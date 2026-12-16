# WorldBox Debug Tools 文本清单

- 生成时间（UTC）：2026-12-16T18:16:38.052977+00:00
- 来源：`resources.assets`（116472640 bytes，SHA-256 `ae23bc338c820745a332458aae8006e2d120ef96f2710197adf8eb8d8b3e6ce4`，Unity 2022.3.60f1）
- 枚举来源：`analysis/il_DebugOption.txt`（199 项）
- 面板根对象：`debug`（GameObject path_id **52939**，Transform path_id **146201**），组件 `UiDebugWindow` path_id **180408**、`ScrollWindow` 等 2 个组件。
- 根对象子树：**1338** 个 GameObject、**327** 个 `UnityEngine.UI.Text` 组件、**145** 个 `UiDebugButton` 组件。
- 面板标题：`Debug Tools`（gameobject `Title` path_id 52950，Text path_id **216448**，位于 `debug/Background/Title`）。
- 标记约定：`Text path_id` 是 `UnityEngine.UI.Text` MonoBehaviour 的 path_id；`GO path_id` 是 GameObject 的 path_id；`UDB path_id` 是 `UiDebugButton` 组件的 path_id。

## 1. 15 个主分区总览

主分区 = Main 页签 `tab_elements` 中带 `1/15`…`15/15` 计数器的 15 个 `content_*` 区块（Main 还包含 TopPart 与 content_catch，见后文）。

| # | 区块 key | 标题 / 名称 | 按钮数 | 所属页签 | 标题 Text path_id | 计数器 |
|---|---|---|---:|---|---:|---|
| 1 | `content_general` | General | 11 | Main | 190746 | 1/15 |
| 2 | `content_overlay_debug_text` | Overlay Debug Text | 16 | Main | 264037 | 2/15 |
| 3 | `content_overlay_arrows` | Arrows | 15 | Main, Arrows | 289371 | 3/15 |
| 4 | `content_cheats` | Civ Cheats for debug/testing | 9 | Main, Cheats | 184692 | 4/15 |
| 5 | `content_cursor` | Cursor Highlight | 16 | Main | 266314 | 5/15 |
| 6 | `content_paths` | Paths | 3 | Main, Map | 181045 | 6/15 |
| 7 | `content_display` | Display Map Overlay | 10 | Main, Map | 277882 | 7/15 |
| 8 | `content_dirty` | Dirty | 1 | Main, Map | 271038 | 8/15 |
| 9 | `content_random` | other stuff | 10 | Main | 221293 | 9/15 |
| 10 | `content_greg` | Greg | 1 | Main, System | 272801 | 10/15 |
| 11 | `content_unit_professions` | Highlight Unit Professions | 4 | Main | 184411 | 11/15 |
| 12 | `content_unit_jobs` | Draw Unit Citizen Jobs | 14 | Main | 211475 | 12/15 |
| 13 | `content_highlight_other` | Highlight Other Stuff | 3 | Main, Cursor | 220935 | 13/15 |
| 14 | `content_mobile` | Mobile - it won't remove your purchase | 1 | Main, System | 215397 | 14/15 |
| 15 | `content_system` | System - AKA SUStem | 27 | Main, System | 284853 | 15/15 |

按钮数合计：**141**（15 个主分区）。全部 145 个 `UiDebugButton` 中另有 **4** 个位于额外区块 `content_art`。

> 注意：按钮的 prefab 静态文本是 `Fast Spawn` 这类带空格的英文，但 `UiDebugButton.Start()` 会用 `transform.gameObject.name`（即 `FastSpawn` 这类枚举名、不带空格）覆盖显示文本。因此运行时英文实际显示为枚举名，汉化按钮也应以 GameObject 名称为 key 在代码层替换，不能改 GameObject 名称（`Awake` 会 `Enum.Parse`）。

## 2. 15 个主分区明细

### 1. General

- 区块：`content_general`（GO path_id **43960**，path `debug/Background/Scroll View/Viewport/Content/content_general`）；所属页签：Main；按钮数 **11**。
- 标题+描述 Text：path_id **190746**，GO `TEXT_TITLE` path_id **67131**，path `debug/Background/Scroll View/Viewport/Content/content_general/TitleBG/TEXT_TITLE`。
- 标题原文：`General\nfor general things`
- 名称：`General`；描述：`for general things`
- 计数器 Text：path_id **233211**，`1/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `FastSpawn` | 27 | Fast Spawn | 230894 | 199626 | 60074 |
| 2 | `Graphy` | 20 | Graphy | 230875 | 199608 | 60063 |
| 3 | `SonicSpeed` | 29 | Sonic Speed | 230917 | 199646 | 60043 |
| 4 | `ShowAmountNearArmy` | 98 | Show Amount Near Army | 233717 | 196725 | 62012 |
| 5 | `ShowWarriorsCityText` | 99 | Show Warriors City Text | 248299 | 266140 | 67611 |
| 6 | `ShowCityWeaponsText` | 101 | Show City Weapons Text | 216174 | 185313 | 52891 |
| 7 | `ShowFoodCityText` | 100 | Show Food City Text | 204950 | 222157 | 48817 |
| 8 | `RenderBigItems` | 79 | Render Big Items | 248713 | 265725 | 67469 |
| 9 | `RenderFavoriteFoods` | 80 | Render Favorite Foods | 194687 | 232235 | 44002 |
| 10 | `RenderHoldingResources` | 81 | Render Holding Resources | 192807 | 210537 | 43505 |
| 11 | `BenchAiEnabled` | 186 | Bench Ai Enabled | 182709 | 220605 | 38880 |

Grid 内非按钮子对象（顺序与预置分隔条）：`GameObject`(无MonoBehaviour, GO 77447)、`GameObject (1)`(无MonoBehaviour, GO 54276)、`GameObject (2)`(无MonoBehaviour, GO 56287)

### 2. Overlay Debug Text

- 区块：`content_overlay_debug_text`（GO path_id **83991**，path `debug/Background/Scroll View/Viewport/Content/content_overlay_debug_text`）；所属页签：Main；按钮数 **16**。
- 标题+描述 Text：path_id **264037**，GO `TEXT_TITLE` path_id **52779**，path `debug/Background/Scroll View/Viewport/Content/content_overlay_debug_text/TitleBG/TEXT_TITLE`。
- 标题原文：`Overlay Debug Text\nUseful info for finding what's wrong with AI`
- 名称：`Overlay Debug Text`；描述：`Useful info for finding what's wrong with AI`
- 计数器 Text：path_id **255312**，`2/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `OverlayCity` | 159 | Overlay City | 253569 | 284789 | 69787 |
| 2 | `OverlayKingdom` | 161 | Overlay Kingdom | 284855 | 253540 | 83130 |
| 3 | `OverlayActorCivs` | 148 | Overlay Actor Civs | 271906 | 240877 | 78223 |
| 4 | `OverlayActorMobs` | 150 | Overlay Actor Mobs | 224123 | 206384 | 56964 |
| 5 | `OverlayActorGroupLeaderOnly` | 153 | Overlay Actor Group Leader Only | 215683 | 184136 | 53379 |
| 6 | `OverlayCursorActor` | 151 | Overlay Cursor Actor | 244026 | 268762 | 66466 |
| 7 | `OverlaySoundsActive` | 147 | Overlay Sounds Active | 203015 | 227382 | 48020 |
| 8 | `OverlaySoundsAttached` | 145 | Overlay Sounds Attached | 257201 | 281238 | 71383 |
| 9 | `OverlaySounds` | 146 | Overlay Sounds | 222191 | 204974 | 56167 |
| 10 | `OverlayBoatTransport` | 149 | Overlay Boat Transport | 251352 | 288671 | 69292 |
| 11 | `OverlayArmies` | 154 | Overlay Armies | 197452 | 234751 | 44369 |
| 12 | `OverlayActorFavoritesOnly` | 152 | Overlay Actor Favorites Only | 186202 | 217037 | 40425 |
| 13 | `OverlayCivBuildings` | 155 | Overlay Civ Buildings | 253678 | 284635 | 69842 |
| 14 | `OverlayTrees` | 156 | Overlay Trees | 189874 | 213370 | 41828 |
| 15 | `OverlayPlants` | 157 | Overlay Plants | 214663 | 190244 | 52167 |
| 16 | `OverlayOtherBuildings` | 158 | Overlay Other Buildings | 191960 | 209559 | 42312 |

Grid 内非按钮子对象（顺序与预置分隔条）：`SEPARATOR`(无MonoBehaviour, GO 51582)、`SEPARATOR`(无MonoBehaviour, GO 44431)

### 3. Arrows

- 区块：`content_overlay_arrows`（GO path_id **75610**，path `debug/Background/Scroll View/Viewport/Content/content_overlay_arrows`）；所属页签：Main, Arrows；按钮数 **15**。
- 标题+描述 Text：path_id **289371**，GO `TEXT_TITLE` path_id **59378**，path `debug/Background/Scroll View/Viewport/Content/content_overlay_arrows/TitleBG/TEXT_TITLE`。
- 标题原文：`Arrows\nShows what civs and units are up to\nSome options can be laggy if many units are visible`
- 名称：`Arrows`；描述：`Shows what civs and units are up to\nSome options can be laggy if many units are visible`
- 计数器 Text：path_id **243478**，`3/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `KingdomDrawAttackTarget` | 122 | Kingdom Draw Attack Target | 239545 | 269840 | 64076 |
| 2 | `CivDrawSettleTarget` | 123 | Civ Draw Settle Target | 183039 | 220295 | 38685 |
| 3 | `ArrowsOnlyForCursorCities` | 116 | Arrows Only For Cursor Cities | 277517 | 260817 | 80256 |
| 4 | `ArrowsUnitsAttackTargets` | 107 | Arrows Units Attack Targets | 197822 | 229205 | 45762 |
| 5 | `ArrowUnitsBehActorTarget` | 108 | Arrow Units Beh Actor Target | 285608 | 254537 | 84306 |
| 6 | `ArrowsUnitsNavigationTargets` | 110 | Arrows Units Navigation Targets | 247775 | 264835 | 67817 |
| 7 | `ArrowsUnitsPaths` | 109 | Arrows Units Paths | 233441 | 195185 | 60575 |
| 8 | `ArrowsUnitsFavoritesOnly` | 112 | Arrows Units Favorites Only | 200216 | 230250 | 46441 |
| 9 | `ArrowsUnitsNextStepPosition` | 113 | Arrows Units Next Step Position | 254379 | 285707 | 70880 |
| 10 | `ArrowsUnitsNextStepTile` | 114 | Arrows Units Next Step Tile | 248451 | 265932 | 67719 |
| 11 | `ArrowsUnitsCurrentPosition` | 115 | Arrows Units Current Position | 248928 | 265386 | 67521 |
| 12 | `BoatPassengerLines` | 162 | Boat Passenger Lines | 187942 | 212077 | 40832 |
| 13 | `BuildingResidents` | 163 | Building Residents | 280430 | 256425 | 82229 |
| 14 | `Lovers` | 164 | Lovers | 183539 | 221409 | 38540 |
| 15 | `CivDrawCityClaimZone` | 124 | Civ Draw City Claim Zone | 276631 | 259965 | 80677 |

Grid 内非按钮子对象（顺序与预置分隔条）：`GameObject (1)`(无MonoBehaviour, GO 84875)、`GameObject (2)`(无MonoBehaviour, GO 67864)、`GameObject (3)`(无MonoBehaviour, GO 66078)

### 4. Civ Cheats for debug/testing

- 区块：`content_cheats`（GO path_id **49519**，path `debug/Background/Scroll View/Viewport/Content/content_cheats`）；所属页签：Main, Cheats；按钮数 **9**。
- 标题+描述 Text：path_id **184692**，GO `TEXT_TITLE` path_id **62819**，path `debug/Background/Scroll View/Viewport/Content/content_cheats/TitleBG/TEXT_TITLE`。
- 标题原文：`Civ Cheats for debug/testing\ngame mechanics/balance breaking stuff. Some City+ stuff will\n seriously break civ logic for unexpected weird behaviour`
- 名称：`Civ Cheats for debug/testing`；描述：`game mechanics/balance breaking stuff. Some City+ stuff will\n seriously break civ logic for unexpected weird behaviour`
- 计数器 Text：path_id **224080**，`4/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `FastCultures` | 135 | Fast Cultures | 256052 | 253404 | 71977 |
| 2 | `CityInfiniteResources` | 138 | City Infinite Resources | 185860 | 183649 | 71232 |
| 3 | `CityFastConstruction` | 139 | City Fast Construction | 257658 | 283069 | 54352 |
| 4 | `CityFastPopGrowth` | 141 | City Fast Pop Growth | 230208 | 197130 | 85183 |
| 5 | `CityFastZonesGrowth` | 136 | City Fast Zones Growth | 271254 | 249984 | 74689 |
| 6 | `CityFastUpgrades` | 140 | City Fast Upgrades | 238107 | 270842 | 85610 |
| 7 | `CityUnlimitedHouses` | 142 | City Unlimited Houses | 241693 | 197398 | 79090 |
| 8 | `CityUnlimitedZoneRange` | 143 | City Unlimited Zone Range | 227383 | 203955 | 64117 |
| 9 | `UnitsAlwaysFast` | 144 | Units Always Fast | 237245 | 215055 | 45648 |

### 5. Cursor Highlight

- 区块：`content_cursor`（GO path_id **85671**，path `debug/Background/Scroll View/Viewport/Content/content_cursor`）；所属页签：Main；按钮数 **16**。
- 标题+描述 Text：path_id **266314**，GO `TEXT_TITLE` path_id **50842**，path `debug/Background/Scroll View/Viewport/Content/content_cursor/TitleBG/TEXT_TITLE`。
- 标题原文：`Cursor Highlight\nHighlight zones/regions/chunks`
- 名称：`Cursor Highlight`；描述：`Highlight zones/regions/chunks`
- 计数器 Text：path_id **251082**，`5/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `CursorChunk` | 5 | Cursor Chunk | 230890 | 199622 | 60078 |
| 2 | `ChunkEdges` | 15 | Chunk Edges | 230918 | 199638 | 60042 |
| 3 | `Region` | 6 | Region | 230920 | 199639 | 60040 |
| 4 | `RegionNeighbours` | 8 | Region Neighbours | 230886 | 199602 | 60052 |
| 5 | `Connections` | 3 | Connections | 230902 | 199621 | 60066 |
| 6 | `PossibleCityReach` | 105 | Possible City Reach | 189850 | 213352 | 41820 |
| 7 | `ConnectedZones` | 7 | Connected Zones | 230445 | 200051 | 60356 |
| 8 | `RenderIslands` | 92 | Render Islands | 210222 | 192957 | 51375 |
| 9 | `RenderConnectedIslands` | 93 | Render Connected Islands | 286383 | 255495 | 83828 |
| 10 | `RenderIslandsTileCorners` | 94 | Render Islands Tile Corners | 220627 | 182750 | 55403 |
| 11 | `RenderRegionOutsideRegionCorners` | 96 | Render Region Outside Region Corners | 198385 | 228563 | 45585 |
| 12 | `RenderIslandsInsideRegionCorners` | 97 | Render Islands Inside Region Corners | 262124 | 279794 | 73482 |
| 13 | `RenderMapRegionEdges` | 90 | Render Map Region Edges | 204896 | 222255 | 48751 |
| 14 | `RenderIslandCenterRegions` | 95 | Render Island Center Regions | 182343 | 219289 | 37578 |
| 15 | `CursorCityZoneRange` | 120 | Cursor City Zone Range | 270927 | 240087 | 77126 |
| 16 | `CursorEnemyFinderChunks` | 121 | Cursor Enemy Finder Chunks | 240094 | 270905 | 63935 |

Grid 内非按钮子对象（顺序与预置分隔条）：`SEPARATOR`(无MonoBehaviour, GO 54685)、`SEPARATOR (1)`(无MonoBehaviour, GO 44629)、`SEPARATOR (2)`(无MonoBehaviour, GO 63112)

### 6. Paths

- 区块：`content_paths`（GO path_id **47932**，path `debug/Background/Scroll View/Viewport/Content/content_paths`）；所属页签：Main, Map；按钮数 **3**。
- 标题+描述 Text：path_id **181045**，GO `TEXT_TITLE` path_id **64632**，path `debug/Background/Scroll View/Viewport/Content/content_paths/TitleBG/TEXT_TITLE`。
- 标题原文：`Paths\nVisualize pathfinding. Very laggy`
- 名称：`Paths`；描述：`Visualize pathfinding. Very laggy`
- 计数器 Text：path_id **226823**，`6/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `PathRegions` | 17 | Path Regions | 230896 | 199628 | 60072 |
| 2 | `ActivePaths` | 18 | Active Paths | 230877 | 199610 | 60061 |
| 3 | `LastPath` | 4 | Last Path | 230903 | 199635 | 60038 |

### 7. Display Map Overlay

- 区块：`content_display`（GO path_id **77983**，path `debug/Background/Scroll View/Viewport/Content/content_display`）；所属页签：Main, Map；按钮数 **10**。
- 标题+描述 Text：path_id **277882**，GO `TEXT_TITLE` path_id **58479**，path `debug/Background/Scroll View/Viewport/Content/content_display/TitleBG/TEXT_TITLE`。
- 标题原文：`Display Map Overlay\nLaggy`
- 名称：`Display Map Overlay`；描述：`Laggy`
- 计数器 Text：path_id **242075**，`7/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `Chunks` | 10 | Chunks | 230913 | 199642 | 60047 |
| 2 | `CityZones` | 9 | City Zones | 230891 | 199623 | 60077 |
| 3 | `Buildings` | 26 | Buildings | 230915 | 199644 | 60045 |
| 4 | `CityPlaces` | 13 | City Places | 230900 | 199619 | 60068 |
| 5 | `CitySettleCalc` | 14 | City Settle Calc | 278862 | 261265 | 81289 |
| 6 | `DisplayUnitTiles` | 75 | Display Unit Tiles | 230910 | 199633 | 60031 |
| 7 | `RenderCityDangerZones` | 102 | Render City Danger Zones | 248812 | 265622 | 67498 |
| 8 | `RenderCityCenterZones` | 103 | Render City Center Zones | 278650 | 261525 | 81547 |
| 9 | `RenderCityFarmPlaces` | 104 | Render City Farm Places | 218918 | 180887 | 54711 |
| 10 | `RenderVisibleZones` | 106 | Render Visible Zones | 232622 | 194323 | 60947 |

### 8. Dirty

- 区块：`content_dirty`（GO path_id **81096**，path `debug/Background/Scroll View/Viewport/Content/content_dirty`）；所属页签：Main, Map；按钮数 **1**。
- 标题+描述 Text：path_id **271038**，GO `TEXT_TITLE` path_id **55367**，path `debug/Background/Scroll View/Viewport/Content/content_dirty/TitleBG/TEXT_TITLE`。
- 标题原文：`Dirty\nvisualize what just updated`
- 名称：`Dirty`；描述：`visualize what just updated`
- 计数器 Text：path_id **262802**，`8/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `ChunksDirty` | 11 | Chunks Dirty | 230881 | 199614 | 60057 |

### 9. other stuff

- 区块：`content_random`（GO path_id **57428**，path `debug/Background/Scroll View/Viewport/Content/content_random`）；所属页签：Main；按钮数 **10**。
- 标题+描述 Text：path_id **221293**，GO `TEXT_TITLE` path_id **77511**，path `debug/Background/Scroll View/Viewport/Content/content_random/TitleBG/TEXT_TITLE`。
- 标题原文：`other stuff\nand things`
- 名称：`other stuff`；描述：`and things`
- 计数器 Text：path_id **202749**，`9/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `ShowMushInfection` | 82 | Show Mush Infection | 181400 | 218422 | 38073 |
| 2 | `ShowPlagueInfection` | 83 | Show Plague Infection | 247178 | 263891 | 66685 |
| 3 | `ShowCursed` | 85 | Show Cursed | 229920 | 198727 | 58863 |
| 4 | `ShowZombieInfection` | 84 | Show Zombie Infection | 221150 | 183796 | 55326 |
| 5 | `ShowPopulationTotal` | 86 | Show Population Total | 249499 | 287214 | 68844 |
| 6 | `DeadUnits` | 167 | Dead Units | 259801 | 276704 | 72911 |
| 7 | `CursorUnitAttackRange` | 117 | Cursor Unit Attack Range | 187560 | 212470 | 41044 |
| 8 | `CursorUnitAttackChunks` | 119 | Cursor Unit Attack Chunks | 262680 | 279261 | 73373 |
| 9 | `ShowDragonTargetting` | 87 | Show Dragon Targetting | 191132 | 208612 | 42799 |
| 10 | `ShowSwimToIslandLogic` | 89 | Show Swim To Island Logic | 206535 | 223927 | 49525 |

### 10. Greg

- 区块：`content_greg`（GO path_id **80231**，path `debug/Background/Scroll View/Viewport/Content/content_greg`）；所属页签：Main, System；按钮数 **1**。
- 标题+描述 Text：path_id **272801**，GO `TEXT_TITLE` path_id **54689**，path `debug/Background/Scroll View/Viewport/Content/content_greg/TitleBG/TEXT_TITLE`。
- 标题原文：`Greg\nDon't press this ever. Greg`
- 名称：`Greg`；描述：`Don't press this ever. Greg`
- 计数器 Text：path_id **260959**，`10/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `Greg` | 19 | Greg | 274939 | 237757 | 79918 |

### 11. Highlight Unit Professions

- 区块：`content_unit_professions`（GO path_id **49383**，path `debug/Background/Scroll View/Viewport/Content/content_unit_professions`）；所属页签：Main；按钮数 **4**。
- 标题+描述 Text：path_id **184411**，GO `TEXT_TITLE` path_id **63160**，path `debug/Background/Scroll View/Viewport/Content/content_unit_professions/TitleBG/TEXT_TITLE`。
- 标题原文：`Highlight Unit Professions\nWITH PIXELS`
- 名称：`Highlight Unit Professions`；描述：`WITH PIXELS`
- 计数器 Text：path_id **223336**，`11/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `ProKing` | 70 | Pro King | 230887 | 199603 | 60051 |
| 2 | `ProLeader` | 71 | Pro Leader | 230914 | 199643 | 60046 |
| 3 | `ProUnit` | 72 | Pro Unit | 230921 | 199640 | 60039 |
| 4 | `ProWarrior` | 73 | Pro Warrior | 230912 | 199641 | 60048 |

### 12. Draw Unit Citizen Jobs

- 区块：`content_unit_jobs`（GO path_id **58994**，path `debug/Background/Scroll View/Viewport/Content/content_unit_jobs`）；所属页签：Main；按钮数 **14**。
- 标题+描述 Text：path_id **211475**，GO `TEXT_TITLE` path_id **75949**，path `debug/Background/Scroll View/Viewport/Content/content_unit_jobs/TitleBG/TEXT_TITLE`。
- 标题原文：`Draw Unit Citizen Jobs\nWITH ICONS`
- 名称：`Draw Unit Citizen Jobs`；描述：`WITH ICONS`
- 计数器 Text：path_id **199526**，`12/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `DrawCitizenJobIcons` | 39 | Draw Citizen Job Icons | 270233 | 239069 | 77485 |
| 2 | `DrawCitizenJobIconsAll` | 40 | Draw Citizen Job Icons All | 249907 | 286894 | 68666 |
| 3 | `CitizenJobFireman` | 41 | Citizen Job Fireman | 230885 | 199601 | 60053 |
| 4 | `CitizenJobBuilder` | 42 | Citizen Job Builder | 230906 | 199629 | 60035 |
| 5 | `CitizenJobGathererBushes` | 43 | Citizen Job Gatherer Bushes | 230876 | 199609 | 60062 |
| 6 | `CitizenJobGathererHerbs` | 44 | Citizen Job Gatherer Herbs | 230884 | 199600 | 60054 |
| 7 | `CitizenJobFarmer` | 46 | Citizen Job Farmer | 230907 | 199630 | 60034 |
| 8 | `CitizenJobHunter` | 47 | Citizen Job Hunter | 230909 | 199632 | 60032 |
| 9 | `CitizenJobWoodcutter` | 48 | Citizen Job Woodcutter | 230878 | 199611 | 60060 |
| 10 | `CitizenJobMiner` | 49 | Citizen Job Miner | 230897 | 199616 | 60071 |
| 11 | `CitizenJobMinerDeposit` | 50 | Citizen Job Miner Deposit | 230883 | 199599 | 60055 |
| 12 | `CitizenJobRoadBuilder` | 51 | Citizen Job Road Builder | 230882 | 199615 | 60056 |
| 13 | `CitizenJobCleaner` | 52 | Citizen Job Cleaner | 240062 | 270960 | 63952 |
| 14 | `CitizenJobAttacker` | 54 | Citizen Job Attacker | 250072 | 288282 | 68424 |

Grid 内非按钮子对象（顺序与预置分隔条）：`SEPARATOR`(无MonoBehaviour, GO 85602)、`SEPARATOR (1)`(无MonoBehaviour, GO 55196)

### 13. Highlight Other Stuff

- 区块：`content_highlight_other`（GO path_id **57218**，path `debug/Background/Scroll View/Viewport/Content/content_highlight_other`）；所属页签：Main, Cursor；按钮数 **3**。
- 标题+描述 Text：path_id **220935**，GO `TEXT_TITLE` path_id **77677**，path `debug/Background/Scroll View/Viewport/Content/content_highlight_other/TitleBG/TEXT_TITLE`。
- 标题原文：`Highlight Other Stuff\nand things`
- 名称：`Highlight Other Stuff`；描述：`and things`
- 计数器 Text：path_id **202328**，`13/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `UnitsInside` | 55 | Units Inside | 230892 | 199624 | 60076 |
| 2 | `TargetedBy` | 38 | Targeted By | 230905 | 199637 | 60036 |
| 3 | `UnitKingdoms` | 56 | Unit Kingdoms | 230898 | 199617 | 60070 |

### 14. Mobile - it won't remove your purchase

- 区块：`content_mobile`（GO path_id **57083**，path `debug/Background/Scroll View/Viewport/Content/content_mobile`）；所属页签：Main, System；按钮数 **1**。
- 标题+描述 Text：path_id **215397**，GO `TEXT_TITLE` path_id **79258**，path `debug/Background/Scroll View/Viewport/Content/content_mobile/TitleBG/TEXT_TITLE`。
- 标题原文：`Mobile - it won't remove your purchase\nRestart the game to get it back`
- 名称：`Mobile - it won't remove your purchase`；描述：`Restart the game to get it back`
- 计数器 Text：path_id **207122**，`14/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `DisablePremium` | 1 | Disable Premium | 254012 | 284322 | 69673 |

### 15. System - AKA SUStem

- 区块：`content_system`（GO path_id **75066**，path `debug/Background/Scroll View/Viewport/Content/content_system`）；所属页签：Main, System；按钮数 **27**。
- 标题+描述 Text：path_id **284853**，GO `TEXT_TITLE` path_id **61890**，path `debug/Background/Scroll View/Viewport/Content/content_system/TitleBG/TEXT_TITLE`。
- 标题原文：`System - AKA SUStem\ncould mess your game and crash it. We use it for finding bugs. \nBetter move along`
- 名称：`System - AKA SUStem`；描述：`could mess your game and crash it. We use it for finding bugs. \nBetter move along`
- 计数器 Text：path_id **248743**，`15/15`（组件 enabled=True）。

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `SystemUnitPathfinding` | 57 | System Unit Pathfinding | 230904 | 199636 | 60037 |
| 2 | `SystemZoneGrowth` | 58 | System Zone Growth | 230893 | 199625 | 60075 |
| 3 | `SystemBuildTick` | 59 | System Build Tick | 230874 | 199607 | 60064 |
| 4 | `SystemCityPlaceFinder` | 60 | System City Place Finder | 230901 | 199620 | 60067 |
| 5 | `SystemWorldBehaviours` | 61 | System World Behaviours | 230899 | 199618 | 60069 |
| 6 | `SystemProduceNewCitizens` | 62 | System Produce New Citizens | 230916 | 199645 | 60044 |
| 7 | `SystemCheckUnitAction` | 63 | System Check Unit Action | 230879 | 199612 | 60059 |
| 8 | `SystemRedrawMap` | 66 | System Redraw Map | 230895 | 199627 | 60073 |
| 9 | `SystemUpdateUnits` | 64 | System Update Units | 230888 | 199604 | 60050 |
| 10 | `SystemUpdateBuildings` | 65 | System Update Buildings | 230908 | 199631 | 60033 |
| 11 | `SystemUpdateCities` | 67 | System Update Cities | 230873 | 199606 | 60065 |
| 12 | `SystemCityTasks` | 68 | System City Tasks | 230911 | 199634 | 60029 |
| 13 | `SystemUpdateDirtyChunks` | 74 | System Update Dirty Chunks | 230889 | 199605 | 60049 |
| 14 | `UseGlobalPathLock` | 76 | Use Global Path Lock | 230880 | 199613 | 60058 |
| 15 | `SystemCheckGoodForBoat` | 128 | System Check Good For Boat | 199985 | 230474 | 46629 |
| 16 | `SystemSplitAstar` | 130 | System Split Astar | 222582 | 206165 | 55962 |
| 17 | `UseCacheForRegionPath` | 134 | Use Cache For Region Path | 240595 | 272191 | 64893 |
| 18 | `ParallelJobsUpdater` | 131 | Parallel Jobs Updater | 222087 | 205080 | 56095 |
| 19 | `ParallelChunks` | 132 | Parallel Chunks | 213567 | 189693 | 52773 |
| 20 | `ChunkBatches` | 133 | Chunk Batches | 216488 | 283112 | 45598 |
| 21 | `ScaleEffectEnabled` | 170 | Scale Effect Enabled | 238155 | 276265 | 63024 |
| 22 | `UseCameraAspect` | 169 | Use Camera Aspect | 190408 | 214444 | 41187 |
| 23 | `AddJobManagerSkips` | 69 | Add Job Manager Skips | 254209 | 285931 | 70857 |
| 24 | `MakeUnitsFollowCursor` | 129 | Make Units Follow Cursor | 278935 | 261225 | 81273 |
| 25 | `DrawBadLinksDiag` | 168 | Draw Bad Links Diag | 221098 | 183843 | 55253 |
| 26 | `DebugIdleSounds` | 198 | Debug Idle Sounds | 238715 | 275609 | 62954 |
| 27 | `PauseOnStart` | 31 | Pause On Start | 266088 | 248356 | 74875 |

其它非按钮文本：

- Text path_id **247951**，GO `Text` path_id 41056（`/Grid/DebugBatchSize/Text`），enabled=True，value=`128`

Grid 内非按钮子对象（顺序与预置分隔条）：`GameObject (6)`(无MonoBehaviour, GO 61070)、`DebugBatchSize`(UiDebugButtonBatchSize+Button+Image, GO 78109)、`GameObject (5)`(无MonoBehaviour, GO 66419)、`GameObject (4)`(无MonoBehaviour, GO 40496)

## 3. 额外页签区块（非 15 个主分区）

这些区块也在 `Content` 下，并可由其它页签的 `WindowMetaTab.tab_elements` 显示；`content_art` 含 4 个 `UiDebugButton`，其余没有 `UiDebugButton`。

### `content_autotester` — Autotester

- GO path_id **45339**；page `debug/Background/Scroll View/Viewport/Content/content_autotester`；所属页签：Autotester；按钮数 **0**。
- 标题 Text path_id **193700**（GO `TEXT_TITLE` path_id 65762，enabled=True）：`Autotester`
- 计数器 Text path_id **229319**：`14/15`（enabled=True）

非按钮文本（16 个）：
- Text path_id **181577**，GO `Text` path_id 44236（`/Grid/test_gene_editor/Text`），enabled=True，value=`Test Gene Editor`
- Text path_id **203396**，GO `Text` path_id 45630（`/Grid/destroy_sim_objects/Text`），enabled=True，value=`Destroy Sim Objects`
- Text path_id **218498**，GO `Text` path_id 39051（`/Grid/test_spawn_units/Text`），enabled=True，value=`Test Spawn Units`
- Text path_id **227825**，GO `Text` path_id 56955（`/Grid/test_world_lava/Text`），enabled=True，value=`Test World Lava`
- Text path_id **230462**，GO `Text` path_id 49090（`/Grid/test_windows/Text`），enabled=True，value=`Test Windows`
- Text path_id **230603**，GO `Text` path_id 82230（`/Grid/test_unit_selection/Text`），enabled=True，value=`Test Unit Selection`
- Text path_id **247109**，GO `Text` path_id 54004（`/Grid/test_meta_windows/Text`），enabled=True，value=`Test Meta Windows`
- Text path_id **251632**，GO `Text` path_id 67225（`/Grid/test_world_change/Text`），enabled=True，value=`Test World Change`
- Text path_id **253442**，GO `Text` path_id 69737（`/Grid/test_chart_windows/Text`），enabled=True，value=`Test Chart Windows`
- Text path_id **255670**，GO `Text` path_id 75391（`/Grid/test_gene_editor/Text`），enabled=True，value=`Test Gene Editor`
- Text path_id **263041**，GO `Text` path_id 38187（`/Grid/test_random_power/Text`），enabled=True，value=`Test Random Power`
- Text path_id **265123**，GO `Text` path_id 63713（`/Grid/test_windows_tooltips/Text`），enabled=True，value=`Test Windows Tooltips`
- Text path_id **271699**，GO `Text` path_id 78484（`/Grid/test_multi_chart/Text`），enabled=True，value=`Test Multi Chart`
- Text path_id **276909**，GO `Text` path_id 62673（`/Grid/test_world_pit/Text`），enabled=True，value=`Test World Pit`
- Text path_id **282495**，GO `Text` path_id 82479（`/Grid/auto_play/Text`），enabled=True，value=`Auto Play`
- Text path_id **284408**，GO `Text` path_id 75999（`/Grid/test_spawn_buildings/Text`），enabled=True，value=`Test Spawn Buildings`

### `content_art` — Art Stuff

- GO path_id **72715**；page `debug/Background/Scroll View/Viewport/Content/content_art`；所属页签：Art；按钮数 **4**。
- 标题 Text path_id **241943**（GO `TEXT_TITLE` path_id 37942，enabled=True）：`Art Stuff\nPENGUIN ZONE`
- 名称：`Art Stuff`；描述：`PENGUIN ZONE`
- 计数器 Text path_id **278221**：`14/15`（enabled=True）

| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |
|---:|---|---:|---|---:|---:|---:|
| 1 | `ArtForceSkinLeader` | 187 | Art Force Skin Leader | 249176 | 287536 | 68706 |
| 2 | `ArtForceSkinKing` | 188 | Art Force Skin King | 284736 | 253605 | 83053 |
| 3 | `ArtForceSkinWarrior` | 189 | Art Force Skin Warrior | 216239 | 185207 | 52916 |
| 4 | `ArtForceSkinBaby` | 190 | Art Force Skin Baby | 270860 | 240135 | 77416 |

### `content_catch` — Can't catch them all

- GO path_id **43811**；page `debug/Background/Scroll View/Viewport/Content/content_catch`；所属页签：Main；按钮数 **0**。
- 标题 Text path_id **265409**（GO `content_catch` path_id 43811，enabled=True）：`Can't catch them all \n¯\_(ツ)_/¯`
- 名称：`Can't catch them all `；描述：`¯\_(ツ)_/¯`

### `content_actors` — Actor #1

- GO path_id **59737**；page `debug/Background/Scroll View/Viewport/Content/content_actors`；所属页签：Actors；按钮数 **0**。
- 标题 Text path_id **272457**（GO `TEXT_TITLE` path_id 70631，enabled=True）：`Actor #1`

- 模板占位文本（49 个 Text 组件，重复模板块）：
  - `Text` = `Button` ×15
  - `Text` = `0` ×15
  - `Text` = `Open` ×5
  - `StatsDescription` = `Stat\nStat\nStat\nStat\nStat` ×5
  - `StatsValues` = `value\nvalue\nvalue\nvalue\nvalue` ×5
  - `TEXT_TITLE` = `Actor #1` ×4
- 完整逐个 path_id 见 JSON `sections_extra[].extra_texts`。

### `content_buildings` — Building #1

- GO path_id **70090**；page `debug/Background/Scroll View/Viewport/Content/content_buildings`；所属页签：Buildings, Avatars；按钮数 **0**。
- 标题 Text path_id **270659**（GO `TEXT_TITLE` path_id 69909，enabled=True）：`Building #1`

- 模板占位文本（41 个 Text 组件，重复模板块）：
  - `Text` = `Button` ×10
  - `Text` = `0` ×10
  - `name` = `disab.` ×2
  - `name` = `main` ×2
  - `name` = `ruin` ×2
  - `name` = `spawn` ×2
  - `StatsValues` = `value\nvalue\nvalue\nvalue\nvalue\nvalue\nvalue\nvalue` ×2
  - `StatsDescription` = `Stat\nStat\nStat\nStat\nStat\nStat\nStat\nStat` ×2
  - `name (1)` = `mini` ×2
  - `name` = `const.` ×2
  - `name` = `spec.` ×2
  - `Text` = `Open` ×2
  - `TEXT_TITLE` = `Building #1` ×1
- 完整逐个 path_id 见 JSON `sections_extra[].extra_texts`。

### `content_kingdoms_foes` — content_kingdoms_foes

- GO path_id **73449**；page `debug/Background/Scroll View/Viewport/Content/content_kingdoms_foes`；所属页签：Kingdoms；按钮数 **0**。

### `Content` 下其它非 `content_*` 子对象

- `runes_parent`（GO path_id **50947**，active=False，path `debug/Background/Scroll View/Viewport/Content/runes_parent`，组件 LayoutElement）
- `TopPart`（GO path_id **51821**，active=True，path `debug/Background/Scroll View/Viewport/Content/TopPart`，组件 Image, LayoutElement）
  - Text path_id **230919**，GO `Text` path_id 60179（`/PressMe/Text`），enabled=True，value=`Islands`
  - CenterTipCaller path_id **180544**：tip_title=`warning` tip_id=`tip_development_menu` → en=`This menu is used for development.\n\nWarning! Actions here can break your game until you restart it\n\nGood luck` / zh_cn=`此设置仅供开发者使用\n\n警告！任何行动均可能导致游戏崩溃或无征兆产生问题，只能重启才能恢复。（启用设置前建议保存当前世界）\n\n祝您好运！`
- `space`（GO path_id **43705**，active=True，path `debug/Background/Scroll View/Viewport/Content/space`，组件 LayoutElement）

## 4. 页签（Tabs）与层级结构

根 `debug` 的 transform 直接子对象：
- `BackButtonContainer`（GO path_id 52959，active=True，组件 无）
- `Tabs Right`（GO path_id 50207，active=True，组件 GridLayoutGroup, DragOrderContainer）
- `Background`（GO path_id 52943，active=True，组件 Image）
- `CloseBackground`（GO path_id 52938，active=True，组件 Image）

`Background` 的 transform 直接子对象：
- `Scroll View`（GO 52944，active=True）
- `Tabs`（GO 38181，active=True）
- `Title`（GO 52950，active=True）
- `Scrollgradient`（GO 77848，active=False）
- `Brain`（GO 37194，active=True）
- `units`（GO 37132，active=True）
- `Sheep`（GO 51834，active=True）
- `Debug`（GO 62651，active=True）

关键层级：`debug` → `Background` → `Scroll View` → `Viewport` → `Content` → `content_*` → `TitleBG`(TEXT_TITLE/TEXT_COUNTER) + `Grid` → 每个按钮 `UiDebugButton`（其子 `Text`，`UiDebugButton.text` 指向它）。`Tabs` 是 `Background` 的子对象；每个页签上的 `WindowMetaTab.tab_elements` 指向 `Content` 下要显示的区块（多个页签可复用同一个区块）。

`Background/Tabs` 子项（顺序即页签顺序）：

| # | 页签 key (GO 名) | GO path_id | 本地化 key | en | 中文（cz） | 点击动作 | 显示区块（tab_elements 的 GO 名） |
|---:|---|---:|---|---|---|---|---|
| 1 | `Main` | 44532 | <code>tab_debug_everything</code> | <code>Everything</code> | <code>所有内容</code> | TabbedWindow.showTab | TopPart, content_general, content_overlay_debug_text, content_overlay_arrows, content_cheats, content_cursor, content_paths, content_display, content_dirty, content_random, content_greg, content_unit_professions, content_unit_jobs, content_highlight_other, content_mobile, content_system, content_catch |
| 2 | `Arrows` | 49529 | <code>tab_debug_arrows</code> | <code>Debug Arrows</code> | <code>调试箭头</code> | TabbedWindow.showTab | content_overlay_arrows |
| 3 | `Map` | 83934 | <code>tab_debug_map</code> | <code>Map</code> | <code>地图</code> | TabbedWindow.showTab | content_paths, content_display, content_dirty |
| 4 | `Cursor` | 50078 | <code>tab_debug_cursor</code> | <code>Cursor</code> | <code>光标</code> | TabbedWindow.showTab | content_highlight_other |
| 5 | `Cheats` | 77481 | <code>tab_debug_cheats</code> | <code>Cheats</code> | <code>作弊</code> | TabbedWindow.showTab | content_cheats |
| 6 | `System` | 76277 | <code>tab_debug_system</code> | <code>System</code> | <code>系统</code> | TabbedWindow.showTab | content_system, content_mobile, content_greg |
| 7 | `space` | 51131 |  |  |  | (spacer) |  |
| 8 | `Kingdoms` | 66084 | <code>tab_debug_kingdoms</code> | <code>Kingdoms</code> | <code>王国</code> | TabbedWindow.showTab | content_kingdoms_foes |
| 9 | `Autotester` | 52584 | <code>tab_debug_autotester</code> | <code>Autotester</code> | <code>自动检测程序</code> | TabbedWindow.showTab | content_autotester |
| 10 | `Art` | 83092 | <code>tab_debug_art</code> | <code>Art</code> | <code>艺术</code> | TabbedWindow.showTab | content_art |
| 11 | `Actors` | 62427 | <code>tab_debug_actors</code> | <code>Actors</code> | <code>实体</code> | TabbedWindow.showTab | SearchField, SortingTabActors, space, content_actors, Kingdom Colors, Skin Colors, Sexes |
| 12 | `Buildings` | 64047 | <code>tab_debug_buildings</code> | <code>Buildings</code> | <code>建筑</code> | TabbedWindow.showTab | SortingTabBuildings, SearchField, content_buildings, Kingdom Colors, space |
| 13 | `Avatars` | 40866 | <code>tab_debug_avatars</code> | <code>Avatars</code> | <code>头像</code> | UiDebugWindow.showDebugAvatarsWindow | SortingTabBuildings, SearchField, content_buildings, Kingdom Colors, space |

右侧页签（`Tabs Right`）：

| # | GO 名 | GO path_id | active | 提示 key | en | 中文 | 文本占位 |
|---:|---|---:|---|---|---|---|---|
| 1 | `Compare` | 38449 | False | <code>chart_comparer</code> | <code>Compare statistics</code> | <code>比较统计数据</code> | <code>Stats</code> |
| 2 | `Kingdom Colors` | 47867 | True | <code>random_kingdom_colors</code> |  |  | <code>Stats</code> |
| 3 | `Skin Colors` | 58344 | True | <code>random_skin_colors</code> |  |  | <code>Stats</code> |
| 4 | `Sexes` | 78794 | True | <code>change_sex</code> |  |  | <code>Stats</code> |

页签标签注意：每个 `Tabs/*` 的 `Text` 静态值只是占位 `Stats`（对应 LocalizedText.key=`village_statistics_kingdom`）；运行时应由 `tab_debug_*` 本地化 key 或代码覆盖。`Tabs Right/*` 的显示文本同样以 `Stats` 占位。

## 5. 面板内其它静态文本（Text 组件）

以下为根子树内既非 15 个主分区按钮/标题、也非额外区块主要内容的 Text 组件（全部 327 个 Text 的完整列表见 JSON `texts`，每条含 role、semantic_id、path、go_id、text_id、enabled）。

| Text path_id | path | GO active | Text enabled | role | value |
|---:|---|---|---|---|---|
| 267466 | `debug/BackButtonContainer/BackButtonBackground/Button/ClickHitbox` | True | True | window_control_placeholder | <code></code> |
| 269014 | `debug/BackButtonContainer/BackButtonBackground/Button/ClickHitbox` | True | True | window_control_placeholder | <code></code> |
| 214814 | `debug/Background/Debug/ProgressClearAchievements/Text` | False | True | progress_button_placeholder | <code>Leader</code> |
| 210121 | `debug/Background/Debug/ProgressClearAll/Text` | False | True | progress_button_placeholder | <code>Leader</code> |
| 185667 | `debug/Background/Debug/ProgressUnbanSignals/Text` | False | True | progress_button_placeholder | <code>Leader</code> |
| 231184 | `debug/Background/Debug/ProgressUnlockAchievements/Text` | False | True | progress_button_placeholder | <code>Leader</code> |
| 214322 | `debug/Background/Debug/ProgressUnlockAll/Text` | False | True | progress_button_placeholder | <code>Leader</code> |
| 230919 | `debug/Background/Scroll View/Viewport/Content/TopPart/PressMe/Text` | False | True | other_top_part | <code>Islands</code> |
| 268712 | `debug/Background/Scroll View/Viewport/SearchField/InputBG/Placeholder` | True | True | search_placeholder | <code>Search by asset id...</code> |
| 248632 | `debug/Background/Scroll View/Viewport/SortingTabActors/SortButtonGeneric (1)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 256319 | `debug/Background/Scroll View/Viewport/SortingTabActors/SortButtonGeneric (2)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 213634 | `debug/Background/Scroll View/Viewport/SortingTabActors/SortButtonGeneric (3)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 227229 | `debug/Background/Scroll View/Viewport/SortingTabActors/SortButtonGeneric (4)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 263286 | `debug/Background/Scroll View/Viewport/SortingTabActors/SortButtonGeneric/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 248402 | `debug/Background/Scroll View/Viewport/SortingTabBuildings/SortButtonGeneric (1)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 256106 | `debug/Background/Scroll View/Viewport/SortingTabBuildings/SortButtonGeneric (2)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 213403 | `debug/Background/Scroll View/Viewport/SortingTabBuildings/SortButtonGeneric (3)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 227451 | `debug/Background/Scroll View/Viewport/SortingTabBuildings/SortButtonGeneric (4)/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 263478 | `debug/Background/Scroll View/Viewport/SortingTabBuildings/SortButtonGeneric/Button/Text` | False | True | asset_sort_label_placeholder | <code>Kingdom</code> |
| 236010 | `debug/Background/Tabs/Actors/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 206506 | `debug/Background/Tabs/Arrows/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 284641 | `debug/Background/Tabs/Art/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 214123 | `debug/Background/Tabs/Autotester/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 188153 | `debug/Background/Tabs/Avatars/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 239355 | `debug/Background/Tabs/Buildings/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 270237 | `debug/Background/Tabs/Cheats/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 209411 | `debug/Background/Tabs/Cursor/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 244860 | `debug/Background/Tabs/Kingdoms/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 197720 | `debug/Background/Tabs/Main/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 286659 | `debug/Background/Tabs/Map/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 266545 | `debug/Background/Tabs/System/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 216448 | `debug/Background/Title` | True | True | panel_title | <code>Debug Tools</code> |
| 216413 | `debug/CloseBackground/Close Button/Text` | False | True | window_control_placeholder | <code>Button</code> |
| 183395 | `debug/Tabs Right/Compare/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 203482 | `debug/Tabs Right/Kingdom Colors/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 274073 | `debug/Tabs Right/Sexes/Text` | False | True | tab_label_placeholder | <code>Stats</code> |
| 227877 | `debug/Tabs Right/Skin Colors/Text` | False | True | tab_label_placeholder | <code>Stats</code> |

面板标题 `Debug Tools`：Text path_id **216448**，GO `Title` path_id **52950**，`LocalizedText` 组件 216415（enabled=false，key=`??????`）不生效。未在 Assembly-CSharp 中找到 `Debug Tools` / `Overlay Debug Text` / `for general things` 的字符串字面量。

## 6. 运行时本地化文本（tooltip / 页签 / 占位符）

这些文本不来自 `Text.m_Text`，而是组件保存的本地化 key，经 `LocalizedTextManager` 从 `Resources.LoadAll("locales/<lang>/*")` 的 TextAsset（JSON）读取。简体中文对应 locale 代码 **`cz`**（`locales/cz/meta_languages` 的 `language_name` = `中文(简体)`）；`locales/ch` 是繁体。

`locales/en/debug` TextAsset path_id **10813**；`locales/cz/debug` path_id **9881**；`locales/en/ui_tips` path_id **9252**；`locales/cz/ui_tips` path_id **9449**。

| key | 来源文件 | en | 中文（cz） | 缺失 | 用到该 key 的组件数 |
|---|---|---|---|---|---:|
| `tip_development_menu` | ui_tips | <code>This menu is used for development.\n\nWarning! Actions here can break your game until you restart it\n\nGood luck</code> | <code>此设置仅供开发者使用\n\n警告！任何行动均可能导致游戏崩溃或无征兆产生问题，只能重启才能恢复。（启用设置前建议保存当前世界）\n\n祝您好运！</code> |  | 1 |
| `tab_debug_everything` | debug | <code>Everything</code> | <code>所有内容</code> |  | 1 |
| `walk_child` | （未找到定义） |  |  | zh 缺失 | 5 |
| `tab_debug_map` | debug | <code>Map</code> | <code>地图</code> |  | 1 |
| `tab_debug_art` | debug | <code>Art</code> | <code>艺术</code> |  | 1 |
| `idle_adult` | （未找到定义） |  |  | zh 缺失 | 5 |
| `random_kingdom_colors` | （未找到定义） |  |  | zh 缺失 | 1 |
| `actor` | （未找到定义） |  |  | zh 缺失 | 5 |
| `actor_description` | （未找到定义） |  |  | zh 缺失 | 5 |
| `idle_child` | （未找到定义） |  |  | zh 缺失 | 5 |
| `swim_child` | （未找到定义） |  |  | zh 缺失 | 5 |
| `tab_debug_arrows` | debug | <code>Debug Arrows</code> | <code>调试箭头</code> |  | 1 |
| `chart_comparer` | statistics | <code>Compare statistics</code> | <code>比较统计数据</code> |  | 1 |
| `chart_comparer_description` | statistics | <code>Compare the best of the best</code> | <code>比较最佳记录</code> |  | 1 |
| `building` | （未找到定义） |  |  | zh 缺失 | 2 |
| `building_description` | （未找到定义） |  |  | zh 缺失 | 2 |
| `tab_debug_cheats` | debug | <code>Cheats</code> | <code>作弊</code> |  | 1 |
| `swim_adult` | （未找到定义） |  |  | zh 缺失 | 5 |
| `tab_debug_avatars` | debug | <code>Avatars</code> | <code>头像</code> |  | 1 |
| `tab_debug_system` | debug | <code>System</code> | <code>系统</code> |  | 1 |
| `unban_all_signals` | （未找到定义） |  |  | zh 缺失 | 1 |
| `random_skin_colors` | （未找到定义） |  |  | zh 缺失 | 1 |
| `go_back` | ui_general | <code>Go Back</code> | <code>返回</code> |  | 1 |
| `hotkey_cancel` | hotkeys | <code>Hotkey: [ $cancel$ ]</code> | <code>热键: [ $cancel$ ]</code> |  | 2 |
| `walk_adult` | （未找到定义） |  |  | zh 缺失 | 5 |
| `clear_all_progress` | （未找到定义） |  |  | zh 缺失 | 1 |
| `tab_debug_cursor` | debug | <code>Cursor</code> | <code>光标</code> |  | 1 |
| `tab_debug_autotester` | debug | <code>Autotester</code> | <code>自动检测程序</code> |  | 1 |
| `tab_debug_kingdoms` | debug | <code>Kingdoms</code> | <code>王国</code> |  | 1 |
| `tab_debug_buildings` | debug | <code>Buildings</code> | <code>建筑</code> |  | 1 |
| `tab_debug_actors` | debug | <code>Actors</code> | <code>实体</code> |  | 1 |
| `unlock_all_progress` | （未找到定义） |  |  | zh 缺失 | 1 |
| `search_by_asset_id` | debug | <code>Search by asset id...</code> | <code>通过资产ID搜索...</code> |  | 1 |
| `button_close` | ui_buttons | <code>Close Window</code> | <code>关闭窗口</code> |  | 1 |
| `clear_all_achievements` | （未找到定义） |  |  | zh 缺失 | 1 |
| `unlock_all_achievements` | （未找到定义） |  |  | zh 缺失 | 1 |
| `change_sex` | （未找到定义） |  |  | zh 缺失 | 1 |

- 缺失说明：`actor`、`actor_description`、`building`、`building_description`、`idle_adult`、`idle_child`、`walk_adult`、`walk_child`、`swim_adult`、`swim_child`、`unban_all_signals`、`clear_all_achievements`、`clear_all_progress`、`unlock_all_progress`、`unlock_all_achievements`、`change_sex`、`random_kingdom_colors`、`random_skin_colors` 这 18 个 key 在当前 `locales/en/*` 和 `locales/cz/*` 全部 70 个 TextAsset 中均无定义。`LocalizedTextManager.getText` 找不到 key 时直接返回 key 本身，所以这些提示在英文/中文下都会显示原始 key（若运行时无别处 add）。
- 上表只列“有实际使用”的 key；`LocalizedText` 的占位 key（`village_statistics_kingdom`、`village_statistics_leader`、`??????`）未计入，它们对应的静态占位文本见第 5 节和 JSON `placeholder_localized_refs`。
- 每个 key 的完整组件级 usage（path、component path_id、字段）见 JSON `runtime_localized_keys[].usages`，共 72 条引用。

`locales/{en,cz}/debug` 中所有 `tab_debug_*`、`dt_*` 等 39 个 key：

| key | en | 中文（cz） | zh 缺失 |
|---|---|---|---|
| `button_debug_button` | <code>Debug menu</code> | <code>调试菜单</code> |  |
| `debug_avatars` | <code>Debug Avatars</code> | <code>调试头像</code> |  |
| `debug_no` | <code>No</code> | <code>不</code> |  |
| `debug_plot_can_be_done_by_clan_member` | <code>Can be done by clan member</code> | <code>可以由氏族成员完成</code> |  |
| `debug_plot_can_be_done_by_king` | <code>Can be done by king</code> | <code>可以由国王完成</code> |  |
| `debug_plot_can_be_done_by_leader` | <code>Can be done by city leader</code> | <code>可以由城市领袖完成</code> |  |
| `debug_plot_min_diplomacy` | <code>Min diplomacy</code> | <code>最低外交</code> |  |
| `debug_plot_min_intelligence` | <code>Min intelligence</code> | <code>最低智力</code> |  |
| `debug_plot_min_level` | <code>Min level</code> | <code>最低等级</code> |  |
| `debug_plot_min_stewardship` | <code>Min stewardship</code> | <code>最低管理能力</code> |  |
| `debug_plot_min_warfare` | <code>Min warfare</code> | <code>最低战争</code> |  |
| `debug_yes` | <code>Yes</code> | <code>是</code> |  |
| `dt_enable_bench` | <code>Enable all benchmarks</code> | <code>启用所有基准</code> |  |
| `dt_hide_zeroes` | <code>Hide zeroes</code> | <code>隐藏零值</code> |  |
| `dt_order_normal_reverse` | <code>Reverse order</code> | <code>反向顺序</code> |  |
| `dt_pause` | <code>Pause</code> | <code>暂停</code> |  |
| `dt_percent_slowest` | <code>Percentage based on slowest item in group - instead of group total</code> | <code>基于组中最慢项目的百分比 - 而不是组整体</code> |  |
| `dt_show_averages` | <code>Show average values</code> | <code>显示平均值</code> |  |
| `dt_show_counter` | <code>Show counters</code> | <code>显示计数器</code> |  |
| `dt_show_frame_budget` | <code>Show frame budget</code> | <code>显示帧预算</code> |  |
| `dt_show_max` | <code>Show max values</code> | <code>显示最大值</code> |  |
| `dt_show_percents` | <code>Show percentages</code> | <code>显示百分比</code> |  |
| `dt_show_seconds` | <code>Show seconds</code> | <code>显示秒</code> |  |
| `dt_show_time_spent` | <code>Show time spent</code> | <code>显示耗时</code> |  |
| `dt_sort_by_name` | <code>Sort by name</code> | <code>名称排序</code> |  |
| `search_by_asset_id` | <code>Search by asset id...</code> | <code>通过资产ID搜索...</code> |  |
| `search_by_field_name` | <code>Search by field name...</code> | <code>通过字段名称搜索...</code> |  |
| `tab_debug_actors` | <code>Actors</code> | <code>实体</code> |  |
| `tab_debug_arrows` | <code>Debug Arrows</code> | <code>调试箭头</code> |  |
| `tab_debug_art` | <code>Art</code> | <code>艺术</code> |  |
| `tab_debug_autotester` | <code>Autotester</code> | <code>自动检测程序</code> |  |
| `tab_debug_avatars` | <code>Avatars</code> | <code>头像</code> |  |
| `tab_debug_buildings` | <code>Buildings</code> | <code>建筑</code> |  |
| `tab_debug_cheats` | <code>Cheats</code> | <code>作弊</code> |  |
| `tab_debug_cursor` | <code>Cursor</code> | <code>光标</code> |  |
| `tab_debug_everything` | <code>Everything</code> | <code>所有内容</code> |  |
| `tab_debug_kingdoms` | <code>Kingdoms</code> | <code>王国</code> |  |
| `tab_debug_map` | <code>Map</code> | <code>地图</code> |  |
| `tab_debug_system` | <code>System</code> | <code>系统</code> |  |

## 7. DebugOption（199 项）与面板按钮对照

- 枚举总数：**199**（值 0..198，`il_DebugOption.txt`）。
- 在 Debug Tools 面板 `UiDebugButton` 中出现：**145** 个（145 个按钮，无重复；全部能在枚举中找到，且每个按钮 GameObject 名 == 枚举名）。
- 未在面板中出现：**54** 个。这些名字也不作为任何其它 GameObject 名出现在 `resources.assets` 的 49,768 个 GameObject 中。

未出现的 54 个枚举名：

Nothing(= 0)、TestAds(= 2)、RegionsDirty(= 12)、ChunkBounds(= 16)、UnlockAllTraits(= 21)、UnlockAllEquipment(= 22)、UnlockAllGenes(= 23)、UnlockAllActors(= 24)、UnlockAllPlots(= 25)、UltraFastSpawn(= 28)、KillAllUnitsOnLoad(= 30)、MemoryCaptureOnClearWorld(= 32)、ExportAssetLibraries(= 33)、GenerateGameplayReport(= 34)、PauseDrops(= 35)、PauseEffects(= 36)、DebugZones(= 37)、CitizenJobGathererHoney(= 45)、CitizenJobManureCleaner(= 53)、ConstructionTiles(= 77)、SystemMusic(= 78)、ShowGodFingerTargetting(= 88)、SystemUpdateUnitAnimation(= 91)、ArrowsUnitsHeight(= 111)、CursorUnitSize(= 118)、KingdomHeads(= 125)、ActorGizmosBoatTaxiRequestTargets(= 126)、ActorGizmosBoatTaxiTarget(= 127)、FmodZones(= 137)、OverlayCityTasks(= 160)、ShowMoneyIcons(= 165)、ShowKingdomIcons(= 166)、LavaGlow(= 171)、TesterLibs(= 172)、ShowLayoutGroupGrid(= 173)、ShowHiddenStats(= 174)、OverrideUnitShooting(= 175)、OverrideUnitWalking(= 176)、IgnoreDamage(= 177)、DebugTooltipUI(= 178)、DebugTooltipActorAI(= 179)、DebugCityReproduction(= 180)、DebugPowerBarTooltipTaxonomy(= 181)、DebugPowerBarTooltipStartingCivMetas(= 182)、DebugPowerBarTooltipSpeciesTraits(= 183)、DebugTownPlans(= 184)、InspectObjectsOnClick(= 185)、DebugFocusUnitTasks(= 191)、DebugUnitHotkeys(= 192)、DebugWindowHotkeys(= 193)、DebugMonolith(= 194)、DebugButton(= 195)、ControlledUnitsAttackRaycast(= 196)、GenerateNewMapOnMapLoadingError(= 197)

完整 199 项逐项对照（值、是否出现、所在区块/GO/UDB/Text path_id）见 JSON `enum_coverage.entries`。

## 8. 其他文本来源与备注

- **静态 prefab Text**（`resources.assets`，`UnityEngine.UI.Text` MonoBehaviour，脚本 `Text` 在 `globalgamemanagers.assets` 的 MonoScript path_id 1140）：15 个主分区标题/描述（同一 Text 内用 `\n` 分行）、计数器、按钮 prefab 文本、额外区块文本、面板标题、占位标签。
- **运行时覆盖按钮文本**：`UiDebugButton.Start()` IL `get_name` → `set_text`，把按钮 `Text` 改为 GameObject 名（枚举名，无空格）。所以按钮 prefab 的 `Fast Spawn` 不是最终英文运行结果；按钮汉化必须在 `Start` 的 `set_text` 前注入字典翻译。`UiDebugButton.Awake()` 在 `Start` 之前用枚举名 `Enum.Parse`，不能改按钮 GameObject 名。
- **运行时本地化 key**：页签标签、tooltip、搜索占位等来自 `TipButton` / `CenterTipCaller` / `LocalizedText` 组件字段，从 `resources.assets` 的 `TextAsset`（`locales/en/*`、`locales/cz/*` 等）读取；`globalgamemanagers` 的 `ResourceManager.m_Container` 保存 `locales/<lang>/<file>` → path_id 的映射。
- **Debug Tools 相关但不在本面板的本地化**：`locales/*/debug` 里的 `dt_*`（DebugTool 窗口：Pause、Hide zeroes、Show averages 等）和 `button_debug_button`、`debug_avatars` 等；它们已存在于 `locales/cz/debug`，本清单只在 JSON `sources.runtime_localized_text.debug_file_keys` 完整收录。
- **`DebugBatchSize`**：`content_system/Grid/DebugBatchSize/Text`（Text path_id 247951）静态值为 `128`，由 `UiDebugButtonBatchSize` 组件（path_id 204348）的 `updateText` 在运行时更新，不是普通标签。
- **代码内字符串与其它资源文件**：`Assembly-CSharp.dll` 中未发现 `Debug Tools`、`for general things`、`Overlay Debug Text` 的 UTF-8/UTF-16 字面量；面板标题/分区标题/描述来自 prefab Text，而非 `ldstr`。`DebugConfig` 的少量 `ldstr` 是运行时日志/提示（如 premium disabled 提示），不是面板静态文字。对 `worldbox_Data` 全目录做 UTF-8/UTF-16 字面量扫描，`Debug Tools`、`for general things`、`Overlay Debug Text`、`Civ Cheats for debug/testing` 只在 `resources.assets` 命中，未出现在其它资源文件；`Search by asset id...` 的 13 次命中也在 `resources.assets`（prefab 占位 + 各语言 TextAsset）。
- **无独立“描述”Text 组件**：每个分区只有 `TitleBG/TEXT_TITLE` 一个 Text，名称和描述以 `\n` 分隔存于同一个 `m_Text`；本清单的 `name`/`description` 是拆分视图，翻译时请以 `title_text` 为准并保留换行结构。
- **字体风险（重要）**：所有需要翻译的 Text（面板标题、分区标题、计数器、按钮标签）都用 Roboto：Roboto-Bold（sharedassets0.assets Font path_id 7，经 m_FileID=4 引用）或 Roboto-Regular（resources.assets Font path_id 10929）。Roboto 不含内置 CJK 字形；中文能否显示依赖 Unity Legacy Text 的动态字体回退（Windows 上可能回退到系统中文字体，但需进游戏实测）。另有少量模板/控件占位 Text 使用内置默认字体（m_FileID=2，path_id 10102，名称未解析）。游戏自带 `NotoSansCJKsc-Bold`（resources.assets Font path_id 10928，`LocalizedText` 在中文下使用它）。若实测出现方框/缺字，第二阶段需把被翻译 Text 的 `m_FontData.m_Font` 改为 10928（或运行时 `set_font`）。各 Text 的字体见 JSON `texts[].font` 与 `sources.fonts`。

