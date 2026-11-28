# 官方 CLI 任务索引

本文件可单独使用。目的：按任务指向应查阅的命令，而不是把 100+ 条帮助全文贴进上下文。实现与调用都以**目标机器上**的下面这条为准：

```text
obsidian help
obsidian help <command>
```

下面的分类来自 2026-11-28 官方 CLI 文档快照的目录，只作索引，不是冻结的命令表，也不是完整参数文档。官方 `obsidian-cli` Skill 同样写明：`obsidian help` 永远是最新的。不确定的参数不要编造，标为待验证或先查帮助。

Windows 上使用 `Obsidian.com`，不要用 `Obsidian.exe`。`vault=` 必须是第一参数。CLI 即使失败也常常返回退出码 0，必须读输出。不要安装 npm 包 `obsidian-cli`。

## 按任务查找

| 你要做的事 | 先看这些命令 | 查阅 |
| --- | --- | --- |
| 当前库 / 已知库 | `vault`、`vaults`；切换库仅 TUI：`vault:open` | `obsidian help vault`、`obsidian help vaults` |
| 判断笔记体量 | `wordcount` | `obsidian help wordcount` |
| 列文件或文件夹 | `file`、`files`、`folder`、`folders` | `obsidian help files`、`obsidian help folders` |
| 拿长文标题树 | `outline`（`format=tree\|md\|json`，可用 `total`） | `obsidian help outline` |
| 全库或限定路径搜索 | `search` | `obsidian help search` |
| 带行号的上下文搜索 | `search:context` | `obsidian help search:context` |
| 打开应用内搜索（给人看，不是给助手读结果） | `search:open` | `obsidian help search:open` |
| 按节读取 | 官方 `read` **没有** `heading=`；用 `outline` + `search:context` + 子层 `scripts/extract_section.py` | `obsidian help read`、`obsidian help outline` |
| 整文件读取（长文禁止作为第一步） | `read`（`file=` / `path=`） | `obsidian help read` |
| 按标题写入 | `append`、`prepend`（有 `heading=`） | `obsidian help append`、`obsidian help prepend` |
| 创建 / 打开 / 移动 / 重命名 / 删除 | `create`、`open`、`move`、`rename`、`delete` | 对应 `obsidian help <command>`。`rename` / `move` 应走 CLI 以便更新链接；`delete` 默认进回收站，不要轻易加 `permanent` |
| 出链 / 反向链接 | `links`、`backlinks` | `obsidian help links`、`obsidian help backlinks` |
| 断链 / 无入链 / 无出链（库健康） | `unresolved`、`orphans`、`deadends` | 对应 help。`orphans` 定义待验证 |
| 标签 | `tags`、`tag` | `obsidian help tags`、`obsidian help tag` |
| 属性 / 别名 | `properties`、`property:read`、`property:set`、`property:remove`、`aliases` | 对应 help。点查字段优先 `property:read` |
| 任务 | `tasks`、`task` | `obsidian help tasks`、`obsidian help task` |
| 已有 Base / 视图 / 查询 | `bases`、`base:query`；列出视图优先读 `.base` 原文 | 对应 help。`base:views` 不能靠 `file=` 指向文件，见下方已核实。新建条目是 `base:create`，属写入，须确认 |
| 日记 | `daily`、`daily:path`、`daily:read`、`daily:append`、`daily:prepend` | 对应 help。日常任务查询优先 `tasks`，不要全库读日记 |
| 模板 | `templates`、`template:read`、`template:insert` | 对应 help |
| 最近打开 | `recents` | `obsidian help recents`。可当入口，不可当作检索 |
| 随机笔记 | `random`、`random:read` | 非查询核心 |
| 版本、同步、发布 | `diff`、`history*`、`sync*`、`publish*` | 改远程或恢复历史须先确认；先 `obsidian help <command>` |
| 应用状态：书签、工作区、标签页、命令、快捷键 | `bookmarks`、`workspace*`、`tabs`、`commands`、`hotkeys` | 一般不作为知识查询入口 |
| 插件 / 主题 / 片段 | `plugins*`、`themes*`、`snippets*` | 安装、卸载、关闭限制模式须先确认。本 Skill 不授权安装社区插件 |
| 开发者工具 | `devtools`、`dev:*`、`eval` | 默认非查询路径。`eval` 须用户明确同意，见 `optional-advanced-graph.md` |
| CLI 自身 | `help`、`version` | 探测必用。`reload` / `restart` 须先确认，以免打断会话 |

创建 unique note 的 `unique` 属于写入场景，非查询核心。

## 已核实（仍以目标机器上的帮助为准）

- `outline format=json`：条目含 `level`、`heading`、`line`（Obsidian 1.15.1 实测；未见单独的偏移字段）
- `base:views`：帮助写的是当前 Base 文件，传入 `file=` / `path=` 仍报 `Error: No active file`。列出视图改读 `.base` 原文；查询本身用 `base:query`（可加 `view=`）

## 待验证（不要写成已证实能力）

先在目标机器上用对应 `obsidian help` 与只读抽样核实，再决定是否作为常规手段：

- `query=` 是否支持 `tag:`、`section:`、`[property:value]`、正则等官方 Search 算子
- `orphans` 是「无入链」还是「出入链都无」
- 多词短语在该机 shell 下的稳妥引号写法
- `eval` 的具体限制（同步执行、输出形态等）

## 完整命令名分类（仅索引，不附帮助正文）

- 通用：`help`、`version`、`reload`、`restart`
- Bases：`bases`、`base:views`、`base:create`、`base:query`
- 书签：`bookmarks`、`bookmark`
- 命令面板与快捷键：`commands`、`command`、`hotkeys`、`hotkey`
- 日记：`daily`、`daily:path`、`daily:read`、`daily:append`、`daily:prepend`
- 历史：`diff`、`history`、`history:list`、`history:read`、`history:restore`、`history:open`
- 文件与文件夹：`file`、`files`、`folder`、`folders`、`open`、`create`、`read`、`append`、`prepend`、`move`、`rename`、`delete`
- 链接：`backlinks`、`links`、`unresolved`、`orphans`、`deadends`
- 大纲：`outline`
- 插件：`plugins`、`plugins:enabled`、`plugins:restrict`、`plugin`、`plugin:enable`、`plugin:disable`、`plugin:install`、`plugin:uninstall`、`plugin:reload`
- 属性：`aliases`、`properties`、`property:set`、`property:remove`、`property:read`
- Publish：`publish:site`、`publish:list`、`publish:status`、`publish:add`、`publish:remove`、`publish:open`
- 随机：`random`、`random:read`
- 搜索：`search`、`search:context`、`search:open`
- Sync：`sync`、`sync:status`、`sync:history`、`sync:read`、`sync:restore`、`sync:open`、`sync:deleted`
- 标签：`tags`、`tag`
- 任务：`tasks`、`task`
- 模板：`templates`、`template:read`、`template:insert`
- 主题与片段：`themes`、`theme`、`theme:set`、`theme:install`、`theme:uninstall`、`snippets`、`snippets:enabled`、`snippet:enable`、`snippet:disable`
- 其它：`unique`、`vault`、`vaults`、`vault:open`、`web`、`wordcount`、`workspace`、`workspaces`、`workspace:save`、`workspace:load`、`workspace:delete`、`tabs`、`tab:open`、`recents`
- 开发者（默认非查询路径）：`devtools`、`dev:debug`、`dev:cdp`、`dev:errors`、`dev:screenshot`、`dev:console`、`dev:css`、`dev:dom`、`dev:mobile`、`eval`

若目标机器上的 `obsidian help` 与上表不一致，以目标机器为准。
