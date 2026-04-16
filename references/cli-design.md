# 为 Skill 设计配套 CLI

不是每个 skill 都需要 CLI。纯知识型 skill（写作规范、代码风格、设计模式）不需要。当 skill 需要调用外部能力（感知、转换、部署）时，CLI 是执行层。

**什么时候读这个文件：** skill 有配套 CLI 或 API 工具时。

---

## 核心原则：让 CLI 自己说话

不要在 skill 里替 CLI 解释配置流程。CLI 的 stderr 和 --help 就是文档。

```bash
# 不好 — skill 里写了 5 行解释
"设置 API key：QSENSE_API_KEY=xxx，base URL：QSENSE_BASE_URL=xxx，
优先级是 CLI 参数 > 环境变量 > ~/.qsense/.env..."

# 好 — skill 里 1 行，CLI 自己输出引导
qsense init    # stderr 会告诉你需要什么
```

5 行 → 1 行。解释的事交给 CLI。

## 先分清两种输出

很多 skill 包装的 CLI 都有两层输出：

- **机器侧契约**：CLI 实际打印什么，agent 怎么解析
- **用户侧消息**：agent 最终怎么向用户汇报

这两层经常不一样，也应该不一样。CLI 可以为了稳定解析返回 JSON / 纯文本 / exit code；agent 面向用户时应该重新整理成简洁的 markdown 消息。

不要把"CLI 的 stdout 设计好了"误认为"用户消息也设计好了"。后者通常应该单独写在 `references/output-format.md`。

## CLI 设计要点

### 机器侧输出规范

先把**机器契约**写清楚，别让 agent 靠猜。

常见默认值：

- **纯结果到 stdout** — 可管道，不混入说明话术
- **诊断到 stderr** — 方便人看，也不污染 stdout
- **Exit code** — 0 成功，1 失败

但这不是唯一合法形状。某些 CLI 会把**结构化错误 JSON 也输出到 stdout**，stderr 只放补充诊断。只要契约一致、明确、可预期，agent 就能稳定工作。

关键不是教条，而是：
- 成功和失败的形状要稳定
- stdout / stderr / exit code 的职责要说清楚
- skill 不要隐含假设"错误一定只在 stderr"

### 用户侧展示规范

CLI 的机器输出不是给用户看的最终消息。

向用户汇报时：

- 成功 → 压缩成紧凑摘要，只保留关键参数和产物
- 失败 → 把原始错误压缩成一句人能懂的话，再给 1-2 条下一步
- batch → 汇总成功/失败，不逐条刷屏
- 连续迭代 → 只有结构性参数没变时才适合 1 行更新

结构性参数指那些会改变工具实际行为的输入，比如 `model`、`channel`、模式切换、参考输入、输出目标等。只要这些参数变了，就不要沿用偷懒的一行模板。

### 非 TTY 检测

CLI 在 agent 环境下运行时，stdin 不是终端。如果 CLI 调用 `input()`，会 EOFError 崩溃。

```python
# 不好 — 非 TTY 下崩溃
api_key = input("Enter API key: ")

# 好 — 检测环境，输出引导
if sys.stdin.isatty():
    run_interactive_setup()
else:
    click.echo(
        "[tool] Non-interactive environment detected.\n"
        "  tool init --api-key <KEY> --base-url <URL>\n"
        "Ask the user for these values.",
        err=True,
    )
    sys.exit(1)
```

### 前置检查不啰嗦

```bash
python3 --version               # 需要 Python >= 3.10；没有就让用户装
pipx --version                  # 没有就: brew install pipx (macOS) / apt install pipx (Linux)
pipx install my-tool            # 全局安装，不用激活环境
my-tool init                    # CLI 引导后续配置
```

agent 逐行执行，哪行失败注释就告诉它怎么办。不需要写说明段落。

### 安装方式

分清**最终用户安装**和**仓库内开发 / 测试**：

- **发布给最终用户的 CLI**：优先 pipx / npx / brew 这类全局安装方式，减少环境负担
- **仓库内开发 / 测试**：优先 `.venv` + `python -m pip install -e .`

不要默认拿系统 Python 当项目环境。Homebrew Python / PEP 668 这类环境里，直接 `pip install` 很容易失败或污染系统解释器。

开发场景的稳妥流程通常是：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m unittest discover -s tests -p "test_*.py" -v
```

最终用户安装和仓库开发安装是两回事，skill 应该分开写。

### 项目地址与源码追溯

如果 skill 包装外部 CLI / SDK / 开源项目，在 SKILL.md 正文里直接放项目地址，并说明"这里可以看源码和检查更新"。

轻量引用通常足够：

```markdown
如果你需要回到项目源码里追具体实现、或检查项目文档有没有更新，直接看项目地址:
https://github.com/example/tool
```

不要默认再做一份很重的 `source-map.md`。只有当仓库足够复杂、agent 经常迷路时，才值得额外维护源码导览。

### 安全

- 配置文件 chmod 600
- .env 注入防护
- API 错误响应清洗（不泄露 key）

---

## SKILL.md 中的 CLI 章节模板

如果 skill 有配套 CLI，在 SKILL.md 中应该包含这些章节：

```markdown
## 安装
前置检查 + CLI 安装命令。让 CLI 引导后续配置。

## 快速参考
覆盖所有主要场景的命令示例。

## 输出约定
stdout / stderr / exit code 的规范。

## 向用户汇报
成功 / 失败 / batch / 迭代时的展示原则。模板细节放 references/output-format.md。

## 错误速查
表格：错误 → 原因 → 修复。
```

### 什么放哪里（CLI 相关内容）

| 内容 | 文件 | 原因 |
|------|------|------|
| 命令语法、主要参数 | SKILL.md | 稳定，每次都需要 |
| 机器输出约定（stdout / stderr / exit code） | SKILL.md | agent 每次都要知道 |
| 详细用户展示模板 | references/output-format.md | 模板会长，按需加载更划算 |
| 错误表 | SKILL.md 或 references/ | 取决于是否足够短、是否需要常驻 |
| 安全规则 | SKILL.md | 不可妥协，必须常驻 |

---

## 验证清单（CLI 部分）

- [ ] 机器侧输出契约明确，不靠猜测
- [ ] 有用户侧展示原则，不会把原始 JSON / 长堆栈直接贴给用户
- [ ] 非 TTY 下 init 有引导而不是崩溃
- [ ] 最终用户安装与仓库开发安装区分清楚
- [ ] 配置文件权限正确（chmod 600）
- [ ] API 错误响应不泄露密钥
- [ ] 包装外部工具时，项目地址在正文可见

---

## 实战案例

### 让 CLI 自己说话

改之前（SKILL.md 里写了 5 行）：
```
## 配置
设置 API key（必需）和 base URL。
运行: qsense init --api-key <KEY> --base-url <URL>
或设置环境变量: QSENSE_API_KEY, QSENSE_BASE_URL
优先级: CLI 参数 > 环境变量 > ~/.qsense/.env
```

改之后（SKILL.md 里 1 行）：
```
qsense init    # stderr 会告诉你需要什么——问用户要对应信息
```

### 前置检查

CLI 在非 TTY 环境下的输出：
```
[qsense] Non-interactive environment detected. Please provide API key and base URL:
  qsense init --api-key <YOUR_API_KEY> --base-url <YOUR_BASE_URL>
Ask the user for these values.
```

agent 看到这个输出就知道下一步该做什么：问用户要 API key 和 base URL。

### 机器输出 vs 用户消息

不好：

```json
{"status":"ok","results":[... 80 行 ...]}
```

好：

```md
> ✅ 完成
>
> > 用户这次的实际请求
>
> - **工具** tool-name · **模式** batch
> - **结果** 18 / 20 成功
> - **失败项** `#3` — rate limit
```

前者是机器契约，后者才是用户消息。不要混为一谈。
