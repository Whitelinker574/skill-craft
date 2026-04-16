# 原子 Skill 设计指南

设计原子 skill 时的具体模式和原则，从 q-imgen（生图）和 qsense（多模态感知）的实践中提炼。

**什么时候读这个文件：** 设计新的原子 skill，或评审已有原子 skill 的架构时。

---

## 核心：原语不编排

原子 skill 只做一个操作。批量、循环、策略、工作流编排全部属于调用方。

```bash
# qsense 只做单次感知
qsense --prompt "describe" --image photo.png

# 长视频分析 = 调用方编排 + qsense 原语
ffmpeg -i video.mp4 -segment_time 60 -f segment chunk_%03d.mp4
for chunk in chunk_*.mp4; do
  qsense --prompt "summarize" --video "$chunk" >> summaries.txt
done
```

判断标准：**如果你在工具里写了循环或条件分支来编排多步操作，说明这个逻辑应该在调用方，不在工具里。**

---

## 决策权分配

原子 skill 最核心的设计问题——三层切分：

| 谁决策 | 决策什么 | 例：q-imgen |
|---|---|---|
| 工具自己 | 执行细节，调用者不关心 | 重试策略、图片编码、响应解析 |
| Skill 教 agent | 需要领域知识才能做的判断 | 模型选择策略、迭代模式、错误处理 |
| 调用者 | Skill 给知识但不替你选 | 最终用什么 model、prompt 怎么写 |

中间层是原子 skill 的价值核心——没有 skill 的话，agent 要么不知道这些知识，要么每次都要自己摸索。但 skill 只教不替，保持调用者的编排自由度。

---

## 不统一本质不同的东西

q-imgen 的 Gemini 和 OpenAI 两个协议客户端是独立的——payload 形状根本不兼容，强行抽象只会造成沉默失真。两个 client 独立演化，共同点只有"成功返回结果或抛异常"这一个接口。

qsense 走另一条路：所有模型都通过 OpenAI SDK 访问，因为用户通常通过兼容代理访问，它们真的兼容。

原则不是"统一"或"不统一"，而是：**接口兼容就统一，payload 不兼容就分开。为了好看的抽象牺牲正确性是不值得的。**

---

## 观察可以，编排不行

q-imgen 的 history 日志是唯一允许的"状态"——它只记录做过什么（观察），不决定下一步做什么（编排）。而且是 best-effort 的：日志写入失败不影响生图。

qsense 更彻底：无状态，不写任何文件（除了首次 init）。

原则：原子工具可以有观察性的状态（日志、审计），但不能有编排性的状态（队列、重试计数、上下文窗口）。

---

## Registry 驱动扩展

加新能力应该改配置，不改代码：

- q-imgen：新协议 = 新 client 文件 + 加入 `VALID_PROTOCOLS`。新端点 = 编辑 `channels.json`
- qsense：新模型 = 编辑 `registry.yaml`，零代码改动。只有引入新的行为标志（如 `stream_only`）才需要改代码

设计时问自己：**用户加一个新的 X（模型/协议/端点），需要改几行代码？** 答案越接近零越好。

---

## 两个入口，同一个内核

q-imgen 提供 CLI 和 Python API 两个入口，共享协议客户端：

- CLI（`cli.py`）：面向 agent 和 shell，stdout JSON + exit code，保存文件 + 记 history
- Python 库（`api.py`）：面向脚本，返回 `list[PIL.Image]`，无副作用

选择权在调用方：简单任务用 CLI 一行搞定，复杂工作流用库自己控制循环和图片处理。

不是所有原子 skill 都需要两个入口——只在 CLI 不够灵活（依赖链、预处理、需要在内存中操作中间结果）时才加 Python API。

---

## 路由抽象要显式

q-imgen 的 channel 是 `(protocol, base_url, api_key, model)` 四元组，存在 `channels.json` 里。不做启发式选择，不做 env var 优先级链。调用方显式传 `--channel`。

qsense 的配置有三层（CLI flag > env var > config file），但模型选择同样是显式的——skill 教 agent 什么时候选什么模型，但工具不自作主张。

原则：**路由决策要可预测、可追溯。隐式的智能路由在出错时很难调试。**
