---
name: skill-craft
description: "创建和优化 Agent Skills。当需要构建新 skill、为 skill 设计配套 CLI、改进现有 skill 结构、或优化 skill 的触发率和使用体验时使用。即使用户只是提到想让 agent 学会某个能力，也应该考虑用这个 skill 来设计方案。"
compatibility: "遵循 Agent Skills 标准 (https://agentskills.io)"
---

# Skill Craft — 创建 Agent Skills

一个关于如何造 skill 的 skill。

## 核心理念

Skill 是**知识层**——教 agent 怎么做一件事、为什么这么做、注意什么。

工具（CLI/API/脚本）是可选的执行层。不是每个 skill 都需要工具，但每个好用的 agent 能力都需要 skill。**Skill 才是产品，工具是脚手架。**

## 从需求出发

不要上来就想文件结构。先回答一个问题：**agent 要做的这件事，需要什么样的 skill？**

### 需不需要建 skill

Skill 的本质是**把专业能力打包成可复用的上下文**——不只是 agent 不知道的知识，而是让 agent 一致地、高质量地完成某类任务。

建 skill 的信号：你发现自己在反复给 agent 类似的多步指导，或者需要捆绑脚本、参考文档、模板来保证完成质量。如果一个简单指令就能搞定、结果也稳定，不需要 skill。

### 两类 skill

#### 原子 skill — 基建层

原子 skill 是最基础的能力原语，给 agent 一个它原本不具备的基础能力。特征：

- **做一件事**：q-imgen 只生图，qsense 只做图像/音频/视频理解。对外暴露的能力是单一、明确的
- **复用性强**：多个上层 skill、多个项目都可能依赖它
- **不替调用者做决策**：skill 提供判断依据，但最终选择权在调用者手里
- **接口稳定**：一旦有东西依赖你的输出契约，改接口就是 breaking change

因为用得广、依赖多，原子 skill 需要谨慎设计。具体的设计模式（决策权分配、协议设计、扩展机制等）见 `references/atomic-skill-design.md`。

纯知识的 skill 也可以是原子型的。比如"代码风格规范"没有配套工具，但被很多场景复用、接口稳定，它的"原语"不是一个命令，是一套判断框架。

#### 上层 skill — 任务层

上层 skill 面向特定任务，把完成这件事需要的知识、流程、判断逻辑封装在一起。它可能调用原子 skill，也可能直接调工具、API，或者纯粹是流程知识——不要求底下一定有原子 skill 打底。

比如"角色一致性出图"会调用 q-imgen，但"事故响应流程"不依赖任何原子 skill，它的价值是编码了一套 agent 自己推断不出来的处理步骤和判断标准。

### 决策流程图

```
agent 需要做一件事
  │
  ▼
需要打包专业能力来保证        ──── 不需要 ──→ 不用建 skill
质量和一致性吗？
  │
  │ 需要
  ▼
基础能力，还是特定任务？
  │                │
  │ 基础能力        │ 特定任务
  ▼                ▼
已有原子 skill     流程/判断逻辑中有 agent
覆盖吗？           推断不出的部分吗？
  │      │          │          │
  │有    │没有       │有        │没有
  ▼      ▼          ▼          ▼
扩展    建新的      建上层     不需要 skill
已有    原子 skill   skill
  ·      │          │
         └────┬─────┘
              ▼
       有确定性重复操作吗？──── 没有 ──→ 纯知识 skill
              │
              │ 有
              ▼
       先写脚本到 scripts/
              │
              ▼
       多处需要复用吗？──── 不是 ──→ 留在 scripts/
              │
              │ 是
              ▼
       抽成可引用的模块
              │
              ▼
       需要命令行入口？
       需要持久状态管理？──── 不是 ──→ 作为可引用的库
       跨项目强复用？
              │
              │ 是
              ▼
       升级成独立 CLI 包
```

工具的演进是需求拉动的，不要预先过度设计。脚本不限语言，核心逻辑写成可引用的形式，方便后续复用。CLI 是独立产品，有自己的版本和用户。

q-imgen 的演化就是这条路径：先有 skill → 发现重复拼 HTTP → 写脚本 → 多处复用 → 抽成可引用的库 → 需要命令行入口 + channel 管理 → 升级成 CLI。

### 上层 skill 怎么引用原子 skill

上层 skill 编排原子 skill 或工具时，只写 agent 自己推断不出来的东西：

- 步骤间有隐含的顺序约束或参数传递 → 写清楚
- 步骤间的关系 agent 看工具输出就能推断 → 不写，让 agent 自己编排

不要把上层 skill 写成死板的 step-by-step 脚本——agent 有判断力，给它决策空间。

确定了类型和工具后，下一步是整理 skill 需要覆盖哪些需求、每个需求对应什么内容。做法见 `references/skill-requirements-mapping.md`。

如果 skill 有配套 CLI，具体设计看 `references/cli-design.md`；如果 CLI 返回机器输出，还要额外看 `references/output-format.md`，定义怎么向用户汇报。

## 结构

### 分层原则

**两个信息如果变化频率不同，就不要放在同一个文件里。**

```
skills/<name>/
├── SKILL.md              # 很少变。核心知识、规则、约定。
├── scripts/              # 可选。原子脚本，agent 调用但不读源码。
└── references/
    ├── <领域>.md          # 偶尔变。领域知识、能力表、策略。
    ├── output-format.md  # 可选。有 CLI 时，给用户看的消息模板。
    └── user-notes.md     # 持续变。agent 维护：偏好、经验、教训。
```

### 三层渐进式加载

| 层 | 内容 | 加载时机 | 预算 |
|----|------|---------|------|
| 元数据 | name + description | 始终在上下文，和所有 skill 竞争注意力 | ~100 词 |
| 正文 | SKILL.md | 触发后加载 | < 500 行 |
| 引用 | references/ + scripts/ | 按需加载 | 不限 |

SKILL.md 每次触发都全量加载，每个 token 都是成本。能挪走的就挪走。

### 什么放哪里

| 内容 | 位置 | 原因 |
|------|------|------|
| 核心知识、安全规则 | SKILL.md | 稳定，不可妥协 |
| 领域知识、策略 | references/ | 随领域演进而变 |
| 确定性操作 | scripts/ | 执行不占上下文 |
| 偏好、经验、教训 | user-notes.md | 持续积累，因人而异 |
| CLI 设计规范 | references/cli-design.md | 有 CLI 时才需要 |
| 用户可见消息模板 | references/output-format.md | 机器输出和用户消息是两回事 |

## 设计原则

### 1. Description：匹配触发策略

硬约束：

- **< 1024 字符**，超了被截断
- **始终在上下文中**，和所有 skill 竞争注意力
- **是唯一的触发依据**

不是所有 skill 都需要同一种写法。先判断 skill 的类型，再选策略：

**广域 skill** — 用户意图分散，说法不可预测（感知、写作、设计、调试）。这类 skill 默认会被**欠触发**，因为用户不会用 skill 的名字来描述需求。策略：**贪心且密**，用最少字符覆盖最大触发面积，每个词拉进一个本来会漏掉的场景。

```yaml
# 太保守 → 用户说"帮我看看这张图"时不会触发
description: "多模态感知 CLI 工具"

# 贪心且密 → 每个短语是独立触发锚点，末尾兜底
description: "Multimodal perception: send images, audio, or video
to an LLM and get text back. Use for image recognition, audio
transcription, video understanding, OCR, and any task where a
model needs to see or hear something."
```

**窄域 / 指令型 skill** — 用户意图明确，触发场景可穷举（commit、deploy、格式化、特定 API 操作）。这类 skill 的风险不是欠触发，而是**误触发**——和相邻 skill 抢地盘。策略：**精确申明边界**，用"Use when / Do NOT use when"显式划定范围。

```yaml
# 太贪心 → "review" 和 code-review skill 打架
description: "Review code, PRs, and changes for quality."

# 精确申明 → 明确触发条件和排除条件
description: "Review code changes for security, performance,
and correctness. Trigger with a PR URL or diff. Do NOT use for
architecture reviews or design feedback — those have dedicated skills."
```

判断标准：**用户说出需求时，会不会自然地用到 skill 的核心关键词？** 会 → 精确就够。不会 → 需要贪心覆盖用户实际会说的话。

### 2. 解释 why，不写 MUST

全大写的 ALWAYS/NEVER 是警告信号。解释原因，agent 理解意图后能自己泛化到类似场景。

```markdown
# 不好 — 死规则，agent 不知道为什么
MUST: 永远不要在 SKILL.md 中放模型能力表。

# 好 — 原因清楚，agent 能举一反三
模型能力表随更新而变，但 SKILL.md 每次触发都加载。
会变的内容放 references/，按需加载，节省上下文。
```

### 3. 不做传声筒

Skill 只写 agent 自己推断不出来的信息。

```markdown
# 不好 — 复述工具自己会输出的内容
"--format 支持 json、csv、text 三种格式，默认 json"

# 好 — 只写 agent 推断不出的决策依据
"批量处理用 csv（下游脚本解析快），单次查看用 text"
```

判断标准：**删掉这段话，agent 跑一次工具后能自己搞清楚吗？** 能 → 删。不能 → 留。

### 4. 让 skill 拥有记忆

user-notes.md 让 skill **越用越好用**——逐渐适应用户的真实场景和习惯。它是**记忆层**，不是实现文档，也不是项目流程库。

如果 skill 有 `references/user-notes.md`,把它当成工作流，不是摆设：
- 本轮里第一次使用这个 skill 时，先读它
- 任务结束后，只要这次新增了稳定偏好、重复性坑、有效经验或被用户明确纠正的选择，立刻回写

**写入框架，不写穷举规则：**
- "use your judgment"，不要 if-else 关键词列表
- 给空分区（Preferences / Patterns / Lessons；`Workflows` 只有在确实属于这个 skill 的可复用流程时才加），agent 自己填

**记录什么：**
- 用户偏好
- 用户对模型 / 渠道 / 参数 / 工作方式的修正
- 反复出现且会影响下次决策的规律
- 踩过且已经确认原因的坑

**不记录什么：**
- 临时调试过程
- 代码实现细节 / 函数名 / parser 结构
- 一次性现象或容易过时的运行数据
- 能从源码或帮助文档直接查到的事实

**关于 Workflows：**
- 只有当流程是这个 skill 范围内**稳定、重复、跨任务可复用**的方法时，才适合写进 skill
- 如果流程只对某个项目成立，应该放到**项目文档、项目专用 skill、或项目下的 reference**，不要放进全局 skill 的 user-notes
- user-notes 里的 `Workflows` 应该是"这个 skill 越用越顺手的套路"，不是"这个项目目前怎么干活的全部流程"

**渐进式磨合：**
- 定期把反复出现的模式**总结为原则**（具体经验 → 抽象规则）
- 一次不改太多——边际优化不能动摇 skill 核心逻辑
- 不确定的先标记观察，多次验证后再固化
- 模式稳定后可从 user-notes 提升到 references/

Skill 不是静态文档，是持续学习系统。种子内容给方向，agent 使用中填充，用户纠正来校准。

### 5. 安装引导：给地址，不给命令

每个 agent 框架安装方式不同，写死命令只会过时。给项目地址和规范链接，agent 知道自己平台怎么装。

如果 skill 包装的是外部 CLI / 开源项目，在 SKILL.md 正文里**直接给项目地址**，并说明"这里可以看源码和检查更新"。轻量引用通常就够了，不要默认再建一个很重的源码导览文档，除非仓库真的复杂到需要导航。

### 6. 确定性操作抽成原子脚本

什么时候该写脚本：
- **重复**：agent 每次都写类似代码（3 次 = 该抽了）
- **确定性**：步骤固定、输入输出明确，不需要判断

设计成**原子操作**——一个脚本做一件事，输入输出清晰：

```bash
# 好 — 原子，agent 自由编排
scripts/extract_frames.py  --video x.mp4 --out frames/
scripts/describe_image.py  --image frame_01.png
scripts/merge_results.py   --dir frames/ --format markdown

# 不好 — 大而全，agent 无法拆分或跳过
scripts/process_video.py   --video x.mp4 --do-everything
```

原子脚本的好处：agent 保留编排权、跨 skill 可复用、独立可测试。

### 7. 在正文里点名重要 reference

末尾的 References 列表只是索引，不是唯一入口。

如果某个 reference 会直接影响当前决策，比如模型选择、输出模板、错误处理、批量格式，就应该在对应段落里顺手点名，而不是只在最后的 references 表里出现一次。

## 验证

### 检查清单

- [ ] `name` + `description` 存在，description < 1024 字符
- [ ] description 足够"贪心"且信息密度高
- [ ] SKILL.md < 500 行，领域知识在 references/
- [ ] 如果有 `user-notes.md` → SKILL.md 明确要求"首次使用先读，任务结束后及时更新"
- [ ] 没有复述工具自己能传达的信息
- [ ] 没有不必要的 MUST/NEVER/ALWAYS
- [ ] 没有写死平台特定的安装命令
- [ ] 重要 reference 在正文对应段落被点名，不只躺在最后索引
- [ ] 如果有配套 CLI → `references/cli-design.md`
- [ ] 如果 CLI 的 stdout 偏机器可读 → 另有 `references/output-format.md` 约定如何向用户汇报

### 触发测试

写 3-5 个 prompt 验证触发：
- 2-3 个应该触发的（含边缘场景）
- 1-2 个不应该触发的（相关但不相关）

漏触发多 → description 不够贪心。误触发多 → 边界不清。

完整评估体系（subagent 并行测试、评分、基准统计、description 自动优化）→ `references/evaluation.md`

## 参考文件

| 类别 | 文件 | 什么时候读 |
|------|------|-----------|
| 设计哲学 | `references/design-philosophy.md` | 修改 skill-craft 自身内容前 |
| 需求映射 | `references/skill-requirements-mapping.md` | 设计 skill 的内容结构时 |
| 原子 skill | `references/atomic-skill-design.md` | 设计新的原子 skill 时 |
| 评估 | `references/evaluation.md` | 测试或改进 skill 时 |
| CLI | `references/cli-design.md` | skill 有配套 CLI 时 |
| 展示 | `references/output-format.md` | CLI 返回机器输出，需要整理成用户消息时 |
| Schema | `references/schemas.md` | 写评估代码时 |
| 案例 | `references/examples.md` | 需要参考模式时 |
| 发布 | `references/publishing-checklist.md` | 发布 skill 到公开仓库前 |
| Subagents | `agents/grader.md` `comparator.md` `analyzer.md` | 启动对应 subagent 时 |
| 脚本 | `scripts/run_eval.py` `run_loop.py` 等 | 运行自动化评估时 |
