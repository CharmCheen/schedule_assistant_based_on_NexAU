# schedule_assistant

一个基于 NexAU 的“个人日程助手”课程原型项目。  
本项目聚焦最小可运行、便于展示和后续讲解，不追求生产级复杂能力。

## 项目简介

`schedule_assistant` 的目标是实现一个简单的个人日程 Agent，支持：

- 新增日程
- 修改日程
- 查询日程
- 从 markdown 笔记中提取候选日程事项

当前项目已经完成 NexAU Agent 接入，并接入了 4 个工具：

- `add_schedule`
- `update_schedule`
- `query_schedule`
- `parse_markdown_schedule`

其中：

- 日程数据使用本地 JSON 文件持久化，路径为 `data/calendar.json`
- markdown 提取工具当前只负责提取候选项，不会自动批量写入日历

实现细节说明可参考：

- [IMPLEMENTATION.md](./IMPLEMENTATION.md)

## 当前已实现功能清单

1. 基于 NexAU 的最小 Agent 运行入口
2. 本地 JSON 日程存储层
3. 日程数据结构定义
4. 日程新增工具 `add_schedule`
5. 日程修改工具 `update_schedule`
6. 日程查询工具 `query_schedule`
7. markdown 候选日程提取工具 `parse_markdown_schedule`
8. 支持直接传入 markdown 文本
9. 支持通过 `file_path` 解析 markdown 文件

## 项目结构

```text
examples/schedule_assistant/
├─ .env.example
├─ README.md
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
│  ├─ parse_markdown_schedule.tool.yaml
│  ├─ query_schedule.tool.yaml
│  └─ update_schedule.tool.yaml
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

## 运行环境

- Python 3.12+
- 当前仓库为 NexAU 源码仓库

## 安装

进入 `examples/schedule_assistant` 目录后执行：

```bash
pip install -r requirements.txt
```

## 配置

1. 复制环境变量模板：

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

2. 在 `.env` 中填写模型配置。

OpenAI 兼容接口示例：

```env
LLM_API_TYPE=openai_chat_completion
LLM_MODEL=gpt-4.1-mini
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your-api-key
```

Anthropic 接口示例：

```env
LLM_API_TYPE=anthropic_chat_completion
LLM_MODEL=claude-3-7-sonnet-latest
LLM_BASE_URL=https://api.anthropic.com
LLM_API_KEY=your-api-key
```

## 运行方式

方式 1：

```bash
python main.py
```

方式 2：

```bash
python -m schedule_assistant
```

## 推荐演示流程

适合作业展示时按下面顺序演示：

1. 启动项目，说明这是基于 NexAU 的个人日程 Agent。
2. 演示“新增日程”，说明系统会调用 `add_schedule` 并写入 `data/calendar.json`。
3. 演示“查询日程”，说明系统会调用 `query_schedule` 返回已有安排。
4. 演示“修改日程”，说明系统会调用 `update_schedule` 更新已有记录。
5. 演示“解析 markdown 笔记”，说明系统会调用 `parse_markdown_schedule` 提取候选事项，但不会自动全部写入。
6. 最后总结当前原型的边界：它强调可运行和可演示，不追求复杂自动化。

## 推荐测试输入

- `请帮我新增一个日程：2026-03-20T14:00:00 到 2026-03-20T15:00:00，题目是项目周会，说明是讨论课程原型，来源 manual。`
- `帮我查询当前所有日程。`
- `请直接修改日程，id 是 123456。把标题改成中期答辩彩排，把结束时间改成 2026-03-21T16:30:00，其他字段保持不变。`
- `请根据 data/notes.md 的内容帮我提取候选日程，不要直接写入日历。`
- `请先解析 data/notes.md，然后告诉我哪些候选项适合继续写入日程表。`

## markdown 提取后的说明

当前版本中，推荐的使用方式是：

1. 先调用 `parse_markdown_schedule` 提取候选事项
2. 再由用户确认其中某一条是否需要正式写入日历
3. 确认后，继续调用 `add_schedule` 完成写入

本阶段不新增“自动确认并批量写入”的桥接工具，避免原型过度复杂。

例如可以这样演示：

- 第一步：`请根据 data/notes.md 的内容帮我提取候选日程，不要直接写入日历。`
- 第二步：`我确认第 1 条候选事项，请帮我写入日历。`

## 当前版本的已知局限

- 时间字段目前统一保存为字符串，没有做复杂时间推理
- 不支持自然语言时间标准化，例如“明天下午三点”不一定能稳定写入
- markdown 提取是规则匹配，不是智能语义解析，可能出现误识别或漏识别
- 修改日程依赖已有 `id`，如果用户没有提供明确 id，需要先查询再修改
- 不包含删除日程能力
- 不包含提醒、消息推送、飞书接入、数据库 ORM 等扩展能力

## 适合作业答辩时强调的点

- 该项目已经具备完整的最小闭环：`输入 -> Agent -> 工具 -> 本地持久化/结果返回`
- 架构上采用了 Agent + 工具函数 + YAML 定义的形式，便于后续扩展
- 当前设计有意保持轻量，目的是突出“原型可运行”而不是“系统复杂度”
- markdown 提取与日程写入被刻意分开，便于在演示中说明安全边界与人工确认流程

## 说明

- 当前 `configs/agent.yaml` 已经完成工具接入，不再是空配置
- 当前版本已经达到课程作业演示所需的最小可运行原型
- 如果后续继续扩展，优先方向应是删除日程、时间解析增强、候选项确认写入
