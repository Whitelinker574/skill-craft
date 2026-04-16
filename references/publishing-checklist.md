# Skill 发布规范

发布一个 skill 到公开仓库前的检查清单和规范。

**什么时候读这个文件：** 准备发布新 skill 或发布现有 skill 的新版本时。

---

## 发布前检查

### 安全

- [ ] **无敏感信息** — grep 扫描 `sk-`、`AIza`、`ghp_`、`Bearer`、真实 API key、密码、token。示例占位符（`<KEY>`、`<YOUR_API_KEY>`）是安全的
- [ ] **配置文件引用安全** — 如果 skill 提到 config 文件，确认推荐了 chmod 600，没有在示例中包含真实路径
- [ ] **无内部 URL** — 内网地址、私有 API 端点、内部文档链接不该出现在公开仓库

### 内容完整性

- [ ] **SKILL.md 存在且有效** — frontmatter 包含 `name` 和 `description`，description < 1024 字符
- [ ] **README.md 存在** — 中英文说明：是什么、怎么用、结构概览
- [ ] **CLAUDE.md 存在** — 给 Claude Code 的项目上下文
- [ ] **.gitignore 存在** — 至少排除 `__pycache__/`、`.env`、编辑器临时文件
- [ ] **references/ 文件齐全** — SKILL.md 正文和参考表里点名的每个 reference 都存在
- [ ] **scripts/ 可运行** — `python -c "from scripts.<name> import ..."` 不报 ImportError（外部依赖除外）

### 质量

- [ ] **SKILL.md < 500 行** — 超了说明有内容应该挪到 references/
- [ ] **没有死链接** — references 表里的文件、正文里 `references/xxx.md` 的引用都指向存在的文件
- [ ] **示例可复现** — 文档里的命令示例在干净环境能跑通（或明确标注了依赖）
- [ ] **schema 和代码一致** — 如果有 schemas.md，实际产出的 JSON 和 schema 对得上

### 触发测试

- [ ] **至少 3 个触发测试** — 2+ 个应该触发，1+ 个不应该触发
- [ ] **边缘场景覆盖** — 不只测正面命中，也测容易误触发的相邻场景

---

## 仓库结构规范

```
<skill-name>/
├── README.md             # 必须。中英文项目说明
├── CLAUDE.md             # 必须。Claude Code 项目上下文
├── SKILL.md              # 必须。Skill 主文档
├── .gitignore            # 必须
├── LICENSE               # 推荐。MIT 或其他开源协议
├── references/           # 按需
│   └── ...
├── agents/               # 按需。Subagent 指令
│   └── ...
└── scripts/              # 按需。自动化脚本
    └── ...
```

## 版本管理

- Skill 用 git tag 标记版本（`v0.1.0`、`v0.2.0`）
- 重大变更（description 改写、结构重组、接口变化）应该打新 tag
- CHANGELOG 不是必须的——git log + tag 通常就够。如果 skill 有外部用户，考虑维护 CHANGELOG.md

## 发布步骤

```bash
# 1. 检查敏感信息
grep -rn "sk-\|AIza\|ghp_\|gho_\|ANTHROPIC_API_KEY=" --include="*.py" --include="*.md"

# 2. 检查 import
python -c "from scripts.<name> import <func>; print('OK')"

# 3. 检查死链接
for f in references/*.md; do [ -f "$f" ] || echo "MISSING: $f"; done

# 4. 提交并打 tag
git add -A
git commit -m "Release v0.x.0: <one-line summary>"
git tag v0.x.0

# 5. 推送
git push origin main --tags
```

## 发布后

- 确认 GitHub 仓库 description 和 skill 的 description 一致
- 如果 skill 有配套 CLI，确认 CLI 的 README 引用了 skill 仓库地址
- 如果 skill 被其他 skill 依赖，通知下游更新引用
