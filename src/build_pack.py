# -*- coding: utf-8 -*-
"""Build the "whale-girl · 大肥鱼" character pack for WorkBuddy Desktop Pet.

Pipeline:
  PC2005-cloud/dsh-pet webm (VP9 + alpha, 640x360)
    -> ffmpeg (libvpx-vp9 decoder keeps alpha) -> 12 fps RGBA PNG frames
    -> crop window / scale to 512x512 canvas
    -> animated WebP (loop according to action)
    -> manifest.json (with per-file SHA-256 "files" list) -> ZIP

The ZIP is written reproducibly: fixed member order, fixed member timestamps
(ZIP_DATE_TIME) and deflate level 6, so identical inputs give identical bytes.

Usage:
  python src/build_pack.py                       # download webm from upstream, build dist zip
  python src/build_pack.py --webm-dir C:/cache/webm
  python src/build_pack.py --out dist/whale-girl-light-v1.0.2.zip

Requirements: Python 3.10+, Pillow, imageio-ffmpeg (pip install pillow imageio-ffmpeg).
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from PIL import Image

UPSTREAM_REPO = "PC2005-cloud/dsh-pet"
UPSTREAM_REF = "main"
UPSTREAM_DIR = "dsh-pet/assets/webm"
WEBM_MAGIC = b"\x1a\x45\xdf\xa3"  # EBML header every Matroska/WebM file starts with
ZIP_DATE_TIME = (2026, 12, 31, 0, 0, 0)  # fixed member timestamp -> reproducible ZIP

# action id -> (source webm basename without .webm, loop)
ACTIONS = [
    ("idle", "待机呼吸休闲", True),
    ("thinking", "工作状态-思考冒泡", True),
    ("working", "写代码", True),
    ("waiting", "工作状态-原地踱步张望", True),
    ("review", "工作状态-清点归档", True),
    ("done", "工作状态-雀跃庆祝", False),
    ("failed", "工作状态-垂头叹气冒汗", False),
    ("click_wave", "点击回应-元气挥手", False),
    ("click_heart", "点击回应-开心跃动", False),
    ("click_shy", "点击回应-害羞惊讶", False),
    ("click_surprised", "被吓一跳", False),
    ("leisure_snack", "吃白饭", True),
    ("leisure_phone", "玩游戏气急败坏", True),
    ("leisure_stretch", "超大伸懒腰", True),
    ("leisure_music", "悠闲哼歌", True),
    ("idle_sleep", "睡觉-循环", False),
    ("idle_bow", "女仆屈膝礼仪", False),
]

FPS = 12
OUT = 512
# unified canvas: source 640x360, crop window left=86, top=-73, side=432 -> 512
SCALE = OUT / 432.0
NEW_W, NEW_H = round(640 * SCALE), round(360 * SCALE)
OX, OY = round(-86 * SCALE), round(73 * SCALE)

MANIFEST = {
    "schema": 3,
    "id": "whale-girl",
    "name": "鲸鱼娘 · 大肥鱼",
    "author": "形象设计：B站 @ZipZipPipe（DeepSeek 版女仆鲸鱼娘）；原型「溟月」：B站 @上善无形；素材源：PC2005-cloud/dsh-pet 社区二创（改编）",
    "version": "1.0.2",
    "license": "CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享；https://creativecommons.org/licenses/by-nc-sa/4.0/）",
    "quality": "light",
    "actions": {
        action: {"file": "actions/%s.webp" % action, "loop": bool(loop)}
        for action, _name, loop in ACTIONS
    },
    "anchor": [0, 0, OUT, OUT],
}


def valid_webm(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return fh.read(4) == WEBM_MAGIC
    except OSError:
        return False


def download_webm(name: str, dest: Path, proxy: str) -> None:
    """Download one upstream webm (skipped when a valid cache exists).

    Tries proxy-prefixed raw URL, plain raw URL, then GitHub contents API
    (base64). Raises RuntimeError listing every failure when all sources fail.
    """
    if dest.exists() and dest.stat().st_size > 10_000:
        if valid_webm(dest):
            return
        print("  cached file is not a webm, re-downloading: %s" % dest.name, file=sys.stderr)
        dest.unlink()
    quoted = urllib.parse.quote(name + ".webm")
    raw = "https://raw.githubusercontent.com/%s/%s/%s/%s" % (UPSTREAM_REPO, UPSTREAM_REF, UPSTREAM_DIR, quoted)
    api = "https://api.github.com/repos/%s/contents/%s/%s?ref=%s" % (UPSTREAM_REPO, UPSTREAM_DIR, quoted, UPSTREAM_REF)
    candidates = [raw]
    if proxy:
        candidates.insert(0, proxy.rstrip("/") + "/" + raw)
    headers = {"User-Agent": "whale-girl-workbuddy-pack-builder"}
    failures = []
    for url in candidates:
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60).read()
            if len(data) > 10_000 and data[:4] == WEBM_MAGIC:
                dest.write_bytes(data)
                return
            failures.append("%s: payload is not a webm" % url.split("/")[2])
        except Exception as exc:  # noqa: BLE001
            failures.append("%s: %s" % (url.split("/")[2], exc))
            print("  download failed (%s): %s" % (url.split("/")[2], exc), file=sys.stderr)
    try:
        payload = json.loads(urllib.request.urlopen(urllib.request.Request(api, headers=headers), timeout=60).read())
        data = base64.b64decode(payload["content"])
        if len(data) > 10_000 and data[:4] == WEBM_MAGIC:
            dest.write_bytes(data)
            return
        failures.append("api.github.com: payload is not a webm")
    except Exception as exc:  # noqa: BLE001
        failures.append("api.github.com: %s" % exc)
        print("  download failed (api.github.com): %s" % exc, file=sys.stderr)
    raise RuntimeError("cannot download %s.webm (%s)" % (name, "; ".join(failures)))


def fetch_all(webm_dir: Path, proxy: str) -> None:
    """Prefetch every action webm in parallel; download_webm skips cached files."""
    jobs = [(src, webm_dir / (src + ".webm")) for _action, src, _loop in ACTIONS]
    started = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(lambda job: download_webm(job[0], job[1], proxy), jobs):
            pass
    ready = sum(1 for _name, dest in jobs if dest.exists())
    print("webm cache ready: %d/%d files (%.1fs)" % (ready, len(jobs), time.time() - started))


def decode_frames(ffmpeg: str, webm: Path, out_dir: Path) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-c:v", "libvpx-vp9",
           "-i", str(webm), "-vf", "fps=%d" % FPS, "-pix_fmt", "rgba", str(out_dir / "%04d.png")]
    subprocess.run(cmd, check=True)
    files = sorted(glob.glob(str(out_dir / "*.png")))
    if not files:
        raise RuntimeError("no frames decoded from " + str(webm))
    return files


def durations_for(n: int) -> list[int]:
    total = round(n * 1000.0 / FPS)
    base = int(1000.0 / FPS)
    extra = total - base * n
    return [base + 1 if i < extra else base for i in range(n)]


def encode_action(files: list[str], out_path: Path) -> tuple[int, int]:
    frames = []
    for f in files:
        im = Image.open(f).convert("RGBA").resize((NEW_W, NEW_H), Image.LANCZOS)
        canvas = Image.new("RGBA", (OUT, OUT), (0, 0, 0, 0))
        canvas.paste(im, (OX, OY))
        frames.append(canvas)
    durations = durations_for(len(frames))
    frames[0].save(out_path, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, quality=80, method=4, minimize_size=False)
    return len(frames), sum(durations)


def add_entry(zf: zipfile.ZipFile, src: Path, arcname: str) -> None:
    """Write one ZIP member with fixed metadata for reproducible output."""
    info = zipfile.ZipInfo(arcname, date_time=ZIP_DATE_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    zf.writestr(info, src.read_bytes(), compresslevel=6)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Build the whale-girl character pack ZIP")
    parser.add_argument("--webm-dir", type=Path, default=repo_root / "build" / "webm",
                        help="cache directory for upstream webm files (downloaded if missing)")
    parser.add_argument("--out", type=Path,
                        default=repo_root / ("dist/whale-girl-light-v%s.zip" % MANIFEST["version"]),
                        help="output ZIP path (default: dist/whale-girl-light-v<manifest version>.zip)")
    parser.add_argument("--proxy", default="https://gh-proxy.com/",
                        help="raw.githubusercontent.com acceleration prefix; pass '' to disable")
    args = parser.parse_args()

    try:
        import imageio_ffmpeg
    except ImportError:
        print("missing dependency: pip install pillow imageio-ffmpeg", file=sys.stderr)
        return 1
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    webm_dir: Path = args.webm_dir
    webm_dir.mkdir(parents=True, exist_ok=True)
    out_zip: Path = args.out
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    started = time.time()
    fetch_all(webm_dir, args.proxy)
    with tempfile.TemporaryDirectory(prefix="whale-girl-pack-") as tmp:
        stage = Path(tmp)
        actions_dir = stage / "actions"
        actions_dir.mkdir()
        for action, webm_name, _loop in ACTIONS:
            webm = webm_dir / (webm_name + ".webm")
            frames_dir = stage / "frames" / action
            files = decode_frames(ffmpeg, webm, frames_dir)
            n, ms = encode_action(files, actions_dir / (action + ".webp"))
            shutil.rmtree(frames_dir)
            print("%-16s frames=%-3d total_ms=%-5d size=%.2f MB  <- %s" % (
                action, n, ms, (actions_dir / (action + ".webp")).stat().st_size / 1048576, webm_name))
        manifest = dict(MANIFEST)
        manifest["actions"] = {k: dict(v) for k, v in MANIFEST["actions"].items()}
        manifest["files"] = {
            "actions/%s.webp" % action: hashlib.sha256((actions_dir / (action + ".webp")).read_bytes()).hexdigest()
            for action, _src, _loop in ACTIONS
        }
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with zipfile.ZipFile(out_zip, "w") as zf:
            add_entry(zf, stage / "manifest.json", "manifest.json")
            for action, _src, _loop in ACTIONS:
                add_entry(zf, actions_dir / (action + ".webp"), "actions/%s.webp" % action)
    print("zip: %s  %.2f MB  sha256=%s  (%.1fs)" % (
        out_zip, out_zip.stat().st_size / 1048576,
        hashlib.sha256(out_zip.read_bytes()).hexdigest(), time.time() - started))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
