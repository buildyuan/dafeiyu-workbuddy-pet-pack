# 安装与导入指南（Windows）

本指南说明如何把「鲸鱼娘 · 大肥鱼」角色包装进 WorkBuddy Desktop Pet，并替换掉桌面上原有的桌宠。全程只需要普通用户权限。

## 1. 安装 WorkBuddy Desktop Pet（v0.7.3 及以上）

- 官方发布页：<https://github.com/Yujianrx/workbuddy-desktop-pet/releases/latest>
- 下载 `workbuddy-desktop-pet-0.7.3-windows-x64-setup.exe`（单用户安装，无需管理员权限，无需安装 Python）。v0.7.3 安装包的 SHA-256 为 `061c55acfc72efab4badf9c473d05d0665f20327dc49de5b568e78a546b1aad3`，可在 PowerShell 中用 `Get-FileHash .\workbuddy-desktop-pet-0.7.3-windows-x64-setup.exe -Algorithm SHA256` 核对。
- 双击按向导安装，向导会询问是否接入 WorkBuddy、余额查询、手动签到和开机自启，按需勾选；也可以静默安装：

  ```powershell
  .\workbuddy-desktop-pet-0.7.3-windows-x64-setup.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-
  ```

- 安装完成后：程序位于 `%LOCALAPPDATA%\Programs\WorkBuddyDesktopPet\`，数据位于 `%LOCALAPPDATA%\WorkBuddyDesktopPet\`，桌面出现「WorkBuddy 桌宠」快捷方式，安装向导会自动把联动插件写入 `%USERPROFILE%\.workbuddy\settings.json`（原配置备份在数据目录 `backups\` 下）。

## 2. 导入角色包

图形界面：右键桌宠（或胶囊）→「角色」页 →「导入 ZIP」→ 选择 `dist/whale-girl-light-v1.0.2.zip` → 预览动作后启用「鲸鱼娘 · 大肥鱼」。

命令行（适合脚本化）：

```powershell
$exe = "$env:LOCALAPPDATA\Programs\WorkBuddyDesktopPet\WorkBuddyDesktopPet.exe"
& $exe --import-pet ".\dist\whale-girl-light-v1.0.2.zip"
& $exe --list-pets
```

导入成功会输出角色 `key`（32 位十六进制）、名称与画质 `light`。角色包会被复制到 `%LOCALAPPDATA%\WorkBuddyDesktopPet\characters\<key>\`，原始 ZIP 不会被修改。

设为默认角色：在「角色」页选中并启用即可；也可在桌面搭子关闭时修改数据目录 `settings.json` 的 `character` 字段为该 `key` 后重新启动。

## 3. 使任务联动生效

- 首次安装后需**重启一次 WorkBuddy 客户端**，使其加载新写入的联动插件；重启后新开会话或执行任务时，鲸鱼娘会随状态切换思考、执行、完成、失败等动作。
- 若只看余额，重启后可正常读取；本机用量与账户余额相互独立。
- 不需要联动时可在桌面搭子「设置」页解除接入，原 WorkBuddy 配置会自动还原。

## 4. 只保留鲸鱼娘

WorkBuddy 客户端自带的桌面 Buddy（抱花小猫）与桌面搭子是两个独立程序，不会自动消失。右键官方 Buddy →「隐藏宠物」，或在 WorkBuddy「设置 → 桌面 Buddy」关闭显示即可。

若此前装过其他独立桌宠（如 dsh-pet 鲸鱼娘），在同一界面结束其进程并删除对应快捷方式即可，避免两只桌宠同时出现。

## 5. 替换与清理旧桌宠（示例：dsh-pet 独立版）

1. 确认旧桌宠进程已退出（任务管理器结束 `dsh-pet.exe`）。
2. 删除桌面旧快捷方式。
3. 删除旧程序目录 `%LOCALAPPDATA%\Programs\dsh-pet-0.4.15-win-x64\`。
4. 删除旧数据目录 `%USERPROFILE%\.dsh\dsh-pet\`（若 `.dsh` 已为空可一并删除）。
5. 删除 Electron 缓存目录 `%APPDATA%\dsh-pet\`。

## 6. 常见问题

| 现象 | 处理 |
|---|---|
| 导入报「完整互动包每段需要 8–240 帧」或尺寸错误 | 确认桌面搭子版本 ≥ v0.7.0（schema 3 支持始于 v0.7.0 之前，但可选 `idle_sleep`/`idle_bow` 需 v0.7.0 及以上；本包在 v0.7.3 验证通过），旧版程序不支持 schema 3 |
| 导入成功但桌面上没变化 | 到「角色」页手动选中「鲸鱼娘 · 大肥鱼」，或右键桌宠 →「角色」切换 |
| 任务状态联动不更新 | 重启 WorkBuddy 客户端；在桌面搭子设置里确认已接入且插件状态正常 |
| 开机不自动出现 | 在桌面搭子「设置」里开启开机自启，或把桌面快捷方式放入 `shell:startup` |
| 想恢复内置角色 | 在「角色」页切回内置角色，或在设置中移除该角色包 |
