# 快速开始

## 前置条件

- 已安装 OpenClaw
- 已安装 Python 3.9+
- 本机已配置好需要接入的消息渠道

## 克隆仓库

```bash
git clone git@github.com:cft0808/edict.git
cd edict
```

## 启动看板

```bash
uv run python dashboard/server.py
```

打开：

```text
http://127.0.0.1:7891
```

## 当前团队角色

- `main`：团队负责人
- `pm`：产品经理
- `ux`：UI/UX设计师
- `fs1`：全栈工程师A
- `fs2`：全栈工程师B
- `opsqa`：运维测试

## 第一条任务如何进入系统

1. 将消息入口交给 `main`
2. `main` 受理后把任务推进到 `pm`
3. `pm` 完成范围定义并移交 `ux`
4. `ux` 产出设计方案后回到 `main`
5. `main` 派单给 `fs1` 或 `fs2`
6. 完成后交给 `opsqa`

## 关键文件

- `scripts/team_profile.py`
- `dashboard/server.py`
- `dashboard/dashboard.html`
- `scripts/kanban_update.py`
