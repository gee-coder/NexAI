# Edict Agent 架构

## 目标

- 可观测：任务、会话、进展、派发都能在看板里看到
- 可回溯：所有状态和流转可以持久化
- 可干预：支持人工推进、退回、重试、回滚
- 可扩展：角色元数据集中管理，后续可增减角色

## 当前团队角色

| Agent | 角色 | 职责 |
|---|---|---|
| `main` | 团队负责人 | 分诊、派单、最终把关 |
| `pm` | 产品经理 | 需求定义、范围与验收标准 |
| `ux` | UI/UX设计师 | 交互与视觉方案 |
| `fs1` | 全栈工程师A | 核心实现 |
| `fs2` | 全栈工程师B | 并行开发与集成 |
| `opsqa` | 运维测试 | 测试、发布、回归 |

## 状态流转

| 状态 | 含义 | 默认负责人 |
|---|---|---|
| `Pending` | 入队待分拣 | `main` |
| `Taizi` | 主控受理 | `main` |
| `Zhongshu` | 产品定义 | `pm` |
| `Menxia` | 体验设计 | `ux` |
| `Assigned` | 技术派单 | `main` |
| `Doing` | 研发执行 | `fs1` / `fs2` |
| `Review` | 测试验收 | `opsqa` |
| `Done` | 已交付 | 完成 |

## 关键实现文件

- `scripts/team_profile.py`
- `scripts/kanban_update.py`
- `scripts/sync_agent_config.py`
- `scripts/sync_from_openclaw_runtime.py`
- `scripts/sync_officials_stats.py`
- `dashboard/server.py`
- `dashboard/dashboard.html`

## 设计约束

- 角色和状态映射必须集中维护
- 看板前端与同步脚本要使用同一套角色语义
- Windows 与 Unix 都应可运行
