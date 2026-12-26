# SlaySpire2TheWatcher — 观者（The Watcher）移植 Mod

将《杀戮尖塔 1》的第四角色 **观者（The Watcher）** 完整移植到《杀戮尖塔 2》（`v0.111.1` + `BaseLib v3.4.10`）。

## 已移植内容

- **核心机制与能力（25 个）**：平静 / 愤怒 / 神格三大姿态、真言、印记、预见（复用 BaseLib `ScryCmd`）、保留，以及精神堡垒、急躁、如水、涅槃、战歌、研习、虔诚、天神形态、确立、掌控现实、欧米茄、斋戒、收集、积怒、自由攻击、格挡返还、挥手、亵渎、腾跃额外回合。
- **卡牌（88 张）**：基础 4 + 普通 19 + 罕见 35 + 稀有 17 = **75 张紫卡**，外加 **8 张衍生牌**（奇迹、惩戒、安全、洞见、穿破暴力、灭除、贝塔、欧米茄）和 **5 张选择项**（许愿 3 项 + 姿态药水 2 项）。
- **专属遗物（9 件）**：至纯之水、圣水、手摇鼓、二元性、泪滴吊坠盒、斗篷扣、黄金眼、紫色莲花、美琅脂。
- **专属药水（3 瓶）**：瓶装奇迹、姿态药水、仙馔密酒。
- **资源与本地化**：包含从《杀戮尖塔 1》提取的卡图、遗物、能力、药水、选人图标、紫球能量图标，以及完整简体中文 (`zhs`) 与英文 (`eng`) 本地化 JSON。

> 说明：战斗/营地/商店骨骼动画目前通过 `BaseLib` 的 `PlaceholderCharacterModel` 复用 2 代骨架以保证兼容稳定；如需替换任何美术资源，直接替换 `WatcherMod/images/` 下对应 `.png` 后重新构建即可。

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
