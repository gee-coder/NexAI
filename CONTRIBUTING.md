# 参与贡献

欢迎对 Edict 提交改进。当前仓库默认使用现代产品研发团队架构。

## 提交前建议

- 先阅读 [README.md](README.md)
- 先看 [ROADMAP.md](ROADMAP.md) 避免重复建设
- 涉及角色、状态、流转时，统一以 `scripts/team_profile.py` 为准

## 本地开发

```bash
uv run python dashboard/server.py
```

如果要修改 React 前端源码：

```bash
cd edict/frontend
npm install
npm run build
```

## 测试

```bash
uv run python -m pytest tests
```

最少保证以下文件相关测试通过：

- `tests/test_kanban.py`
- `tests/test_e2e_kanban.py`
- `tests/test_file_lock.py`

## 提交规范

建议使用 Conventional Commits：

```text
feat: add xxx
fix: repair xxx
docs: update xxx
test: cover xxx
refactor: simplify xxx
```

## 改动边界

- 运行时角色定义：`scripts/team_profile.py`
- 看板服务：`dashboard/server.py`
- 当前默认前端：`dashboard/dashboard.html`
- React 前端源码：`edict/frontend`

如果只改其中一条路径，请确认不会让另一条路径回退到旧角色体系。
