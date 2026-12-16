# DebugOption 199 个枚举名——建议中文译法（非官方）

- 来源：`analysis/il_DebugOption.txt`（199 项）；面板内按钮 145 个、未在面板出现 54 个（据 `inventory/debug_texts.json`）。
- 规则：本表是**建议译法**；`status=official` 仅 2 项（与官方英文整词/官方简中完全一致：`Buildings`→建筑、`Greg`→格雷格）。
- 组件依据见 `debugoption_terms.json` 的 `components[].basis`；术语口径见 `glossary.json` 与 `style_guide.md`。
- 面板按钮建议 ≤6 汉字、硬上限 8–9 汉字。


## (未在面板出现)（(未在面板出现)）

| 枚举名（值） | 英文 prefab 文本 | 建议中文 | 状态 | 依据（部分） |
|---|---|---|---|---|
| `Nothing` (0) | Nothing | **无** | recommended | — |
| `DisablePremium` (1) | Disable Premium | **禁用高级版** | recommended | Premium→高级版 |
| `TestAds` (2) | Test Ads | **测试广告** | recommended | Ads→广告 |
| `Connections` (3) | Connections | **连接** | recommended | — |
| `LastPath` (4) | Last Path | **上次路径** | recommended | Path→路径 |
| `CursorChunk` (5) | Cursor Chunk | **光标区块** | recommended | Cursor→光标；Chunk→区块 |
| `Region` (6) | Region | **地区** | recommended | Region→地区 |
| `ConnectedZones` (7) | Connected Zones | **相连区域** | recommended | Zone→区域 |
| `RegionNeighbours` (8) | Region Neighbours | **相邻地区** | recommended | Region→地区 |
| `CityZones` (9) | City Zones | **城市区域** | recommended | City→城市；Zone→区域 |
| `Chunks` (10) | Chunks | **区块** | recommended | Chunk→区块 |
| `ChunksDirty` (11) | Chunks Dirty | **变动区块** | recommended | Chunk→区块 |
| `RegionsDirty` (12) | Regions Dirty | **变动地区** | recommended | Region→地区 |
| `CityPlaces` (13) | City Places | **城市地点** | recommended | City→城市 |
| `CitySettleCalc` (14) | City Settle Calc | **城市定居计算** | recommended | City→城市 |
| `ChunkEdges` (15) | Chunk Edges | **区块边缘** | recommended | Chunk→区块 |
| `ChunkBounds` (16) | Chunk Bounds | **区块边界** | recommended | Chunk→区块 |
| `PathRegions` (17) | Path Regions | **路径地区** | recommended | Path→路径；Region→地区 |
| `ActivePaths` (18) | Active Paths | **活动路径** | recommended | Path→路径 |
| `Greg` (19) | Greg | **格雷格** | official | Greg→格雷格 |
| `Graphy` (20) | Graphy | **Graphy** | recommended | Graphy→Graphy |
| `UnlockAllTraits` (21) | Unlock All Traits | **解锁全部特质** | recommended | Unlock→解锁；Trait→特质 |
| `UnlockAllEquipment` (22) | Unlock All Equipment | **解锁全部装备** | recommended | Unlock→解锁 |
| `UnlockAllGenes` (23) | Unlock All Genes | **解锁全部基因** | recommended | Unlock→解锁 |
| `UnlockAllActors` (24) | Unlock All Actors | **解锁全部实体** | recommended | Unlock→解锁；Actor→实体 |
| `UnlockAllPlots` (25) | Unlock All Plots | **解锁全部谋划** | recommended | Unlock→解锁 |
| `Buildings` (26) | Buildings | **建筑** | official | Building→建筑 |
| `FastSpawn` (27) | Fast Spawn | **快速生成** | recommended | Fast→快速；Spawn→生成 |
| `UltraFastSpawn` (28) | Ultra Fast Spawn | **极速生成** | recommended | Fast→快速；Spawn→生成 |
| `SonicSpeed` (29) | Sonic Speed | **超音速** | recommended | Speed→速度 |
| `KillAllUnitsOnLoad` (30) | Kill All Units On Load | **加载时杀死全部单位** | recommended | Unit→单位 |
| `PauseOnStart` (31) | Pause On Start | **启动时暂停** | recommended | Pause→暂停 |
| `MemoryCaptureOnClearWorld` (32) | Memory Capture On Clear World | **清除世界时捕获内存** | recommended | — |
| `ExportAssetLibraries` (33) | Export Asset Libraries | **导出资产库** | recommended | — |
| `GenerateGameplayReport` (34) | Generate Gameplay Report | **生成玩法报告** | recommended | — |
| `PauseDrops` (35) | Pause Drops | **暂停掉落物** | recommended | Pause→暂停 |
| `PauseEffects` (36) | Pause Effects | **暂停特效** | recommended | Pause→暂停 |
| `DebugZones` (37) | Debug Zones | **调试区域** | recommended | Debug→调试；Zone→区域 |
| `TargetedBy` (38) | Targeted By | **被锁定目标** | recommended | — |
| `DrawCitizenJobIcons` (39) | Draw Citizen Job Icons | **绘制市民职业图标** | recommended | Draw→绘制；Citizen→市民；Job→职业；Icons→图标 |
| `DrawCitizenJobIconsAll` (40) | Draw Citizen Job Icons All | **绘制全部职业图标** | recommended | Draw→绘制；Citizen→市民；Job→职业；Icons→图标 |
| `CitizenJobFireman` (41) | Citizen Job Fireman | **消防员** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobBuilder` (42) | Citizen Job Builder | **建筑工** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobGathererBushes` (43) | Citizen Job Gatherer Bushes | **采集灌木** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobGathererHerbs` (44) | Citizen Job Gatherer Herbs | **采集香草** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobGathererHoney` (45) | Citizen Job Gatherer Honey | **采集蜂蜜** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobFarmer` (46) | Citizen Job Farmer | **农民** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobHunter` (47) | Citizen Job Hunter | **猎人** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobWoodcutter` (48) | Citizen Job Woodcutter | **伐木工** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobMiner` (49) | Citizen Job Miner | **矿工** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobMinerDeposit` (50) | Citizen Job Miner Deposit | **矿床开采** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobRoadBuilder` (51) | Citizen Job Road Builder | **筑路工** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobCleaner` (52) | Citizen Job Cleaner | **清洁工** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobManureCleaner` (53) | Citizen Job Manure Cleaner | **清理粪便** | recommended | Citizen→市民；Job→职业 |
| `CitizenJobAttacker` (54) | Citizen Job Attacker | **攻击者** | recommended | Citizen→市民；Job→职业；Attack→攻击 |
| `UnitsInside` (55) | Units Inside | **建筑内单位** | recommended | Unit→单位 |
| `UnitKingdoms` (56) | Unit Kingdoms | **单位所属王国** | recommended | Unit→单位；Kingdom→王国 |
| `SystemUnitPathfinding` (57) | System Unit Pathfinding | **系统：单位寻路** | recommended | System→系统；Unit→单位；Pathfinding→寻路 |
| `SystemZoneGrowth` (58) | System Zone Growth | **系统：区域成长** | recommended | System→系统；Zone→区域 |
| `SystemBuildTick` (59) | System Build Tick | **系统：建造更新** | recommended | System→系统 |
| `SystemCityPlaceFinder` (60) | System City Place Finder | **系统：城市选址** | recommended | System→系统；City→城市 |
| `SystemWorldBehaviours` (61) | System World Behaviours | **系统：世界行为** | recommended | System→系统 |
| `SystemProduceNewCitizens` (62) | System Produce New Citizens | **系统：产生新市民** | recommended | System→系统；Citizen→市民 |
| `SystemCheckUnitAction` (63) | System Check Unit Action | **系统：检查单位行为** | recommended | System→系统；Unit→单位 |
| `SystemUpdateUnits` (64) | System Update Units | **系统：更新单位** | recommended | System→系统；Unit→单位 |
| `SystemUpdateBuildings` (65) | System Update Buildings | **系统：更新建筑** | recommended | System→系统；Building→建筑 |
| `SystemRedrawMap` (66) | System Redraw Map | **系统：重绘地图** | recommended | System→系统 |
| `SystemUpdateCities` (67) | System Update Cities | **系统：更新城市** | recommended | System→系统；Cities→城市 |
| `SystemCityTasks` (68) | System City Tasks | **系统：城市任务** | recommended | System→系统；City→城市；Task→任务 |
| `AddJobManagerSkips` (69) | Add Job Manager Skips | **添加职业管理跳过** | recommended | Job→职业 |
| `ProKing` (70) | Pro King | **国王职业** | recommended | King→国王 |
| `ProLeader` (71) | Pro Leader | **领主职业** | recommended | Leader→领主 |
| `ProUnit` (72) | Pro Unit | **单位职业** | recommended | Unit→单位 |
| `ProWarrior` (73) | Pro Warrior | **战士职业** | recommended | Warrior→战士 |
| `SystemUpdateDirtyChunks` (74) | System Update Dirty Chunks | **系统：更新变动区块** | recommended | System→系统；Chunk→区块 |
| `DisplayUnitTiles` (75) | Display Unit Tiles | **显示单位地块** | recommended | Unit→单位 |
| `UseGlobalPathLock` (76) | Use Global Path Lock | **使用全局路径锁** | recommended | Path→路径 |
| `ConstructionTiles` (77) | Construction Tiles | **建造地块** | recommended | — |
| `SystemMusic` (78) | System Music | **系统：音乐** | recommended | System→系统 |
| `RenderBigItems` (79) | Render Big Items | **渲染大型物品** | recommended | Render→渲染；Items→物品 |
| `RenderFavoriteFoods` (80) | Render Favorite Foods | **渲染收藏食物** | recommended | Render→渲染；Favorite→收藏；Food→食物 |
| `RenderHoldingResources` (81) | Render Holding Resources | **渲染手持资源** | recommended | Render→渲染；Resources→资源 |
| `ShowMushInfection` (82) | Show Mush Infection | **显示蘑菇感染** | recommended | Show→显示 |
| `ShowPlagueInfection` (83) | Show Plague Infection | **显示瘟疫感染** | recommended | Show→显示 |
| `ShowZombieInfection` (84) | Show Zombie Infection | **显示丧尸病毒** | recommended | Show→显示；Zombie→丧尸 |
| `ShowCursed` (85) | Show Cursed | **显示诅咒** | recommended | Show→显示；Cursed→诅咒 |
| `ShowPopulationTotal` (86) | Show Population Total | **显示人口总数** | recommended | Show→显示；Population→人口 |
| `ShowDragonTargetting` (87) | Show Dragon Targetting | **显示龙的目标** | recommended | Show→显示；Dragon→龙 |
| `ShowGodFingerTargetting` (88) | Show God Finger Targetting | **显示神之指目标** | recommended | Show→显示；God Finger→神之指 |
| `ShowSwimToIslandLogic` (89) | Show Swim To Island Logic | **显示游向岛屿逻辑** | recommended | Show→显示；Island→岛屿 |
| `RenderMapRegionEdges` (90) | Render Map Region Edges | **渲染地图地区边缘** | recommended | Render→渲染；Region→地区 |
| `SystemUpdateUnitAnimation` (91) | System Update Unit Animation | **系统：更新单位动画** | recommended | System→系统；Unit→单位 |
| `RenderIslands` (92) | Render Islands | **渲染岛屿** | recommended | Render→渲染；Islands→岛屿 |
| `RenderConnectedIslands` (93) | Render Connected Islands | **渲染相连岛屿** | recommended | Render→渲染；Islands→岛屿 |
| `RenderIslandsTileCorners` (94) | Render Islands Tile Corners | **渲染岛屿地块角** | recommended | Render→渲染；Islands→岛屿 |
| `RenderIslandCenterRegions` (95) | Render Island Center Regions | **渲染岛屿中心地区** | recommended | Render→渲染；Island→岛屿；Region→地区 |
| `RenderRegionOutsideRegionCorners` (96) | Render Region Outside Region Corners | **渲染地区外围角** | recommended | Render→渲染；Region→地区 |
| `RenderIslandsInsideRegionCorners` (97) | Render Islands Inside Region Corners | **渲染地区内岛屿角** | recommended | Render→渲染；Islands→岛屿；Region→地区 |
| `ShowAmountNearArmy` (98) | Show Amount Near Army | **显示军队附近数量** | recommended | Show→显示；Army→军队 |
| `ShowWarriorsCityText` (99) | Show Warriors City Text | **显示城市战士文本** | recommended | Show→显示；Warrior→战士；City→城市 |
| `ShowFoodCityText` (100) | Show Food City Text | **显示城市食物文本** | recommended | Show→显示；Food→食物；City→城市 |
| `ShowCityWeaponsText` (101) | Show City Weapons Text | **显示城市武器文本** | recommended | Show→显示；City→城市 |
| `RenderCityDangerZones` (102) | Render City Danger Zones | **渲染城市危险区域** | recommended | Render→渲染；City→城市；Zone→区域 |
| `RenderCityCenterZones` (103) | Render City Center Zones | **渲染城市中心区域** | recommended | Render→渲染；City→城市；Zone→区域 |
| `RenderCityFarmPlaces` (104) | Render City Farm Places | **渲染城市农田位置** | recommended | Render→渲染；City→城市 |
| `PossibleCityReach` (105) | Possible City Reach | **城市可达范围** | recommended | City→城市 |
| `RenderVisibleZones` (106) | Render Visible Zones | **渲染可见区域** | recommended | Render→渲染；Zone→区域 |
| `ArrowsUnitsAttackTargets` (107) | Arrows Units Attack Targets | **单位攻击目标箭头** | recommended | Arrows→箭头；Unit→单位；Attack→攻击 |
| `ArrowUnitsBehActorTarget` (108) | Arrow Units Beh Actor Target | **单位行为目标箭头** | recommended | Arrow→箭头；Unit→单位；Actor→实体 |
| `ArrowsUnitsPaths` (109) | Arrows Units Paths | **单位路径箭头** | recommended | Arrows→箭头；Unit→单位；Path→路径 |
| `ArrowsUnitsNavigationTargets` (110) | Arrows Units Navigation Targets | **单位导航目标箭头** | recommended | Arrows→箭头；Unit→单位 |
| `ArrowsUnitsHeight` (111) | Arrows Units Height | **单位高度箭头** | recommended | Arrows→箭头；Unit→单位 |
| `ArrowsUnitsFavoritesOnly` (112) | Arrows Units Favorites Only | **仅收藏单位箭头** | recommended | Arrows→箭头；Unit→单位；Favorite→收藏 |
| `ArrowsUnitsNextStepPosition` (113) | Arrows Units Next Step Position | **单位下一步位置箭头** | recommended | Arrows→箭头；Unit→单位 |
| `ArrowsUnitsNextStepTile` (114) | Arrows Units Next Step Tile | **单位下一步地块箭头** | recommended | Arrows→箭头；Unit→单位 |
| `ArrowsUnitsCurrentPosition` (115) | Arrows Units Current Position | **单位当前位置箭头** | recommended | Arrows→箭头；Unit→单位 |
| `ArrowsOnlyForCursorCities` (116) | Arrows Only For Cursor Cities | **仅光标城市箭头** | recommended | Arrows→箭头；Cursor→光标；Cities→城市 |
| `CursorUnitAttackRange` (117) | Cursor Unit Attack Range | **光标单位攻击范围** | recommended | Cursor→光标；Unit→单位；Attack→攻击 |
| `CursorUnitSize` (118) | Cursor Unit Size | **光标单位体形** | recommended | Cursor→光标；Unit→单位 |
| `CursorUnitAttackChunks` (119) | Cursor Unit Attack Chunks | **光标单位攻击区块** | recommended | Cursor→光标；Unit→单位；Attack→攻击；Chunk→区块 |
| `CursorCityZoneRange` (120) | Cursor City Zone Range | **光标城市区域范围** | recommended | Cursor→光标；City→城市；Zone→区域 |
| `CursorEnemyFinderChunks` (121) | Cursor Enemy Finder Chunks | **光标寻敌区块** | recommended | Cursor→光标；Chunk→区块 |
| `KingdomDrawAttackTarget` (122) | Kingdom Draw Attack Target | **王国绘制攻击目标** | recommended | Kingdom→王国；Draw→绘制；Attack→攻击 |
| `CivDrawSettleTarget` (123) | Civ Draw Settle Target | **文明绘制定居目标** | recommended | Civ→文明；Draw→绘制 |
| `CivDrawCityClaimZone` (124) | Civ Draw City Claim Zone | **文明绘制城市宣称区** | recommended | Civ→文明；Draw→绘制；City→城市；Zone→区域 |
| `KingdomHeads` (125) | Kingdom Heads | **王国首脑** | recommended | Kingdom→王国 |
| `ActorGizmosBoatTaxiRequestTargets` (126) | Actor Gizmos Boat Taxi Request Targets | **实体：船只接送请求目标** | recommended | Actor→实体；Boat→船 |
| `ActorGizmosBoatTaxiTarget` (127) | Actor Gizmos Boat Taxi Target | **实体：船只接送目标** | recommended | Actor→实体；Boat→船 |
| `SystemCheckGoodForBoat` (128) | System Check Good For Boat | **系统：检查适航性** | recommended | System→系统；Boat→船 |
| `MakeUnitsFollowCursor` (129) | Make Units Follow Cursor | **让单位跟随光标** | recommended | Unit→单位；Cursor→光标 |
| `SystemSplitAstar` (130) | System Split Astar | **系统：拆分A*寻路** | recommended | System→系统 |
| `ParallelJobsUpdater` (131) | Parallel Jobs Updater | **并行作业更新器** | recommended | Job→职业 |
| `ParallelChunks` (132) | Parallel Chunks | **并行区块** | recommended | Chunk→区块 |
| `ChunkBatches` (133) | Chunk Batches | **区块批次** | recommended | Chunk→区块；Batch→批次 |
| `UseCacheForRegionPath` (134) | Use Cache For Region Path | **地区路径使用缓存** | recommended | Region→地区；Path→路径 |
| `FastCultures` (135) | Fast Cultures | **快速文化** | recommended | Fast→快速；Culture→文化 |
| `CityFastZonesGrowth` (136) | City Fast Zones Growth | **城市区域快速成长** | recommended | City→城市；Fast→快速；Zone→区域 |
| `FmodZones` (137) | Fmod Zones | **FMOD区域** | recommended | Zone→区域 |
| `CityInfiniteResources` (138) | City Infinite Resources | **城市无限资源** | recommended | City→城市；Resources→资源 |
| `CityFastConstruction` (139) | City Fast Construction | **城市快速建造** | recommended | City→城市；Fast→快速 |
| `CityFastUpgrades` (140) | City Fast Upgrades | **城市快速升级** | recommended | City→城市；Fast→快速 |
| `CityFastPopGrowth` (141) | City Fast Pop Growth | **城市人口快速增长** | recommended | City→城市；Fast→快速 |
| `CityUnlimitedHouses` (142) | City Unlimited Houses | **城市无限房屋** | recommended | City→城市；House→房屋 |
| `CityUnlimitedZoneRange` (143) | City Unlimited Zone Range | **城市无限区域范围** | recommended | City→城市；Zone→区域 |
| `UnitsAlwaysFast` (144) | Units Always Fast | **单位始终高速** | recommended | Unit→单位；Fast→快速 |
| `OverlaySoundsAttached` (145) | Overlay Sounds Attached | **叠加显示附着音效** | recommended | Overlay→叠加显示；Sounds→声音 |
| `OverlaySounds` (146) | Overlay Sounds | **叠加显示音效** | recommended | Overlay→叠加显示；Sounds→声音 |
| `OverlaySoundsActive` (147) | Overlay Sounds Active | **叠加显示活动音效** | recommended | Overlay→叠加显示；Sounds→声音 |
| `OverlayActorCivs` (148) | Overlay Actor Civs | **叠加显示文明实体** | recommended | Overlay→叠加显示；Actor→实体；Civ→文明 |
| `OverlayBoatTransport` (149) | Overlay Boat Transport | **叠加显示船只运输** | recommended | Overlay→叠加显示；Boat→船 |
| `OverlayActorMobs` (150) | Overlay Actor Mobs | **叠加显示生物实体** | recommended | Overlay→叠加显示；Actor→实体；Mob→生物 |
| `OverlayCursorActor` (151) | Overlay Cursor Actor | **叠加显示光标实体** | recommended | Overlay→叠加显示；Cursor→光标；Actor→实体 |
| `OverlayActorFavoritesOnly` (152) | Overlay Actor Favorites Only | **仅叠加显示收藏实体** | recommended | Overlay→叠加显示；Actor→实体；Favorite→收藏 |
| `OverlayActorGroupLeaderOnly` (153) | Overlay Actor Group Leader Only | **仅叠加显示群体领袖** | recommended | Overlay→叠加显示；Actor→实体；Leader→领袖 |
| `OverlayArmies` (154) | Overlay Armies | **叠加显示军队** | recommended | Overlay→叠加显示；Army→军队 |
| `OverlayCivBuildings` (155) | Overlay Civ Buildings | **叠加显示文明建筑** | recommended | Overlay→叠加显示；Civ→文明；Building→建筑 |
| `OverlayTrees` (156) | Overlay Trees | **叠加显示树木** | recommended | Overlay→叠加显示；Trees→树木 |
| `OverlayPlants` (157) | Overlay Plants | **叠加显示植物** | recommended | Overlay→叠加显示；Plants→植物 |
| `OverlayOtherBuildings` (158) | Overlay Other Buildings | **叠加显示其他建筑** | recommended | Overlay→叠加显示；Building→建筑 |
| `OverlayCity` (159) | Overlay City | **叠加显示城市** | recommended | Overlay→叠加显示；City→城市 |
| `OverlayCityTasks` (160) | Overlay City Tasks | **叠加显示城市任务** | recommended | Overlay→叠加显示；City→城市；Task→任务 |
| `OverlayKingdom` (161) | Overlay Kingdom | **叠加显示王国** | recommended | Overlay→叠加显示；Kingdom→王国 |
| `BoatPassengerLines` (162) | Boat Passenger Lines | **船只乘客线路** | recommended | Boat→船 |
| `BuildingResidents` (163) | Building Residents | **建筑居民** | recommended | Building→建筑；Residents→居民 |
| `Lovers` (164) | Lovers | **爱人** | recommended | — |
| `ShowMoneyIcons` (165) | Show Money Icons | **显示金钱图标** | recommended | Show→显示；Money→金钱；Icons→图标 |
| `ShowKingdomIcons` (166) | Show Kingdom Icons | **显示王国图标** | recommended | Show→显示；Kingdom→王国；Icons→图标 |
| `DeadUnits` (167) | Dead Units | **死亡单位** | recommended | Unit→单位 |
| `DrawBadLinksDiag` (168) | Draw Bad Links Diag | **绘制错误链接诊断** | recommended | Draw→绘制 |
| `UseCameraAspect` (169) | Use Camera Aspect | **使用相机宽高比** | recommended | — |
| `ScaleEffectEnabled` (170) | Scale Effect Enabled | **缩放效果已启用** | recommended | Enabled→已启用 |
| `LavaGlow` (171) | Lava Glow | **熔岩发光** | recommended | Lava→熔岩 |
| `TesterLibs` (172) | Tester Libs | **测试器库** | recommended | — |
| `ShowLayoutGroupGrid` (173) | Show Layout Group Grid | **显示布局网格** | recommended | Show→显示 |
| `ShowHiddenStats` (174) | Show Hidden Stats | **显示隐藏属性** | recommended | Show→显示 |
| `OverrideUnitShooting` (175) | Override Unit Shooting | **接管单位射击** | recommended | Unit→单位 |
| `OverrideUnitWalking` (176) | Override Unit Walking | **接管单位行走** | recommended | Unit→单位 |
| `IgnoreDamage` (177) | Ignore Damage | **无视伤害** | recommended | Damage→伤害 |
| `DebugTooltipUI` (178) | Debug Tooltip UI | **调试控件工具提示** | recommended | Debug→调试 |
| `DebugTooltipActorAI` (179) | Debug Tooltip Actor AI | **调试实体AI工具提示** | recommended | Debug→调试；Actor→实体；AI→AI |
| `DebugCityReproduction` (180) | Debug City Reproduction | **调试城市繁殖** | recommended | Debug→调试；City→城市 |
| `DebugPowerBarTooltipTaxonomy` (181) | Debug Power Bar Tooltip Taxonomy | **调试权能栏分类提示** | recommended | Debug→调试 |
| `DebugPowerBarTooltipStartingCivMetas` (182) | Debug Power Bar Tooltip Starting Civ Metas | **调试权能栏初始文明元数据** | recommended | Debug→调试；Civ→文明 |
| `DebugPowerBarTooltipSpeciesTraits` (183) | Debug Power Bar Tooltip Species Traits | **调试权能栏物种特质提示** | recommended | Debug→调试；Trait→特质 |
| `DebugTownPlans` (184) | Debug Town Plans | **调试城镇计划** | recommended | Debug→调试 |
| `InspectObjectsOnClick` (185) | Inspect Objects On Click | **点击检查对象** | recommended | — |
| `BenchAiEnabled` (186) | Bench Ai Enabled | **AI基准测试已启用** | recommended | AI→AI；Enabled→已启用 |
| `ArtForceSkinLeader` (187) | Art Force Skin Leader | **强制领袖皮肤** | recommended | Leader→领袖 |
| `ArtForceSkinKing` (188) | Art Force Skin King | **强制国王皮肤** | recommended | King→国王 |
| `ArtForceSkinWarrior` (189) | Art Force Skin Warrior | **强制战士皮肤** | recommended | Warrior→战士 |
| `ArtForceSkinBaby` (190) | Art Force Skin Baby | **强制婴儿皮肤** | recommended | — |
| `DebugFocusUnitTasks` (191) | Debug Focus Unit Tasks | **调试：聚焦单位任务** | recommended | Debug→调试；Unit→单位；Task→任务 |
| `DebugUnitHotkeys` (192) | Debug Unit Hotkeys | **调试：单位热键** | recommended | Debug→调试；Unit→单位；Hotkey→热键 |
| `DebugWindowHotkeys` (193) | Debug Window Hotkeys | **调试：窗口热键** | recommended | Debug→调试；Hotkey→热键 |
| `DebugMonolith` (194) | Debug Monolith | **调试黑色方碑** | recommended | Debug→调试；Monolith→黑色方碑 |
| `DebugButton` (195) | Debug Button | **调试按钮** | recommended | Debug→调试 |
| `ControlledUnitsAttackRaycast` (196) | Controlled Units Attack Raycast | **受控单位攻击射线** | recommended | Unit→单位；Attack→攻击 |
| `GenerateNewMapOnMapLoadingError` (197) | Generate New Map On Map Loading Error | **地图加载出错时生成新地图** | recommended | — |
| `DebugIdleSounds` (198) | Debug Idle Sounds | **调试闲置音效** | recommended | Debug→调试；Sounds→声音 |
