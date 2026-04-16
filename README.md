# Skill Craft

一个关于如何造 skill 的 skill。  
A skill about how to build skills.

---

## 是什么 / What Is This

Skill Craft 是一个 **Agent Skill**（遵循 [Agent Skills 标准](https://agentskills.io)），教 agent 如何设计、评估和改进其他 skill。它本身不是代码库或 CLI——产出是知识和方法论，配套评估脚本。

Skill Craft is an **Agent Skill** (following the [Agent Skills standard](https://agentskills.io)) that teaches agents how to design, evaluate, and improve other skills. It's not a code library or CLI — the deliverable is knowledge and methodology, with evaluation scripts.

## 核心理念 / Core Ideas

- **Skill 是产品，工具是脚手架** — 知识层比执行层更重要  
  Skills are the product, tools are scaffolding — the knowledge layer matters more than the execution layer

- **从需求出发** — 先确认痛点，再决定建什么类型的 skill、需不需要配套工具  
  Start from needs — confirm the pain point before deciding what type of skill to build

- **两类 skill** — 原子 skill（基建层，强复用，谨慎设计）和上层 skill（任务层，封装流程和判断知识）  
  Two types — atomic skills (infrastructure, high reuse, careful design) and upper-layer skills (task-oriented, encapsulating workflow and judgment)

- **工具演进是需求拉动的** — 脚本 → 可引用模块 → CLI，不预先过度设计  
  Tool evolution is need-driven — scripts → importable modules → CLI, no premature design

## 结构 / Structure

```
SKILL.md              — 主文档 / Main skill document
references/
  design-philosophy.md        — 设计哲学 / Design philosophy & guardrails
  skill-requirements-mapping.md — 需求映射方法 / Requirements mapping method
  atomic-skill-design.md      — 原子 skill 设计模式 / Atomic skill design patterns
  cli-design.md               — CLI 设计规范 / CLI design guidelines
  output-format.md            — 用户消息模板 / User-facing message templates
  evaluation.md               — 评估体系 / Evaluation workflow
  schemas.md                  — JSON 结构定义 / JSON schema definitions
  examples.md                 — 实战案例 / Real-world examples
agents/
  grader.md                   — 评分 subagent / Grading subagent
  comparator.md               — 盲比较 subagent / Blind comparison subagent
  analyzer.md                 — 事后分析 subagent / Post-hoc analysis subagent
scripts/
  run_eval.py                 — 触发率评估 / Trigger rate evaluation
  run_loop.py                 — 优化循环 / Optimization loop
  improve_description.py      — Description 改写 / Description rewriting
  aggregate_benchmark.py      — 基准聚合 / Benchmark aggregation
  generate_report.py          — HTML 报告 / HTML report generation
```

## 怎么用 / How to Use

### 作为 Skill 使用 / As a Skill

将此仓库安装为 agent skill（具体方式取决于你的 agent 框架）。安装后，当你需要设计新 skill 或改进现有 skill 时，agent 会自动调用它。

Install this repo as an agent skill (method depends on your agent framework). Once installed, your agent will invoke it when you need to design or improve a skill.

### 评估脚本 / Evaluation Scripts

```bash
# 测 description 触发率 / Test description trigger rate
python -m scripts.run_eval \
  --eval-set <trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id> \
  --runs-per-query 3 --verbose

# 完整优化循环 / Full optimization loop (needs ANTHROPIC_API_KEY)
python -m scripts.run_loop \
  --eval-set <trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id> \
  --max-iterations 5 --verbose

# 聚合基准结果 / Aggregate benchmark results
python -m scripts.aggregate_benchmark <workspace>/iteration-N \
  --skill-name <name>
```

**依赖 / Dependencies**: `anthropic` SDK（`run_loop.py` 和 `improve_description.py`）。评估脚本需要 `claude` CLI 在 PATH 上。  
评估脚本当前只支持 Claude CLI。

## 设计哲学 / Design Philosophy

详见 [`references/design-philosophy.md`](references/design-philosophy.md)。

See [`references/design-philosophy.md`](references/design-philosophy.md) for details.

## 兼容性 / Compatibility

遵循 [Agent Skills 标准](https://agentskills.io)。  
Follows the [Agent Skills standard](https://agentskills.io).

## License

MIT
