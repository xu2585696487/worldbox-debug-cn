# WorldBox Debug Tools 汉化补丁 — 工程说明（第三轮正式构建）

状态：**正式补丁已构建完成，并已于 2026-12-17 02:29 安装到本机 `D:\steam\steamapps\common\worldbox\worldbox_Data`，重启游戏后完成实机验证通过（备份：`patch\backups\20261217-022932\`）。** 实机验证记录见 [`../verification/README.md`](../verification/README.md)。
构建时间：2026-12-17（Asia/Hong_Kong）。文本清单见 [`../inventory/debug_texts.md`](../inventory/debug_texts.md) / [`../inventory/debug_texts.json`](../inventory/debug_texts.json)。

## 1. 最终产物与校验摘要

| 文件 | 大小 | SHA-256 | 说明 |
|---|---:|---|---|
| `patch\out\resources.assets` | 116,473,392 bytes | `afe9c678f52d11d893ae91fcacddc3a7e0d0493671c38b875d29abb597baab7a` | 42 个静态 Text + `locales/cz/debug`（18 个追加 key） |
| `patch\out\Assembly-CSharp.dll` | 4,526,080 bytes | `9595622956d6493283283f46f58744f9a311239e66da55574c9665beb4b0d9d2` | 145 个按钮名 → 中文显示 |
| `patch\stage\worldbox_Data\resources.assets` | 116,473,392 bytes | 同上 `afe9c678…` | 与 out 完全一致 |
| `patch\stage\worldbox_Data\Managed\Assembly-CSharp.dll` | 4,526,080 bytes | 同上 `95956229…` | 与 out 完全一致 |

原始文件（`D:\steam`，只读，未改动）：

| 文件 | 大小 | SHA-256 |
|---|---:|---|
| `worldbox_Data\resources.assets` | 116,472,640 | `ae23bc338c820745a332458aae8006e2d120ef96f2710197adf8eb8d8b3e6ce4` |
| `worldbox_Data\Managed\Assembly-CSharp.dll` | 4,535,296 | `51d275f0168be2f6ca26341ab292406714e694e0270eafcb25b999d5df6dd69f` |

正式构建计数：

- buttons：**145 / 145**（145 个面板内 `DebugOption` 全部覆盖，无未知/重复/缺失）。
- static：**42** = 37（`general_overlay` 4、`map_cursor` 22、`civ_jobs` 6、`system_misc` 5）+ 5（`extras.json` 的 5 个 Actor/Building 模板标题）。
- locale cz：**18**（全部为 `locales/cz/debug` 原先缺失的运行时 key）。
- warnings：**空**；override_log：7 条（全部是 sample 被正式文件覆盖，无正式文件间冲突）。
- 对象级校验：290,154 个对象；差异 **43** 个（42 个静态 Text + TextAsset 9881）；`expected_diff_count == 43`、`diff_count_matches == true`、`unexpected_diff_count == 0`、`readback_all_ok == true`；文件 +752 bytes；`metadata_size`（6,995,678）与 `data_offset`（6,995,728）不变。
- 静态 Text：42/42 改写并按 typetree 回读一致；其中 5 个新增模板标题为 Text 244882、254900、224618、222144（Actor #1→实体#1）与 219611（Building #1→建筑#1）。
- locale：`locales/cz/debug`（path_id **9881**，ResourceManager 容器解析：`m_FileID=4` → `resources.assets`，`m_PathID=9881`，TextAsset `m_Name=debug`）JSON 合法；key 数 39 → 57；原 39 条 key / 顺序 / 值全部保留；18 条新 key 按追加顺序写入、值一致；`script_chars` 1285 → 1829；**`locales/en/debug`（10813）逐字节未变**。
- DLL 校验：`ILDumpPatched` 可读；`Start` 含 1 次 `DebugToolsI18n.GetDisplayName` 且在 `set_text` 前；`Awake` IL 与原始逐指令相同且含 `Enum.Parse`；`RunPatchedHelper.exe` 实测 145 个译名全部命中，未映射/空/null 回退通过。
- `stage` 独立回读校验（`verify_assets.py` 对 stage 文件）：`ok=true`，43 个差异（42 static + 1 locale），`unexpected=0`；stage DLL 运行时冒烟 145/145 通过；stage 两文件 SHA-256 与 `out/build_manifest.json` 一致。

本轮并入的译文文件（`build_manifest.json.translation_files`）：

| 文件 | 大小 | SHA-256 | 属性 |
|---|---:|---|---|
| `general_overlay.json` | 2665 | `4f57c2d9c454d5757003361ac7c7dc5a18337cf894aa33eba94b43a3950a3f57` | 正式 |
| `map_cursor.json` | 2808 | `0269869ef097d636df437b7d63b8845f79ef7e45ae2f09d0d1ab1f4c95aa518b` | 正式 |
| `civ_jobs.json` | 2583 | `af49e2ea1dac5846256a230ff4cb725cccb62d8308528ca6248f4d4b69be57c5` | 正式 |
| `system_misc.json` | 3139 | `f2ea9bac380925b421bafd02dae5a3c8d5c2aee82bc268ca2793d0c0e6453a97` | 正式 |
| `extras.json` | 1494 | `f679f07d8720aa92900a6d558d2e8046c2263e445bf5a2fa93c6605c989d3cf9` | 正式（第三轮补充） |
| `sample.zh-CN.json` | 759 | `fb89af30e380cde44d50c36dd40760062720c3b728b2368efe4d9ac42ebaafb1` | 样例，最低优先级 |

报告/产物索引：

- `out\build_manifest.json`：输入/输出哈希、145+42+18 映射、校验结果（权威）。
- `out\audit_final.json`：最终审计（计数、分区按钮覆盖、42 静态目标明细、18 locale 条目、stage 与 out 哈希对照）。
- `out\static_targets.md`：42 个静态 Text 的 key / path_id / 语义 / 路径 / 原→新译文。
- `out\locale_cz_keys.md`：18 个 locale key 的 key / 译文 / 来源。
- `out\ildump_UiDebugButton_original.txt`、`out\ildump_UiDebugButton_patched.txt`、`out\ildump_DebugToolsI18n_patched.txt`：IL 证据。
- `out\assets_patch_report.json`、`out\assets_verify_report.json`：资源补丁/回读报告。
- `stage\worldbox_Data\stage_manifest.json`：staging 文件哈希。

## 2. 文本来源与范围

- **面板根**：GameObject `debug`（path_id 52939），组件 `UiDebugWindow`（180408）；子树 1,338 个 GameObject、327 个 `UnityEngine.UI.Text`、145 个 `UiDebugButton`。
- **15 个主分区**（Main 页签，计数器 1/15…15/15；共 141 个按钮）：General 11、Overlay Debug Text 16、Arrows 15、Civ Cheats for debug/testing 9、Cursor Highlight 16、Paths 3、Display Map Overlay 10、Dirty 1、other stuff 10、Greg 1、Highlight Unit Professions 4、Draw Unit Citizen Jobs 14、Highlight Other Stuff 3、Mobile 1、System 27。
- **额外区块**：`content_autotester`（16 个 `UiAutoTesterButton` 标签，已随 42 静态全部覆盖）、`content_art`（4 个 `UiDebugButton`，计入 145）、`content_catch`、`content_actors`（5 个模板标题，已全部覆盖）、`content_buildings`（2 个模板标题，已全部覆盖）、`content_kingdoms_foes`（无文字）。
- **按钮 prefab 文本**：145 个 `UiDebugButton` 的 `m_Text` 是 `Fast Spawn` 这类带空格英文，但 `UiDebugButton.Start()` 会以 GameObject 名（枚举名 `FastSpawn`）覆盖显示。因此按钮汉化在 `Start()` 的 `set_text` 前完成；不改 GameObject 名（`Awake()` 的 `Enum.Parse` 不动）。
- **静态文本**：所有 15 个主分区标题、panel.title、Autotester 标题+16 标签、catch、Art 标题、Actor/Building 的 5 个重复模板标题，以及已由 semantic_id 指向的 2 个模板标题，合计 42 个 Text。每个分区的名称和描述在同一个 `m_Text` 内用 `\n` 分隔。
- **运行时本地化 key**：37 个被引用 key 中 19 个原本已有中文（`tab_debug_*` 等），18 个原本在全部 en/cz locale TextAsset 中都没有定义；本轮把这 18 个中文追加到 `locales/cz/debug`（不改英文 locale、不改其它 locale 文件）。
- 其余来源说明（无 `ldstr` 标题、跨资源扫描结论、页签 `tab_debug_*` 机制）见 `inventory/debug_texts.md` 第 6–8 节。

## 3. 补丁方案

### A. `resources.assets`（静态 Text + locale TextAsset，单次保存）

`AssetsPatcher.py <in> <static_map.json> <out> --locale-map <locale_cz_map.json> --game-data <worldbox_Data> --report ...`：

1. 加载原始 `resources.assets`，注册 `globalgamemanagers.assets`；用 TypeTreeGeneratorAPI 0.0.10 为 `UnityEngine.UI.Text` 生成 typetree。
2. 对 `static_map.json` 的每个 Text path_id：`m_Text = 译文` → `save_typetree`。
3. 若提供 `--locale-map`：
   - 读 `globalgamemanagers` 的 `ResourceManager.m_Container`，解析 `locales/cz/debug` → 校验指向 `resources.assets`、path_id 为 9881、对象为 TextAsset 且 `m_Name=debug`；
   - 解析现有 JSON（必须为合法对象）；若待追加 key 已存在则**报错中止，不覆盖**；
   - 追加 `locale["cz"]` 的 key/value（保持原 39 条顺序与值），用 `json.dumps(..., ensure_ascii=False, indent=2)` 重写（已确认原文件往返字节一致）；
   - 写回 TextAsset 的 `m_Script`。
4. 同一环境、同一 `sf.save()` 一次写出整个 `resources.assets`；不会出现“静态已改、locale 未改”的中间文件。
5. 校验（`verify_assets.py`，带 `--locale-map`）：
   - 全对象快照（类型/字节数/原始字节 SHA-1）；允许差异集合 = 42 个静态目标 + 9881；`unexpected_diffs=0`；`en/debug` 10813 不在差异中且内容前后相同；
   - 静态 Text 按生成 typetree 回读比对；
   - 9881 回读 JSON 合法、原 39 条 key/顺序/值不变、18 条新增在末尾且值一致、总数 57；
   - `build_patch.py` 进一步核对实际差异数 == 42 static changed + 1 locale = 43。

### B. `Assembly-CSharp.dll`

`DllPatcher.cs`（Mono.Cecil 0.11.6）：

- 新增全局静态类 `DebugToolsI18n`：`Dictionary<string,string> Map` + `GetDisplayName(string)`（未命中/空/null 原样返回）。
- 在 `UiDebugButton.Start()` 的 `get_name` 与 `set_text` 之间插入 `call DebugToolsI18n.GetDisplayName`；`Awake()` 不动。
- 注入后 `Start`：

```
0000: ldarg.0
0001: ldfld UiDebugButton::text
0006: ldarg.0
0007: call UnityEngine.Component::get_transform
000C: callvirt UnityEngine.Component::get_gameObject
0011: callvirt UnityEngine.Object::get_name
0016: call DebugToolsI18n::GetDisplayName      <-- 新增
001B: callvirt UnityEngine.UI.Text::set_text
0020: ldarg.0
0021: call UiDebugButton::checkButtonGraphics
0026: ret
```

- 已踩坑并修复：`Dictionary<string,string>` 的 MemberRef 参数/返回类型必须保留泛型参数 `!0`/`!1`，不能替换成 `System.String`，否则运行时 `MissingMethodException`。
- 输出 4,526,080 bytes（原 4,535,296）；Cecil 重写元数据/PE，未使用原 PDB；无强名称。
- 验证：`ILDumpPatched` 可读；`Awake` IL 一致；`RunPatchedHelper.exe` 实际调用 145 个译名全部通过。

### C. 按输入文件分工

| 文件 | buttons | static | locale cz |
|---|---:|---:|---:|
| `general_overlay.json` | 42 | 4 | 0 |
| `map_cursor.json` | 30 | 22 | 0 |
| `civ_jobs.json` | 30 | 6 | 0 |
| `system_misc.json` | 43 | 5 | 0 |
| `extras.json` | 0 | 5 | 18 |
| **合计** | **145** | **42** | **18** |

sample 的 7 条（5 按钮 + 2 静态）全部被正式文件覆盖，无样例值残留：`button_map` 与“排除 sample 后的正式文件并集”相等，`static_map` 同理。

## 4. 字体：仍未改，保留专项预案

- 需要翻译的 42 个静态 Text 中：21 个用 Roboto-Bold（`sharedassets0.assets` path_id 7，经 `m_FileID=4`），16 个 Autotester 标签用本地 Roboto-Regular（`resources.assets` 10929），5 个新增模板标题用 Roboto-Bold（`sharedassets0` 7）；145 个按钮 Text 全部用本地 Roboto-Regular（10929）。
- Roboto 的 cmap 无“中/调”等汉字；Font 资产只配置了 `Roboto-Regular ↔ Roboto-Bold` 与 DisposableDroid 两对 fallback，**没有 Noto/CJK fallback**。游戏里的 4 个普通中文 Text（`other` / `community_links` 窗口）同样用 sharedassets0 的 Roboto-Bold `(4,7)`，说明游戏自身在部分位置依赖 Unity 运行时/OS 字体回退；Windows 上有 msyh/simsun 等字体，但**是否在 Debug Tools 全部 187 个目标上正常显示仍需进游戏目测**。
- 若出现方框，最小方案：把 42 个静态目标 + 145 个按钮 prefab Text（共 187 个，互不重叠）的 `m_FontData.m_Font` 改为 `{"m_FileID":0,"m_PathID":10928}`（本地 NotoSansCJKsc-Bold；外部 Roboto-Bold 的 26 个目标改为 fileID=0 后无需修改 `sharedassets0.assets`）。
- 已在 W8 临时副本试改 3 个 Text 并回读成功；预案风险是 Noto 行高/上伸部更大，可能造成按钮/标题文字变大、偏移或裁剪，必须实测后再启用；改法为可选 `--cjk-font-id 10928`，约 30–50 行 + 校验扩展，当前正式构建未启用。
- **实机结论（2026-12-17）**：Windows 下 Roboto 通过运行时/OS 字体回退正常显示全部已查看的中文标题与按钮，无方框/缺字，**无需启用 Noto 字体专项**。详见 `../verification/README.md`。

## 5. 输入格式（`translations/*.json`）

详见 [`../translations/README.md`](../translations/README.md)。要点：

```json
{
  "buttons": { "FastSpawn": "快速生成" },
  "static": { "190746": "一般\n一般事项", "244882": "实体#1" },
  "locale": { "cz": { "change_sex": "切换性别" } }
}
```

- `buttons`：145 个面板内 DebugOption 枚举名；未知/空值报错。
- `static`：Text path_id 或清单 `semantic_id`；Actor/Building 重复模板标题用 path_id（244882、254900、224618、222144、219611）。
- `locale`：只允许 `cz`；key 只允许 18 个当前缺失的运行时 key；未知/空值报错；合并后由 `AssetsPatcher` 追加到 `locales/cz/debug`，已有同名 key 时中止。
- 文件按“sample 优先加载（最低优先级）→ 非 sample 按文件名”合并；相同 key 后者覆盖前者并记入 `override_log`。
- 本轮 `translations\*` 未被构建脚本修改；构建只读取它们并复制快照哈希进 manifest。

## 6. 使用

### 只重建 + 写 staging（不动游戏）

```powershell
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\apply.ps1" -Rebuild
# 或跳过构建，直接用现有 out：
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\apply.ps1" -NoBuild
```

当前 `patch\out` 与 `patch\stage` 已是本轮正式构建结果；`stage_manifest.json` 的哈希与 `out/build_manifest.json` 一致。**staging 不是可运行的游戏目录**（只含两个被替换文件与清单），用于核对。

### 正式安装（需用户同意关闭游戏后执行；2026-12-17 02:29 已执行并成功）

```powershell
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\apply.ps1" `
  -GameDataDir "D:\steam\steamapps\common\worldbox\worldbox_Data" `
  -ConfirmGameClosed -NoBuild
```

- `-NoBuild`：安装当前已校验的 `out` 产物（manifest 哈希固定）；若想在安装前按最新 `translations\` 重新构建，可去掉 `-NoBuild`（但必须确认最终 `out` 重新校验通过）。
- 安装脚本会：检测 `worldbox` 进程（运行时拒绝）→ 校验当前游戏两文件的 SHA-256 等于 `base_original`（`ae23bc33…` / `51d275f0…`，当前只读核对仍一致）→ 备份原文件到 `patch\backups\<时间戳>\`（含 `backup_manifest.json`）并校验 → 原子替换两文件 → 校验最终哈希等于 `out`。
- 如果目标哈希不等于基线（游戏更新/已装过补丁/之前未回滚），脚本会中止且不修改任何文件；先核对或回滚。

### 安装后校验点

1. `Get-FileHash` 两份目标文件：`resources.assets` 应为 `afe9c678…baab7a`，`Assembly-CSharp.dll` 应为 `95956229…9d2`（与 `out/build_manifest.json` 一致）。
2. 进入游戏打开 Debug Tools：面板标题应显示“调试工具”；15 个主分区标题/描述为中文；任意切页签（如 Map / Cursor / Cheats / System / Art / Actors / Buildings / Autotester）。
3. General 等页按钮显示中文（如 `FastSpawn`→“快速生成”），点击按钮功能仍切换（`Enum.Parse` 未受影响）；检查日志无 `Enum.Parse`/`MissingMethodException`/缺失 locale 报错。
4. 检查原 18 个缺失 key 的位置：右侧 Kingdom Colors/Skin Colors/Sexes tooltip，`content_actors` 模板的 Open/动画 tooltip、`content_buildings` 的 Open tooltip、Debug 进度按钮（Unban/Clear/Unlock）。
5. 目测字体（是否方框/缺字/文字溢出裁剪）；如异常，先回滚，再按 §4 做字体专项。
6. 确认 `resources.assets.resS`、`resources.resource`、`sharedassets0.assets`、`globalgamemanagers*` 均未被修改（本补丁只替换两个文件）。

### 回滚

```powershell
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\rollback.ps1" -List
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\rollback.ps1" -ConfirmGameClosed
# 指定备份：
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\rollback.ps1" `
  -BackupDir "D:\DS Bot\worldbox-debug-cn\patch\backups\<时间戳>" -ConfirmGameClosed
```

回滚同样要求 `-ConfirmGameClosed`、检测进程、先校验备份哈希，再原子恢复并校验恢复后的哈希（原始 `ae23bc33…` / `51d275f0…`）；staging 模式不产生备份。

> `.ps1` 含中文，保存为 **UTF-8 with BOM**（Windows PowerShell 5.1 对无 BOM 的 UTF-8 会按 ANSI 解码并出现语法错误）；用编辑器重写脚本后请保留 BOM。

### 已做的安装/回滚脚本测试（假目标副本，非真实游戏）

在 `patch\tests\` 的临时副本上验证过：安装后目标哈希等于 out、`rollback.ps1 -List` 可列备份、回滚后哈希恢复原始；测试大文件已清理，只保留 `sample_backup_manifest.json` / `sample_rollback_report.json`。

## 7. 未决/风险

1. **已实机验证（2026-12-17）**：补丁已安装并重启游戏实测：中文显示正常（无方框）、页签切换正常、按钮点击开关正常、日志无相关异常。证据见 `../verification/README.md`。
2. **字体回退**：见 §4；实测 Roboto 运行时回退可正常显示中文，无需启用 Noto 10928 方案。尚未逐屏目测的页签（光标高亮、职业/市民等）若有文字溢出，可参考 `../glossary/review_report.md` 的缩短预案微调。
3. **`resources.assets` 保存布局**：UnityPy 重排对象数据/重写对象表；对象级校验通过（仅 43 个目标变化，其余 290,111 个对象原始字节一致），且已由游戏成功加载运行。
4. **Cecil 重写 DLL 的 Mono 兼容性**：已在游戏 Mono 中加载实测通过（Debug Tools 面板按钮显示与点击均正常，无 `MissingMethodException`/`Enum.Parse` 异常）。
5. **locale 追加的边界**：只补 `cz/debug`；英文与其它 36 个 locale 仍没有这 18 个 key（英文界面仍显示原始 key，符合“不改英文 locale”的要求）。若游戏更新在任一 cz 文件补了同名 key，构建会在 9881 冲突时中止（若在别的文件则先加载者胜并写冲突日志）；更新后需重新核对 inventory 并可能删掉对应追加项。
6. **游戏更新**：`apply.ps1` 的基线哈希校验会阻止把旧补丁装到新版本上；需重新提取/构建/校验。
7. **字体专项/模板标题重复**：5 个重复模板标题现已在 42 静态目标中，不再遗漏；`content_actors`/`content_buildings` 的其余运行时占位文本（Stats/Animations 等）未翻译，属于运行时模板。
8. **`Tabs Right` 文本占位**：其静态 Text 仍是 `Stats`，实际显示由代码/本地化 key 控制；本轮只补了 3 个缺失 tooltip key（random_kingdom_colors/random_skin_colors/change_sex），未改其控制器逻辑。

## 8. 复现/单独校验

```powershell
# 最终构建（out + stage）
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\apply.ps1" -Rebuild

# 单独验证 out 资源（原始 vs 补丁）
$env:PYTHONPATH = "D:\DS Bot\worldbox-debug-cn\tools\pylibs"
& "D:\DSBot\DS Bot\resources\primary-runtime\dependencies\python\python.exe" "D:\DS Bot\worldbox-debug-cn\patch\verify_assets.py" `
  "D:\steam\steamapps\common\worldbox\worldbox_Data\resources.assets" `
  "D:\DS Bot\worldbox-debug-cn\patch\out\resources.assets" `
  "D:\DS Bot\worldbox-debug-cn\patch\out\static_map.json" `
  --locale-map "D:\DS Bot\worldbox-debug-cn\patch\out\locale_cz_map.json" `
  --report "D:\DS Bot\worldbox-debug-cn\patch\out\assets_verify_report.json"

# DLL 读取与运行时冒烟
$env:WB_MANAGED = "D:\steam\steamapps\common\worldbox\worldbox_Data\Managed"
$env:WB_TARGET_DLL = "D:\DS Bot\worldbox-debug-cn\patch\out\Assembly-CSharp.dll"
& "D:\DS Bot\worldbox-debug-cn\patch\ILDumpPatched.exe" type UiDebugButton il
& "D:\DS Bot\worldbox-debug-cn\patch\RunPatchedHelper.exe" `
  "D:\steam\steamapps\common\worldbox\worldbox_Data\Managed" `
  "D:\DS Bot\worldbox-debug-cn\patch\out\Assembly-CSharp.dll" `
  "D:\DS Bot\worldbox-debug-cn\patch\out\button_map.tsv"
```
