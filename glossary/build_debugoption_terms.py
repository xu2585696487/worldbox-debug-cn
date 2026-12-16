#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
为 DebugOption 枚举全部 199 个名称生成建议中文译法（debugoption_terms.json / .md）。

输入：
  analysis/il_DebugOption.txt            199 个枚举（名称 + 数值）
  inventory/debug_texts.json             面板内 145 个按钮的 prefab 文本、所属分区
  glossary/glossary.json                 术语表（依据）
  glossary/en_official.json / zh_official.json  用于识别与官方英文整词完全相同的少数名称

约定：
  - 除少数能在官方文本里找到「整词相同」译名的名称（status=official，带 source_key）外，
    其余一律 status=recommended，recommended_zh 为建议译法，不冒充官方。
  - basis 是由 glossary 词条 + 官方 key 自动拼出的组成部分依据（只列命中的术语成分）。
  - 按钮（面板内 145 个）建议 ≤6 个汉字、硬上限 8–9 个汉字；非按钮的枚举名也尽量控长。
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ENUM_FILE = ROOT / "analysis" / "il_DebugOption.txt"
INV_FILE = ROOT / "inventory" / "debug_texts.json"

EN = json.loads((HERE / "en_official.json").read_text(encoding="utf-8"))
ZH = json.loads((HERE / "zh_official.json").read_text(encoding="utf-8"))
GLOSS = json.loads((HERE / "glossary.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------------------
# 199 个 DebugOption 的建议中文（按枚举值顺序）。note 可选。
# ---------------------------------------------------------------------------
REC = {
    # ---- 0-20 基础 / 调试显示 ----
    "Nothing": ("无", "枚举占位值，不显示为按钮。官方 gene_empty 把 Nothing 译作“空”，那是基因语境，这里的占位值建议“无”。"),
    "DisablePremium": ("禁用高级版", "Premium 官方 premium_restore_title→恢复高级版。"),
    "TestAds": ("测试广告", "Ads 官方 loading_ads→广告加载中……。"),
    "Connections": ("连接", ""),
    "LastPath": ("上次路径", "Path→路径（官方 fire_elemental_description）。"),
    "CursorChunk": ("光标区块", "Chunk 官方无词条，建议“区块”。"),
    "Region": ("地区", ""),
    "ConnectedZones": ("相连区域", "Zone→区域；Connected→相连。"),
    "RegionNeighbours": ("相邻地区", ""),
    "CityZones": ("城市区域", ""),
    "Chunks": ("区块", "Chunk 官方无词条，建议“区块”。"),
    "ChunksDirty": ("变动区块", "Dirty 指被标记为已变更的数据；为控长作“变动区块”。"),
    "RegionsDirty": ("变动地区", ""),
    "CityPlaces": ("城市地点", ""),
    "CitySettleCalc": ("城市定居计算", "Settle=定居；Calc=计算。"),
    "ChunkEdges": ("区块边缘", ""),
    "ChunkBounds": ("区块边界", ""),
    "PathRegions": ("路径地区", ""),
    "ActivePaths": ("活动路径", ""),
    "Greg": ("格雷格", "官方 greg、achievement_greg：Greg→格雷格。"),
    "Graphy": ("Graphy", "第三方性能监控插件名，保留英文。"),
    # ---- 21-38 解锁 / 生成 / 系统 ----
    "UnlockAllTraits": ("解锁全部特质", ""),
    "UnlockAllEquipment": ("解锁全部装备", ""),
    "UnlockAllGenes": ("解锁全部基因", ""),
    "UnlockAllActors": ("解锁全部实体", "Actor→实体（官方 tab_debug_actors）。"),
    "UnlockAllPlots": ("解锁全部谋划", "Plot 官方 meta_plots→谋划。"),
    "Buildings": ("建筑", "官方 buildings 等：Buildings→建筑。"),
    "FastSpawn": ("快速生成", ""),
    "UltraFastSpawn": ("极速生成", ""),
    "SonicSpeed": ("超音速", "官方 speed_x120：Super Sonic Speed→超音速。"),
    "KillAllUnitsOnLoad": ("加载时杀死全部单位", "非面板按钮，长度放宽。“全部”与 All 一致。"),
    "PauseOnStart": ("启动时暂停", ""),
    "MemoryCaptureOnClearWorld": ("清除世界时捕获内存", "非面板按钮，长度放宽。"),
    "ExportAssetLibraries": ("导出资产库", "官方 search_by_asset_id 用“资产”译 asset。"),
    "GenerateGameplayReport": ("生成玩法报告", ""),
    "PauseDrops": ("暂停掉落物", ""),
    "PauseEffects": ("暂停特效", ""),
    "DebugZones": ("调试区域", ""),
    "TargetedBy": ("被锁定目标", "指显示“被谁锁定/针对”，与 Targeted 对应；备选“被针对”。"),
    # ---- 39-69 市民职业 / 系统 ----
    "DrawCitizenJobIcons": ("绘制市民职业图标", "8 字，按钮上限内。"),
    "DrawCitizenJobIconsAll": ("绘制全部职业图标", "原意含 Citizen，为控长省“市民”；可作“绘制全部市民职业图标”（10 字，超按钮上限）。"),
    "CitizenJobFireman": ("消防员", "职业名用短词，不放“市民职业：”前缀。"),
    "CitizenJobBuilder": ("建筑工", ""),
    "CitizenJobGathererBushes": ("采集灌木", "Gatherer=采集者；Bushes=灌木。"),
    "CitizenJobGathererHerbs": ("采集香草", "官方 herbs：Herbs→香草（二轮审校更正）。"),
    "CitizenJobGathererHoney": ("采集蜂蜜", ""),
    "CitizenJobFarmer": ("农民", "官方 village_statistics_farmers：Farmers→农民（二轮审校更正）。"),
    "CitizenJobHunter": ("猎人", ""),
    "CitizenJobWoodcutter": ("伐木工", ""),
    "CitizenJobMiner": ("矿工", ""),
    "CitizenJobMinerDeposit": ("矿床开采", "Miner Deposit 指开采矿床；备选“矿脉开采”。"),
    "CitizenJobRoadBuilder": ("筑路工", "Road→道路（官方 roads）。"),
    "CitizenJobCleaner": ("清洁工", ""),
    "CitizenJobManureCleaner": ("清理粪便", ""),
    "CitizenJobAttacker": ("攻击者", "Attack→攻击（官方 possession_tip_attack）。"),
    "UnitsInside": ("建筑内单位", "指显示建筑内的单位，补出“建筑”以便理解。"),
    "UnitKingdoms": ("单位所属王国", ""),
    "SystemUnitPathfinding": ("系统：单位寻路", "System 为分组前缀；官方 tab_debug_system→系统。Pathfinding 建议“寻路”。"),
    "SystemZoneGrowth": ("系统：区域成长", "Growth 官方 mind 块有“成长”译法。"),
    "SystemBuildTick": ("系统：建造更新", "Tick=逻辑帧/刻；面向玩家用“更新”，备选“系统：建造刻”。"),
    "SystemCityPlaceFinder": ("系统：城市选址", ""),
    "SystemWorldBehaviours": ("系统：世界行为", ""),
    "SystemProduceNewCitizens": ("系统：产生新市民", "按钮 8 字，达上限。"),
    "SystemCheckUnitAction": ("系统：检查单位行为", "9 字（含冒号）超建议值；非必要可缩“系统：检查动作”（7）。"),
    "SystemUpdateUnits": ("系统：更新单位", ""),
    "SystemUpdateBuildings": ("系统：更新建筑", ""),
    "SystemRedrawMap": ("系统：重绘地图", ""),
    "SystemUpdateCities": ("系统：更新城市", ""),
    "SystemCityTasks": ("系统：城市任务", ""),
    "AddJobManagerSkips": ("添加职业管理跳过", "Job 在这里指职业管理器的作业项，为避免与“职业”混淆，备选“添加作业跳过项”。"),
    "ProKing": ("国王职业", "Pro=Profession（职业），与分区标题 Highlight Unit Professions 对应；这组是“按职业高亮”的开关。"),
    "ProLeader": ("领主职业", "Leader 作为村镇领袖的职业名，从官方村镇面板标签 loyalty_leader：Leader→领主；与“领袖”条目不矛盾（此处是职业名）。"),
    "ProUnit": ("单位职业", "Pro Unit 即普通单位职业，直译保留对应关系。"),
    "ProWarrior": ("战士职业", ""),
    "SystemUpdateDirtyChunks": ("系统：更新变动区块", ""),
    "DisplayUnitTiles": ("显示单位地块", "Tile=地块（游戏里的一句“pixels”官方作“方块”，此处的 tile 用“地块”）。"),
    # ---- 70-91 渲染 / 显示 / 感染 ----
    "UseGlobalPathLock": ("使用全局路径锁", ""),
    "ConstructionTiles": ("建造地块", ""),
    "SystemMusic": ("系统：音乐", ""),
    "RenderBigItems": ("渲染大型物品", ""),
    "RenderFavoriteFoods": ("渲染收藏食物", "Favorite Food 官方 creature_statistics_favorite_food→收藏食物。"),
    "RenderHoldingResources": ("渲染手持资源", ""),
    "ShowMushInfection": ("显示蘑菇感染", ""),
    "ShowPlagueInfection": ("显示瘟疫感染", ""),
    "ShowZombieInfection": ("显示丧尸病毒", "官方 zombie_infection：Zombie Infection→丧尸病毒（二轮审校更正）；Zombie→丧尸。"),
    "ShowCursed": ("显示诅咒", "官方 trait_cursed：Cursed→诅咒。"),
    "ShowPopulationTotal": ("显示人口总数", ""),
    "ShowDragonTargetting": ("显示龙的目标", "官方 dragon→龙。"),
    "ShowGodFingerTargetting": ("显示神之指目标", "官方 god_finger：God Finger→神之指。"),
    "ShowSwimToIslandLogic": ("显示游向岛屿逻辑", ""),
    "RenderMapRegionEdges": ("渲染地图地区边缘", ""),
    "SystemUpdateUnitAnimation": ("系统：更新单位动画", ""),
    "RenderIslands": ("渲染岛屿", ""),
    "RenderConnectedIslands": ("渲染相连岛屿", ""),
    "RenderIslandsTileCorners": ("渲染岛屿地块角", ""),
    "RenderIslandCenterRegions": ("渲染岛屿中心地区", ""),
    "RenderRegionOutsideRegionCorners": ("渲染地区外围角", "英文含两个 Region，为控长合为“地区外围角”。"),
    "RenderIslandsInsideRegionCorners": ("渲染地区内岛屿角", "8 字。"),
    "ShowAmountNearArmy": ("显示军队附近数量", ""),
    "ShowWarriorsCityText": ("显示城市战士文本", ""),
    "ShowFoodCityText": ("显示城市食物文本", ""),
    "ShowCityWeaponsText": ("显示城市武器文本", ""),
    "RenderCityDangerZones": ("渲染城市危险区域", ""),
    "RenderCityCenterZones": ("渲染城市中心区域", ""),
    "RenderCityFarmPlaces": ("渲染城市农田位置", ""),
    "PossibleCityReach": ("城市可达范围", ""),
    "RenderVisibleZones": ("渲染可见区域", ""),
    # ---- 92-124 箭头 / 光标 ----
    "ArrowsUnitsAttackTargets": ("单位攻击目标箭头", ""),
    "ArrowUnitsBehActorTarget": ("单位行为目标箭头", "Beh=Behaviour，行为。"),
    "ArrowsUnitsPaths": ("单位路径箭头", ""),
    "ArrowsUnitsNavigationTargets": ("单位导航目标箭头", ""),
    "ArrowsUnitsHeight": ("单位高度箭头", ""),
    "ArrowsUnitsFavoritesOnly": ("仅收藏单位箭头", ""),
    "ArrowsUnitsNextStepPosition": ("单位下一步位置箭头", "9 字，非按钮可接受。"),
    "ArrowsUnitsNextStepTile": ("单位下一步地块箭头", "9 字。"),
    "ArrowsUnitsCurrentPosition": ("单位当前位置箭头", ""),
    "ArrowsOnlyForCursorCities": ("仅光标城市箭头", "为控长省略“所在”；完整可作“仅光标所在城市箭头”。"),
    "CursorUnitAttackRange": ("光标单位攻击范围", ""),
    "CursorUnitSize": ("光标单位体形", "官方 size→体形（属性面板用词）。"),
    "CursorUnitAttackChunks": ("光标单位攻击区块", ""),
    "CursorCityZoneRange": ("光标城市区域范围", ""),
    "CursorEnemyFinderChunks": ("光标寻敌区块", ""),
    "KingdomDrawAttackTarget": ("王国绘制攻击目标", ""),
    "CivDrawSettleTarget": ("文明绘制定居目标", ""),
    "CivDrawCityClaimZone": ("文明绘制城市宣称区", "9 字；Claim Zone=宣称区域，控长省“域”。"),
    "KingdomHeads": ("王国首脑", ""),
    "ActorGizmosBoatTaxiRequestTargets": ("实体：船只接送请求目标", "非按钮，长度放宽；Gizmos=调试图形。"),
    "ActorGizmosBoatTaxiTarget": ("实体：船只接送目标", ""),
    "SystemCheckGoodForBoat": ("系统：检查适航性", "GoodForBoat=检查单位是否适合乘船；备选“系统：检查可乘船”。"),
    "MakeUnitsFollowCursor": ("让单位跟随光标", ""),
    "SystemSplitAstar": ("系统：拆分A*寻路", "Astar=A*（A 星）寻路；用 A* 保留常用写法。"),
    "ParallelJobsUpdater": ("并行作业更新器", "此 Jobs 指并行作业，不是职业。"),
    "ParallelChunks": ("并行区块", ""),
    "ChunkBatches": ("区块批次", "Chunk、Batch 官方无词条，均为建议词。"),
    "UseCacheForRegionPath": ("地区路径使用缓存", "8 字。"),
    # ---- 125-144 作弊（Civ Cheats）----
    "FastCultures": ("快速文化", ""),
    "CityFastZonesGrowth": ("城市区域快速成长", ""),
    "FmodZones": ("FMOD区域", "FMOD 为音频中间件名，保留；官方无译名。"),
    "CityInfiniteResources": ("城市无限资源", ""),
    "CityFastConstruction": ("城市快速建造", ""),
    "CityFastUpgrades": ("城市快速升级", ""),
    "CityFastPopGrowth": ("城市人口快速增长", ""),
    "CityUnlimitedHouses": ("城市无限房屋", ""),
    "CityUnlimitedZoneRange": ("城市无限区域范围", ""),
    "UnitsAlwaysFast": ("单位始终高速", "指单位始终高速移动；备选“单位始终快速”。"),
    # ---- 145-166 Overlay ----
    "OverlaySoundsAttached": ("叠加显示附着音效", ""),
    "OverlaySounds": ("叠加显示音效", ""),
    "OverlaySoundsActive": ("叠加显示活动音效", ""),
    "OverlayActorCivs": ("叠加显示文明实体", ""),
    "OverlayBoatTransport": ("叠加显示船只运输", ""),
    "OverlayActorMobs": ("叠加显示生物实体", ""),
    "OverlayCursorActor": ("叠加显示光标实体", ""),
    "OverlayActorFavoritesOnly": ("仅叠加显示收藏实体", "9 字；按钮上限边缘，观察是否溢出。"),
    "OverlayActorGroupLeaderOnly": ("仅叠加显示群体领袖", "9 字；Group Leader=群体领袖，备选“仅叠加显示领袖”。"),
    "OverlayArmies": ("叠加显示军队", ""),
    "OverlayCivBuildings": ("叠加显示文明建筑", ""),
    "OverlayTrees": ("叠加显示树木", ""),
    "OverlayPlants": ("叠加显示植物", ""),
    "OverlayOtherBuildings": ("叠加显示其他建筑", ""),
    "OverlayCity": ("叠加显示城市", ""),
    "OverlayCityTasks": ("叠加显示城市任务", ""),
    "OverlayKingdom": ("叠加显示王国", ""),
    "BoatPassengerLines": ("船只乘客线路", ""),
    "BuildingResidents": ("建筑居民", "Residents 官方→居民。"),
    "Lovers": ("爱人", "官方 lover：Lover→爱人（二轮审校更正）。"),
    "ShowMoneyIcons": ("显示金钱图标", "官方 attackers_money：Money→金钱。"),
    "ShowKingdomIcons": ("显示王国图标", ""),
    "DeadUnits": ("死亡单位", ""),
    # ---- 167-198 系统 / 美术 / 调试 ----
    "DrawBadLinksDiag": ("绘制错误链接诊断", "Bad Links=错误链接；Diag=诊断。"),
    "UseCameraAspect": ("使用相机宽高比", ""),
    "ScaleEffectEnabled": ("缩放效果已启用", ""),
    "LavaGlow": ("熔岩发光", "官方 lava→熔岩。"),
    "TesterLibs": ("测试器库", ""),
    "ShowLayoutGroupGrid": ("显示布局网格", ""),
    "ShowHiddenStats": ("显示隐藏属性", ""),
    "OverrideUnitShooting": ("接管单位射击", "Override 在调试里是“强制接管/覆盖”；备选“覆盖单位射击”。"),
    "OverrideUnitWalking": ("接管单位行走", ""),
    "IgnoreDamage": ("无视伤害", "Damage 官方 damage→伤害。"),
    "DebugTooltipUI": ("调试控件工具提示", "UI 官方 show_ui→控件。"),
    "DebugTooltipActorAI": ("调试实体AI工具提示", "含 AI 与实体；9 个单位（AI 计 2）。"),
    "DebugCityReproduction": ("调试城市繁殖", ""),
    "DebugPowerBarTooltipTaxonomy": ("调试权能栏分类提示", "Taxonomy=分类；权能栏为 power bar 的常用译法。"),
    "DebugPowerBarTooltipStartingCivMetas": ("调试权能栏初始文明元数据", "非按钮，长度放宽；Metas=元数据。"),
    "DebugPowerBarTooltipSpeciesTraits": ("调试权能栏物种特质提示", ""),
    "DebugTownPlans": ("调试城镇计划", ""),
    "InspectObjectsOnClick": ("点击检查对象", ""),
    "BenchAiEnabled": ("AI基准测试已启用", "Bench=基准测试（官方 dt_enable_bench：启用所有基准）。"),
    "ArtForceSkinLeader": ("强制领袖皮肤", "位于美术分区 content_art（tab_debug_art→艺术）；为控长不加“美术：”前缀。"),
    "ArtForceSkinKing": ("强制国王皮肤", "位于美术分区 content_art。"),
    "ArtForceSkinWarrior": ("强制战士皮肤", "位于美术分区 content_art。"),
    "ArtForceSkinBaby": ("强制婴儿皮肤", "位于美术分区 content_art。"),
    "DebugFocusUnitTasks": ("调试：聚焦单位任务", ""),
    "DebugUnitHotkeys": ("调试：单位热键", ""),
    "DebugWindowHotkeys": ("调试：窗口热键", ""),
    "DebugMonolith": ("调试黑色方碑", "官方 monolith→黑色方碑。"),
    "DebugButton": ("调试按钮", ""),
    "ControlledUnitsAttackRaycast": ("受控单位攻击射线", ""),
    "GenerateNewMapOnMapLoadingError": ("地图加载出错时生成新地图", "非按钮，长度放宽。"),
    "DebugIdleSounds": ("调试闲置音效", ""),
}

# ---------------------------------------------------------------------------
# 组成部分 → 依据（用于自动生成 basis）
# 格式: (英文片段, 显示名, 中文, 依据)
# ---------------------------------------------------------------------------
PATTERNS = [
    ("Pathfinding", "Pathfinding", "寻路", "建议词（glossary: recommended，无官方词条；相关官方 fire_elemental_description→路径）"),
    ("GodFinger", "God Finger", "神之指", "官方 god_finger：God Finger→神之指"),
    ("Overlay", "Overlay", "叠加显示", "建议词（glossary: recommended；官方 map_names_description 有“地图叠加层”，age_overlay_effect 译“纪元滤镜强度”）"),
    ("Cities", "Cities", "城市", "官方 history_group_cities：Cities→城市"),
    ("City", "City", "城市", "官方 happiness_conquered_city：a city→城市"),
    ("Citizen", "Citizen", "市民", "建议词（glossary: recommended；官方 citizens→公民、residents→居民）"),
    ("Cultures", "Culture", "文化", "官方 culture：Culture→文化"),
    ("Culture", "Culture", "文化", "官方 culture：Culture→文化"),
    ("Kingdom", "Kingdom", "王国", "官方 kingdom：Kingdom→王国"),
    ("King", "King", "国王", "官方 king：King→国王"),
    ("Warriors", "Warrior", "战士", "官方 warriors：Warriors→战士"),
    ("Warrior", "Warrior", "战士", "官方 warriors：Warriors→战士"),
    ("Leader", "Leader", "领袖", "官方 happiness_become_leader：Became a leader→成为领袖"),
    ("Houses", "House", "房屋", "官方 house：House→房屋"),
    ("House", "House", "房屋", "官方 house：House→房屋"),
    ("Buildings", "Building", "建筑", "官方 buildings：Buildings→建筑"),
    ("Building", "Building", "建筑", "官方 buildings：Buildings→建筑"),
    ("Traits", "Trait", "特质", "官方 trait：Trait→特质"),
    ("Trait", "Trait", "特质", "官方 trait：Trait→特质"),
    ("Resources", "Resources", "资源", "官方 resources：Resources→资源"),
    ("Resource", "Resource", "资源", "官方 resources：Resources→资源"),
    ("Zones", "Zone", "区域", "官方 zones：Zones→区域"),
    ("Zone", "Zone", "区域", "官方 zones：Zones→区域"),
    ("Regions", "Region", "地区", "建议词（无官方整词；temperature_description 有“地区”）"),
    ("Region", "Region", "地区", "建议词（无官方整词；temperature_description 有“地区”）"),
    ("Chunks", "Chunk", "区块", "建议词（glossary: recommended，官方无 Chunk 词条）"),
    ("Chunk", "Chunk", "区块", "建议词（glossary: recommended，官方无 Chunk 词条）"),
    ("Batches", "Batch", "批次", "建议词（glossary: recommended，官方无 Batch 词条）"),
    ("Batch", "Batch", "批次", "建议词（glossary: recommended，官方无 Batch 词条）"),
    ("Units", "Unit", "单位", "官方 world_laws_tab_units：Units→单位"),
    ("Unit", "Unit", "单位", "官方 world_laws_tab_units：Units→单位"),
    ("Actors", "Actor", "实体", "官方 tab_debug_actors：Actors→实体"),
    ("Actor", "Actor", "实体", "官方 tab_debug_actors：Actors→实体"),
    ("Mobs", "Mob", "生物", "官方 mobs：Mobs→生物"),
    ("Armies", "Army", "军队", "官方 army：Army→军队"),
    ("Army", "Army", "军队", "官方 army：Army→军队"),
    ("Jobs", "Job", "职业", "建议词（glossary: recommended；官方 task_unit_find_city_job 求职中）"),
    ("Job", "Job", "职业", "建议词（glossary: recommended；官方 task_unit_find_city_job 求职中）"),
    ("Paths", "Path", "路径", "官方 fire_elemental_description：path→路径"),
    ("Path", "Path", "路径", "官方 fire_elemental_description：path→路径"),
    ("Spawn", "Spawn", "生成", "官方 world_laws_tab_spawn：Spawn→生成"),
    ("Foods", "Food", "食物", "官方 food：Food→食物"),
    ("Food", "Food", "食物", "官方 food：Food→食物"),
    ("Diplomacy", "Diplomacy", "外交", "官方 diplomacy：Diplomacy→外交"),
    ("Bandits", "Bandits", "盗贼", "官方 bandits：Bandits→盗贼"),
    ("Civ", "Civ", "文明", "官方 sort_by_civs：civ→文明"),
    ("Graphy", "Graphy", "Graphy", "插件名，保留英文（glossary: recommended）"),
    ("Greg", "Greg", "格雷格", "官方 greg：Greg→格雷格"),
    ("Debug", "Debug", "调试", "官方 button_debug_button：Debug menu→调试菜单"),
    ("Fast", "Fast", "快速", "官方 culture_trait_fast_learners：Fast Learners→快速学习"),
    ("Speed", "Speed", "速度", "官方 mod_speed：Speed→速度"),
    ("Show", "Show", "显示", "官方 dt_show_averages：Show average values→显示平均值"),
    ("Render", "Render", "渲染", "官方 option_description_preload_buildings：rendering→渲染"),
    ("Draw", "Draw", "绘制", "官方 border_brush_description：Draw city borders→绘制城市边界"),
    ("Arrows", "Arrows", "箭头", "官方 tab_debug_arrows：Debug Arrows→调试箭头"),
    ("Arrow", "Arrow", "箭头", "官方 tab_debug_arrows：Debug Arrows→调试箭头"),
    ("Cursor", "Cursor", "光标", "官方 tab_debug_cursor：Cursor→光标"),
    ("System", "System", "系统", "官方 tab_debug_system：System→系统"),
    ("Pause", "Pause", "暂停", "官方 dt_pause：Pause→暂停"),
    ("Enabled", "Enabled", "已启用", "官方 genes_enabled：Genes Enabled→基因已启用"),
    ("Unlock", "Unlock", "解锁", "官方 achievement_creatures_explorer_description：Unlock→解锁"),
    ("Sounds", "Sounds", "声音", "官方 sounds：Sounds→声音"),
    ("Trees", "Trees", "树木", "官方 world_laws_tab_trees：Trees→树木"),
    ("Plants", "Plants", "植物", "官方 world_laws_tab_plants：Plants→植物"),
    ("Boats", "Boats", "船只", "官方 boats：Boats→船只"),
    ("Boat", "Boat", "船", "官方 boat：Boat→船"),
    ("Residents", "Residents", "居民", "官方 residents：Residents→居民"),
    ("Favorites", "Favorite", "收藏", "官方 favorite_items：Favorite Items→收藏物品"),
    ("Favorite", "Favorite", "收藏", "官方 favorite_items：Favorite Items→收藏物品"),
    ("Icons", "Icons", "图标", "官方 icons_happiness：Show Happiness Icons→显示幸福图标"),
    ("Items", "Items", "物品", "官方 items：Items→物品"),
    ("Money", "Money", "金钱", "官方 attackers_money：Attackers Money→进攻方金钱"),
    ("Population", "Population", "人口", "官方 population：Population→人口"),
    ("Tasks", "Task", "任务", "官方 task：Task→任务"),
    ("Task", "Task", "任务", "官方 task：Task→任务"),
    ("Damage", "Damage", "伤害", "官方 damage：Damage→伤害"),
    ("Hotkeys", "Hotkey", "热键", "官方 hotkey_cancel：Hotkey→热键"),
    ("Hotkey", "Hotkey", "热键", "官方 hotkey_cancel：Hotkey→热键"),
    ("Islands", "Islands", "岛屿", "官方 world_statistics_islands：Islands→岛屿"),
    ("Island", "Island", "岛屿", "官方 world_statistics_islands：Islands→岛屿"),
    ("Lava", "Lava", "熔岩", "官方 lava：Lava→熔岩"),
    ("Monolith", "Monolith", "黑色方碑", "官方 monolith：Monolith→黑色方碑"),
    ("Zombie", "Zombie", "丧尸", "官方 zombie：Zombie→丧尸"),
    ("Cursed", "Cursed", "诅咒", "官方 trait_cursed：Cursed→诅咒"),
    ("Dragon", "Dragon", "龙", "官方 dragon：Dragon→龙"),
    ("Finger", "Finger", "手指", "官方 finger：Finger→手指"),
    ("Premium", "Premium", "高级版", "官方 premium_restore_title：Restore Premium→恢复高级版"),
    ("Ads", "Ads", "广告", "官方 loading_ads：Loading ads...→广告加载中……"),
    ("Attack", "Attack", "攻击", "官方 possession_tip_attack：Attack→攻击"),
    ("AI", "AI", "AI", "建议保留英文（glossary: recommended）"),
    ("Ai", "AI", "AI", "建议保留英文（glossary: recommended）"),
    ("Pixels", "Pixels", "方块", "官方 antimatter_bomb_description：pixels→方块"),
    ("Pause", "Pause", "暂停", "官方 dt_pause：Pause→暂停"),
]
PATTERNS.sort(key=lambda x: len(x[0]), reverse=True)


def basis_for(name):
    comps = []
    i = 0
    n = len(name)
    while i < n:
        for pat, en, zh, src in PATTERNS:
            if name.startswith(pat, i):
                comps.append({"component": en, "zh": zh, "basis": src})
                i += len(pat)
                break
        else:
            i += 1
    # 去重（同一成分只留一次）
    seen = set()
    out = []
    for c in comps:
        if c["component"] not in seen:
            seen.add(c["component"])
            out.append(c)
    if name == "ProLeader":
        # 职业名取村镇面板的官方标签“领主”（loyalty_leader），与通用词条 Leader→领袖 区分
        for c in out:
            if c["component"] == "Leader":
                c["zh"] = "领主"
                c["basis"] = "官方 loyalty_leader：Leader→领主（村镇统计标签）"
    return out


def humanize(n):
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", n)
    s = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", s)
    return s.replace("Ai ", "AI ")


def main():
    txt = ENUM_FILE.read_text(encoding="utf-8")
    pairs = sorted(((n, int(v)) for n, v in re.findall(r"FIELD static DebugOption (\w+) = (\d+)", txt)), key=lambda x: x[1])
    names = [n for n, _ in pairs]
    assert len(names) == 199, len(names)

    inv = json.loads(INV_FILE.read_text(encoding="utf-8"))
    meta = {}
    for s in inv.get("sections_primary", []) + inv.get("sections_extra", []):
        for b in s.get("buttons", []):
            if b.get("enum_name"):
                meta[b["enum_name"]] = b
    missing_btn = [n for n in names if n not in meta]
    assert len(names) - len(missing_btn) == 145, len(missing_btn)

    # 整词与官方英文相同的名称（官方词条可查）
    official_exact = {}
    for n in names:
        te = (meta.get(n, {}).get("prefab_text") or humanize(n)).strip()
        if n in REC and REC[n][0] == "无":
            continue  # Nothing 的官方匹配是基因语境（空），不采用
        hits = [(k) for k in EN if isinstance(EN[k], str) and EN[k].strip().lower() == te.lower()]
        for k in hits:
            if ZH[k] == REC[n][0]:
                official_exact[n] = k
                break

    entries = []
    warn = []
    for n, v in pairs:
        if n not in REC:
            raise SystemExit("未提供建议译法: " + n)
        zh, note = REC[n]
        m = meta.get(n)
        te = (m or {}).get("prefab_text") or humanize(n)
        status = "official" if n in official_exact else "recommended"
        e = {
            "enum": n,
            "value": v,
            "term_en": te,
            "recommended_zh": zh,
            "status": status,
            "source_key": official_exact.get(n),
            "in_panel": n in meta,
            "section_key": (m or {}).get("section_key"),
            "components": basis_for(n),
            "note": note or "",
        }
        entries.append(e)
        # 面板按钮长度提示（按汉字计；ASCII 字符按 0.5 个汉字折算）
        if n in meta:
            units = sum(0.5 if ord(ch) < 128 else 1 for ch in zh)
            if units > 8:
                warn.append((n, zh, units))

    doc = {
        "meta": {
            "title": "WorldBox DebugOption 199 个枚举名的建议中文译法",
            "version": "1.0",
            "source_enum": "analysis/il_DebugOption.txt（199 项，值 0..198）",
            "source_panel": "inventory/debug_texts.json（面板内 145 个按钮、54 个未在面板出现）",
            "rule": "本表是「建议译法」清单，不是官方术语表；只有 status=official 的条目是官方英文整词与官方简中完全相同"
                    "（可在 glossary/zh_official.json 的 source_key 查到）。其余 recommended_zh 均按 glossary.json 的"
                    "官方术语 + 建议词组合而成。basis 在 components[].basis 中逐项标注（official: key / 建议词）。",
            "length_rule": "面板按钮建议 ≤6 个汉字、硬上限 8–9 个汉字；ASCII 字符按 0.5 个汉字折算；不换行、不加省略号。",
            "total": len(entries),
            "official_exact": sorted(official_exact),
            "over_limit_buttons": [{"enum": n, "zh": z, "units": u} for n, z, u in warn],
        },
        "entries": entries,
    }
    (HERE / "debugoption_terms.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    # Markdown 版
    lines = ["# DebugOption 199 个枚举名——建议中文译法（非官方）", "",
             "- 来源：`analysis/il_DebugOption.txt`（199 项）；面板内按钮 145 个、未在面板出现 54 个（据 `inventory/debug_texts.json`）。",
             "- 规则：本表是**建议译法**；`status=official` 仅 2 项（与官方英文整词/官方简中完全一致：`Buildings`→建筑、`Greg`→格雷格）。",
             "- 组件依据见 `debugoption_terms.json` 的 `components[].basis`；术语口径见 `glossary.json` 与 `style_guide.md`。",
             "- 面板按钮建议 ≤6 汉字、硬上限 8–9 汉字。", ""]
    cur_sec = None
    sec_titles = {}
    for s in inv.get("sections_primary", []):
        sec_titles[s["key"]] = s.get("name") or s["key"]
    for e in entries:
        sec = e["section_key"] or "(未在面板出现)"
        if sec != cur_sec:
            cur_sec = sec
            title = sec_titles.get(sec, sec)
            lines += ["", "## %s（%s）" % (title, sec), "", "| 枚举名（值） | 英文 prefab 文本 | 建议中文 | 状态 | 依据（部分） |", "|---|---|---|---|---|"]
        comp = "；".join("%s→%s" % (c["component"], c["zh"]) for c in e["components"][:6])
        lines.append("| `%s` (%d) | %s | **%s** | %s | %s |" % (
            e["enum"], e["value"], e["term_en"], e["recommended_zh"], e["status"], comp or "—"))
    (HERE / "debugoption_terms.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    from collections import Counter
    print("entries:", len(entries), "| in_panel:", sum(1 for e in entries if e["in_panel"]),
          "| status:", dict(Counter(e["status"] for e in entries)))
    print("official exact:", sorted(official_exact))
    print("buttons over 8 units:", [(n, z, u) for n, z, u in warn])


if __name__ == "__main__":
    main()


