# WorldBox Debug Tools 汉化：实机验证记录

- 验证时间：2026-12-17 02:30–02:35（Asia/Hong_Kong）
- 安装备份：`D:\DS Bot\worldbox-debug-cn\patch\backups\20261217-022932`
- 验证环境：用户保存并退出后安装；由 `worldbox.exe` 重新启动（新进程 pid 23508），游戏进入原存档，语言简体中文。

## 安装结果

| 文件 | 大小（bytes） | SHA-256 |
|---|---:|---|
| `worldbox_Data\resources.assets` | 116,473,392 | `afe9c678f52d11d893ae91fcacddc3a7e0d0493671c38b875d29abb597baab7a` |
| `worldbox_Data\Managed\Assembly-CSharp.dll` | 4,526,080 | `9595622956d6493283283f46f58744f9a311239e66da55574c9665beb4b0d9d2` |

安装后实测哈希与构建产物一致。备份含原版 `resources.assets`（116,472,640 bytes）与 `Assembly-CSharp.dll`（4,535,296 bytes）及 `backup_manifest.json`。

## 实机检查项

| 检查项 | 结果 | 证据 |
|---|---|---|
| 面板标题 `Debug Tools` → 「调试工具」 | 通过，中文正常渲染（无方框） | `01-general-overlay.png` |
| 分区 1/15 一般：标题/描述「一般 / 一般事项」、11 个按钮全中文 | 通过，按钮文字无溢出 | `01-general-overlay.png` |
| 分区 2/15 叠加调试文本：标题/描述与 16 个按钮 | 通过（前 6 个按钮在截图内可见） | `01-general-overlay.png` |
| 页签切换：调试箭头 / 地图 / 作弊 / 系统 | 通过，页签 tooltip 中文（官方已有） | `02`–`05` |
| 分区 3/15 箭头：三行标题/描述 + 15 个按钮 | 通过，8 字按钮未溢出 | `02-arrows.png` |
| 分区 6/15 路径、7/15 显示地图叠加层、8/15 有变动 | 通过 | `03-map-paths-display-dirty.png` |
| 分区 4/15 文明作弊：三行长描述 + 9 个按钮 | 通过 | `04-cheats.png` |
| 分区 10/15 格雷格、14/15 移动端、15/15 系统 | 通过；「系统——又名 SUStem」等标题/长句正常 | `05-greg-mobile-system.png` |
| 系统分区全部 27 个按钮滚动查看（含「添加职业管理跳过」「使用全局路径锁」「使用相机宽高比」等） | 通过，无溢出；滚到底部显示彩蛋「一个都抓不到」 | `06-system-bottom-catch.png` |
| 按钮点击功能：点击「显示军队附近数量」→ 按钮变红（开启）；再点一次 → 变灰（关闭） | 通过，说明 `UiDebugButton.Awake` 的 `Enum.Parse` 与点击切换逻辑正常，文字保持中文 | `07-button-toggle-on.png`、`08-button-toggle-off.png` |
| 日志检查：`Player.log` / `Player-prev.log` 中与补丁相关的异常（`DebugToolsI18n`、`MissingMethodException`、`NullReference`、`Enum.Parse` 等） | 0 条；仅有一条与本次无关的 `Discord.ResultException: InternalError` | 见玩家目录日志 |
| 字体回退 | 未启用 Noto 字体专项；Roboto 依赖运行时/OS 回退已能正常显示中文，无需改字体 | 各截图 |

## 未逐屏截图但已由资源回读/冒烟验证的部分

- 其余分区（5/15 光标高亮、9/15 其他内容、11/15 高亮显示单位职业、12/15 绘制单位市民职业、13/15 高亮显示其他内容）的标题/描述与按钮文字均已在 `resources.assets` 中逐对象写入并回读一致，按钮映射经 145/145 冒烟验证。
- `content_art`（美术内容 / 企鹅区）、`content_autotester`（自动检测程序 + 16 个标签）、`content_catch`、5 个 Actor/Building 模板标题：静态文本已写入并回读一致。
- 18 个补充的 `locales/cz/debug` key：已写入并回读一致（39 → 57 key），英文 `locales/en/debug` 逐字节未变。
- 未在实机逐屏目测这些页签（入口在页签列表下方需拖动），如出现个别文字溢出可按 `glossary/review_report.md` 第 5 节的缩短预案微调后重建。

## 回滚方式

```powershell
powershell -ExecutionPolicy Bypass -File "D:\DS Bot\worldbox-debug-cn\patch\rollback.ps1" -ConfirmGameClosed
```

需先退出游戏；默认恢复最近备份（`patch\backups\20261217-022932`），可用 `-BackupDir` 指定。
