# glossary/ —— 官方简中提取与术语表

本目录是 WorldBox Debug Tools 汉化的「术语与译审」资料，全部来自本机安装的官方游戏数据
（只读 `D:\steam\...\worldbox_Data\resources.assets`，未改动游戏文件）。

## 文件

| 文件 | 内容 |
|---|---|
| `zh_official.json` | **官方简体中文全量**：`key -> 中文`，6345 个 key，来自 70 个分类 TextAsset（locale 代码 `cz`）。 |
| `en_official.json` | 官方英文全量：`key -> English`，6345 个 key（locale 代码 `en`），key 集合与简中完全一致。 |
| `zh_official_by_category.json` / `en_official_by_category.json` | 按 70 个分类组织的官方文本。 |
| `zh_official_sources.json` / `en_official_sources.json` | **来源偏移**：每个分类块的 `file_offset`（resources.assets 绝对偏移）、`byte_size`、`object_pid`；每个 key 的 `key_byte_offset_in_file`。 |
| `blocks_index.json` | 扫描到的 2658 个 locale 分类块索引（分类、语言判定、pid、偏移、key 数）。 |
| `glossary.json` | **术语对照表**：80 条（56 条 official + 24 条 recommended），字段见文件内 `meta.fields`。 |
| `style_guide.md` | 译名规范：保留英文清单、标点/空格、按钮长度、WITH PIXELS 类俏皮说明、审校清单。 |
| `debugoption_terms.json` / `debugoption_terms.md` | **DebugOption 199 个枚举名的建议中文译法**：199 条（面板按钮 145、未出现 54），逐项给出组成成分与依据（`components[].basis`）；仅 `Buildings`→建筑、`Greg`→格雷格 与官方整词一致（official），其余 197 条为 recommended。 |
| `review_report.md` | **第二轮审校报告**：145 按钮 + 37 静态的校验结果、18 条改动（原译→定稿+理由）、存疑点裁决、待实测清单。 |
| `validate_translations.py` / `validation_result.json` | 译文代码级校验脚本与结果（key 覆盖、静态对应、换行、长度、禁用词）。 |
| `extract_official_locales.py` | 提取脚本（可重复运行，带目录交叉校验）。 |
| `build_glossary.py` | 由官方 json 构建并校验 `glossary.json`。 |
| `build_debugoption_terms.py` | 生成 `debugoption_terms.json/.md`（读取枚举 IL、inventory、glossary）。 |

## 复现

```powershell
$py = 'D:\DSBot\DS Bot\resources\primary-runtime\dependencies\python\python.exe'
& $py 'D:\DS Bot\worldbox-debug-cn\glossary\extract_official_locales.py'
& $py 'D:\DS Bot\worldbox-debug-cn\glossary\build_glossary.py'
```

## 关键事实

- 官方简体中文的 locale 代码是 **`cz`**（`langToCulture`: cz→zh-Hans，ch→zh-Hant，en→en）。
- 每种语言 70 个分类 TextAsset（`locales/cz/<分类>`），每个是一份 UTF-8 JSON（`Dictionary<string,string>`）；
  运行时 `Resources.LoadAll("locales/cz")` 后按 key 合并。70 个分类之间没有重复 key 冲突。
- `resources.assets` 对象表条目布局：`[pathID i64][byte_start i64][byte_size i32][type_id i32]`。
  目录 `locales/cz/*`、`locales/en/*` 的 pathID 与提取到的块 **70/70 全部吻合**。
- 提取结果与 `inventory/debug_texts.json` 的 `locales/{en,cz}/debug` 等对照表一致
  （例：`tab_debug_actors` Actors→实体、`button_debug_button` Debug menu→调试菜单）。
- 说明：`inventory/debug_texts.json` 里少数条目的查表方式若把 path_id 直接当对象表偏移匹配，请注意对象表
  是按 pathID 索引的；本目录的 `*_sources.json` 给出了可直接复核的绝对偏移。

## 怎么核对某个术语

1. 在 `glossary.json` 找到条目，看 `status`：
   - `official`：取 `zh_official` 与 `source_key`（同一记录里已附 `source_en` / `source_zh` 全文）。
   - `recommended`：`zh_official` 为 `null`，用 `recommended`，理由在 `recommended_reason`；`related_keys` 仅是相近官方用法，不冒充官方对应。
2. 需要看位置：`zh_official_sources.json` → `keys[<key>]` → `block_file_offset` / `key_byte_offset_in_file`。
3. 需要看上下文：`zh_official_by_category.json[<category>][<key>]`。


