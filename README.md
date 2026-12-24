# WorldBox Debug Tools 简体中文汉化

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

把 WorldBox（Steam 版 0.51.2，Unity 2022.3.60f1）内置调试面板 **Debug Tools** 完整汉化为简体中文，并已实机安装验证通过。

- 术语与译名全部对照游戏自带官方简体中文词库（`locales/cz/*`，共 6345 个 key），不自创专名译法。
- 只改两个文件：`worldbox_Data/resources.assets` 与 `worldbox_Data/Managed/Assembly-CSharp.dll`。
- 安装前自动备份原文件，可一键回滚。

## 汉化成果

| 项目 | 数量 | 说明 |
|---|---:|---|
| 按钮 | **145 / 145** | 15 个主分区 141 个 + `content_art` 4 个；不修改 GameObject 名，`UiDebugButton.Start()` 里把枚举名翻译后显示，`Awake()` 的 `Enum.Parse` 原样保留 |
| 静态文本 | **42** | 面板标题「调试工具」、15 个主分区标题+描述、Autotester 标题与 16 个标签、彩蛋标题、Art Stuff 标题、Actor/Building 模板块标题 5 个 |
| 缺失的本地化 key | **18** | 游戏官方英文/简中 locale 中原本都不存在的 key（随机王国颜色、切换性别、解锁全部成就等），追加到 `locales/cz/debug`，英文 locale 未动 |

界面示例：

| 英文原文 | 中文译文 |
|---|---|
| Debug Tools | 调试工具 |
| General / for general things | 一般 / 一般事项 |
| Overlay Debug Text | 叠加调试文本 |
| Civ Cheats for debug/testing | 文明作弊，用于调试/测试 |
| Highlight Unit Professions / WITH PIXELS | 高亮显示单位职业 / 用方块标出！ |
| Draw Unit Citizen Jobs / WITH ICONS | 绘制单位市民职业 / 用图标显示！ |
| FastSpawn / SonicSpeed / OverlayCity | 快速生成 / 超音速 / 叠加显示城市 |
| Greg / Don't press this ever. Greg | 格雷格 / 千万别按。格雷格 |

翻译中遵守的官方术语示例：City→城市、Village→村镇、Civ→文明、Actor→实体、Mob→生物、UI→控件、General→一般、Pixels→方块、Trait→特质、Favorite Food→收藏食物、Greg→格雷格、Zombie Infection→丧尸病毒、Herbs→香草、Farmers→农民。

### 实机验证

2026-12-17 已安装到本机游戏并在重新启动后实测：

- 面板标题、分区标题/描述、按钮文字均正常显示中文，无方框/缺字（Roboto 依靠 Unity 运行时字体回退，无需替换字体）。
- 切换「所有内容 / 调试箭头 / 地图 / 作弊 / 系统」页签正常；点击「显示军队附近数量」按钮变红开启、再点变灰关闭，功能正常。
- 日志无补丁相关异常（仅有一条与补丁无关的 `Discord.ResultException`）。
- 安装后两文件哈希与构建产物一致；备份位于 `patch/backups/20261217-022932/`。
- 实机截图在 `verification/`（`01-general-overlay.png` … `08-button-toggle-off.png`），逐项检查记录见 [verification/README.md](verification/README.md)。

> 说明：15 个主分区全部在「所有内容」页连续排列，已逐屏滚动查看；光标高亮、职业/市民等其余页签未逐屏截图，但 42 个静态 Text、145 个按钮映射与 18 个 locale key 均已在资源层逐对象写入并回读校验（`unexpected_diff_count = 0`），按钮映射经 145/145 运行时冒烟验证。

## 仓库结构

```
.
├── README.md                  ← 本文件
├── inventory/                 ← Debug Tools 文本清单（来源权威）
│   ├── debug_texts.json       （327 个 Text、145 个 UiDebugButton、15 个主分区、枚举对照）
│   └── debug_texts.md
├── glossary/                  ← 术语与译审
│   ├── README.md
│   ├── glossary.json          （80 条术语：56 条官方原文 + 24 条建议）
│   ├── debugoption_terms.json/.md  （DebugOption 199 个枚举名的逐项译法依据）
│   ├── style_guide.md         （官方用词硬规则、排版、长度限制、审校清单）
│   ├── review_report.md       （审校记录：18 条改动、裁决与待实测清单）
│   ├── validate_translations.py / validation_result.json
│   ├── extract_official_locales.py / build_glossary.py / build_debugoption_terms.py
│   └── （zh_official*.json 等官方全量提取文件不打包，可由 extract_official_locales.py 从游戏重新生成）
├── translations/              ← 译文输入（构建脚本读取）
│   ├── general_overlay.json   （42 按钮 + 4 静态）
│   ├── map_cursor.json        （30 按钮 + 22 静态）
│   ├── civ_jobs.json          （30 按钮 + 6 静态）
│   ├── system_misc.json       （43 按钮 + 5 静态）
│   ├── extras.json            （5 静态模板标题 + 18 个 cz locale key）
│   ├── sample.zh-CN.json      （原型样例，最低优先级，已被正式译文覆盖）
│   └── README.md              （译文 JSON 格式）
├── patch/                     ← 补丁工程
│   ├── README.md              （方案、校验摘要、使用与风险）
│   ├── build_patch.py         （合并译文 → 生成映射 → 调用 DLL/资源补丁器 → 校验 → manifest）
│   ├── AssetsPatcher.py       （UnityPy 修改 resources.assets 的静态 Text 与 locale TextAsset）
│   ├── verify_assets.py       （全对象哈希对比 + 回读校验）
│   ├── DllPatcher.cs          （Mono.Cecil 注入 DebugToolsI18n，UiDebugButton.Start 前翻译）
│   ├── ILDumpPatched.cs / RunPatchedHelper.cs
│   ├── apply.ps1 / rollback.ps1  （staging / 安装 / 备份 / 回滚）
│   └── out/                   （仅文本报告与映射：manifest、audit、IL 证据、目标清单；二进制产物被 .gitignore 排除）
├── tools/                     ← 提取与分析工具源码
│   ├── extract_inventory.py   （从 resources.assets 生成 inventory）
│   ├── ILDump.cs              （IL 反汇编/字符串工具源码）
│   └── dlwheels.js / dl_tpk.js / pypi.js / dl.js  （依赖下载脚本）
├── verification/              ← 实机验证记录与 8 张实机截图
│   ├── README.md
│   └── 01-general-overlay.png … 08-button-toggle-off.png
└── .gitignore
```

## 原理速览

1. **按钮文字**：`UiDebugButton.Start()` 原逻辑是 `text.set_text(transform.gameObject.name)`，GameObject 名就是 `DebugOption` 枚举名（如 `FastSpawn`）。`Awake()` 里会用 `Enum.Parse` 解析这个名字，所以不能改名。补丁用 Mono.Cecil 注入 `DebugToolsI18n.GetDisplayName(string)`，在 `get_name` 与 `set_text` 之间调用，查字典返回中文，未命中则原样返回。
2. **静态文本**：面板标题、分区标题/描述、Autotester 标签等都存于 `resources.assets` 的 `UnityEngine.UI.Text.m_Text`。用 UnityPy + TypeTreeGeneratorAPI 读取 typetree，改写目标 Text 后在**同一次保存**里写回（同时把 18 个缺失 key 追加进 `locales/cz/debug` TextAsset，path_id 9881）。
3. **全对象校验**：安装前原始 `resources.assets` 的 290,154 个对象逐个哈希对比，最终只应有 43 个差异对象（42 个静态 Text + 1 个 locale TextAsset），其余 290,111 个对象原始字节完全一致。
4. **安装/回滚**：`apply.ps1` 校验游戏进程已关闭、目标哈希等于基线（防游戏更新后误打），先备份并校验备份再替换；`rollback.ps1` 按备份恢复并校验哈希。

## 复现 / 使用

> 路径按本机当前环境写死（项目在 `D:\DS Bot\worldbox-debug-cn`，游戏在 `D:\steam\steamapps\common\worldbox`），换机器请相应调整脚本内路径。

```powershell
# 1) 只重建 + 写 staging（不动游戏）
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\apply.ps1" -Rebuild

# 2) 正式安装（必须先保存并退出游戏）
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\apply.ps1" `
  -GameDataDir "D:\steam\steamapps\common\worldbox\worldbox_Data" `
  -ConfirmGameClosed -NoBuild

# 3) 回滚（先退出游戏）
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\rollback.ps1" -ConfirmGameClosed
```

依赖与详细复现步骤（UnityPy 1.25.4、Mono.Cecil 0.11.6、TypeTreeGeneratorAPI、csc.exe 编译辅助工具等）见 [patch/README.md](patch/README.md) 第 6、8 节。

## 已知边界

- 本汉化仅覆盖简体中文（`cz` locale）；英文与其它语言未追加那 18 个 key，切到英文时这些位置仍显示游戏原始的 key 名。
- 游戏更新会改变 `resources.assets` 基线哈希，`apply.ps1` 会拒绝安装；需要重新运行 `tools/extract_inventory.py` 核对清单后重建。
- `content_actors` / `content_buildings` 的运行时统计模板占位文本（Stats / Animations 等）属于运行时动态文本，未纳入本次静态汉化。
- 仓库不包含游戏本体文件、备份、第三方依赖 wheel 与官方 locale 原始全量转储；这些可由脚本重新生成或本地已有。

## 声明

本项目仅用于学习与本地化交流。WorldBox 及其游戏文本、资源的版权归原作者 Maxim Karpenko 所有；本仓库只包含补丁脚本、译文映射、术语对照与验证记录，不分发游戏本体资源。
