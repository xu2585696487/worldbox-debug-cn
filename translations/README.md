# translations/ 输入格式（给译文 Bot）

补丁构建脚本读取 `translations/*.json`（按文件名排序；`*.md` 忽略）。可放多个文件，后加载的文件覆盖相同 key。文件名或 `_meta.sample=true` 标记为 sample 的文件优先级最低（先加载，非 sample 可覆盖它），方便先保留第一轮样例、再逐步合入正式译文。

推荐格式：

```json
{
  "_meta": { "locale": "zh-CN" },
  "buttons": {
    "FastSpawn": "快速生成"
  },
  "static": {
    "190746": "通用\n一些通用设置"
  },
  "locale": {
    "cz": {
      "actor": "实体",
      "change_sex": "切换性别"
    }
  }
}
```

规则：

- `buttons` 的 key 必须是 **DebugOption 枚举名 / 按钮 GameObject 名**（如 `FastSpawn`，不是 `Fast Spawn`，也不要带空格）。只能使用 `inventory/debug_texts.json` 里 `enum_coverage.in_panel == true` 的 145 个名字；拼错会构建失败。
- `static` 的 key 可以是：
  - `Text path_id`（字符串，例如 `"190746"`，即 `content_general/TitleBG/TEXT_TITLE`）；或
  - 清单里的 `semantic_id`（例如 `"section.content_general.title"`、`"panel.title"`）。
- 分区标题与描述在同一个 Text 中，用 `\n` 分隔：`General\nfor general things`。翻译时请用 `inventory/debug_texts.md` 中该分区的 `title_text`，保留换行（名称一行，描述另起一行）。
- **不要**把按钮英文 prefab 文本（`Fast Spawn`）填进 `buttons`：运行时 `UiDebugButton.Start()` 会用枚举名覆盖它，按钮显示文本由 `buttons` 字典翻译。
- 不建议把 `static` 指向按钮 prefab 的 Text path_id（如 230894）：那只是 prefab 占位文本，会被 `Start()` 覆盖，对游戏内显示无效（构建时会给 warning）。
- 值必须是字符串，不能为空；键名区分大小写。
- 可选：`inventory/debug_texts.json` 的 `texts[]` 里每个 Text 都有 `text_id`、`semantic_id`、`role`、`path`、`text`，译文可按它逐条登记。
- `locale`（顶层可选字段）只允许 `{"cz": {...}}`（简体中文，locale 代码 `cz`；其它语言代码会直接报错）。`cz` 里的 key 只能是清单 `runtime_localized_keys` 中 `missing_in_zh_cn == true` 的 18 个缺失运行时 key（`actor`、`actor_description`、`building`、`building_description`、`idle_adult`、`idle_child`、`walk_adult`、`walk_child`、`swim_adult`、`swim_child`、`random_kingdom_colors`、`random_skin_colors`、`change_sex`、`unban_all_signals`、`clear_all_achievements`、`clear_all_progress`、`unlock_all_achievements`、`unlock_all_progress`）；未知 key 或空值会构建失败。
- `locale["cz"]` 的条目由补丁**追加**到 `resources.assets` 的 `locales/cz/debug` TextAsset（path_id 9881）JSON 末尾，原有 39 条及顺序不变；若该文件已含同名 key，构建会报错而不会覆盖。`locales/en/*` 与其它语言不改。
- 若 `static` 要指向 Actor/Building 的重复模板标题（它们没有独立 semantic_id），直接用 `Text path_id`：`244882`、`254900`、`224618`、`222144`（Actor 模板标题）和 `219611`（Building 模板标题）。
- 已有中文的运行时 key（`tab_debug_*`、`search_by_asset_id`、`tip_development_menu` 等 19 个）在官方 `locales/cz/*` 中已存在，不需要也不应写进 `locale`；清单第 6 节有完整列表。

兼容简写：如果 JSON 顶层没有 `buttons`/`static`/`locale`，脚本会把“key 是枚举名”的条目当按钮，把“key 是 Text path_id 或 semantic_id”的条目当静态文本，其余 key 报错（简写不支持 `locale`）。

构建：`patch\apply.ps1 -Rebuild`（默认只写入 `patch\stage`，不会碰游戏目录；构建日志会列出被忽略/覆盖的条目）。
