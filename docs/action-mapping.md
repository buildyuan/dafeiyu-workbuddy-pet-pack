# 动作映射与规格

角色包 `dist/whale-girl-light-v1.0.2.zip` 为 schema 3、`quality: light` 长动画包：全部帧为 512×512 透明底动画 WebP，12 fps，单段最长 12 秒，`anchor` 为 `[0, 0, 512, 512]`。共 17 个动作（15 个必填 + 可选 `idle_sleep`、`idle_bow`）、1979 帧。

| 动作标识 | 上游 webm（`dsh-pet/assets/webm/`） | 循环 | 帧数 | 时长 | 体积 |
|---|---|---|---|---|---|
| `idle` | 待机呼吸休闲.webm | 是 | 120 | 10000 ms | 2.82 MB |
| `thinking` | 工作状态-思考冒泡.webm | 是 | 120 | 10000 ms | 3.19 MB |
| `working` | 写代码.webm | 是 | 120 | 10000 ms | 2.77 MB |
| `waiting` | 工作状态-原地踱步张望.webm | 是 | 120 | 10000 ms | 3.07 MB |
| `review` | 工作状态-清点归档.webm | 是 | 120 | 10000 ms | 2.79 MB |
| `done` | 工作状态-雀跃庆祝.webm | 否 | 120 | 10000 ms | 3.10 MB |
| `failed` | 工作状态-垂头叹气冒汗.webm | 否 | 59 | 4917 ms | 1.50 MB |
| `click_wave` | 点击回应-元气挥手.webm | 否 | 120 | 10000 ms | 2.89 MB |
| `click_heart` | 点击回应-开心跃动.webm | 否 | 120 | 10000 ms | 3.10 MB |
| `click_shy` | 点击回应-害羞惊讶.webm | 否 | 120 | 10000 ms | 2.84 MB |
| `click_surprised` | 被吓一跳.webm | 否 | 120 | 10000 ms | 2.86 MB |
| `leisure_snack` | 吃白饭.webm | 是 | 120 | 10000 ms | 2.88 MB |
| `leisure_phone` | 玩游戏气急败坏.webm | 是 | 120 | 10000 ms | 3.15 MB |
| `leisure_stretch` | 超大伸懒腰.webm | 是 | 120 | 10000 ms | 2.83 MB |
| `leisure_music` | 悠闲哼歌.webm | 是 | 120 | 10000 ms | 3.15 MB |
| `idle_sleep` | 睡觉-循环.webm | 否 | 120 | 10000 ms | 2.50 MB |
| `idle_bow` | 女仆屈膝礼仪.webm | 否 | 120 | 10000 ms | 2.75 MB |

## 转换说明

- **解码**：FFmpeg 需显式指定 `-c:v libvpx-vp9` 才能保留 VP9 alpha 透明通道，普通默认解码会得到无透明通道的 RGB 帧。
- **取帧**：`-vf fps=12 -pix_fmt rgba`，每段 59–120 帧。
- **统一画布**：源视频 640×360，取左 86、上 -73、边长 432 的方形窗口（越界部分透明），缩放系数 `512 / 432` 放大到 512×512 画布后粘贴到 `(-102, 87)`；所有动作使用同一窗口，保证角色比例与脚底基线一致。
- **帧时长**：按 12 fps 均分，`base = 83 ms`，前若干帧补 1 ms，使单段时间接近整 10 秒（`failed` 为 4.9 秒）。
- **编码**：动画 WebP，`quality=80`、`method=4`、`minimize_size=False`、`loop=0`（由播放端按 manifest 的 `loop` 控制）。
- **选材取舍**：上游没有「玩手机」动作，`leisure_phone` 以「玩游戏气急败坏」近似；`leisure_snack` 曾尝试「大口吃零食」，但碎屑横向范围过大导致整体显示比例被压小，改用「吃白饭」。
- **校验**：导入 WorkBuddy Desktop Pet v0.7.3 即触发其内置素材校验（格式、每帧尺寸与时长、可见包围盒、anchor、循环设置、SHA-256 清单）；本包已通过完整导入与解码校验。
