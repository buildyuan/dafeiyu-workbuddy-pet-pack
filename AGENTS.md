# AGENTS.md

本文件写给在本仓库里工作的编码 Agent（Codex / Claude Code / WorkBuddy 等 CLI Agent），用来全自动完成「改素材 → 重建角色包 → 校验 → 导入桌宠 → 收尾提交」这条链路。开始动手前请通读本文件与 `NOTICE.md`，红线在第 4 节。

## 1. 项目一句话与当前状态

把上游 [PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet) 的「鲸鱼娘 · 大肥鱼」VP9-alpha 动画，转成 [Yujianrx/workbuddy-desktop-pet](https://github.com/Yujianrx/workbuddy-desktop-pet)（桌面搭子）的 schema 3 角色包并打包分发。

| 项 | 当前值 |
|---|---|
| 分支 / 版本 | `main` / `v1.0.1`（tag `v1.0.1`） |
| 唯一改动入口 | `src/build_pack.py`（单文件，无第三方仓库内依赖） |
| 产物 | `dist/whale-girl-light-v1.0.1.zip`，约 48.1 MB，SHA-256 `df58fea87156f2cbd8e991e6563e14081cd81b76f3e1cca730cd25ea02eb5072` |
| 规格 | schema 3、`quality: light`、17 动作（15 必填 + `idle_sleep`、`idle_bow`）、1979 帧、512×512 透明底动画 WebP、12 fps、`anchor [0,0,512,512]` |
| 运行平台 | Windows 10/11 x64（桌面搭子仅支持 Windows；构建脚本跨平台） |
| 依赖 | Python 3.10+、`pillow`、`imageio-ffmpeg`（自带 ffmpeg 二进制，无需系统装 ffmpeg） |

目录：`src/build_pack.py` 构建脚本；`dist/` 分发 ZIP；`docs/` 安装、动作映射与预览图；`NOTICE.md`/`LICENSE`/`LICENSE-CC-BY-NC-SA-4.0.txt` 许可文件；`build/` 下载缓存（已 gitignore，不入库）。

## 2. 快速路径（TL;DR）

```bash
pip install pillow imageio-ffmpeg
python src/build_pack.py --webm-dir build/webm --out dist/whale-girl-light-v1.0.1.zip
```

Windows 上的导入与切换（PowerShell）：

```powershell
$exe = "$env:LOCALAPPDATA\Programs\WorkBuddyDesktopPet\WorkBuddyDesktopPet.exe"
& $exe --import-pet ".\dist\whale-girl-light-v1.0.1.zip"   # 成功会打印角色 key（32 位十六进制）
& $exe --list-pets                                         # 应出现「鲸鱼娘 · 大肥鱼」light
```

设为当前显示角色（必须先退出桌宠再改，避免被运行时覆盖）：

1. `taskkill /IM WorkBuddyDesktopPet.exe /F`，确认 `tasklist` 里已无该进程；
2. 备份 `%LOCALAPPDATA%\WorkBuddyDesktopPet\settings.json`，把其中 `character` 改为上一步输出的 key，**写临时文件后 `os.replace` 原子替换**；
3. 用桌面快捷方式「WorkBuddy 桌宠」或 `explorer.exe "<桌面>\WorkBuddy 桌宠.lnk"` 重新拉起（注意：直接在 Agent 终端里 `Start-Process` 起的 GUI 进程可能随命令结束被回收，用 `explorer.exe` 或用户双击更稳）；
4. `tasklist /FI "IMAGENAME eq WorkBuddyDesktopPet.exe"` 确认进程存活，并用 Pillow `ImageGrab.grab(all_screens=True)` 截屏核对右下角显示。

## 3. 校验清单（改动后逐项过）

1. `python -m py_compile src/build_pack.py` 通过；
2. 构建输出 17 行动作日志，无 `download failed` 重试失败、无 ffmpeg 报错，ZIP 体积在 45–52 MB 区间；
3. 解压检查 `manifest.json`：`schema == 3`、`quality == "light"`、17 个动作、`anchor == [0, 0, 512, 512]`、`author` 含三方署名、`license` 含 `CC BY-NC-SA 4.0` 与许可链接；若 manifest 含 `files` 哈希清单，17 项 SHA-256 须与解压出的文件逐一一致（v1.0.1 `dist` 为旧构建产物，暂无此字段，见常见坑）；
4. 逐动作解码动画 WebP：尺寸 512×512、模式带 alpha、帧数 8–240、帧时长 80–85 ms、总时长为 10 s（`failed` 段约 4.9 s）；
5. 导入桌面搭子成功（`--import-pet` 返回 0 且 `--list-pets` 能看到该角色）——导入本身就会运行其内置校验（尺寸、透明度、包围盒、anchor、帧数、时长、清单哈希）；
6. 若脚本或文档有改动：`git status` 干净、本次提交信息合规、文档里的帧数/时长/体积/manifest 数值与实际产物一致（`docs/action-mapping.md` 的表格、`README.md` 的「1979 帧 / 约 48 MB」）；
7. 未安装桌面搭子的环境：第 5 步可跳过，用仓库外的方式拉取官方 `tools/validate_pet_pack.py`（`https://raw.githubusercontent.com/Yujianrx/workbuddy-desktop-pet/main/tools/validate_pet_pack.py`）做等价校验，并在交付说明中写明未做实机导入。

## 4. 红线（不可违反）

1. **署名与许可不得删改**：`MANIFEST` 的 `author` 必须保留 B 站 @ZipZipPipe（DeepSeek 版女仆鲸鱼娘设计）、B 站 @上善无形（原型「溟月」）、素材源 `PC2005-cloud/dsh-pet`；`license` 必须保留 `CC BY-NC-SA 4.0` 及许可链接。README、NOTICE 里的上游仓库地址与许可链接不得移除。
2. **不得夹带上游程序**：仓库中不得加入 `workbuddy-desktop-pet` 的源码、安装包、可执行文件或其内置角色素材（薄荷星伴等素材另行授权、不可再分发）；也不得加入 dsh-pet 的代码文件或 webm 原片——`build/` 是本地缓存，不提交。
3. **非商业**：不得引入付费、赞助解锁、广告变现等商业化内容，也不得给素材附加 DRM 或额外限制（违反 BY-NC-SA 的相同方式共享条款）。
4. **动作集合固定**：必填 15 个 `idle` `thinking` `working` `waiting` `review` `done` `failed` `click_wave` `click_heart` `click_shy` `click_surprised` `leisure_snack` `leisure_phone` `leisure_stretch` `leisure_music`，可选 `idle_sleep` `idle_bow`。增删改动作 id 需先确认桌面搭子 schema 3 仍接受，且要同步 `manifest`、`README.md`、`docs/action-mapping.md`；循环语义（`loop` 是/否）不要随意翻转。
5. **画面几何参数是全局的**：`SCALE = 512/432`、统一裁切窗口（左 86、上 -73、边长 432）、粘贴偏移 `(-102, 87)` 是所有动作共用的。只改单个动作的窗口或缩放会破坏比例与脚底基线；确要改，必须对全部 17 个动作重算可见包围盒并目检。
6. **上游取数参数不要乱动**：`UPSTREAM_REPO = PC2005-cloud/dsh-pet`、`UPSTREAM_DIR = dsh-pet/assets/webm`、`UPSTREAM_REF = main`；换素材源等于换授权链，须先重做许可评估。
7. **版本号联动**：`--out` 默认名与 `dist/` 文件名由 `MANIFEST["version"]` 派生；发新版时同步改 `MANIFEST["version"]`，以及 README、NOTICE、`docs/install.md`、`docs/action-mapping.md` 中出现的 `v1.0.1` / `whale-girl-light-v1.0.1.zip` 字样，并打同名 tag。
8. **Git**：不 `push --force`、不在已发布提交上 `amend`、不重打已有 tag；无用户明确指示不要 `git push` 或创建远程仓库。仓库 git 身份为 `buildyuan <buildyuan@outlook.com>`，不要改为占位身份或他人信息。

## 5. 常见坑

- **透明通道丢失**：ffmpeg 必须显式 `-c:v libvpx-vp9` 解码，默认解码器给出的是无 alpha 的 RGB 帧（脚本已处理）。
- **GitHub 直连不稳**：`download_webm` 依次尝试 `gh-proxy.com` 加速、raw 直连、GitHub contents API（base64），三者都失败才会抛 `RuntimeError`（汇总各源失败原因）；不要删掉这个兜底逻辑。
- **角色 key 只随内容变化**：`--import-pet` 输出的 32 位 key 由包内文件名与文件内容字节计算，与 ZIP 时间戳等容器元数据无关（当前 `dist` 的 ZIP 对应 `d3fa6567ac1d9c7ec306a51fb28909ac`）。任何脚本都应以 `--import-pet` 实际输出为准，不要硬编码。
- **v1.0.1 `dist` 是旧构建器的产物**：自「构建管线可复现」提交起，构建器固定 ZIP 条目时间戳（`ZIP_DATE_TIME`）并在 `manifest.json` 写入 `files` 哈希清单，还会校验缓存 webm 的 EBML 魔数。用它重建会得到与 `dist` 内容等价但不逐字节相同的 ZIP（两者都通过官方校验），属预期；发布新版时直接以新构建器产物作为 `dist` 并按红线 7 联动版本号。
- **改 `settings.json` 前必须退出桌宠**：运行中的进程会回写配置；写入用「临时文件 + `os.replace`」，并先备份 `settings.json.bak`。
- **许可文本已随仓库分发**：CC BY-NC-SA 4.0 全文在 `LICENSE-CC-BY-NC-SA-4.0.txt`，无需联网重下，也不得删除。

## 6. 提交与文档规范

- 提交信息用中文 + Conventional Commits 前缀：`feat:`、`fix:`、`docs:`、`chore:`，首行不超过 60 字；
- 文档一律简体中文、全角中文标点（引号用「」或“”），代码块与命令内保持 ASCII；
- 改动产物后更新 `docs/action-mapping.md` 的帧数/时长/体积表格与 `README.md` 的汇总数字，确保文档与 `dist/` 一致；
- 新增素材或派生动画一律标注 CC BY-NC-SA 4.0 并在 `NOTICE.md` 的修改说明里补充改动要点。
