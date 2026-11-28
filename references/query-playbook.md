# 查询编排与长文协议

本文件可单独使用。目的：按问题类型选择通道，并给出长文「先大纲、再定位、再按节抽取」的操作细节。不要第一步整文件读取长文。不要把四种通道的结果无差别拼成超长上下文。

配套阅读：`SKILL.md` 模块 1、2、4；命令以目标机器上的 `obsidian help <command>` 为准。

## 1. 四条通道，不要对齐堆积

| 通道 | 它回答什么 | 官方怎么查 | 做不到什么 |
| --- | --- | --- | --- |
| 全文搜索 | 哪些笔记里出现过这些词 / 标签 / 属性 / 任务 | 丑层 `search`、`search:context`；可能还有 Search 算子（待验证） | 近义但不共享字面的内容；有意连接但正文没重复关键词的邻居 |
| 链接图谱 | 作者显式连上的邻居、反向引用、断链、孤岛 | 一跳：`links` / `backlinks`；全库健康：`unresolved` / `orphans` / `deadends` | 可视化布局；默认的多跳 / 最短路径 / 桥接（需迭代或可选 eval） |
| Bases / 属性 | 符合这组字段条件的笔记列表 | 写 `.base` 是子层；`base:query` / `property:read` / `tags` 是丑层 | 语义相似；字段没写就不在结果里的深层论证 |
| 可选切块检索 | 意思相近的段落，即使没连上、也没共享关键词 | 官方默认不做 embedding；仅当约定入口可达 | 不能代替双链里的「有意连接」；不可达时必须降级 |

每种通道最多带有限条（建议每通道先不超过 8 条命中的正文片段），并标明来源通道。

## 2. 按问题类型选用

1. 先完成环境探测（见 `environment.md`），明确库与执行点。
2. **目录 / 状态 / 标签 / 已有 Base：** 先 `bases` 列出文件，再用 `base:query`（可加 `view=`）；或 `tags` / `tag` / `properties`。有合适视图就用，不要临时发明一套等价筛选，除非用户要新建 Base。`base:views` 即使加上 `file=` / `path=` 也会报 `Error: No active file`（帮助原文是「当前 Base 文件」）；不要为激活文件而去打开或改用户当前文件，改读该 `.base` 原文列出视图。库里几乎没有 Base 时，不要先造库结构，改走搜索 + 大纲 + 链接。
3. **这段话在哪、哪一节在讲、对长文提问：** 走第 3 节长文协议。
4. **和这篇相关的还有什么：** 找到入口后走 `graph.md` 的一跳；需要时再有限加跳。
5. **任务：** 用 `tasks` / `task`（可按 `todo` / `done` / `daily` 等过滤，以 `obsidian help tasks` 为准），不要全库读日记。
6. **单点字段：** `property:read`，不要读全文再「看 frontmatter」。别名用 `aliases`。
7. **字面与链接都不够，且可选层可达：** 才走 `optional-kbsearch.md`；命中仍按长文协议与一跳链接核对。
8. 列出文件或先判断体量：`files` / `folders` / `wordcount`。`recents` 有时可当入口，不可当作检索。

## 3. 长文定位协议（逐步）

对可能较长的笔记（超过约 200 行、`wordcount` 偏高，或长度不明）一律走本协议。禁止第一步 `obsidian read` 或把整份文件读进上下文。官方 `read` 只接受 `file=` / `path=`，**没有 `heading=`**，会读出整个文件。

### 3.1 判断体量

在目标机器上：

```text
obsidian vault="<库>" wordcount path="<文件>"
```

参数以 `obsidian help wordcount` 为准。也可以在子层可读时查看文件大小或行数，但仍不要把全文读进模型。

### 3.2 先拿大纲

```text
obsidian vault="<库>" outline path="<文件>" format=json
```

`format` 可为 `tree` / `md` / `json`（以帮助为准）。优先 json。可用 `total` 计标题数。已核实（Obsidian 1.15.1）：`format=json` 的条目含 `level`、`heading`、`line`；未见单独的偏移字段。仍以目标机器上的帮助为准。若某环境没有行号，按标题文本交给切片脚本即可。

### 3.3 在文件范围内定位相关行

```text
obsidian vault="<库>" search:context query="<查询>" path="<文件或所在文件夹>" format=json
```

输出一般为 grep 风格 `path:line: text`。用 `path=` 收窄，避免全库噪音。`limit=` / `case` 等以 `obsidian help search:context` 为准。

不要用 `search:open` 作为助手读结果的方法（那是打开应用内搜索视图给人看）。

### 3.4 只抽取命中的那一节

根据大纲与命中行，确定所属标题，然后只取「该标题到下一同级（或更高级）标题之前」，含子标题。

**优先（子层可读时）**，在**库所在机器**上运行本 Skill 附带脚本，避免把整篇长文读进模型再人工裁：

```text
python3 scripts/extract_section.py "<笔记路径>" "<标题文本>"
python3 scripts/extract_section.py --file "<笔记路径>" --heading "<标题文本>"
python3 scripts/extract_section.py --list "<笔记路径>"
```

说明：

- 脚本只使用 Python 3 标准库，UTF-8，Windows / Linux 均可。
- 标题可带或不带前导 `#`。重复标题默认取第一次出现，并向 stderr 警告；`--nth N` 选第几次，`--strict` 在重复时失败，`--level` 限定层级。
- 处理 ATX 标题；Setext 只认「上一行非空 + 紧随其后一行纯 `=` 或纯 `-`」。围栏代码块内的标题不作为结构；文件开头成对的 YAML frontmatter 不解析为标题。
- 引用块、列表项、表格里的标题兼容性不做保证。一节过长时脚本原样输出，由本协议第 3.5 步再切。
- 自带 `scripts/fixtures/` 下的小型样例与 `scripts/test_extract_section.py`，不要用真实库文件当测试夹具。

**若只能用 CLI、不能跑切片脚本：** 用若干次 `search:context`（必要时调整上下文窗口，以帮助为准）凑齐尽量小的行窗口。必须在回答里说明：官方 `read` 不能按节取，本次是降级窗口，可能略宽或略残。

### 3.5 一节仍然过长

继续按更小标题切，或只保留 `search:context` 命中行附近。不要退回整文件 `read`。

### 3.6 写入一节（仅当用户明确要求）

官方 `append` / `prepend` **有** `heading=`，可以把内容写到指定标题下。不要为了改一节而重写整文件，除非用户要求。`content=` 会转义 `\n` / `\t`；大约 4 KB 以上或含反斜杠的内容应直接写文件。先读 `obsidian help append` / `obsidian help prepend`。多库未确认不写。

## 4. 搜索用法与待验证项

文档写明的常用参数（仍以帮助为准）：`query=`（必填）、`path=`、`limit=`、`format=text|json`、`total`、`case`。

核心插件 Search 还支持更丰富的算子（精确短语、`OR`、排除、`file:` / `path:` / `tag:` / `section:`、属性 `[property:value]`、正则 `/.../` 等）。**CLI 的 `query=` 是否把同一套算子完整交给官方索引，待验证。** 不要把这些算子写成已证实的 CLI 能力。先用字面与短语；验收或实践确认后再作为常规手段。

多词短语的引号很容易被 shell 吃掉，结果会空。稳妥做法：

1. 先在目标机器上看 `obsidian version` 与 `obsidian help search`。
2. 按该机 shell 的规则为 `query=` 加引号，避免助手把引号写错。
3. 若库里明明有、命令却空：不要立刻全库 Grep 灌上下文；核对引号与安装器 / CLI 版本后，降级到子层、在已收窄的文件夹内搜索。

## 5. Bases、属性、标签、任务

- `bases` 列出库中 `.base` 文件；`base:query` 按 Base 与可选视图查询（可加 `view=`），`format` 可为 `json|csv|tsv|md|paths`，默认 json（以帮助为准）。`base:views` 列出的是**当前已激活**的 Base 的视图：帮助未列出可用的 `file=` / `path=`，实测传入后仍报 `Error: No active file`。不要为了列出视图而去打开或改用户当前文件；改用子层读取该 `.base` 原文（YAML 里的 `views` / `name` / `type`）。
- Bases 适合已经结构化的目录（按状态、标签、文件夹列出字段），不替代全文检索或可选语义检索。
- 新建或修改 `.base` 遵循官方 `obsidian-bases` Skill；v1 以查询为主，创建是次要路径，改之前要确认。
- `property:read` 只取一个字段；`tags` / `tag` 按标签收束；`tasks` 可 `verbose`（含行号）或 `ref=path:line` 定位，以帮助为准。

## 6. 与官方 Skills 的分工

本 playbook 不复述 Markdown / Bases 语法，也不抄 100+ 条命令帮助。语法用官方对应 Skill；命令索引见 `cli-index.md`。
