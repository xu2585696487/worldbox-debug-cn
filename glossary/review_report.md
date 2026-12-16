# 第二轮审校报告 · WorldBox Debug Tools 汉化定稿

- 审校输入：`translations/general_overlay.json`、`map_cursor.json`、`civ_jobs.json`、`system_misc.json`（`sample.zh-CN.json` 未审、未动）
- 审校依据：`glossary/glossary.json`（官方术语 + 建议词）、`glossary/zh_official.json` / `en_official.json`（6345 key 官方简中/英文）、`glossary/style_guide.md`、`glossary/debugoption_terms.json`、`inventory/debug_texts.json` / `.md`、`analysis/il_DebugOption.txt`
- 结论：**4 个文件 182 条（145 按钮 + 37 静态）全部审完；修改 18 条值（3 个文件），另更新 3 个文件的 `_meta.notes`；校验 0 error / 0 warning，可定稿。**

---

## 1. 覆盖率与代码级校验

校验脚本：`glossary/validate_translations.py`（bundled python 运行）；结果：`glossary/validation_result.json`。

| 文件 | 作者 | buttons | static | 本次改动值 |
|---|---|---:|---:|---:|
| `general_overlay.json` | 译文-通用 | 42 | 4 | 0 |
| `map_cursor.json` | 译文-地图 | 30 | 22 | 1 |
| `civ_jobs.json` | 译文-文明 | 30 | 6 | 1 |
| `system_misc.json` | 译文-系统 | 43 | 5 | 16 |
| **合计** | | **145** | **37** | **18** |

校验结果（`validation_result.json` 的 `summary`）：

- JSON 可解析 4/4；UTF-8 无 BOM 4/4；`buttons`/`static` 值全部为非空字符串；无首尾空白；无重复 key。
- **按钮覆盖**：并集 145 == inventory `in_panel` 145；缺失 0、多出 0（key 拼写错误 0）。
- **静态文本**：并集 37 == 期望 37；对应关系全部命中 inventory 的 Text：
  - `panel_title` 1（`panel.title` → text 216448）
  - `section_title` 20（15 个主分区 + Autotester + Art + Actors + Buildings + content_catch）
  - `legacy_autotester_label` 16
  - static key 形态：数字 Text path_id 22 个（都在 `map_cursor.json`） + semantic_id 15 个（其余 3 个文件）；两种 key 都已按 text_id 归一核对，无指向同一 Text 的重复。
- **换行**：37 条 static 的 `\n` 数量与英文原文逐一相同（20 个 section_title 全部保留原行数）；按钮全部无换行。
- **按钮长度**（汉字=1、ASCII=0.5、全角标点=1）：最大 **8.0**；>8 的 0 条；>6 的 47 条（8 单位 34 条、7 单位 13 条），均为需实测/关注项，见第 5 节。
- **禁用词扫描**（像素/演员/怪物/通用/特性/特征/界面/调试模式）：0 命中。
- **空格/标点扫描**：中英文之间的空格 0 处（唯一例外是 `系统——又名 SUStem`，按 style_guide 附录为约定写法，已放行）；中文后接半角 `,;!?` 0 处；`...` 0 处。

复现命令：

```powershell
& 'D:\DSBot\DS Bot\resources\primary-runtime\dependencies\python\python.exe' 'D:\DS Bot\worldbox-debug-cn\glossary\validate_translations.py'
```

---

## 2. 改动清单（原译 → 定稿 + 理由）

### 2.1 `system_misc.json`：15 个 `System*` 按钮统一去掉「系统：」前缀

理由：它们都在 `content_system`（分区标题「系统——又名 SUStem」）内，前缀冗余；去掉后全部 ≤6 个汉字（原 7–9 字，其中 2 条 9 字超过硬上限 8），并消除了「系统：」与同分区 12 个无前缀开关的混排。`System` 语义由分区标题承载，与第一轮 style_guide「按钮目标 ≤6」一致。

| key（DebugOption） | 原译 | 定稿 |
|---|---|---|
| `SystemUnitPathfinding` | 系统：单位寻路 | 单位寻路 |
| `SystemZoneGrowth` | 系统：区域成长 | 区域成长 |
| `SystemBuildTick` | 系统：建造更新 | 建造更新 |
| `SystemCityPlaceFinder` | 系统：城市选址 | 城市选址 |
| `SystemWorldBehaviours` | 系统：世界行为 | 世界行为 |
| `SystemProduceNewCitizens` | 系统：产生新市民 | 产生新市民 |
| `SystemCheckUnitAction` | 系统：检查单位行为 | 检查单位行为 |
| `SystemRedrawMap` | 系统：重绘地图 | 重绘地图 |
| `SystemUpdateUnits` | 系统：更新单位 | 更新单位 |
| `SystemUpdateBuildings` | 系统：更新建筑 | 更新建筑 |
| `SystemUpdateCities` | 系统：更新城市 | 更新城市 |
| `SystemCityTasks` | 系统：城市任务 | 城市任务 |
| `SystemUpdateDirtyChunks` | 系统：更新变动区块 | 更新变动区块 |
| `SystemCheckGoodForBoat` | 系统：检查适航性 | 检查适航性 |
| `SystemSplitAstar` | 系统：拆分A*寻路 | 拆分A*寻路 |

### 2.2 其余 3 条

| 文件 | key | 原译 | 定稿 | 理由 |
|---|---|---|---|---|
| `system_misc.json` | `AddJobManagerSkips` | 添加作业跳过项 | **添加职业管理跳过** | ①术语：`Job→职业`（glossary `task_unit_find_city_job` 求职中；同分区 `Pro*` 用「职业」），`JobManager` 是职业管理器，不译「作业」；②DLL 字符串上下文为 `pRandomTickSkips / random_tick_skips / current_skips`，此处 skips 指 tick 跳过；③8 字（原 7 字），仍在硬上限内。语义细节见第 5 节待实测。 |
| `map_cursor.json` | `247109`（`autotester.Text.247109`，Test Meta Windows） | 测试元窗口 | **测试元对象窗口** | 「元窗口」不成词；官方 `only_favorited_meta_description` 把 meta objects 译「元对象」，改后 7 字，语义清楚。 |
| `civ_jobs.json` | `TargetedBy` | 被瞄准地块 | **被瞄准目标** | DLL 中 `targetedBy` 与 `attackedBy / isGettingCapturedBy / setTargetedBy / drawTargetedBy` 相邻，是单位（Actor）的字段/方法，不是地块；「地块」无依据。改为「目标」，5 字。具体显示形式待实测（第 5 节）。 |

### 2.3 `_meta.notes` 同步

- `system_misc.json`：原文「…15 个 System* 按钮统一用「系统：」前缀，其余 12 个系统开关不使用前缀以控制宽度」已改为「…统一去掉「系统：」前缀以控长（去前缀后最长 6 个汉字）…AddJobManagerSkips 定稿为「添加职业管理跳过」」，避免备注与内容矛盾。
- `map_cursor.json`、`civ_jobs.json`：在 notes 末尾追加了二轮审校说明（Meta 窗口、TargetedBy）。
- `general_overlay.json`：无改动。

---

## 3. 译文 Bot 存疑点裁决

| 事项 | 来稿 / 问题 | 裁决 | 理由 |
|---|---|---|---|
| `OverlayActorGroupLeaderOnly` | 仅叠加显示领袖（7） | **保留**（待实测） | 比「仅叠加显示群体领袖」(9) 短且达意；`Group` 省译，见第 5 节。 |
| `ArrowsUnitsNextStepPosition` | 下一步位置箭头（7） | **保留** | 分区为 Arrows，`单位` 可从上文承接；比首轮建议「单位下一步位置箭头」(9) 短，7 字达标。 |
| `ArrowsUnitsNextStepTile` | 下一步地块箭头（7） | **保留** | 同上；与 `ArrowsUnitsCurrentPosition`「单位当前位置箭头」同屏可读。 |
| `CivDrawCityClaimZone` | 文明绘制宣称区（7） | **保留**（待实测） | 首轮建议「文明绘制城市宣称区」为 9 字；在 Arrows 分区中「宣称区」可理解，取短。若实测觉得缺宾语，备选「文明绘制城市宣称区」(9) 或「文明绘制城市领地」(8)。 |
| `CivDrawSettleTarget` | 文明绘制定居目标（8） | **保留** | 与 `CivDrawCityClaimZone`、`KingdomDrawAttackTarget` 句式一致。 |
| `OverlaySoundsAttached` | 叠加显示附着音效（8） | **保留** | `Attached`=附着/绑定；与 `OverlaySoundsActive`「活动音效」成对。 |
| `BenchAiEnabled` | AI基准已启用（6） | **保留** | 官方 `dt_enable_bench` 把 benchmarks 译「基准」（启用所有基准），「AI基准已启用」比首轮「AI基准测试已启用」更贴官方且更短。 |
| `Test Meta Windows`（247109） | 测试元窗口 | **改为「测试元对象窗口」** | 见 2.2。 |
| `Auto Play`（282495） | 自动游玩 | **保留** | Autotester 语境即自动跑流程/自动游玩；5 字以内。 |
| `Test World Pit`（276909） | 测试世界坑洞 | **保留**（待实测） | 「坑洞」可读；若游戏内指世界底部深坑，可换「测试世界深坑」（6 字）。 |
| `PathRegions` | 路径地区（4） | **保留** | 保持 Zone→区域 / Region→地区 的官方区分；`Path→路径` 有官方依据。 |
| `ProUnit` | 单位职业（4） | **保留** | `Pro`=Profession（职业），与 `ProKing/ProLeader/ProWarrior` 同构；直译保留对应关系。 |
| `FastCultures` | 文化快速发展（6） | **保留** | 与 Civ Cheats 其余「城市快速…」动词短语一致；比首轮「快速文化」更像功能开关。 |
| `CityFastZonesGrowth` | 城市快速扩张（6） | **保留** | 压缩 Zone(s) Growth 为「扩张」，比「城市区域快速成长」(8) 短，语义到位。 |
| `CitizenJobMinerDeposit` | 矿床开采（4） | **保留** | 直译 `Miner Deposit`（开采矿床）；备选「矿脉开采」。 |
| `CitizenJobGathererBushes` | 采集灌木（4） | **保留**（待实测） | 直译 Bushes；官方 `bushes` 见 `sickle_description`「灌木丛」。若实测其实是采浆果，可换「采集浆果」（官方 berries→浆果）。 |
| `CitizenJobGathererHerbs` | 采集香草（4） | **保留**（**官方正确**） | 官方 `herbs`：Herbs→**香草**（首轮建议「草药」有误，已在 glossary/debugoption_terms 更正）。 |
| `CitizenJobFarmer` | 农民（2） | **保留**（**官方正确**） | 官方 `village_statistics_farmers`：Farmers→**农民**（首轮建议「农夫」已更正）。 |
| `Lovers` | 爱人（2） | **保留**（**官方正确**） | 官方 `lover`→**爱人**、`cursor_arrow_lover`→爱人箭头（首轮建议「恋人」已更正）。 |
| `ShowZombieInfection` | 显示丧尸病毒（6） | **保留**（**官方正确**） | 官方 `zombie_infection`：Zombie Infection→**丧尸病毒**；`ShowMushInfection`「蘑菇感染」、`ShowPlagueInfection`「瘟疫感染」保留 `感染`（两者英文为 Infection，官方无「蘑菇病毒/瘟疫病毒」的固定词）。 |
| `ShowMushInfection` | 显示蘑菇感染（6） | **保留** | 同上；mushroom 官方→蘑菇（`mushroom`）。 |
| `SystemCheckGoodForBoat` | 系统：检查适航性 → 检查适航性（5） | **去前缀，保留「检查适航性」** | 与 2.1 统一；「适航性」为航运常用词，比「检查可乘船」更像专业检查项；待实测。 |
| `SystemBuildTick` | 系统：建造更新 → 建造更新（4） | **去前缀，保留「建造更新」** | `Tick` 为逻辑刻，面向用户用「更新」易懂；备选「建造周期」。 |
| `AddJobManagerSkips` | 添加作业跳过项 → 添加职业管理跳过 | **改**，见 2.2 | — |
| Actors / Buildings 标题 | 实体#1 / 建筑#1，是否加空格 | **保留（不加空格）** | 官方全量简中没有「中文 + 空格 + 数字」的用法；`#1` 是序号后缀，直接贴「实体#1」「建筑#1」。`Actor→实体`、`Building→建筑` 均官方。 |
| System 分区 9 字按钮 | 是否缩短 / 去前缀 | **统一去掉 15 个 System* 的前缀** | 见 2.1；另保留 12 个无 System 前缀的开关不动。 |

### 3.1 与首轮 `debugoption_terms.json` 建议不同但**采纳来稿**的条目（说明理由）

| key | 首轮建议 | 定稿 | 说明 |
|---|---|---|---|
| `DrawCitizenJobIcons` | 绘制市民职业图标（8） | 绘制职业图标（6） | 更短，且与 All 版「绘制全部职业图标」一致；分区标题已有「绘制单位市民职业」。 |
| `UseCacheForRegionPath` | 地区路径使用缓存（8） | 使用地区路径缓存（8） | 同为 8 字，来稿更贴英文 `Use ... For ...` 结构。 |
| `OverlayActorMobs` | 叠加显示生物实体（8） | 叠加显示生物（6） | `mobs` 官方就是「生物」，去掉「实体」更短，与 `OverlayActorCivs` 的「文明实体」不冲突（Civs 需要「实体」来明确对象）。 |
| `OverlayActorFavoritesOnly` | 仅叠加显示收藏实体（9） | 仅叠加显示收藏项（8） | 官方 `only_favorited_meta`「高亮显示收藏项」有「收藏项」用法；8 字，降一档。 |
| `CivDrawCityClaimZone` / `ArrowsUnitsNextStep*` / `OverlayActorGroupLeaderOnly` | 9 字版 | 7 字版 | 控长，见第 3 节。 |
| `FastCultures` / `CityFastZonesGrowth` | 快速文化 / 城市区域快速成长 | 文化快速发展 / 城市快速扩张 | 动词短语/控长，见第 3 节。 |

> 结论：第一轮 `debugoption_terms.json` 是建议稿；**定稿以 `translations/*.json` 与本报告为准**。其中 4 条有官方词条校正的（香草、农民、爱人、丧尸病毒）已回写进 `glossary/debugoption_terms.json`。

---

## 4. 术语与跨文件一致性核对

- 官方术语（全部符合 glossary / 官方原文）：
  `General→一般`（标题）、`Overlay→叠加显示…`（统一 19 个 Overlay* 按钮 + 标题「叠加调试文本」「显示地图叠加层」）、`Show→显示`、`Render→渲染`、`Draw→绘制`、`Highlight→高亮显示`、`Debug→调试`、`Greg→格雷格`、`Actor→实体`、`Building→建筑`、`Civ→文明`、`Mob→生物`、`Unit→单位`、`Zone→区域`、`Region→地区`、`Kingdom→王国`、`City→城市`、`Culture→文化`、`Trait→特质`、`Chunk→区块`、`Batch→批次`、`Job/Profession→职业`、`Pathfinding→寻路`、`Pixels→方块`、`Icons→图标`、`Favorite Food→收藏食物`、`Resources→资源`、`Warrior→战士`、`King→国王`、`Leader→领袖`（职业名 `ProLeader` 取村镇官方标签「领主」）、`Herbs→香草`、`Farmers→农民`、`Lover→爱人`、`Zombie Infection→丧尸病毒`、`Sound(s)→音效/声音`、`Money→金钱`、`Population→人口`、`Task→任务`、`Damage→伤害`、`Hotkey→热键`、`Island→岛屿`、`Lava→熔岩`、`Monolith→黑色方碑`、`Premium→高级版`。
- 跨文件一致：
  - Overlay 系：19 个 Overlay* 全部「叠加显示…/仅叠加显示…」；两个标题「叠加调试文本」「显示地图叠加层」一致；
  - System 分区：15 个 `System*` 去前缀，其余 12 个开关不变（第 2.1）；
  - 箭头系：`Arrows*` 统一「…箭头」；`ArrowUnitsBehActorTarget` 按原英文单数 Arrow 保留「单位行为目标箭头」；
  - 「单位」系：`CursorUnit* / ArrowsUnits* / ShowUnit*` 统一「单位」；
  - 同名词：`城市`（city）、`村镇`（village，来稿中无 village 按钮）、`区域/地区`、`职业/市民`、`农民`（来稿统一「农民」，无「农夫」）、`香草`（无「草药」）、`感染`（蘑菇/瘟疫）与「丧尸病毒」（zombie_infection 官方词）已按官方区分；
  - 标点/空格：全量无违规（见第 1 节）；`A*` 保留半角星号；`#1` 不加空格；`SUStem` 前保留一个空格（约定）。
- 漏译/错译：**未发现漏译**；145 个按钮与 37 个静态在语义上均与英文原文对应。静态文本逐条核对了原文信息点（例：`content_cheats.title` 3 行信息完整；`content_overlay_arrows.title` 保留「部分选项可能会卡顿」；`content_mobile.title` 保留「不会移除购买内容/重启恢复」；`content_system.title` 保留 3 行与「排查问题/最好别碰」；`content_catch` 译「一个都抓不到」保留颜文字）。

---

## 5. 待实测 / 待定

### 5.1 长度需实测（8 单位 = 34 条；7 单位 13 条仅关注）

> 均未超过硬上限 8；建议实际进游戏在 1080p/2K 分辨率及 2 列网格下看是否被截断。若溢出，优先按下列方式缩短，不改语义。

**8 单位（34 条，需实测）**

- General：`ShowAmountNearArmy`(显示军队附近数量) `ShowWarriorsCityText`(显示城市战士文本) `ShowCityWeaponsText`(显示城市武器文本) `ShowFoodCityText`(显示城市食物文本)
- Overlay：`OverlayActorCivs`(叠加显示文明实体) `OverlayCursorActor`(叠加显示光标实体) `OverlaySoundsActive`(叠加显示活动音效) `OverlaySoundsAttached`(叠加显示附着音效) `OverlayBoatTransport`(叠加显示船只运输) `OverlayActorFavoritesOnly`(仅叠加显示收藏项) `OverlayCivBuildings`(叠加显示文明建筑) `OverlayOtherBuildings`(叠加显示其他建筑)
- Arrows：`KingdomDrawAttackTarget`(王国绘制攻击目标) `CivDrawSettleTarget`(文明绘制定居目标) `ArrowsUnitsAttackTargets`(单位攻击目标箭头) `ArrowUnitsBehActorTarget`(单位行为目标箭头) `ArrowsUnitsNavigationTargets`(单位导航目标箭头) `ArrowsUnitsCurrentPosition`(单位当前位置箭头)
- Cursor / Map：`RenderIslandsInsideRegionCorners`(渲染地区内岛屿角) `RenderMapRegionEdges`(渲染地图地区边缘) `RenderIslandCenterRegions`(渲染岛屿中心地区) `CursorCityZoneRange`(光标城市区域范围) `RenderCityDangerZones`(渲染城市危险区域) `RenderCityCenterZones`(渲染城市中心区域) `RenderCityFarmPlaces`(渲染城市农田位置) `CursorUnitAttackRange`(光标单位攻击范围) `CursorUnitAttackChunks`(光标单位攻击区块) `ShowSwimToIslandLogic`(显示游向岛屿逻辑)
- Civ Cheats / System：`CityFastPopGrowth`(城市人口快速增长) `CityUnlimitedZoneRange`(城市无限区域范围) `DrawCitizenJobIconsAll`(绘制全部职业图标) `UseCacheForRegionPath`(使用地区路径缓存) `AddJobManagerSkips`(添加职业管理跳过) `DrawBadLinksDiag`(绘制错误链接诊断)

缩短预案（仅在实测溢出时用）：Overlay 系去掉「显示」（`叠加文明实体` 6、`叠加活动音效` 6…，全组统一）；`Show*` 去掉「显示」或改「显示…数」；箭头系去掉「箭头」（分区已说明）或「单位」；`Render*` 去「渲染」或「城市」。

**7 单位（13 条，达标，仅关注）**：`OverlayActorGroupLeaderOnly`(仅叠加显示领袖)、`ArrowsOnlyForCursorCities`(仅光标城市箭头)、`ArrowsUnitsFavoritesOnly`(仅收藏单位箭头)、`ArrowsUnitsNextStepPosition`(下一步位置箭头)、`ArrowsUnitsNextStepTile`(下一步地块箭头)、`CivDrawCityClaimZone`(文明绘制宣称区)、`RenderIslandsTileCorners`(渲染岛屿地块角)、`RenderRegionOutsideRegionCorners`(渲染地区外围角)、`UseGlobalPathLock`(使用全局路径锁)、`ParallelJobsUpdater`(并行作业更新器)、`ScaleEffectEnabled`(缩放效果已启用)、`UseCameraAspect`(使用相机宽高比)、`MakeUnitsFollowCursor`(让单位跟随光标)。

### 5.2 语义待进游戏实测（不影响本次定稿）

| 项 | 现定稿 | 备用/说明 |
|---|---|---|
| `TargetedBy` | 被瞄准目标 | 依据 DLL 字段 `targetedBy` 与 `drawTargetedBy`；若实际是“显示谁在瞄准/谁被瞄准”的箭头，可改「被瞄准单位」或「瞄准关系」。 |
| `AddJobManagerSkips` | 添加职业管理跳过 | DLL 上下文是 tick skips；若实测是“跳过职业检查/跳过项”，可改「跳过职业管理」(6)。 |
| `SystemCheckGoodForBoat` | 检查适航性 | 若实际是“单位能否乘船”，可改「检查可乘船」(5)。 |
| `OverlayActorGroupLeaderOnly` | 仅叠加显示领袖 | `Group` 省译；若实际指队长/队长单位，可改「仅叠加显示队长」(7) 或「仅叠加显示群体领袖」(9)。 |
| `CivDrawCityClaimZone` | 文明绘制宣称区 | 备选「文明绘制城市宣称区」(9)；若指领土可作「文明绘制城市领地」(8)。 |
| `CitizenJobGathererBushes` | 采集灌木 | 若实测是采浆果：`采集浆果`(4)（官方 berries→浆果、fruit_bush→浆果丛）。 |
| `Test World Pit` | 测试世界坑洞 | 备选「测试世界深坑」(6)。 |
| `Auto Play` | 自动游玩 | 备选「自动运行」。 |
| `测试元对象窗口`（247109） | 测试元对象窗口 | Meta 若指“元数据窗口”可改「测试元数据窗口」(8)。 |
| `实体#1` / `建筑#1` | 不加空格 | 若实机视觉上过挤，再统一加空格；当前按官方无空格规则。 |
| `content_catch.title` | 一个都抓不到\n¯\_(ツ)_/¯ | 意译自 “Can't catch them all”；保留颜文字与换行。 |

---

## 6. 产物与复现

- 定稿译文：`translations/general_overlay.json`、`map_cursor.json`、`civ_jobs.json`、`system_misc.json`（仅这 4 个；`sample.zh-CN.json` 未动）。
- 校验脚本：`glossary/validate_translations.py`；校验结果：`glossary/validation_result.json`。
- 已同步：`glossary/debugoption_terms.json/.md`（香草/农民/爱人/丧尸病毒 4 条官方校正）。
- 术语/规范：`glossary/glossary.json`、`glossary/style_guide.md`、`glossary/README.md`。
- 复核：运行上面的 validate 命令；或在 `inventory/debug_texts.json` 中按 `enum_coverage.entries[].name` / `texts[].text_id|semantic_id` 对照。

**最终状态：4 个文件、145 按钮 + 37 静态，校验 0 error / 0 warning；改动 18 条值。**
