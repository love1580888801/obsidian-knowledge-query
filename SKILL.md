---
name: obsidian-knowledge-query
description: >
  编排查询已有的 Obsidian 知识库：长文先大纲再按节抽取、按双向链接做一跳（有限多跳）扩展、
  跨机器把官方 CLI 下发到库所在机器、可选检索不可用时必须降级。
  在需要查询或维护 Obsidian 库、定位长文章节、按链接展开相关笔记，或助手并不在库所在电脑上时使用。
  不替代官方 obsidian-cli、obsidian-markdown、obsidian-bases 等 7 个 Skills，而是在其上做查询编排。
  Use when querying or maintaining an Obsidian vault, locating a section in a long note,
  expanding related notes by wikilinks, or when the assistant is not on the vault's machine.
---

# Obsidian 知识库查询编排

本 Skill 是**查询编排层**，不是再写一本 CLI 手册，也不替代官方已发布的 7 个 Skills：

- 写 Obsidian Flavored Markdown、`.base`、JSON Canvas 的语法，用官方 `obsidian-markdown` / `obsidian-bases` / `json-canvas`
- 官方 CLI 的探测细节与命令帮助，用官方 `obsidian-cli`，并以目标机器上的 `obsidian help <command>` 为准
- Sync / Publish 的无界面工具、网页清洗、模板渲染，需要时用官方 `obsidian-headless` / `defuddle` / `knap`，不并入本 Skill

本 Skill 对准三件官方与多数社区 Skill 都偏弱的事：长文按节读取、跨机器路由与降级、把可选切块检索当作可关闭的一层。细节按需阅读 `references/`，不要把参考文件一次性全部读进上下文。

库路由由使用者配置或在会话中指定，**不要把某个库的绝对路径写进本文件或当作成套默认值**。

## 硬规则

1. **禁止第一步整文件读取长文。** 对可能较长的笔记（超过约 200 行、`wordcount` 偏高，或长度不明），禁止第一步就执行 `obsidian read` 或把整份文件读进上下文。先走「长文定位协议」。
2. **官方 `read` 没有 `heading=`。** 按节读取必须用子层切片（优先 `scripts/extract_section.py`）或用 `search:context` 的行窗口凑齐尽量小的一段，并如实说明局限。
3. **`vault=` 必须是 CLI 的第一个参数。** 放在后面会被忽略，可能打到错误的库。正确形态：`obsidian vault="<库名或路径>" <command> ...`。
4. **Windows 使用 `Obsidian.com`，不要用 `Obsidian.exe`。** 前者才是官方 CLI Skill 写明的终端重定向器。候选还包括 PATH 里的 `obsidian`。不要安装同名 npm 包 `obsidian-cli`。
5. **跨机器：命令下发到库所在机器，禁止去连那台机器的 `127.0.0.1`。** 若助手当前执行点不是库所在机器（例如助手在另一台电脑上），不得把该机的 localhost 服务误当成本地可达；需要 CLI 或读库文件时，把命令下发到库所在机器执行。
6. **禁止把打开关系图谱 UI 当作查询步骤。** 也不要把「打开应用内搜索」或 `search:open` 当成助手读取结果的方法。可查询的是笔记里的 `[[双向链接]]`、反向链接和元数据。
7. **`eval` 默认关闭。** 未得到用户明确同意前，不得执行 `eval`、reload、restart，也不得安装或卸载插件与主题。
8. **Dataview、Smart Connections、社区 MCP 默认关闭。** 本 Skill 不授权安装社区插件或 MCP。官方 MCP 若尚未可安装，不要用第三方 MCP 顶上。
9. **可选检索（kbsearch 一类）探测失败必须降级。** 只检查预先约定的可选入口是否可达；不可达就关闭该层，改用官方搜索 / 大纲 / 按节抽取 / 一跳链接，并一句说明。禁止扫描端口碰运气，禁止把未约定的部署细节写入命令或回复。
10. **CLI 即使失败也常常返回退出码 0。** 必须阅读输出再判断成败，不能只看退出码。
11. **多库时禁止在未确认的库里写入。** 用户已指定则用指定库；否则列出已知库并在多库时询问。
12. **不确定的 CLI 参数不要编造。** 以目标机器上的 `obsidian help <command>` 为准，并在参考文件中标注「待验证」项。

## 三层能力与路由

必须严格区分，不要把官方 CLI 说成「完全不依赖服务」。

| 层 | 名称 | 何时可用 | 能做什么 | 做不到什么 |
| --- | --- | --- | --- | --- |
| 子 | 库文件夹与文件格式 | 助手能在**库所在机器**上看到并读取该库文件 | 按标题切片、解析 `[[wikilink]]`、读 frontmatter / `.base` 原文 | 官方全库搜索索引、未解析链接、按别名解析、跑 Bases 公式得到当前结果集 |
| 丑 | 官方桌面 CLI | 桌面端 Obsidian 开着、CLI 已注册，且命令在**能连上该 Obsidian 实例的那台机器**上执行 | `search` / `search:context`、`outline`、`links` / `backlinks`、`base:query`、`tags` / `property:read` / `tasks`、`wordcount` 等 | 官方 `read` 不能按节取；没有一次按跳数遍历或最短路径的专用命令；不解决跨机器 localhost |
| 寅 | 可选独立服务或工具 | 仅当预先约定的可选入口探测成功，或用户明确要求并具备依赖时 | 例如切块 + 融合检索（可选）；Headless 只做 Sync / Publish，不替代桌面 CLI 检索 | 不是默认路径；探测失败必须降级；Headless 不提供搜索索引 |

路由：优先用当前已探测到的最高合适层。丑层适合索引型查询；子层负责按节抽取与在 CLI 不可用时的降级；寅层默认关闭。四种通道（搜索、链接、Bases / 属性、可选语义切块）不要无差别拼成超长上下文，每种只带有限条并标明来源。详见 [references/environment.md](references/environment.md) 与 [references/query-playbook.md](references/query-playbook.md)。

## 环境探测（模块 0）

每次新的库查询会话，先形成一张路由表，再查询。顺序：

1. **明确目标库。** 用户已指定则用指定库；否则用丑层 `vaults` / `vault`（若 CLI 可用）或请用户指定。`vault=` 必须放在 CLI 第一参数。
2. **判断「这条命令将在哪台机器上执行」。** 执行点就是库所在机器且 Obsidian 已开，优先丑层。执行点不是库所在机器时，把命令下发过去，禁止在助手自己这边连 `127.0.0.1` 去「找 CLI 或可选检索」。
3. **探测 CLI。** 在目标机器上对候选可执行文件跑 `version` / `help`（Windows 含 `Obsidian.com` 与 PATH 里的 `obsidian`）。失败则说明如何在「设置 → 常规」打开 Command line interface，不要安装 npm `obsidian-cli`，也不要改用户设置（除非用户同意）。
4. **探测子层。** 目标库文件夹是否可读。可读则可按节抽取、解析 wikilink，即使 CLI 暂时失败。
5. **探测可选检索。** 只对预先约定的可选入口做一次轻量可达检查。不可达就关闭寅层。禁止扫描端口，禁止记录或输出超出约定的部署信息。
6. **写下本次路由表：** CLI 可用 / 仅文件 / 仅可选检索 / 都不可用则停下来告诉用户缺什么。

探测步骤的操作说明见 [references/environment.md](references/environment.md)。

## 查询编排（模块 1）

按问题类型选通道，细节见 [references/query-playbook.md](references/query-playbook.md)：

- 目录型、状态型、已经有 Base 的：先 `bases` 列出文件，再用 `base:query`（可加 `view=`），或 `tags` / `properties`；有合适视图就用，不要临时发明一套等价筛选（除非用户要新建 Base）。`base:views` 的帮助写的是当前 Base 文件，传入 `file=` / `path=` 仍会报 `No active file`；不要为激活文件而去打开或改用户当前文件，改读该 `.base` 原文列出视图
- 找段落、对长文提问：走长文定位协议（模块 2）
- 「和这篇相关的还有什么」：走图谱一跳（模块 3），需要时再有限加跳
- 字面与链接都不够，且可选层探测成功：才走可选切块检索；命中仍按模块 2 / 3 核对
- 任务用 `tasks`，不要全库读日记

推荐配合顺序：先定位库与执行点 → Bases / 标签 / 属性（若问题是目录或状态）→ `search:context` + `outline` + 按节抽取（若问题是段落或章节）→ `links` / `backlinks` 带上有意连接的邻居 → 仅在前几步不够且可选层可用时才用语义切块。

## 长文定位协议（模块 2）

这是本 Skill 相对官方 `obsidian-cli` 最需要写死的工作流。

1. 可先 `wordcount` 或看文件大小，确认体量。禁止第一步 `obsidian read` 或整文件读入。
2. 先 `outline`（优先 `format=json`）拿标题树。已核实（Obsidian 1.15.1）：json 含 `level`、`heading`、`line`。仍以目标机器上的 `obsidian help outline` 为准；若某环境没有行号，按标题文本交给切片脚本即可。
3. 用 `search:context` 并加 `path=` 限定到该文件或所在文件夹，定位相关行。输出一般为 `path:line: text`。
4. **只抽取命中标题所属的那一节**（含子标题，到下一同级标题之前）：
   - 子层可读写文件时，在**目标机器**上按标题切片，优先使用本 Skill 的 `scripts/extract_section.py`，避免把整篇长文读进模型再「人工裁」
   - 若只能用 CLI，则用 `search:context` 的行上下文凑齐尽量小的窗口，并说明官方 `read` 不能按节取
5. 若一节仍然过长，继续按更小标题切，或只取 `search:context` 命中附近。
6. 写入可用 `append` / `prepend` 的 `heading=`；不要为了改一节而重写整文件，除非用户要求。注意官方文档：`content=` 会转义 `\n` / `\t`，大约 4 KB 以上或含反斜杠的内容应直接写文件，不要走 `content=`。

`search` / `search:context` 的 `query=` 是否完整支持官方 Search 算子（`tag:`、`section:`、`[property:value]`、正则等）**待验证**。先用字面与短语查询；多词短语的引号容易被 shell 吃掉，失败时查看 `obsidian help search`，再降级到子层文件搜索，不要立刻全库 Grep 灌进上下文。

切片脚本用法见 [references/query-playbook.md](references/query-playbook.md)。在目标机器上：

```text
python3 scripts/extract_section.py "<笔记的绝对或库内路径>" "<标题文本>"
python3 scripts/extract_section.py --list "<笔记路径>"
```

脚本只处理本地 Markdown 文件，不替代 CLI 搜索。

## 一跳图谱（模块 3）

默认一跳，多跳有限。细节见 [references/graph.md](references/graph.md)。

- 对入口笔记执行 `links` 与 `backlinks`（建议 `format=json`，需要时加 `counts`）。这是「作者显式连上的邻居」，不是向量相似，也不是打开图谱 UI。
- 需要邻居正文时，对邻居再走模块 2，不要整文件读所有邻居。默认每侧最多列出 8 条带摘要的邻居，超出只列标题。
- 多跳：默认用官方命令迭代，默认跳数 2，最大由用户指定（建议未经指定不要超过 3）。每跳只保留新出现的节点，防止爆炸。不要把整库邻接表倒进上下文。
- `unresolved` / `orphans` / `deadends` 用于库健康，不用于日常问答扩写。`orphans` 帮助页写的是「没有入链」；社区有的把它说成「出入链都无」，**待验证**后按实测写进回答，不要把仍有出链的笔记叫成孤岛。
- 多跳、最短路径、桥接、枢纽统计没有官方专用命令。默认不要用 `eval`。高级层见 [references/optional-advanced-graph.md](references/optional-advanced-graph.md)，须用户明确同意且必须有输出上限。

子层可解析笔记里的出链作降级；反向链接在没有索引时需要扫描，成本更高，应限制范围并说明局限。

## Bases 与元数据（模块 4）

- 先 `bases` 看库里已有哪些目录，有合适的视图就 `base:query`（可加 `view=`），不要先造一套库结构。列出视图时不要依赖 `base:views` 的 `file=` / `path=`（会报没有当前文件），改读 `.base` 原文。库里几乎没有 Base 时，v1 仍以搜索 + 大纲 + 链接为主。
- 单点字段用 `property:read`，不要读全文再「看 frontmatter」。标签用 `tags` / `tag`。
- 新建或修改 `.base` 文件遵循官方 `obsidian-bases` Skill；v1 以查询已有 Base 为主，创建是次要路径，改之前要确认。

## 写入与安全闸（模块 5）

默认可做（只读查询）：

- 搜索、大纲、按节读、一跳链接、只读属性 / 标签 / 任务、`base:query`、`wordcount`、列文件

仅在用户明确要求时：

- 追加到指定标题、创建新笔记、改一个属性、切换一项任务

必须先确认（用户明确同意之前不得执行）：

- 永久删除（`delete` 默认进回收站，不要轻易加 `permanent`）
- 历史恢复、发布 / 取消发布
- 安装或卸载插件与主题、关闭限制模式
- `eval`、`reload` / `restart` 应用

另外：`rename` / `move` 应走 CLI，以便更新链接；多库未确认不写；本 Skill 不授权安装社区插件或 MCP。

## 可选层与降级（模块 6）

默认全部关闭，探测到且确有需要才打开。

- **可选切块检索（kbsearch 一类）：** 只在预先约定的可选入口探测成功时，作为「切块 + 融合检索」入口。返回的是段落级线索，随后仍按模块 2 / 3 核对。不可用时必须降级并一句说明，不得重试其它 localhost 端口来碰运气，不得把相似度说成「官方知识图谱」。说明见 [references/optional-kbsearch.md](references/optional-kbsearch.md)。
- **Headless、Smart Connections、Dataview、社区 MCP、`eval` 图算法：** 只在参考文件写清依赖与风险，不作为默认路径。Headless（`ob`）只同步和发布，不替代桌面 CLI 的检索；同一设备同一库不要同时开桌面 Sync 与 Headless Sync。

## v1 明确不做什么

- 不安装、不对接第三方 MCP 或社区插件
- 不发布仓库、不写推广文案
- 不做「比 Local REST API 更全的官方级 MCP」
- 不把 LLM Wiki 流水线、论文工作流、Canvas 生成、插件开发并入本 Skill
- 不固化个人库绝对路径、账户信息，或任何超出约定的检索服务细节

## 参考文件（按需打开，只向下深一层）

- [references/environment.md](references/environment.md) — 探测 CLI / 库 / 文件访问 / 可选服务；跨机器路由
- [references/query-playbook.md](references/query-playbook.md) — 通道选用顺序、长文协议细节、切片脚本
- [references/graph.md](references/graph.md) — 一跳官方命令；有限多跳迭代；不要打开图谱 UI
- [references/optional-kbsearch.md](references/optional-kbsearch.md) — 可选检索：约定入口、失败降级
- [references/optional-advanced-graph.md](references/optional-advanced-graph.md) — 可选 `eval` 图算法，默认关，须用户同意
- [references/cli-index.md](references/cli-index.md) — 按任务指向 `obsidian help <command>`
- [references/acceptance.md](references/acceptance.md) — 真实环境验收清单
