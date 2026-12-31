# 鲸鱼娘 · 大肥鱼 —— WorkBuddy 桌面搭子角色包

把社区桌宠项目 [PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet) 的「鲸鱼娘 · 大肥鱼」动画转成 [WorkBuddy Desktop Pet（桌面搭子）](https://github.com/Yujianrx/workbuddy-desktop-pet) 的 schema 3 角色包，附完整转换脚本与安装说明。换上后，鲸鱼娘会跟随 WorkBuddy 任务状态切换思考、执行、完成、失败等动作，并支持点击互动与随机闲置动作。

> 本仓库是基于 dsh-pet 的**非官方二创衍生项目**，原作者 GitHub 地址：<https://github.com/PC2005-cloud/dsh-pet>。角色形象非 DeepSeek 官方形象，详见 [NOTICE.md](NOTICE.md)。

![角色包 17 个动作预览](docs/preview.jpg)

## 包内内容

| 文件 | 说明 |
|---|---|
| [`dist/whale-girl-light-v1.0.1.zip`](dist/whale-girl-light-v1.0.1.zip) | 可直接导入的角色包（约 48 MB）：17 个动作、1979 帧、512×512 透明底动画 WebP、12 fps |
| [`src/build_pack.py`](src/build_pack.py) | 从上游 webm 重新生成角色包的脚本（下载 → 解码 → 裁切缩放 → 编码 → 打包） |
| [`docs/install.md`](docs/install.md) | 桌面搭子安装、导入角色包、设为当前角色与清理步骤 |
| [`docs/action-mapping.md`](docs/action-mapping.md) | 17 个动作与上游素材的对应表、帧数与时长 |
| [`NOTICE.md`](NOTICE.md) | 署名、许可分层与修改说明 |
| `LICENSE` / `LICENSE-CC-BY-NC-SA-4.0.txt` | 原创代码 MIT；角色包 CC BY-NC-SA 4.0 |

## 快速开始

1. **安装桌面搭子**：从 [workbuddy-desktop-pet Releases](https://github.com/Yujianrx/workbuddy-desktop-pet/releases/latest) 下载 Windows x64 安装包（本包在 v0.7.3 上验证通过；因含可选动作 `idle_sleep`、`idle_bow`，需 v0.7.0 及以上）并按向导安装；本仓库不包含该程序本体。
2. **导入角色包**：在本仓库下载 `dist/whale-girl-light-v1.0.1.zip`（发布到 GitHub 后也可在 Releases 附件下载），打开桌宠的「角色」页 →「导入 ZIP」→ 选择该文件；或使用命令行：

   ```powershell
   & "$env:LOCALAPPDATA\Programs\WorkBuddyDesktopPet\WorkBuddyDesktopPet.exe" --import-pet ".\whale-girl-light-v1.0.1.zip"
   ```

3. **启用**：在「角色」页选中「鲸鱼娘 · 大肥鱼」并启用；任务联动需重启一次 WorkBuddy 客户端加载插件后生效。
4. 完整步骤（含隐藏官方猫 Buddy、替换旧桌宠、清理）见 [docs/install.md](docs/install.md)。

## 动作映射

| 分类 | 动作标识 | 上游动作 | 循环 |
|---|---|---|---|
| 任务状态 | `idle` `thinking` `working` `waiting` `review` | 待机呼吸休闲、思考冒泡、写代码、原地踱步张望、清点归档 | 是 |
| 任务状态 | `done` `failed` | 雀跃庆祝、垂头叹气冒汗 | 否 |
| 点击回应 | `click_wave` `click_heart` `click_shy` `click_surprised` | 元气挥手、开心跃动、害羞惊讶、被吓一跳 | 否 |
| 休闲 | `leisure_snack` `leisure_phone` `leisure_stretch` `leisure_music` | 吃白饭、玩游戏气急败坏、超大伸懒腰、悠闲哼歌 | 是 |
| 可选闲置 | `idle_sleep` `idle_bow` | 睡觉-循环、女仆屈膝礼仪 | 否 |

完整帧数、时长与改动说明见 [docs/action-mapping.md](docs/action-mapping.md)。

## 重新构建

依赖 Python 3.10+、`pillow`、`imageio-ffmpeg`：

```bash
pip install pillow imageio-ffmpeg
python src/build_pack.py --webm-dir build/webm --out dist/whale-girl-light-v1.0.1.zip
```

脚本会从 `PC2005-cloud/dsh-pet` 下载所需 webm（默认经 `gh-proxy.com` 加速，可用 `--proxy ""` 关闭），逐动作解码为 12 fps 帧序列后重新编码并打包；构建产物统一为 512×512（`quality: light`）。生成后可导入桌面搭子验证，导入成功即通过其素材校验（格式、帧数、时长、透明度与 anchor 边界）。

## 给自动化 Agent

仓库根目录附 [AGENTS.md](AGENTS.md)：写明重建命令、导入与切换步骤、校验清单、禁改红线与常见坑，可直接交给 CLI 编码 Agent（Codex、Claude Code、WorkBuddy 等）全自动执行「改素材 → 重建 → 校验 → 导入桌宠 → 提交」。

## 许可与署名

| 内容 | 许可 |
|---|---|
| 本仓库原创脚本与文档 | MIT（见 [LICENSE](LICENSE)） |
| 角色包 ZIP、派生动画与预览图 | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)（署名 · 非商业 · 相同方式共享） |

- 形象出处：「大肥鱼」原型「溟月」出自 B 站 [@上善无形](https://space.bilibili.com/4456176)，DeepSeek 版（女仆鲸鱼娘）设计出自 B 站 [@ZipZipPipe](https://space.bilibili.com/4168597)；素材动画来自 [PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet)（其 README 声明素材允许开源使用、形象授权为 CC BY-NC-SA 4.0）。
- 本仓库不含 [workbuddy-desktop-pet](https://github.com/Yujianrx/workbuddy-desktop-pet) 的程序代码、安装包及其内置角色素材（其程序代码为 MIT，角色素材另行授权、不可按 MIT 再分发）。
- **禁止任何形式的商业使用**；转载请注明出处并保留 [NOTICE.md](NOTICE.md)；改编后公开分发须继续采用 CC BY-NC-SA 4.0。完整条款、改动说明与免责声明见 [NOTICE.md](NOTICE.md)。

## English summary

An unofficial, non-commercial fan-made character pack that converts the "whale girl · 大肥鱼" animations from [PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet) into a schema-3 pack for [WorkBuddy Desktop Pet](https://github.com/Yujianrx/workbuddy-desktop-pet). Original scripts and docs are MIT-licensed; the character pack and derived animations are licensed under CC BY-NC-SA 4.0 (attribution: character design by @ZipZipPipe and @上善无形 via dsh-pet, non-commercial, share-alike). No code, installer, or built-in character assets from workbuddy-desktop-pet are included. Not affiliated with or endorsed by DeepSeek, WorkBuddy, or the upstream authors.
