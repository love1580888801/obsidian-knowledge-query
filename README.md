# obsidian-knowledge-query

一套可重用的 **Obsidian 知识库查询编排 Skill**。给已经能使用官方 Skills / 官方 CLI 的助手，补上长文按节读取、跨机器路由与降级、以及可选切块检索的关闭与降级规则。

Skill 名称：`obsidian-knowledge-query`（短横线小写，与 Agent Skills 规范一致）。

## 这是什么

助手查询已有的 Obsidian 库时，容易犯几件事：一上来把长文整份读进上下文；把关系图谱界面当成查询步骤；人在另一台电脑上，却去连库所在机器的 `127.0.0.1`。本 Skill 把这些写成硬规则，并按「子 / 丑 / 寅」三层路由：

- **子：** 只要能在库所在机器上看到库文件夹，就能按标题切片、解析双向链接
- **丑：** 桌面端 Obsidian 开着、且命令下发到能连上该实例的机器时，使用官方 CLI 搜索、大纲、出链与反向链接、Bases 查询等
- **寅：** 预先约定的可选检索等独立服务；探测失败必须降级，禁止扫描端口碰运气

主说明是 `SKILL.md`，细节按需见 `references/`，按节抽取脚本在 `scripts/`。主文件只保留硬规则与编排，体积按规范控制在 500 行以内。

## 不替代官方 7 个 Skills

本目录是**编排层**，不要用它替换或覆盖已经安装的官方 Skills：

| 官方 Skill | 继续用它做什么 |
| --- | --- |
| `obsidian-markdown` | 写 Obsidian Flavored Markdown |
| `obsidian-bases` | 编写 `.base` 的语法与视图 |
| `json-canvas` | 编写 JSON Canvas |
| `obsidian-cli` | 官方 CLI 的探测与命令惯例，并以 `obsidian help` 为准 |
| `obsidian-headless` | 无桌面端时的 Sync / Publish（v1 不自动启用） |
| `defuddle` / `knap` | 网页清洗与模板渲染（与「查已有库」无关，需要时用官方 Skill） |

官方 MCP 若尚未发布，本 Skill 也不用第三方 MCP 去顶替。

## 如何把这个文件夹当作 Skill 装给助手

本仓库（或本文件夹）目前就是一套 Skill 源文件，由使用者自行交给助手。不要在未决定前，把它写进某个助手的全局 Skills 库，也不要覆盖官方那 7 个 Skills。

通用做法：

1. 保持文件夹名称 `obsidian-knowledge-query`，内含 `SKILL.md`、`references/`、`scripts/`。
2. 按目标助手的 Skills / Connectors / 项目技能目录规则，把**这整个文件夹**放进该助手会加载 Skill 的位置（用户级或某个工作区级均可，取决于该助手的支持方式）。
3. 确认助手能读到 `SKILL.md` 的 `name` 与 `description`（用于判断何时启用），并在启用时能按需打开 `references/` 与调用 `scripts/`。
4. **库路由由使用者配置或在会话中指定，不写进 `SKILL.md`。** 不要把个人库的绝对路径、机器名或账户写进本目录后当作默认值分发。
5. 若助手需要在库所在机器上跑官方 CLI 或切片脚本，请保证该机器已按官方文档打开 CLI（设置 → 常规 → Command line interface），且 Windows 使用 `Obsidian.com` 而不是 `Obsidian.exe`。切片脚本需要 Python 3（仅标准库）。
6. 同一助手可以同时安装官方 7 个 Skills 与本 Skill：本 Skill 负责查询编排，语法与 CLI 惯例仍听从官方。

不同助手的具体菜单名称不同，以该助手自己的「安装 Skill / 添加本地 Skill」说明为准。本 README 不假定某一种发布渠道。

## v1 范围

做：

- 环境探测与跨机器路由（命令下发到库所在机器；禁止误连对方的 `127.0.0.1`）
- 长文协议：先 `outline`，再 `search:context`，再按节抽取；禁止第一步整文件 `read`
- 附带 `scripts/extract_section.py`（UTF-8，标准库，Windows / Linux）
- 一跳图谱（`links` / `backlinks`）与有限跳数迭代；不打开图谱 UI
- 查询已有 Bases、标签、属性、任务
- 写入与破坏性操作的安全闸
- 可选切块检索：仅当预先约定的入口可达才用，失败必须降级

不做：

- 安装或对接第三方 MCP、社区插件（Dataview、Smart Connections、Local REST API 等默认关闭）
- 做一个完整的、与官方路线图对标的 MCP
- 把 LLM Wiki 流水线、论文工作流、Canvas 生成、插件开发并入本 Skill
- 固化个人库绝对路径、账户信息，或任何超出约定的检索服务细节
- 默认启用 `eval`、Headless、或任何会改应用状态的开发者命令
- 修改使用者的知识库内容（本 Skill 只提供方法；写入须用户明确要求）

验收清单见 [references/acceptance.md](references/acceptance.md)，需要在真实环境跑，不能只读文本。

## 目录

```text
obsidian-knowledge-query/
  README.md
  SKILL.md
  references/
    environment.md
    query-playbook.md
    graph.md
    optional-kbsearch.md
    optional-advanced-graph.md
    cli-index.md
    acceptance.md
  scripts/
    extract_section.py
    test_extract_section.py
    fixtures/
      sample.md
      edges.md
```

切片脚本自检（在本目录下）：

```text
python3 scripts/test_extract_section.py
python3 scripts/extract_section.py --help
```

## 不确定时怎么办

官方 CLI 参数以目标机器上的 `obsidian help <command>` 为准，不要编造。已核实与仍标为「待验证」的事项见 `references/cli-index.md` 与 `references/acceptance.md`（例如搜索算子、`orphans` 的精确定义）。
