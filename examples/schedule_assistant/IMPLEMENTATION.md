# schedule_assistant 实现说明

本文档用于说明 `examples/schedule_assistant` 课程原型项目在当前阶段的实现方式、关键设计、联调过程与局限，适合作为课程作业提交材料和答辩讲解参考。

## 1. 项目目标

本项目的目标是基于 NexAU 框架实现一个最小可运行的“个人日程助手”原型，支持以下核心能力：

- 新增日程
- 修改日程
- 查询日程
- 从 markdown 笔记中提取候选日程事项

项目原则是：

- 优先可运行
- 优先简单清晰
- 优先便于课程展示和后续扩展

因此本项目没有引入数据库 ORM、飞书 API、提醒系统、复杂记忆管理或复杂时间推理。

## 2. 相比最初骨架的关键改动

项目从最初的空骨架逐步演进到当前状态，关键改动包括：

### 2.1 项目骨架初始化

最初先搭建了一个最小的 NexAU 示例项目结构，包含：

- `main.py`
- `configs/agent.yaml`
- `prompts/system_prompt.md`
- `schedule_assistant/` Python 包
- `.env.example`
- `requirements.txt`
- `README.md`

这一阶段的目标是让项目能够按标准方式安装、配置和启动。

### 2.2 本地 JSON 存储层

新增了基于本地 JSON 文件的轻量持久化实现，使用：

- `data/calendar.json`
- `schedule_assistant/storage.py`
- `schedule_assistant/models.py`

这样可以在不引入数据库的前提下完成日程数据保存和读取，满足课程原型要求。

### 2.3 CRUD 工具实现

实现了 3 个核心工具函数：

- `add_schedule`
- `update_schedule`
- `query_schedule`

这些工具统一放在：

- `schedule_assistant/tools/schedule_tools.py`

并补充了对应的 NexAU YAML 工具定义：

- `tools/add_schedule.tool.yaml`
- `tools/update_schedule.tool.yaml`
- `tools/query_schedule.tool.yaml`

### 2.4 markdown 候选提取工具

新增了：

- `parse_markdown_schedule`

该工具采用简单规则匹配方式，从 markdown 列表项或含有日期、时间、截止、会议、汇报、答辩、提交等关键词的行中提取候选事项。

同时新增了：

- `tools/parse_markdown_schedule.tool.yaml`
- `data/notes.md`

用于演示从 markdown 笔记中提取候选日程的流程。

### 2.5 Agent 工具接入

完成了 NexAU Agent 与 4 个工具的接入：

- `add_schedule`
- `update_schedule`
- `query_schedule`
- `parse_markdown_schedule`

对应配置位于：

- `configs/agent.yaml`

此后项目从“只有工具函数”升级为“自然语言驱动 Agent 自动调工具”的完整原型。

### 2.6 prompt 优化

多次优化了：

- `prompts/system_prompt.md`

主要目的有两个：

1. 明确不同用户意图对应的工具调用策略
2. 降低真实 LLM 场景下工具调用不稳定的问题

重点优化过的场景包括：

- markdown 提取后先展示候选项，再确认单条写入
- 修改日程时如果已给出 `schedule_id` 和更新字段，应直接调用 `update_schedule`

### 2.7 MiniMax Anthropic 兼容配置与端到端测试修复

在真实 API 联调过程中，发现当前 `.env` 使用的是：

- `LLM_API_TYPE=anthropic_chat_completion`
- `LLM_MODEL=MiniMax-M2.5`
- `LLM_BASE_URL=https://api.minimaxi.com/anthropic`

最初 `agent.yaml` 中固定使用 `tool_call_mode: openai`，在真实 Anthropic 兼容接口下会导致 400 `invalid params`。

为此做了一个最小修复：

- 在 `schedule_assistant/agent.py` 中，根据 `llm_config.api_type` 自动切换 `tool_call_mode`
  - Anthropic 兼容接口使用 `anthropic`
  - 其余情况使用 `openai`

同时，为了解决 Windows 控制台在真实 LLM 输出中遇到 emoji 或特殊字符时的编码问题，又对：

- `schedule_assistant/__main__.py`

增加了 `_safe_print()` 输出兜底逻辑。

这两个修复都属于“为了真实环境可运行”的最小修复，而不是新功能。

## 3. 整体架构

当前项目可以概括为 4 层：

### 3.1 入口层

- `main.py`
- `schedule_assistant/__main__.py`

负责：

- 启动命令行交互
- 加载 Agent
- 接收用户输入
- 输出模型回复

### 3.2 Agent 配置层

- `configs/agent.yaml`
- `prompts/system_prompt.md`
- `schedule_assistant/agent.py`

负责：

- 定义模型配置
- 定义工具列表
- 定义系统提示词
- 构建 NexAU Agent 实例

### 3.3 工具层

- `schedule_assistant/tools/schedule_tools.py`
- `tools/*.tool.yaml`

负责：

- 新增日程
- 修改日程
- 查询日程
- markdown 候选提取

### 3.4 数据层

- `schedule_assistant/models.py`
- `schedule_assistant/storage.py`
- `data/calendar.json`

负责：

- 定义日程数据结构
- 管理本地 JSON 文件读写
- 提供异常处理与基本校验

## 4. 主要文件结构说明

```text
examples/schedule_assistant/
├─ .env.example
├─ README.md
├─ IMPLEMENTATION.md
├─ requirements.txt
├─ main.py
├─ configs/
│  └─ agent.yaml
├─ data/
│  ├─ calendar.json
│  └─ notes.md
├─ prompts/
│  └─ system_prompt.md
├─ tools/
│  ├─ add_schedule.tool.yaml
│  ├─ update_schedule.tool.yaml
│  ├─ query_schedule.tool.yaml
│  └─ parse_markdown_schedule.tool.yaml
└─ schedule_assistant/
   ├─ __init__.py
   ├─ __main__.py
   ├─ agent.py
   ├─ models.py
   ├─ settings.py
   ├─ storage.py
   └─ tools/
      ├─ __init__.py
      └─ schedule_tools.py
```

## 5. 各功能如何实现

### 5.1 新增日程

用户通过自然语言表达新增需求，例如给出标题、开始时间、结束时间、说明等。

Agent 根据系统提示词判断这是“新增日程”场景，调用：

- `add_schedule`

工具内部会：

1. 校验必填字段
2. 自动生成 `id`
3. 自动生成 `created_at` 和 `updated_at`
4. 读入 `calendar.json`
5. 追加新日程
6. 写回 `calendar.json`

### 5.2 修改日程

修改流程依赖：

- `schedule_id`

这是当前原型中定位已有日程的唯一关键字段。

当用户给出 `schedule_id`，并至少给出一个更新字段时，Agent 应调用：

- `update_schedule`

工具内部会：

1. 校验 `schedule_id`
2. 过滤出需要更新的字段
3. 在现有日程列表中找到对应 id
4. 更新对应字段
5. 刷新 `updated_at`
6. 写回 `calendar.json`

### 5.3 查询日程

查询由：

- `query_schedule`

完成。当前支持的查询条件包括：

- `schedule_id`
- `title`
- `source`
- `start_time_from`
- `start_time_to`
- `limit`

这是一个轻量过滤逻辑，主要用于课程原型演示，不做复杂索引优化。

### 5.4 markdown 候选提取

markdown 候选提取由：

- `parse_markdown_schedule`

完成。该工具支持：

- 直接传入 `markdown_content`
- 传入 `file_path` 自动读取文件

解析策略采用规则匹配：

- 识别 markdown 列表项
- 识别日期模式，如 `2026-03-15`
- 识别时间点或时间范围，如 `09:00-10:00`
- 识别关键词，如“截止”“会议”“汇报”“答辩”“提交”等

输出结果中每个候选项包含：

- `title`
- `start_time`
- `end_time`
- `description`
- `source=markdown`

## 6. 各工具的输入输出和逻辑

### 6.1 add_schedule

输入：

- `title`
- `start_time`
- `end_time`
- `description`
- `source`

输出：

- `success`
- `message`
- `schedule`

逻辑：

- 校验必填字段
- 创建新日程
- 写入 JSON

### 6.2 update_schedule

输入：

- `schedule_id`
- 可选更新字段：
  - `title`
  - `start_time`
  - `end_time`
  - `description`
  - `source`

输出：

- `success`
- `message`
- `schedule`

逻辑：

- 校验 `schedule_id`
- 查找已有日程
- 更新指定字段
- 写回 JSON

### 6.3 query_schedule

输入：

- `schedule_id`
- `title`
- `source`
- `start_time_from`
- `start_time_to`
- `limit`

输出：

- `success`
- `message`
- `count`
- `schedules`

逻辑：

- 读取全部日程
- 根据条件过滤
- 返回匹配结果

### 6.4 parse_markdown_schedule

输入：

- `markdown_content`
- `file_path`

输出：

- `success`
- `message`
- `file_path`
- `count`
- `items`

逻辑：

- 读取 markdown 内容
- 对每一行做规则解析
- 生成候选日程列表
- 不直接写入 `calendar.json`

## 7. Agent 如何调用工具

当前 Agent 通过：

- `configs/agent.yaml`

注册工具，并通过：

- `prompts/system_prompt.md`

约束不同场景的工具调用策略。

当前调用策略如下：

- 新增日程 -> `add_schedule`
- 修改日程 -> `update_schedule`
- 查询日程 -> `query_schedule`
- 从 markdown 提取候选项 -> `parse_markdown_schedule`

这意味着工具并不是由用户手动调用，而是由 Agent 在理解自然语言之后自动选择调用。

## 8. markdown 候选提取和确认写入流程

当前项目将“提取候选项”和“正式写入日历”分成两个步骤：

### 第一步：提取

用户说：

- “请根据 data/notes.md 提取候选日程”

Agent 调用：

- `parse_markdown_schedule`

返回候选事项列表。

### 第二步：确认

用户说：

- “我确认第 1 条候选事项，请帮我写入日历”

Agent 不新增桥接工具，而是直接复用已有候选项信息，再调用：

- `add_schedule`

完成写入。

这种设计的好处是：

- 简单
- 清晰
- 安全边界明确
- 便于答辩中解释“为什么不自动全量导入”

## 9. 本地持久化如何实现

本项目没有使用数据库，而是采用本地 JSON 文件持久化：

- 文件路径：`data/calendar.json`

主要特点：

- 当文件不存在时，自动初始化为空列表结构
- 所有日程按统一结构保存
- 每次新增或修改后都写回文件

数据结构包含：

- `id`
- `title`
- `start_time`
- `end_time`
- `description`
- `source`
- `created_at`
- `updated_at`

这对课程原型来说足够，同时代码成本低、便于展示。

## 10. 真实 API 联调时遇到的问题与修复

### 10.1 工具路径解析问题

问题：

- `agent.yaml` 中最初使用了错误的相对路径
- 导致工具 YAML 文件无法加载

修复：

- 将 `system_prompt` 和 `tools` 的路径统一修正为相对于 `configs/` 目录的正确路径

### 10.2 Anthropic 兼容接口与 tool_call_mode 不匹配

问题：

- 当前 `.env` 使用的是 Anthropic 兼容接口
- 最初配置中固定使用 `tool_call_mode: openai`
- 在真实请求中产生 400 `invalid params`

修复：

- 在 `schedule_assistant/agent.py` 中根据 `api_type` 动态切换 `tool_call_mode`

当前逻辑：

- `anthropic_chat_completion` -> `anthropic`
- 其他 -> `openai`

### 10.3 Windows 控制台编码问题

问题：

- 真实模型回复中可能包含 emoji 或特殊字符
- Windows 控制台使用 GBK 编码时，打印可能报 `UnicodeEncodeError`

修复：

- 在 `schedule_assistant/__main__.py` 中增加 `_safe_print()`

这样不会影响工具逻辑，只是提高命令行展示稳定性。

### 10.4 修改日程在真实 LLM 下触发不稳定

问题：

- `update_schedule` 工具本身可用
- 但真实 LLM 场景下，模型容易停留在澄清阶段，而不是直接调用更新工具

修复：

- 不改工具、不改存储
- 只通过 `system_prompt.md` 明确规定：
  - 如果已有 `schedule_id`
  - 且有至少一个可更新字段
  - 就应直接调用 `update_schedule`

这属于 prompt 级最小优化。

## 11. 当前局限

当前版本仍然有以下局限：

- 时间字段统一保存为字符串，不做复杂时间推理
- 不支持稳定的自然语言时间标准化
- markdown 提取是规则匹配，不是语义理解
- 修改日程依赖 `schedule_id`
- 不支持删除日程
- 不包含提醒、消息推送、飞书集成、数据库 ORM
- 仍然是课程原型，而不是生产系统

## 12. 后续优化方向

如果后续继续扩展，建议优先顺序如下：

1. 增加删除日程工具
2. 提高修改日程场景下的真实 LLM 调用稳定性
3. 增强自然语言时间解析
4. 增加候选事项确认后的更细粒度交互
5. 视需求再考虑数据库或第三方平台接入

## 13. 适合答辩时重点说明的内容

答辩时建议重点强调：

1. 项目已经具备完整最小闭环：  
   `自然语言输入 -> Agent 判断 -> 调用工具 -> 本地持久化/返回结果`
2. 整体架构清晰，分为入口层、配置层、工具层、数据层
3. markdown 提取与正式写入被刻意拆开，体现了安全边界和人工确认逻辑
4. 项目已经完成真实大模型 API 联调，不是纯本地假数据演示
5. 对真实联调中出现的问题做了最小修复，而没有为了“看起来复杂”去过度设计

## 14. 结论

到当前阶段，`schedule_assistant` 已经达到课程原型项目的目标：

- 能运行
- 能演示
- 能通过真实大模型 API 调用工具
- 结构清晰
- 易于讲解

它不是一个生产级日程系统，但已经是一个完整、真实、可提交的课程原型。
