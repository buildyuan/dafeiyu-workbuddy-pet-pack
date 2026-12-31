# 版权、许可与署名声明（NOTICE）

本文件说明本仓库各部分内容的权利归属、许可条款与修改记录。转载、镜像或再分发本仓库任何内容前请先阅读本文件。

## 1. 许可分层一览

| 内容 | 位置 | 许可 | 权利人 |
|---|---|---|---|
| 转换脚本、构建脚本与文档（原创部分） | `src/`、`docs/`、`README.md`、`NOTICE.md`、`AGENTS.md` | [MIT](LICENSE) | 本仓库贡献者 |
| 鲸鱼娘派生动画与角色包 | `dist/whale-girl-light-v1.0.2.zip`、`docs/preview.jpg` | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)（全文见 [LICENSE-CC-BY-NC-SA-4.0.txt](LICENSE-CC-BY-NC-SA-4.0.txt)） | 形象原作者及上游项目，见下文第 2 节 |

`LICENSE`（MIT）**只覆盖本仓库的原创脚本与文档**，不覆盖角色形象、动画与角色包 ZIP；角色包相关内容一律按 CC BY-NC-SA 4.0 授权，不能按 MIT 再分发。

## 2. 上游素材来源：PC2005-cloud/dsh-pet

- 项目地址：<https://github.com/PC2005-cloud/dsh-pet>
- 使用内容：仓库内 `dsh-pet/assets/webm/` 下的 17 段 VP9-alpha 透明动画（`待机呼吸休闲.webm`、`工作状态-思考冒泡.webm`、`写代码.webm` 等）。
- 上游许可声明（摘自其 [README](https://github.com/PC2005-cloud/dsh-pet/blob/main/README.md)「许可」一节）：
  - 代码：MIT；
  - 素材（动画/提示词/源视频）：允许开源使用，具体授权参考角色原型的形象授权；
  - **二次创作（二创）约定**：基于本项目的衍生 / 改版 / 换皮作品，在 GitHub 仓库、产品官网等公开渠道上须附上原作者 GitHub 地址 <https://github.com/PC2005-cloud/dsh-pet>（本仓库 README 与本节均已附上）；
  - **形象出处**：宠物形象为社区二创的 DeepSeek「大肥鱼」（鲸鱼娘），**非 DeepSeek 官方形象**；原型「溟月」出自 B 站 [@上善无形](https://space.bilibili.com/4456176)，DeepSeek 版（女仆鲸鱼娘）设计出自 B 站 [@ZipZipPipe](https://space.bilibili.com/4168597)；
  - **形象授权**：[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)（署名 · 非商业 · 相同方式共享），声明原文见 <https://www.bilibili.com/opus/1247156596114456581>：「大肥鱼是遵守 CC BY-NC-SA 4.0 协议的形象，不可以以任何形式商业化。若您非常喜爱该形象，希望其拥有实体，您可以自行定制。」

### 本仓库对上游素材的修改（CC BY-NC-SA 4.0 条款 3(a)(1)(B) 要求的改动说明）

`dist/whale-girl-light-v1.0.2.zip` 中的动画 **并非上游原始文件**，而是由上游 webm 转换得到的派生作品：

1. 使用 FFmpeg 的 `libvpx-vp9` 解码器解码 VP9-alpha 视频并保留透明通道，按 12 fps 抽帧（每段 59–120 帧）；
2. 对 640×360 源帧使用统一窗口（左 86、上 -73、边长 432 的方形裁切）放大到 512×512 透明画布，保证各动作比例与脚底基线一致；
3. 以有损动画 WebP（quality 80、method 4）重新编码，`loop` 按动作类型设置；
4. 按 WorkBuddy Desktop Pet 的 schema 3 命名规范重新映射、命名动作（详见 [docs/action-mapping.md](docs/action-mapping.md)），其中 `leisure_snack` 采用上游「吃白饭」动作、`leisure_phone` 采用「玩游戏气急败坏」动作（上游无「玩手机」动作）；
5. 新编写了 `manifest.json`（含署名与许可字段）并打包为 ZIP，未改动任何上游仓库文件。

派生动画与角色包按上游形象授权继续采用 **CC BY-NC-SA 4.0**，未附加任何额外限制。

## 3. 兼容的桌宠程序：Yujianrx/workbuddy-desktop-pet

- 项目地址：<https://github.com/Yujianrx/workbuddy-desktop-pet>；本仓库按其发布页 [v0.7.3](https://github.com/Yujianrx/workbuddy-desktop-pet/releases/tag/v0.7.3) 的 schema 3 角色包格式制作素材。
- 该项目 [LICENSE](https://github.com/Yujianrx/workbuddy-desktop-pet/blob/main/LICENSE)：程序代码采用 MIT（Copyright 2026 Yujianrx），**不覆盖角色素材**；其内置角色另行授权（薄荷星伴为 Buddy娘 / CC-BY-4.0；蓝色小鱼、白发龙角女仆仅授权该项目使用，原包未声明通用再分发许可），详见其 [NOTICE.md](https://github.com/Yujianrx/workbuddy-desktop-pet/blob/main/NOTICE.md)。
- 本仓库**未包含**该程序的代码、安装包、可执行文件或其任何内置角色素材，也未复制其文档原文；仅按其公开的素材规范制作兼容角色包，并提供指向官方发布页的安装指引。本仓库与该项目作者无隶属或背书关系。

## 4. 使用边界

- **非商业**：依据 CC BY-NC-SA 4.0，不得将角色包及其派生动画用于任何商业目的，包括但不限于售卖、付费分发、付费会员内容、以本仓库内容为主要卖点的广告或赞助变现；商业用途须另行取得形象权利人的授权。
- **署名**：转载或再分发角色包时须保留本 NOTICE 或等效署名（大肥鱼形象：@ZipZipPipe、@上善无形；素材源：PC2005-cloud/dsh-pet；角色包格式：Yujianrx/workbuddy-desktop-pet），并附上许可链接。
- **相同方式共享**：改编角色包后公开分发时，须以 CC BY-NC-SA 4.0 或兼容许可发布，不得附加额外法律限制或技术限制（如 DRM）。
- **商标与官方关系**：DeepSeek、WorkBuddy 等名称仅用于说明用途与兼容对象；本仓库为社区爱好者二创，与 DeepSeek、WorkBuddy 官方及上述上游作者均无关联，亦未获其背书。

## 5. 构建工具（不随仓库分发）

构建脚本运行时会调用本机安装的 Pillow 与 imageio-ffmpeg（含 FFmpeg 可执行文件），它们分别遵循各自发行包中的许可（HPND / BSD 风格许可及 LGPL/GPL 等），本仓库不包含上述软件的二进制文件。

## 6. 免责声明

本声明基于上游仓库及形象作者公开声明的许可信息整理，不构成法律意见；本仓库未独立核验上游形象授权链的完整性。如相关权利人认为本仓库内容不当，请通过 Issue 联系，我们将及时调整或移除相关内容。
