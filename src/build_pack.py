# -*- coding: utf-8 -*-
"""Build the "whale-girl · 大肥鱼" character pack for WorkBuddy Desktop Pet.

Pipeline:
  PC2005-cloud/dsh-pet webm (VP9 + alpha, 640x360)
    -> ffmpeg (libvpx-vp9 decoder keeps alpha) -> 12 fps RGBA PNG frames
    -> crop window / scale to 512x512 canvas
    -> animated WebP (loop according to action) -> manifest.json -> ZIP

Usage:
  python src/build_pack.py                       # download webm from upstream, build dist zip
  python src/build_pack.py --webm-dir C:/cache/webm
  python src/build_pack.py --out dist/whale-girl-light-v1.0.1.zip

Requirements: Python 3.10+, Pillow, imageio-ffmpeg (pip install pillow imageio-ffmpeg).
"""
from __future__ import annotations

import argparse
import base64
import glob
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
    "version": "1.0.1",
    "license": "CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享；https://creativecommons.org/licenses/by-nc-sa/4.0/）",
    "quality": "light",
    "actions": {
        action: {"file": "actions/%s.webp" % action, "loop": bool(loop)}
        for action, _name, loop in ACTIONS
    },
    "anchor": [0, 0, OUT, OUT],
}


def download_webm(name: str, dest: Path, proxy: str) -> None:
    """Download one upstream webm. Tries raw URL, optional gh-proxy, then GitHub contents API."""
    if dest.exists() and dest.stat().st_size > 10_000:
        return
    quoted = urllib.parse.quote(name + ".webm")
    raw = "https://raw.githubusercontent.com/%s/%s/%s/%s" % (UPSTREAM_REPO, UPSTREAM_REF, UPSTREAM_DIR, quoted)
    api = "https://api.github.com/repos/%s/contents/%s/%s?ref=%s" % (UPSTREAM_REPO, UPSTREAM_DIR, quoted, UPSTREAM_REF)
    candidates = [raw]
    if proxy:
        candidates.insert(0, proxy.rstrip("/") + "/" + raw)
    headers = {"User-Agent": "whale-girl-workbuddy-pack-builder"}
    for url in candidates:
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60).read()
            if len(data) > 10_000:
                dest.write_bytes(data)
                return
        except Exception as exc:  # noqa: BLE001
            print("  download failed (%s): %s" % (url.split("/")[2], exc), file=sys.stderr)
    payload = json.loads(urllib.request.urlopen(urllib.request.Request(api, headers=headers), timeout=60).read())
    dest.write_bytes(base64.b64decode(payload["content"]))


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


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Build the whale-girl character pack ZIP")
    parser.add_argument("--webm-dir", type=Path, default=repo_root / "build" / "webm",
                        help="cache directory for upstream webm files (downloaded if missing)")
    parser.add_argument("--out", type=Path, default=repo_root / "dist" / "whale-girl-light-v1.0.1.zip")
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
    with tempfile.TemporaryDirectory(prefix="whale-girl-pack-") as tmp:
        stage = Path(tmp)
        actions_dir = stage / "actions"
        actions_dir.mkdir()
        for action, webm_name, _loop in ACTIONS:
            webm = webm_dir / (webm_name + ".webm")
            download_webm(webm_name, webm, args.proxy)
            frames_dir = stage / "frames" / action
            files = decode_frames(ffmpeg, webm, frames_dir)
            n, ms = encode_action(files, actions_dir / (action + ".webp"))
            shutil.rmtree(frames_dir)
            print("%-16s frames=%-3d total_ms=%-5d size=%.2f MB  <- %s" % (
                action, n, ms, (actions_dir / (action + ".webp")).stat().st_size / 1048576, webm_name))
        manifest = dict(MANIFEST)
        manifest["actions"] = {k: dict(v) for k, v in MANIFEST["actions"].items()}
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.write(stage / "manifest.json", "manifest.json")
            for action, _name, _loop in ACTIONS:
                zf.write(actions_dir / (action + ".webp"), "actions/%s.webp" % action)
    print("zip: %s  %.2f MB  (%.1fs)" % (out_zip, out_zip.stat().st_size / 1048576, time.time() - started))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
