# 远程 Skills 快速入门

## 启动看板

```bash
uv run python dashboard/server.py
```

## 示例：为产品经理添加技能

```bash
uv run python scripts/skill_manager.py add-remote \
  --agent pm \
  --name code_review \
  --source https://raw.githubusercontent.com/openclaw-ai/skills-hub/main/code_review/SKILL.md \
  --description "代码审查能力"
```

## 示例：查看远程技能列表

```bash
uv run python scripts/skill_manager.py list-remote
```

## 推荐分配

- `pm`: 需求分析、竞品、文档整理
- `ux`: 设计规范、交互检查
- `fs1`, `fs2`: 代码实现、API 设计、重构
- `opsqa`: 测试、安全、发布检查
- `main`: 协调、拆解、总览类技能
