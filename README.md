# SlaySpire2TheWatcher — 观者（The Watcher）移植 Mod

将《杀戮尖塔 1》的第四角色 **观者（The Watcher）** 完整移植到《杀戮尖塔 2》（`v0.111.1` + `BaseLib v3.4.10`）。

## 已移植内容

- **核心机制与能力（25 个）**：平静 / 愤怒 / 神格三大姿态、真言、印记、预见（复用 BaseLib `ScryCmd`）、保留，以及精神堡垒、急躁、如水、涅槃、战歌、研习、虔诚、天神形态、确立、掌控现实、欧米茄、斋戒、收集、积怒、自由攻击、格挡返还、挥手、亵渎、腾跃额外回合。
- **卡牌（88 张）**：基础 4 + 普通 19 + 罕见 35 + 稀有 17 = **75 张紫卡**，外加 **8 张衍生牌**（奇迹、惩戒、安全、洞见、穿破暴力、灭除、贝塔、欧米茄）和 **5 张选择项**（许愿 3 项 + 姿态药水 2 项）。
- **专属遗物（9 件）**：至纯之水、圣水、手摇鼓、二元性、泪滴吊坠盒、斗篷扣、黄金眼、紫色莲花、美琅脂。
- **专属药水（3 瓶）**：瓶装奇迹、姿态药水、仙馔密酒。
- **资源与本地化**：包含从《杀戮尖塔 1》提取的卡图、遗物、能力、药水、选人图标、紫球能量图标，以及完整简体中文 (`zhs`) 与英文 (`eng`) 本地化 JSON。

> 说明：战斗立绘使用从《杀戮尖塔 1》Spine 骨骼渲染的透明 PNG 站姿图，选人界面显示 1 代原画全屏背景与头像；如需替换任何美术资源，直接替换 `WatcherMod/images/` 下对应 `.png` 后重新构建即可。

## 安装与分享给朋友

### 方式一：直接通过 GitHub Release 安装（推荐，立即可用）

1. 在 Steam 创意工坊订阅 **BaseLib**（`>= 3.4.10`）。
2. 前往本仓库 [Releases](https://github.com/iwannayouhearme/SlaySpire2TheWatcher/releases) 下载 `WatcherMod-v1.0.0.zip`。
3. 解压出 `WatcherMod/` 文件夹，放到游戏安装目录的 `mods/` 下：
   `<Steam安装目录>\steamapps\common\Slay the Spire 2\mods\WatcherMod\`
   （目录内应包含 `WatcherMod.dll`、`WatcherMod.pck`、`WatcherMod.json`、`WatcherMod.pdb`）。
4. 启动游戏，在 **设置 → 模组（Mods）** 中同时启用 **BaseLib** 与 **The Watcher (观者)**，重启游戏即可游玩（联机时双方启用相同版本即可）。

### 方式二：上传到 Steam 创意工坊（好友一键订阅）

- 使用官方命令行工具 [`megacrit/sts2-mod-uploader`](https://github.com/megacrit/sts2-mod-uploader)，将 `WatcherMod/` 放入工作区 `content/` 目录，配置 `workshop.json`（声明 BaseLib 依赖、可见性可设为好友可见或公开）与小于 1MB 的 `image.png` 后执行上传；
- 或在创意工坊使用游戏内上传工具（如 **Workshop Uploader**）绑定本地 `WatcherMod` 直接提交。
- 注：Steam 创意工坊提交后会进入 Mega Crit 的审核队列，审核通过后其他玩家即可搜索订阅。

## 环境依赖

- 《杀戮尖塔 2》（Steam 安装，`v0.111.1`）
- Steam 创意工坊订阅并启用 **BaseLib**（`v3.4.10`）
- **.NET 9 SDK**（无需安装 Godot 编辑器，`WatcherMod.csproj` 使用 NuGet 包 `BSchneppe.StS2.PckPacker` 自动打包 `.pck`）

## 构建与部署

```powershell
# 编译 Release 并自动生成 .pck、部署到 <STS2>/mods/WatcherMod/
dotnet build WatcherMod.csproj -c Release

# 全量校验（模型数、双语 JSON、贴图、PCK 结构）
python tools/validate_mod.py --check-pck
```

> 若本地安装了《杀戮尖塔 1》，可通过 `python tools/extract_sts1_assets.py` 和 `python tools/generate_localization.py` 重新从 `desktop-1.0.jar` 提取资源与基础文本。
>
> **免责声明**：本仓库包含的《杀戮尖塔 1》相关美术与文本素材版权归 Mega Crit Games 所有，仅用于个人学习与非商业 Mod 开发移植。
