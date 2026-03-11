# Edict

面向现代互联网公司小型产品研发团队的多 Agent 协作面板与任务流转系统。

当前默认团队架构：

- `main`：团队负责人，负责受理、分诊、技术派单、最终把关
- `pm`：产品经理，负责需求澄清、范围定义、验收标准
- `ux`：UI/UX 设计师，负责交互、信息架构、界面方案
- `fs1`：全栈工程师 A，负责核心实现与主链路交付
- `fs2`：全栈工程师 B，负责并行开发、集成与稳定性增强
- `opsqa`：运维测试，负责测试验收、发布检查、回归与运维

## 功能概览

- 任务看板：查看 `Pending -> Taizi -> Zhongshu -> Menxia -> Assigned -> Doing -> Review -> Done`
- 团队调度：查看当前任务分布、角色工作状态、自动派发情况
- 团队总览：查看模型、活跃度、会话数、任务统计
- 模型配置：按 Agent 切换模型
- 技能配置：查看各 Agent 已安装技能
- 小任务面板：跟踪 `OC-*` / `MC-*` 会话
- 任务归档：完成任务自动归档，支持导出 Markdown
- 模板库：用模板快速创建任务

## 当前运行方式

仓库中同时保留了两套前端资源：

- `dashboard/dashboard.html`：当前默认运行入口，零依赖单文件面板
- `edict/frontend`：React 前端源码，可单独构建

当前看板服务已配置为直接返回 `dashboard/dashboard.html`。

## 快速启动

前置条件：

- 已安装 OpenClaw
- 可用 Python 3.9+
- Windows / macOS / Linux 均可

启动看板：

```bash
python dashboard/server.py
```

或在当前仓库里使用：

```bash
uv run python dashboard/server.py
```

默认地址：

```text
http://127.0.0.1:7891
```

## 项目结构

```text
agents/
  main/ pm/ ux/ fs1/ fs2/ opsqa/
dashboard/
  dashboard.html
  server.py
scripts/
  team_profile.py
  kanban_update.py
  sync_agent_config.py
  sync_from_openclaw_runtime.py
  sync_officials_stats.py
tests/
edict/frontend/
```

## 关键配置

- 团队角色与流转映射：`scripts/team_profile.py`
- 看板服务入口：`dashboard/server.py`
- 看板前端：`dashboard/dashboard.html`
- 任务流转 CLI：`scripts/kanban_update.py`

## 开发说明

- Windows 下文件锁已经改为跨平台实现，见 `scripts/file_lock.py`
- `dashboard/server.py` 和相关脚本优先使用当前解释器，不再依赖 `python3` 命令
- `dashboard/dist` 仍是历史构建产物，但默认运行路径已不再依赖它

## 相关文档

- [快速开始](docs/getting-started.md)
- [任务流转架构](docs/task-dispatch-architecture.md)
- [远程技能说明](docs/remote-skills-guide.md)
- [贡献指南](CONTRIBUTING.md)
- [路线图](ROADMAP.md)
