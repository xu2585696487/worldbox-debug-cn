#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
构建 Debug Tools 术语对照表 glossary.json。

数据来源：glossary/zh_official.json + glossary/en_official.json（由 extract_official_locales.py 从
resources.assets 的官方简体中文 / 英文 locale 文本块提取）。

字段约定：
  term_en            英文术语（Debug Tools 中出现的写法）
  sense              同形异义词的义项（可选）
  category           "UI 常用词" / "游戏世界术语" / "Debug Tools 界面"
  status             "official"   —— 官方文本中有对应译名（可核查 source_key）
                     "recommended"—— 官方无对应译名，给出建议译法 recommended + 理由
  zh_official        官方译名（仅 status=official）
  source_key         官方 key（仅 status=official，可在 zh_official.json / en_official.json 中查到）
  source_en/source_zh 该 key 的英文原文与官方中文全文（自动填入，便于核对语境）
  match              "exact" 官方词条整条即该词 / "phrase" 出现在官方短语中 / "inflected" 词形变化
  recommended        建议译法（仅 status=recommended）
  recommended_reason 理由（仅 status=recommended）
  related_keys       官方相近用法的 key（仅作参考，不冒充官方对应）
  note               补充说明（陷阱、易混词等）

校验：build 时断言 source_key 存在；official 条目的 zh_official 必须是 source_zh 的子串。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


ZH = load("zh_official.json")
EN = load("en_official.json")

entries = []


def O(term_en, category, zh_official, source_key, match, note="", sense=None):
    entries.append({
        "term_en": term_en, "sense": sense, "category": category,
        "status": "official", "zh_official": zh_official, "source_key": source_key,
        "match": match, "recommended": None, "recommended_reason": None,
        "related_keys": [], "note": note,
    })


def R(term_en, category, recommended, reason, related_keys=None, note="", sense=None):
    entries.append({
        "term_en": term_en, "sense": sense, "category": category,
        "status": "recommended", "zh_official": None, "source_key": None,
        "match": None, "recommended": recommended, "recommended_reason": reason,
        "related_keys": related_keys or [], "note": note,
    })


# ============================ UI 常用词 ============================
O("General", "UI 常用词", "一般", "tab_general", "exact",
  note="官方所有界面标签里的 General 都译“一般”（tab_general / tab_general_stats / worldnet_maptype_general）。虽然“通用”更符合调试工具语境，但须服从官方，统一用“一般”。")
R("Overlay", "UI 常用词", "叠加层（名词）/ 叠加显示（动词）",
  "官方没有把 Overlay 单独成词的译法：age_overlay_effect（Age Overlay Effect）被处理成“纪元滤镜强度”（滤镜）；\n但 map_names_description 把 “selected map layer” 译成“所选地图叠加层”，官方中文里存在“叠加层”这个说法。\n调试工具里 Overlay* 指在地图上叠加显示信息，建议名词“叠加层”、动词“叠加显示”；不要照搬“滤镜”。",
  related_keys=["map_names_description", "age_overlay_effect"],
  note="同批文案统一用“叠加显示”（动词，如“叠加显示城市”）或“叠加调试文本”这种“叠加+名词”的定语结构。")
O("Debug", "UI 常用词", "调试", "button_debug_button", "phrase",
  note="官方 Debug menu→调试菜单；debug_avatars→调试头像；tab_debug_arrows→调试箭头。一律译“调试”，不要用“除错/调试模式”的自创写法。")
R("Tools", "UI 常用词", "工具",
  "官方没有独立的 Tools 词条，但多处把 tool 译作“工具”（onomastics_consonant_replacer_info_2：A tool to…→这个工具可以…；demolish→拆除工具）。Debug Tools 标题建议“调试工具”。",
  related_keys=["onomastics_consonant_replacer_info_2", "demolish", "tooltip_units_description"])
O("Cheats", "UI 常用词", "作弊", "tab_debug_cheats", "exact",
  note="官方调试页签 tab_debug_cheats：Cheats→作弊。“Civ Cheats”按组成部分译“文明作弊”（civ→文明，见 sort_by_civs）。")
O("Show", "UI 常用词", "显示", "dt_show_averages", "phrase",
  note="官方 Show average values→显示平均值、Show Happiness Icons→显示幸福图标、Show Task Icons→显示任务图标。“显示”与“展示”官方并存（city_layer_description 用“展示”），本项目的开关类文案统一用“显示”。")
O("Highlight", "UI 常用词", "高亮显示", "highlight_kingdom_enemies", "phrase",
  note="官方 Highlight Kingdom Enemies→高亮显示王国的敌人；only_favorited_meta：Highlight Favorited→高亮显示收藏项；marks_favorite_items_description 也用“高亮显示”。")
O("Render", "UI 常用词", "渲染", "option_description_preload_buildings", "inflected",
  note="官方 preload 选项描述里 rendering 译“渲染”（使建筑的渲染更加流畅）。Debug Tools 的 Render* 开关建议统一译“渲染……”，不要混用“显示”。")
O("Draw", "UI 常用词", "绘制", "border_brush_description", "phrase",
  note="官方 Draw city borders like a mad king→像疯狂的国王一样绘制城市边界。边界/图标/路径的 Draw 一律“绘制”。")
O("Enable", "UI 常用词", "启用", "dt_enable_bench", "phrase",
  note="官方 Enable all benchmarks→启用所有基准；map_layers_description：Enable displaying…→启用所选图层的区域显示；option_description_music 用“启用或禁用音乐”。统一“启用/禁用”，不用“打开/关闭”。")
O("Enabled", "UI 常用词", "已启用", "genes_enabled", "phrase",
  note="官方 Genes Enabled→基因已启用。开关状态建议“已启用 / 已禁用”；“Disabled”官方短语见 world_law_gaias_covenant_description（…已被禁用）。")
O("Disabled", "UI 常用词", "已被禁用", "world_law_gaias_covenant_description", "phrase",
  note="官方 …is disabled→…已被禁用；option_description 多处用“禁用”。状态标签建议“已禁用”。")
R("Batch", "UI 常用词", "批次",
  "官方无 Batch 词条。批处理/批渲染语境（Chunk Batches、ParallelChunks 等调试开关）建议“批次”。",
  related_keys=["option_description_graphs", "world_size_warning"],
  note="“Batch”在调试工具中指一批同时处理的任务，译“批次”比“批量”更像名词；作动词/形容词时用“批量”（如“批量处理”）。")
O("Layer", "UI 常用词", "图层", "army_layer", "inflected",
  note="官方 Army Layer→军队图层、Culture Layer→文化图层、Village Layer→村镇图层；map_names_description 里 map layer 对应“地图叠加层”。Debug 工具里 Layer 译“图层”。")
O("Tooltip", "UI 常用词", "工具提示", "tooltip_units_description", "phrase",
  note="官方 tooltip_units_description：Show tooltip…→…显示工具提示；tooltip_units 条目本身译“单位信息提示”。一般“工具提示”，功能名可用“…信息提示”。")
O("Icons", "UI 常用词", "图标", "icons_happiness", "inflected",
  note="官方 Show Happiness Icons→显示幸福图标；Show Task Icons→显示任务图标；Favorite Icons→收藏图标。")
O("Text", "UI 常用词", "文本", "language_trait_eternal_text", "phrase",
  note="官方 Eternal Text→永恒文本；Divine text→神圣文本。Debug 工具里的 Text 一律“文本”。")
O("Pixels", "UI 常用词", "方块", "antimatter_bomb_description", "phrase",
  note="重要：官方简体中文从不使用“像素”，在 powers 描述里把 pixels 一律译作“方块”（Annihilates pixels→消除一切方块；Copies pixels→将选中的方块复制…；Pixels Exploded→爆炸的方块）。所以 WITH PIXELS 应译“用方块…”，不要写“像素”。")
O("UI", "UI 常用词", "控件", "show_ui", "phrase",
  note="官方 Show UI→显示控件。Hide UI 可译“隐藏控件”；不要用“界面/UI”另造。")
O("Information", "UI 常用词", "信息", "tab_info_description", "phrase",
  note="官方 General information→一般信息。")
O("Settings", "UI 常用词", "设置", "settings", "exact",
  note="官方 Settings→设置；Debug 工具里若出现 Options，也建议统一为“设置/选项”时不与官方冲突：官方无 Options 词条，菜单名用“设置”。")

# ============================ 游戏世界术语 ============================
O("World", "游戏世界术语", "世界", "world", "exact",
  note="官方 World→世界。")
O("City", "游戏世界术语", "城市", "happiness_conquered_city", "phrase",
  note="官方 Conquered a city→征服了一座城市；log_city_port→港口城市。注意：WorldBox 的 city 是内部对象名，界面显示名常叫 Village→村镇；排序/统计类文本里 city 用“城市”，村镇面板里的 Village 用“村镇”。")
O("Cities", "游戏世界术语", "城市", "history_group_cities", "exact",
  note="官方 history_group_cities：Cities→城市；cities 词条：Number of Cities→城市数目。")
O("Village", "游戏世界术语", "村镇", "village", "exact",
  note="官方 Village→村镇；与 city（城市）在英文里常指同一个定居点：英文 key 叫 city_* 的，界面常显示 Village→村镇。界面左侧/统计面板的 Village(s) 统一译“村镇”。")
O("Kingdom", "游戏世界术语", "王国", "kingdom", "exact",
  note="官方 Kingdom→王国。注意 taxonomy_kingdom（生物分类“界”）也是 Kingdom→界，别混用。")
O("Culture", "游戏世界术语", "文化", "culture", "exact",
  note="官方 Culture→文化；Culture Traits→文化特质。")
O("Civilization", "游戏世界术语", "文明", "plot_new_civilization", "phrase",
  note="官方 Start a new Civilization→开启新文明。")
O("Civ", "游戏世界术语", "文明", "sort_by_civs", "phrase",
  note="官方 sort_by_civs：Show only civ/not civ units→仅显示文明/非文明单位。Civ 是 civilization 的缩写，一律译“文明”，不要音译或保留 civ。")
O("Zone", "游戏世界术语", "区域", "zones", "exact",
  note="官方 Zones→区域；army_layer_description：armies and their zones→军队及其区域。Debug 开关中的 Zone 一律“区域”。")
O("Unit", "游戏世界术语", "单位", "world_laws_tab_units", "exact",
  note="官方 Units→单位；unit_age→单位年龄相关表述。Debug 工具显示单个对象时也用“单位”。")
O("Creature", "游戏世界术语", "生物", "creature", "exact",
  note="官方 Creature→生物；achievement_group_creatures→生物。与 unit 的区别：unit 偏调试/统计口径，creature 是游戏内泛称“生物”。")
O("Mob", "游戏世界术语", "生物", "mobs", "exact",
  note="官方 Mobs→生物（trait_owners_mobs：Mobs: $amount$→生物：$amount$）；world_laws_tab_mobs 里译“其他生物”。OverlayActorMobs 建议“叠加显示生物”，不要保留 mob 或译“怪物”。")
O("Actor", "游戏世界术语", "实体", "tab_debug_actors", "phrase",
  note="官方调试页签 Actors→实体（这是官方对 actor 的定译）。普通游戏界面里 unit/actor 都可译单位/实体；Debug 工具里统一“单位/实体”。不要译“演员”。")
O("Army", "游戏世界术语", "军队", "army", "exact",
  note="官方 Army→军队；Army Layer→军队图层。")
O("Warrior", "游戏世界术语", "战士", "warriors", "exact",
  note="官方 Warriors→战士；army_size_description：warriors in the Army→军队中的战士总数。")
O("Leader", "游戏世界术语", "领袖", "happiness_become_leader", "phrase",
  note="官方两套：叙事/成就里 leader→领袖（Became a leader→成为领袖；city leader→城市领袖），村镇统计面板里 Leader 标签→领主（loyalty_leader、village_statistics_leader）。“OverlayActorGroupLeaderOnly”这类调试项用“领袖”。")
O("King", "游戏世界术语", "国王", "king", "exact",
  note="官方 King→国王。注意 opinion_king 条目被官方误译为“王国”，不要参考那一条。")
O("House", "游戏世界术语", "房屋", "house", "exact",
  note="官方 House→房屋；Houses→房屋。")
O("Building", "游戏世界术语", "建筑", "buildings", "exact",
  note="官方 Buildings→建筑（tab_debug_buildings、statistics_buildings）。task_unit_build 的 Building→建造中 是进行时“建造”，不是名词“建筑”。")
R("Job", "游戏世界术语", "职业（市民岗位/工作）",
  "官方无 Job 词条；只有 task_unit_find_city_job（Job-Seeking→求职中）。Debug Tools 的 CitizenJob* 指市民所从事的工作/岗位，建议“职业”，描述性句子可用“工作”。",
  related_keys=["task_unit_find_city_job", "icons_tasks", "icons_tasks_description", "task_unit_find_house"],
  note="官方用“任务”（icons_tasks）指单位当前 Task；Citizen Job 是更具体的职业。为避免与“任务”混淆，Citizen Job 译“市民职业”。")
R("Profession", "游戏世界术语", "职业",
  "官方无 Profession 词条；最接近的是 task_unit_find_city_job（求职中）与 culture_trait_* 中的“领导职务”。Debug Tools 的 Highlight Unit Professions 指按职业高亮单位，建议“职业”。",
  related_keys=["task_unit_find_city_job", "culture_trait_matriarchy_info"],
  note="job 与 profession 同译“职业”；若要区分，Job 可作“工作”，Profession 作“职业”。全表统一：Citizen Job→市民职业；Unit Professions→单位职业。")
O("Trait", "游戏世界术语", "特质", "trait", "exact",
  note="官方 Trait→特质；Traits→特质。绝不译“特性/特征”。")
O("Path", "游戏世界术语", "路径", "fire_elemental_description", "phrase",
  note="官方在 power 描述里把 in its path 译“路径上”。寻路系统的 path 建议“路径”；Road 另译“道路”（roads→道路），勿混。")
R("Pathfinding", "游戏世界术语", "寻路",
  "官方无对应词条（没有出现 pathfinding 的官方中译）。Debug Tools 的 Paths 面板说明“Visualize pathfinding”指寻路可视化，行业通用译法为“寻路”。",
  related_keys=["fire_elemental_description"],
  note="“路径寻找/寻路”都通，统一用两字“寻路”，与“路径”区分：Path=路径，Pathfinding=寻路。")
O("Spawn", "游戏世界术语", "生成", "world_laws_tab_spawn", "exact",
  note="官方 Spawn→生成（world_laws_tab_spawn）；hotkey_many_mod：to spawn multiple units→生成多个单位。游戏内“召唤”另用于宗教/法术描述（如 summon vegetation→召唤植物），调试工具一律“生成”。")
O("Food", "游戏世界术语", "食物", "food", "exact",
  note="官方 Food→食物。")
O("Favorite Food", "游戏世界术语", "收藏食物", "creature_statistics_favorite_food", "exact",
  note="官方把 favorite 系列统一处理成“收藏”（Favorite Items→收藏物品、Favorite units→收藏单位），所以 Favorite Food 官方译“收藏食物”。虽然语义上可读作“最爱的食物”，界面/统计文案须用官方“收藏食物”。")
O("Weapons", "游戏世界术语", "武器", "trait_group_weapons", "exact",
  note="官方 Weapons→武器（trait_group_weapons、ui_class_weapons）；Weapon→武器。")
O("Resources", "游戏世界术语", "资源", "resources", "exact",
  note="官方 Resources→资源（resources、tab_resources）。")
R("AI", "游戏世界术语", "AI",
  "官方简体中文文本里没有出现 AI / 人工智能 的译法（355 条含 ai 子串的条目都是其他单词）。游戏内 AI 属技术缩写，中文技术语境通用，建议保留英文“AI”，不写“人工智能”。",
  related_keys=[], note="与官方保留英文缩写（如 WorldBox、Alpha、Beta）的习惯一致；正文中“AI”前后按中文排版加空格。")
O("Diplomacy", "游戏世界术语", "外交", "diplomacy", "exact",
  note="官方 Diplomacy→外交；world_laws_tab_diplomacy→外交。")
O("War", "游戏世界术语", "战争", "war", "exact",
  note="官方 War→战争；World War→世界大战。")
O("Peace", "游戏世界术语", "和平状态", "peace", "exact",
  note="官方独立词条 Peace→和平状态（状态标签）；叙事文本中“和平”更自然（happiness_dialog_just_made_peace_1→和平……至少现在是如此）。状态/标签用“和平状态”。")
O("Age", "游戏世界术语", "年龄", "age", "exact",
  note="单位/生物的年龄：官方 Age→年龄（age、unit_age、creature_statistics_age）。世界历史分期另见 Age (world era)。", sense="单位年龄")
O("Age", "游戏世界术语", "纪元", "loyalty_world_era", "phrase",
  note="世界/历史分期：官方 World Age→世界纪元（loyalty_world_era、opinion_world_era）；Age of Chaos→混沌纪元；Village Age→村镇历史。", sense="世界纪元/时代")
O("Year", "游戏世界术语", "年", "year", "exact",
  note="官方 Year→年；Year $current_era_year$→$current_era_year$ 年（数字与“年”之间官方有空格）。")
O("Bandits", "游戏世界术语", "盗贼", "bandits", "exact",
  note="官方复数词条 Bandits→盗贼（bandits）；单数 Bandit→匪徒（bandit）。Debug/权能名用复数“盗贼”，单数生物名用“匪徒”。")
O("Bandit", "游戏世界术语", "匪徒", "bandit", "exact",
  note="官方 Bandit→匪徒；与复数 bandits→盗贼 并存，按单复数/语境取用。")
R("Citizen", "游戏世界术语", "居民 / 公民",
  "官方没有独立的 Citizen 词条，但有两条相关译法：citizens→公民（kingdom_trait_tax_rate_local_high_info：城市对其公民征收重税）、Residents→居民（residents）。\nDebug Tools 的 Citizen Job 指村镇居民的工作，建议用“市民/居民”，税收等公民身份语境用“公民”。",
  related_keys=["kingdom_trait_tax_rate_local_high_info", "residents"],
  note="“绘制单位市民职业”取“市民”义；不要音译或写“公民工作”。")
O("Residents", "游戏世界术语", "居民", "residents", "exact",
  note="官方 Residents→居民。")

# ============================ Debug Tools 界面 ============================
R("Debug Tools", "Debug Tools 界面", "调试工具",
  "官方无整词，但组成部分都有官方译法：Debug→调试（button_debug_button），tool→工具（onomastics_consonant_replacer_info_2）。窗口标题建议“调试工具”。",
  related_keys=["button_debug_button", "onomastics_consonant_replacer_info_2"])
R("Civ Cheats", "Debug Tools 界面", "文明作弊",
  "组成部分均为官方：Cheats→作弊（tab_debug_cheats），civ→文明（sort_by_civs）。官方无整词，建议“文明作弊”。",
  related_keys=["tab_debug_cheats", "sort_by_civs"])
R("Overlay Debug Text", "Debug Tools 界面", "叠加调试文本",
  "Overlay 用官方“叠加层”的“叠加”（map_names_description），Debug→调试，Text→文本；整词官方没有，建议“叠加调试文本”。",
  related_keys=["map_names_description", "button_debug_button", "language_trait_eternal_text"],
  note="副标题“Useful info for finding what's wrong with AI”建议“用于排查 AI 问题的实用信息”。")
R("Paths", "Debug Tools 界面", "路径",
  "Path→路径 有官方依据（fire_elemental_description），但 Paths 作为面板标题官方无对应；建议“路径”，说明里的 pathfinding 用“寻路”。",
  related_keys=["fire_elemental_description"],
  note="说明“Visualize pathfinding. Very laggy”建议“可视化寻路。非常卡顿”（可视化、卡顿均为官方用词：button_button_culture→文化可视化；option_description_minimap_transition_animation→缩放时卡顿请关闭此选项）。")
R("Highlight Unit Professions", "Debug Tools 界面", "高亮显示单位职业",
  "Highlight→高亮显示、Unit→单位 为官方用词；Profession 官方无词条，与 Job 统一译“职业”。",
  related_keys=["highlight_kingdom_enemies", "world_laws_tab_units", "task_unit_find_city_job"],
  note="第二行 WITH PIXELS 见词条“WITH PIXELS”。")
R("Draw Unit Citizen Jobs", "Debug Tools 界面", "绘制单位市民职业",
  "Draw→绘制、Unit→单位 为官方用词；Citizen 官方有“居民/公民”，Job 官方仅见“求职中”，本项目统一 Job→职业，整句“绘制单位市民职业”。",
  related_keys=["border_brush_description", "world_laws_tab_units", "residents", "task_unit_find_city_job"],
  note="如嫌过长，可缩短为“绘制市民职业”（仍保留 Draw→绘制、Job→职业）。")
R("Highlight Other Stuff", "Debug Tools 界面", "高亮显示其他内容",
  "Highlight→高亮显示 有官方依据；Other/Stuff 官方无词条，Stuff 口语，界面里译“其他内容”最自然。",
  related_keys=["highlight_kingdom_enemies", "only_favorited_meta"],
  note="副标题“and things”建议“以及各种杂项”/“之类的”。")
O("Under Development", "Debug Tools 界面", "开发中", "under_development", "exact",
  note="官方 under_development：Under Development→开发中。")
R("Work In Progress", "Debug Tools 界面", "开发中",
  "官方没有 Work In Progress 整词；同义的 Under Development 官方译“开发中”（under_development），建议沿用。",
  related_keys=["under_development"],
  note="副标题“Nothing to see here”官方无对应，建议“这里没什么可看的”或“此处暂无内容”。")
R("Fast Spawn", "Debug Tools 界面", "快速生成",
  "Fast 与 Spawn 均有官方用法（trait_fast→迅捷 是“快速”义；world_laws_tab_spawn→生成），但调试开关 FastSpawn 官方无整词，建议“快速生成”。",
  related_keys=["world_laws_tab_spawn", "subspecies_trait_fast_builders", "culture_trait_fast_learners"],
  note="“UltraFastSpawn”可译“极速生成”；“Fast Spawn”与“Fast Spawn (Ultra)”保持“快速/极速”的层级。")
O("Sonic Speed", "Debug Tools 界面", "超音速", "speed_x120", "phrase",
  note="官方速度档位 x120 - Super Sonic Speed→x120 - 超音速。调试开关 SonicSpeed 建议“超音速”（不要另造“音速”）。")
R("Graphy", "Debug Tools 界面", "Graphy",
  "第三方性能监控插件名（Tayx.Graphy），官方界面没有对应译名。产品名保留英文，不翻译。",
  related_keys=["option_description_graphs"], note="可在首次出现时写“Graphy（性能监控）”。")
O("Greg", "Debug Tools 界面", "格雷格", "greg", "exact",
  note="官方 greg、achievement_greg 均把 Greg 译作“格雷格”（另 greg_description：This is Greg→这是Greg，官方自己也混用）。调试面板的 Greg（content_greg / Greg 区块）建议统一用官方术语“格雷格”，不保留英文。")
R("Chunk", "Debug Tools 界面", "区块",
  "官方无 Chunk 词条（en_official.json 中无 Chunk）。地图分块调试语境通用译法为“区块”。",
  related_keys=[], note="Chunk 是地图分块单位，不要译“大块/块”。")
R("Chunk Batches", "Debug Tools 界面", "区块批次",
  "Chunk 官方无词条（建议“区块”），Batch 官方无词条（建议“批次”），组合为“区块批次”。",
  related_keys=[], note="若作为开关名过长，可作“区块批处理”；但保持术语一致优先“区块批次”。")
R("WITH PIXELS", "Debug Tools 界面", "用方块标出",
  "官中把 pixels 译为“方块”（antimatter_bomb_description→消除一切方块），从不用“像素”。所以 WITH PIXELS 不能译“用像素”；建议“用方块标出”，全大写强调可用感叹号或破折号保留俏皮语气。",
  related_keys=["antimatter_bomb_description", "finger_description"],
  note="备选：“用方块显示！”“——以方块呈现”。详见 style_guide.md。")
R("WITH ICONS", "Debug Tools 界面", "用图标显示",
  "Icons 官方译“图标”（icons_happiness→显示幸福图标）；WITH 结构建议“用图标显示/标出”，与 WITH PIXELS 保持同一句式。",
  related_keys=["icons_happiness", "icons_tasks"],
  note="与 WITH PIXELS 成对出现时，句式统一：“用方块标出”/“用图标显示”。")
R("Visualize", "Debug Tools 界面", "可视化",
  "官方英文没有直接出现 Visualize，但官方中文有“可视化”（button_button_culture：View Culture→文化可视化）。用于 pathfinding 描述时译“可视化”。",
  related_keys=["button_button_culture"])
R("Laggy", "Debug Tools 界面", "卡顿",
  "官方把 low FPS / freezes 等卡顿表述译作“卡顿”（option_description_night_lights→掉帧卡顿时建议禁用；option_description_minimap_transition_animation→缩放时卡顿请关闭此选项）。",
  related_keys=["option_description_night_lights", "option_description_minimap_transition_animation"])

# ---------------------------------------------------------------------------
# 校验与输出
# ---------------------------------------------------------------------------
problems = []
for e in entries:
    e["source_en"] = None
    e["source_zh"] = None
    if e["status"] == "official":
        k = e["source_key"]
        if k not in EN or k not in ZH:
            problems.append(("missing source_key", e["term_en"], k))
            continue
        e["source_en"] = EN[k]
        e["source_zh"] = ZH[k]
        if e["zh_official"] not in ZH[k]:
            problems.append(("zh_official not substring of source_zh", e["term_en"], e["zh_official"], ZH[k]))
        if e["term_en"].lower() not in EN[k].lower():
            problems.append(("term_en not found in source_en", e["term_en"], k, EN[k][:80]))
    else:
        if not e["recommended"] or not e["recommended_reason"]:
            problems.append(("recommended missing fields", e["term_en"]))
        for k in e["related_keys"]:
            if k not in EN:
                problems.append(("bad related_key", e["term_en"], k))

if problems:
    for p in problems:
        print("VALIDATION FAIL:", p)
    raise SystemExit(1)

for i, e in enumerate(entries, 1):
    e["id"] = "%02d" % i

doc = {
    "meta": {
        "title": "WorldBox Debug Tools 官中术语对照表",
        "version": "1.0",
        "source": "resources.assets 官方简体中文 locale（语言代码 cz → zh-Hans）/ 官方英文 locale（en），提取结果见 zh_official.json / en_official.json",
        "source_files": ["glossary/zh_official.json", "glossary/en_official.json",
                          "glossary/extract_official_locales.py", "glossary/build_glossary.py"],
        "rule": "status=official 的译名必须能在 source_key 的官方文本中查到，且 zh_official 是官方中文全文的子串；"
                "status=recommended 表示官方没有对应词，recommended 为建议译法，不冒充官方。",
        "fields": ["id", "term_en", "sense", "category", "status", "zh_official", "source_key",
                   "source_en", "source_zh", "match", "recommended", "recommended_reason",
                   "related_keys", "note"],
        "total": len(entries),
    },
    "entries": entries,
}
(HERE / "glossary.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

from collections import Counter
print("entries:", len(entries), "| status:", dict(Counter(e["status"] for e in entries)),
      "| category:", dict(Counter(e["category"] for e in entries)))
print("written:", HERE / "glossary.json")

