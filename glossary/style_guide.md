# WorldBox Debug Tools 汉化译名规范（v1.0）

> 配套文件：`glossary.json`（80 条术语，56 条有官方来源 key，24 条为建议译法）、`debugoption_terms.json/.md`（DebugOption 199 个枚举名的建议中文译法与逐项依据）、`zh_official.json` / `en_official.json`（官方简中 / 英文全量 6345 个 key）、`zh_official_sources.json`（每个 key 的来源偏移）。
> 文中「官方」一律指 `resources.assets` 中语言代码 **cz（zh-Hans）** 的官方简体中文文本，不是英文原文，也不是其他语言的翻译。

---

## 1. 三条硬规则

1. **有官方译名就用官方，不自创。** 术语先查 `glossary.json` 的 `zh_official` + `source_key`；可打开 `zh_official.json[source_key]` 核对原文。
2. **没有官方对应才用建议译法。** `glossary.json` 里 `status: "recommended"` 的条目（如 Tools→工具、Batch→批次、Job/Profession→职业、Pathfinding→寻路、Chunk→区块、AI→AI）不得写成「官方译名」，在提交译文时注明「建议」。
3. **占位符、富文本标签、换行符原样保留，不译、不改、不增删空格。**
   如 `$name$`、`%kingdom%`、`$amount$`、`{#Status_%stat%}`、`<color=#FFCC1C>…</color>`、`[ $cancel$ ]`、`\n`。
   注意：`UiDebugButton.Start()` 运行时会用 GameObject 名（即 `FastSpawn` 这类枚举名）覆盖按钮文字，**按钮文字翻译要按枚举名做映射**，不能改 GameObject 名。

---

## 2. 哪些保留英文，哪些必须译成中文

| 英文 | 处理 | 依据 / 说明 |
|---|---|---|
| WorldBox | 保留 `WorldBox`（品牌大小写） | 官方多作 `WorldBox`；少量旧条目写 `Worldbox`（如 `button_about`→关于Worldbox），统一按品牌写法 `WorldBox`。 |
| Steam、ID、Beta | 保留英文 | 官方：`Steam`、`通过资产ID搜索`、`返回Beta版本测试`。 |
| AI | **建议保留 `AI`** | 官方全量 6345 条里没有 AI / 人工智能 的译法；技术缩写，中文语境通用。 |
| Graphy | 保留 `Graphy` | 第三方性能监控插件名（Tayx.Graphy），官方无对应；可首次加注「Graphy（性能监控）」。 |
| Greg | **译「格雷格」** | 官方 `greg`、`achievement_greg` 均译「格雷格」（`greg_description` 一处写「这是Greg」，属官方自身混用）；调试面板统一用官方术语「格雷格」。 |
| SUStem | 保留英文梗 `SUStem` | System 的谐音梗，无官方译法；可写「系统——又名 SUStem」。 |
| PENGUIN ZONE、PENGUIN | 建议「企鹅区 / 企鹅」 | 官方 `penguin` 类条目有「企鹅」译法可循；作为区域名可直译。 |
| Alpha | 看语境：官方 `Became the alpha`→**成为阿尔法**；`Alpha` 作版本/测试称谓可保留 | 不要同时出现「阿尔法/Alpha」两种写法在同一界面。 |
| Debug | **必须译「调试」** | `button_debug_button`：Debug menu→调试菜单；`debug_avatars`→调试头像；`tab_debug_arrows`→调试箭头。 |
| Civ | **必须译「文明」** | `sort_by_civs`：仅显示文明/非文明单位。不要保留 civ。 |
| UI | **译「控件」** | 官方 `show_ui`：Show UI→显示控件；不要写「UI」。 |
| Actor | **译「实体」**（Debug 页签） | 官方 `tab_debug_actors`：Actors→实体。绝不译「演员」。 |
| Mob | **译「生物」** | 官方 `mobs`→生物；`world_laws_tab_mobs`→其他生物。不写 mob、不写「怪物」。 |
| General | **译「一般」** | 官方 `tab_general` 等 3 处均为「一般」。不要写「通用」。 |
| Pixels | **译「方块」** | 官方从不写「像素」；`antimatter_bomb_description`：Annihilates pixels→消除一切方块。 |

**必须统一的用词（审校重点）**：

- `pixels` 一律「方块」，全量官方文本里「像素」出现 **0 次**；
- `actor` 在 Debug 语境一律「实体」（官方「演员」0 次）；
- `mob(s)` 一律「生物」；官方「怪物」只出现在「肿瘤怪物」「动物、生物与怪物」等特定称呼里，不作为 mob 的通用译名；
- `General` 一律「一般」（官方「通用」0 次）；
- 系统名词 `trait` 一律「特质」；官方个别叙事句用「特性/特征」（如「了解具有此特性的语言」「影响单位的行动等特征」），但本次汉化的系统标签不得混用；
- `Debug` 译「调试」，不写「调试模式」；
- `UI` 作为系统名词译「控件」（官方 `show_ui`→显示控件）；官方另有「交互界面」「用户界面设置」（`tab_interface`），指设置页时可用「界面」，但不要写成「UI」。

---

## 3. 排版规范（以官方文本实测为准）

统计自 6345 条官方简中文本：

| 项目 | 官方实测 | 本项目规范 |
|---|---|---|
| 逗号 | 全角 `，` 904 次；半角 `,` 12 次 | 用全角 `，` |
| 感叹号 / 问号 / 句号 | 全角 `！` 470 / `？` 130 / `。` 280，远多于半角 | 用全角 `！？。` |
| 括号 | 半角 `()` 22 次 vs 全角 `（）` 4 次 | 用半角 `()`，括号内不额外加空格；如 `(没实际作用厌倦就关了吧)` |
| 冒号 | 全角 `：` 50 次、半角 `: ` 40 次 | **句内说明用全角 `：`**；**「标签: 值」用半角冒号+一个空格**，与官方 `热键: [ $cancel$ ]`、`单位: %unit%`、`王国: %kingdom%` 一致 |
| 省略号 | 官方大量用 `……`（137 处成对） | 用 `……`（中文六点），不用 `...` |
| 破折号 | 官方用 `——` | 用 `——`，前后不加空格 |
| 引号 | 官方用 `“”` 10 对；`「」` 仅 1 处 | 用 `“”` |
| 中文与英文/数字之间的空格 | **官方 0 例在中文后加空格**（`喜欢Worldbox吗`、`返回Beta版本测试`、`粘贴World ID！`） | **不加空格**（`高亮显示单位职业`、`绘制地图叠加层` 不写成 `绘制 地图`）。官方模板字符串内部的空格（`x1 - 正常速度`、`热键: [ $cancel$ ]`）保留 |
| 换行 | 官方用 `\n` | 保留原有 `\n` 数量与位置；分区标题第一行是名称、第二行是说明 |

补充：

- 英文大小写、拼写按官方：`WorldBox`、`Steam`、`Beta`、`ID`、`Graphy`。
- 数字与中文直接连写（官方：`还有200个`、`x1 - 正常速度` 例外保留模板空格）；比例/坐标等数学写法按原样。
- 全角标点后不加空格；半角冒号后加一个空格（`标签: 值`）。
- 中文句子要「像官方那样口语化」，但术语必须按表；官方文本常带 `！`、`……`、`~` 等俏皮语气，可使用。

---

## 4. 按钮 / 标题 / 描述的长度限制

依据 `inventory/debug_texts.json` 的 Text 字号与当前 2 列按钮网格：

| 位置 | 角色 / 字号 | 建议长度 | 说明 |
|---|---|---|---|
| 面板标题 | `panel_title`，字号 10 | ≤ 8 个汉字 | `Debug Tools`→「调试工具」 |
| 页签 | 字号 6 | ≤ 6 个汉字（官方最长「自动检测程序」6） | 官方 `tab_debug_*` 已有译名，直接复用 |
| 分区标题第一行 | `section_title`，字号 6–10，整行宽度 | ≤ 12 个汉字，硬上限 16 | 如「高亮显示单位职业」8 字 |
| 分区说明 | `section_title` 同一 Text，`\n` 后 | 每行 ≤ 20 个汉字，最多 3 行 | 官方原换行尽量保留，长句可拆行 |
| **按钮文字** | `button_prefab_label`，字号 6，两列网格 | **目标 ≤ 6 个汉字；硬上限 8–9 个汉字**（约 18 个拉丁字符，如 `ShowAmountNearArmy` 已接近满宽） | **不要换行、不要省略号、不要括号补充**；超长先换短词（如「高亮显示」→「高亮」需全表统一，不能个别省）|
| tooltip / 搜索占位 | 字号 6–8 | ≤ 20 个汉字 | 可完整说明 |

> 经验：按钮满宽大约相当于 18 个半角字符。`High...Professions` 一类长名建议用「高亮单位职业」（6 字）或「高亮显示单位职业」（8 字，观察是否溢出）；若溢出，用 6 字版本。同一批按钮里动词要统一（全部「高亮」或全部「高亮显示」），不许混用。

---

## 5. 「WITH PIXELS」这类全大写俏皮说明怎么译

官方风格允许俏皮（例：`Gotta go fast`→「你被强化了，快上！」；`Tastes like pixels`→「吃起来有点扎嘴」；`A mind is a terrible thing to waste`→「浪费大脑是件可怕的事情」）。要点：

1. **保留两行结构**：第一行正经功能名，第二行是 `WITH PIXELS` / `WITH ICONS` 这种「用……呈现」的强调。
2. **中文没有大小写**，不要用全角字母硬凑「全大写」；用短句 + 感叹号，或「——用方块！」来补强调。
3. **PIXELS 必须落回官方用词「方块」**（官方从不写「像素」）；ICONS→「图标」。
4. 与 `Highlight`（高亮显示）、`Draw`（绘制）保持一致。

推荐（均为建议译法，非官方）：

| 英文 | 推荐 | 备选 |
|---|---|---|
| `Highlight Unit Professions\nWITH PIXELS` | `高亮显示单位职业\n用方块标出！` | `高亮显示单位职业\n——用方块画出` |
| `Draw Unit Citizen Jobs\nWITH ICONS` | `绘制单位市民职业\n用图标显示！` | `绘制单位市民职业\n——用图标标出` |
| `Highlight Other Stuff\nand things` | `高亮显示其他内容\n之类的` | `高亮显示其他内容\n以及各种杂项` |
| `other stuff\nand things` | `其他内容\n之类的` | |
| `Greg\nDon't press this ever. Greg` | `格雷格\n千万别按。格雷格` | 官方 greg→格雷格 |
| `System - AKA SUStem\ncould mess your game and crash it. We use it for finding bugs. \nBetter move along` | `系统——又名 SUStem\n可能弄坏游戏导致崩溃。我们用它排查问题。\n最好别碰` | |
| `Mobile - it won't remove your purchase\nRestart the game to get it back` | `移动端——不会移除你的购买内容\n重启游戏即可恢复` | |
| `Dirty\nvisualize what just updated` | `有变动\n可视化刚刚更新的内容` | 原意是「脏标记」，面向玩家用「有变动」 |
| `Art Stuff\nPENGUIN ZONE` | `美术内容\n企鹅区` | |

---

## 6. 官方已有、可直接复用的 Debug 页签与运行时文本

来自官方 `cz/debug`（39 个 key），**直接采用，不必再译**：

- 页签：`Everything`→所有内容、`Debug Arrows`→调试箭头、`Map`→地图、`Cursor`→光标、`Cheats`→作弊、`System`→系统、`Kingdoms`→王国、`Autotester`→自动检测程序、`Art`→艺术、`Actors`→实体、`Buildings`→建筑、`Avatars`→头像。
- 控件/提示：`Debug menu`→调试菜单、`Debug Avatars`→调试头像、`Go Back`→返回、`Close Window`→关闭窗口、`Search by asset id...`→通过资产ID搜索...、`Search by field name...`→通过字段名称搜索...。
- DebugTool 窗口（`dt_*`）：`Pause`→暂停、`Hide zeroes`→隐藏零值、`Reverse order`→反向顺序、`Show average values`→显示平均值、`Show counters`→显示计数器、`Show frame budget`→显示帧预算、`Show max values`→显示最大值、`Show percentages`→显示百分比、`Show seconds`→显示秒、`Show time spent`→显示耗时、`Enable all benchmarks`→启用所有基准、`Sort by name`→名称排序、`Percentage based on slowest item in group - instead of group total`→基于组中最慢项目的百分比 - 而不是组整体。
- 提示：`tip_development_menu` 有完整官中（「此设置仅供开发者使用…祝您好运！」），直接用；`chart_comparer`→比较统计数据；`tab_debug_*` 以外的占位 key（`change_sex`、`random_*_colors` 等 18 个）在官方 en/cz 中**均无定义**，游戏会直接显示原始 key，不要为它们自造译文（除非工程侧另行在代码中补 key）。

---

## 7. 易错点（审校重点）

- **City / Village**：英文同一个定居点，界面标签 `Village(s)`→「村镇」，`City/Cities` 在统计里→「城市」；`city_*` 的内部 key 显示名常是 Village。按**英文原文**选词，不要一律写「城市」。
- **Favorite → 收藏**：`Favorite Food` 官方是「收藏食物」（`creature_statistics_favorite_food`），不是「最喜欢的食物」；收藏物品/收藏单位同理。
- **Leader**：叙事/成就→「领袖」；村镇统计标签 `Leader`→「领主」。
- **Bandit**：单数 `Bandit`→匪徒；复数 `Bandits`→盗贼（两个都是官方，按原文单复数取）。
- **Age**：单位年龄→年龄；世界/时代→纪元（World Age→世界纪元）。
- **Peace**：状态标签→和平状态；叙事文本可用「和平」。
- **Spawn**：调试/生成→「生成」；宗教法术的 summon/spawn 官方用「召唤」，Debug 工具统一「生成」。
- **Sword/Weapon**：Weapon(s)→武器（不要「兵器」）；`ui_class_weapons`、`trait_group_weapons` 均可证。
- **Rendering → 渲染**（不是「显示」）；**Show → 显示**；**Highlight → 高亮显示**；**Draw → 绘制**；**Enable → 启用**（状态「已启用/已被禁用」）。四组动词不要串。
- **Path / Pathfinding**：Path=路径；Pathfinding=寻路（建议）；Road=道路。三者不要混。
- 官方 `opinion_king` 把 King 译成「王国」是**官方误译**，不要引用；`king`、`kingdom_statistics_king` 等均为「国王」。

---

## 8. 官方简体中文与英文 key 的对应方式（供复核）

- 语言代码：**`cz` → zh-Hans（中文(简体)）**，`ch` → zh-Hant（中文(繁体)），`en` → English。由 `LocalizedTextManager.langToCulture` 的 IL 确认。
- 每种语言 70 个分类 TextAsset（`locales/cz/<分类>`，分类如 `_others`、`ui_general`、`debug`、`traits_units`…），每个是 `Dictionary<string,string>` 的 UTF-8 JSON；运行时 `Resources.LoadAll("locales/cz")` 后**按 key 逐个合并**，同名 key 后加载覆盖先加载。本表已确认 70 个分类之间**没有重复 key 冲突**。
- 最终：zh-Hans 70 个分类 → **6345 个 key**；英文 en 70 个分类 → **6345 个 key**，key 集合完全一致。
- 对象表条目布局为 `[pathID i64][byte_start i64][byte_size i32][type_id i32]`；`globalgamemanagers` 资源目录的 `locales/cz/<分类>` / `locales/en/<分类>` 的 pathID 与提取到的块 70/70 全部吻合（见 `extract_official_locales.py` 的校验输出）。
- 偏移核查：`zh_official_sources.json` 的 `blocks[]` 给出每个分类块在 `resources.assets` 中的 `file_offset`（绝对字节偏移）、`byte_size`、`object_pid`；`keys[key].key_byte_offset_in_file` 给出带引号 key 的绝对偏移。`en_official_sources.json` 同结构。
- 例外：`lb`（卢森堡语）、`ka`（格鲁吉亚语）在部分分类有两块旧版 key 集合；以多数 key 集（36 种语言）为准。

---

## 9. 附录：15 个主分区标题建议（**非官方**，供译文统一）

以下均按 `glossary.json` 的词条组合而成，属于**建议译法**；`\n` 为原文换行，仅供组内统一口径，不是强制译文。

| # | 英文（`\n` 分行） | 建议中文（非官方） |
|---:|---|---|
| 1 | `General\nfor general things` | `一般\n一般事项` |
| 2 | `Overlay Debug Text\nUseful info for finding what's wrong with AI` | `叠加调试文本\n排查 AI 问题的实用信息` |
| 3 | `Arrows\nShows what civs and units are up to\nSome options can be laggy if many units are visible` | `箭头\n显示文明与单位的动向\n单位较多时，部分选项可能会卡顿` |
| 4 | `Civ Cheats for debug/testing\ngame mechanics/balance breaking stuff. Some City+ stuff will\n seriously break civ logic for unexpected weird behaviour` | `文明作弊，用于调试/测试\n会破坏游戏机制/平衡的内容。部分城市相关内容会\n严重破坏文明逻辑，导致意想不到的怪异行为` |
| 5 | `Cursor Highlight\nHighlight zones/regions/chunks` | `光标高亮\n高亮显示区域/地区/区块` |
| 6 | `Paths\nVisualize pathfinding. Very laggy` | `路径\n可视化寻路。非常卡顿` |
| 7 | `Display Map Overlay\nLaggy` | `显示地图叠加层\n卡顿` |
| 8 | `Dirty\nvisualize what just updated` | `有变动\n可视化刚刚更新的内容` |
| 9 | `other stuff\nand things` | `其他内容\n之类的` |
| 10 | `Greg\nDon't press this ever. Greg` | `格雷格\n千万别按。格雷格` |
| 11 | `Highlight Unit Professions\nWITH PIXELS` | `高亮显示单位职业\n用方块标出！` |
| 12 | `Draw Unit Citizen Jobs\nWITH ICONS` | `绘制单位市民职业\n用图标显示！` |
| 13 | `Highlight Other Stuff\nand things` | `高亮显示其他内容\n之类的` |
| 14 | `Mobile - it won't remove your purchase\nRestart the game to get it back` | `移动端——不会移除你的购买内容\n重启游戏即可恢复` |
| 15 | `System - AKA SUStem\ncould mess your game and crash it. We use it for finding bugs. \nBetter move along` | `系统——又名 SUStem\n可能弄坏游戏并导致崩溃。我们用它排查问题。\n最好别碰` |
| 附 | `Art Stuff\nPENGUIN ZONE` | `美术内容\n企鹅区` |
| 附 | `Can't catch them all\n¯\_(ツ)_/¯` | `一个都抓不到\n¯\_(ツ)_/¯`（颜文字保留） |

**39 个运行时本地化 key（`cz/debug`）** 已有官方译名，直接采用，见第 6 节；不要为它们另造译文。

---

## 10. 审校清单（可直接照做）

1. 术语是否在 `glossary.json` 里？`official` 条目是否用了 `zh_official` 原文？`recommended` 条目是否没有冒充官方？
2. 禁用词扫描：`像素|演员|怪物|通用|特性|特征|界面|调试模式|civ|Civ|mob|Mob`（正文专名除外）。
3. 占位符完整性：`\$[a-z_]+\$`、`%[a-z_]+%`、`<color[^>]*>`、`</color>`、`\[ \$[a-z_]+\$ \]` 的数量与英文一一对应。
4. 换行 `\n` 数量是否与英文一致（分区标题 2–3 行；按钮不换行）。
5. 按钮长度：目标 ≤6 汉字、硬上限 8–9 汉字；同组按钮动词一致。
6. 标点：全角 `，。！？`；标签用 `: `；括号半角；省略号 `……`；中英文间不加空格；标签/模板内原有空格保留。
7. 英文大小写：`WorldBox`、`Steam`、`ID`、`Beta`、`Graphy`；`Greg`→格雷格。




