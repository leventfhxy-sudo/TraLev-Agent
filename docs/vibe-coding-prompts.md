# Vibe Coding Prompts

This document records selected human prompts used during TraLev's AI-assisted
development process. These prompts are not runtime system prompts. They document
how the project requirements, architecture, debugging, and release polish were
iteratively specified through vibe coding with an AI coding assistant.

## 1. Initial BYOA Project Framing

```text
我现在面临下面这个项目的开发：
"Experiment 2: Bring Your Own Agent (BYOA)"
You will use vibe coding ... to rapidly scaffold and deploy a custom,
single-purpose AI agent ... as long as it relies on external tools and context
rather than just the LLM's base knowledge.

我目前的想法是做一个旅游规划的 Agent 设计，其名称为 TraLev。
请你跟我进行多次问答交互来确认我的需求，包括技术栈等等各个方面的内容。
务必保证本项目的专业性，我们不仅是在做一个课程项目，我希望这个达到
GitHub 开源社区的标准。
```

Purpose: force a requirement-discovery phase before implementation instead of
letting the assistant immediately generate generic boilerplate.

## 2. MVP Scope and Required Skills

```text
解决的核心问题应该是：作为一个旅游规划师，自动生成行程、根据预算推荐路线、
实时查天气和景点开放时间、整理交通方案、生成可分享旅行计划。

MVP 支持的输入为：
"我想 5 天去东京，预算 8000 元，喜欢动漫和美食"

工具应该包括：
1. 天气查询工具
2. 行程规划工具
3. 汇率换算工具

最终输出形态应该是 Markdown 行程。
TraLev 需要真实外部数据。
项目应该做好 WebUI + API Server。
```

Purpose: define the single-purpose agent task, external context requirement,
and at least two distinct tool skills.

## 3. Technical Stack and Local-First Constraints

```text
后端层面：确认你的推荐方案。
前端层面：确认你的推荐方案的技术栈。
Agent 工具协议采用 OpenAI Responses API Function Calling 为主，
MCP Server 作为加分项/标准化工具层。
天气 API、汇率 API、POI、开放时间、交通时间使用免费低门槛方案。

部署目标只需要本地部署，需要保护密钥 API 不会被其他人盗用和使用。
我没有 Docker，并且不打算装。
Python 包倾向于 pip + pyproject.toml。
前端需要专业 SaaS 工具风 + 少量旅行视觉元素。
做独立本地 MCP server。
用户输入缺少日期时，TraLev 应该追问日期。
```

Purpose: prevent premature implementation and lock down the architecture:
FastAPI backend, React/Vite frontend, local-only deployment, no Docker,
function calling, and MCP.

## 4. Tool-Call Compatibility Debugging

```text
我输入：
"我想 2026 年 6 月 15 日出发，5 天去东京，预算 8000 元，
喜欢动漫和美食，希望交通不要太折腾。"

为什么输出了下面这些工具标签？具体内容呢？

<DSML tool_calls>
  invoke get_weather ...
  invoke get_exchange_rate ...
</DSML tool_calls>

其输出依旧是这个样子，进行专业性的修改！
```

Purpose: identify that the model provider sometimes returned DSML-like tool
markup instead of standard tool-call JSON. The fix was a DSML parser, alias
mapping, argument normalization, and a second final-answer generation pass.

## 5. Timeout and Output Completeness Prompt

```text
External request failed: ReadTimeout.
报错这个了，你需要兼顾所有进行项目的修改完善。

你的输出依旧会存在被截断的情况。
这里对于调用的 DeepSeek v4 的 token 不设限制，我们需要解决输出内容被截断的问题。
```

Purpose: improve reliability with provider timeout separation, frontend request
timeout extension, finish-reason checks, continuation prompts, and backend
completeness validation.

## 6. Markdown Formatting and UX Polish

```text
你的输出太乱了，我需要一份格式整齐的输出内容。
前端整体界面太过简陋了，你应当适当添加旅行视觉元素。

输出内容中出现的 ||| 和 --- 没有很好地作为隔绝符使排版更加整洁。
内容输出并不完整，但是其已经结束输出了。
```

Purpose: shift the final output from table-heavy Markdown to a readable,
sectioned itinerary with limited tables and fixed daily time blocks.

## 7. Release and Repository Quality Prompt

```text
我们将其推送到我的 GitHub 上面吧。
推送之前请将整个项目进行整理，需要删除多余的文件，
并且整个项目要符合 GitHub 上的相关风格。
```

Purpose: trigger open-source cleanup: `.gitignore`, `SECURITY.md`,
`CONTRIBUTING.md`, GitHub Actions CI, dependency audit, cache cleanup, and
commit history hygiene.

## Engineering Lessons Captured by These Prompts

- Clarify architecture before implementation.
- Keep secrets local and out of frontend code.
- Treat public tool data as best-effort context.
- Do not trust provider-specific tool-call formats blindly.
- Add post-processing and tests for long-form Markdown reliability.
- Use AI for scaffolding, but use engineering checks for correctness.
