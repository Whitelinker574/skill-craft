# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

skill-craft is itself an Agent Skill — a meta-skill that teaches agents how to create, evaluate, and improve other skills. It follows the [Agent Skills standard](https://agentskills.io). There is no installable package or CLI; the deliverable is `SKILL.md` + `references/` + `agents/` + `scripts/`.

## Design Philosophy

**Read `references/design-philosophy.md` before making any changes.** Core principles:

1. **需求驱动** — 追溯不到需求的改动不该做
2. **教方法不教步骤** — 给判断标准和决策依据，不写死模板
3. **自己过自己的检查** — skill-craft 要遵守自己定义的原则
4. **原子和上层是两个产品形态** — 设计约束不同，不能互相强加
5. **工具是脚手架，skill 是产品** — 脚本坏了要修，但不要为工具完善偏移对设计知识的投入

项目级的设计哲学（适用于 q-imgen、qsense 等所有基建项目）：原子原语不做编排、需求拉动演进、可引用优先、观察可以编排不行、agent 友好的 I/O 契约。

## Repository Structure

```
SKILL.md                              — 主文档，触发后加载
references/
  design-philosophy.md                — 项目设计哲学和修改准则
  skill-requirements-mapping.md       — 需求映射方法 + skill-craft 自身的需求表
  atomic-skill-design.md              — 原子 skill 设计模式（从 q-imgen/qsense 提炼）
  cli-design.md                       — 配套 CLI 的设计规范
  output-format.md                    — 用户可见消息模板
  evaluation.md                       — 评估体系：测试用例 → 基准 → 改进
  schemas.md                          — 评估产物的 JSON 结构定义
  examples.md                         — 实战案例
agents/
  grader.md                           — Subagent：评估断言
  comparator.md                       — Subagent：盲 A/B 比较
  analyzer.md                         — Subagent：事后分析
scripts/
  run_eval.py                         — 测 description 触发率（并行 claude -p）
  run_loop.py                         — 评估 + 改进循环（train/test 分割）
  improve_description.py              — 用扩展思考改写 description
  aggregate_benchmark.py              — 聚合 grading.json 为基准统计
  generate_report.py                  — 生成 HTML 优化报告
  utils.py                            — parse_skill_md() frontmatter 解析
```

## Architecture Notes

**两套评估系统：**

1. **Skill 质量评估**（`references/evaluation.md`）— 测试 skill 是否真的帮 agent 做得更好。启动配对 subagent（with-skill vs baseline），用 `agents/grader.md` 评分，用 `scripts/aggregate_benchmark.py` 聚合。

2. **Description 触发优化**（`references/evaluation.md` § "Description 优化"）— 测试 description 是否让 Claude 为相关查询触发 skill。`scripts/run_eval.py` 并行启动 `claude -p`，解析 stream-json 事件检测触发。`scripts/run_loop.py` 编排 eval→improve 循环，train/test 分割（默认 60/40）防止过拟合。

**触发检测机制**（`scripts/run_eval.py`）：创建临时 `.claude/commands/<skill-name>-skill-<uuid>.md`，运行 `claude -p --output-format stream-json --include-partial-messages`，监听 `content_block_start` 事件。跳过不相关的 tool call，继续监听后续 block，直到发现 Skill/Read 工具调用包含目标 skill name（返回 True）或消息结束（返回 False）。注意：评估脚本当前只支持 Claude CLI。

**`improve_description.py`** 直接使用 Anthropic SDK（不是 `claude -p`），启用扩展思考（`budget_tokens=10000`）。超过 1024 字符时会追加一轮对话要求缩短。

## Running Scripts

从 skill-craft 目录运行，作为 Python 模块：

```bash
# 触发率评估
python -m scripts.run_eval \
  --eval-set <trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id> \
  --runs-per-query 3 \
  --verbose

# 完整优化循环（需要 ANTHROPIC_API_KEY）
python -m scripts.run_loop \
  --eval-set <trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id> \
  --max-iterations 5 \
  --verbose

# 聚合基准结果
python -m scripts.aggregate_benchmark <workspace>/iteration-N \
  --skill-name <name>
```

**依赖**：`anthropic` SDK（`improve_description.py` 和 `run_loop.py` 需要）。评估脚本调用 `claude` CLI，需要在 PATH 上。`run_eval.py` 会剥离 `CLAUDECODE` 环境变量以允许在 Claude Code 会话内嵌套 `claude -p`。

## Key Design Decisions

- **SKILL.md 是产品**，不是 README。每个 token 都是上下文成本，不直接帮 agent 的内容应该放 `references/`
- **三层渐进式加载**：元数据（始终加载，~100 词）→ SKILL.md 正文（触发后加载，<500 行）→ references/scripts（按需加载，不限）
- **Description < 1024 字符**是硬限制，始终在上下文中和所有 skill 竞争注意力
- **agents/ 是 prompt，不是代码**——给 Claude subagent 的指令，不是独立程序
- **两类 skill 设计约束不同**——原子 skill（基建，谨慎设计，接口稳定）vs 上层 skill（任务导向，快速创建淘汰）
- **工具演进路径**：脚本 → 可引用模块 → CLI 包，每一步都是需求拉动

## Status & Known Issues

以下内容是已知的待改进项，不是 bug：

- `references/atomic-skill-design.md` — 新写，待实际使用验证
- SKILL.md 设计原则 1（Description 触发策略）— 广域/窄域分类待 eval 验证
- SKILL.md 检查清单 — 部分条目需要和新的触发策略对齐
- 上层 skill 设计指南 — 目前较薄，只有两段简述
- `references/examples.md` — 缺 q-imgen 演化案例和上层 skill 案例

需求映射和完整状态见 `references/skill-requirements-mapping.md`。
