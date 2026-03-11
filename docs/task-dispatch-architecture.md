# 任务流转架构

## 当前状态机

```text
Pending -> Taizi -> Zhongshu -> Menxia -> Assigned -> Doing -> Review -> Done
```

## 状态与默认负责人

| 状态 | 标签 | 默认负责人 |
|---|---|---|
| `Pending` | 需求池 | `main` |
| `Taizi` | 主控受理 | `main` |
| `Zhongshu` | 产品定义 | `pm` |
| `Menxia` | 体验设计 | `ux` |
| `Assigned` | 技术派单 | `main` |
| `Doing` | 研发执行 | `fs1` / `fs2` |
| `Review` | 测试验收 | `opsqa` |
| `Done` | 已交付 | 结束 |

## 默认流转语义

1. `main` 受理任务
2. `pm` 定义需求与验收标准
3. `ux` 完成交互与设计方案
4. `main` 安排研发 owner
5. `fs1` 或 `fs2` 执行实现
6. `opsqa` 完成验收与发布检查

## 关键映射来源

统一以 `scripts/team_profile.py` 为准：

- `TEAM_AGENTS`
- `DEFAULT_ALLOW_AGENTS`
- `STATE_AGENT_MAP`
- `ORG_AGENT_MAP`
- `STATE_FLOW`

## 看板服务

`dashboard/server.py` 根据当前状态决定自动派发对象，并把任务展示到 `dashboard/dashboard.html`。
