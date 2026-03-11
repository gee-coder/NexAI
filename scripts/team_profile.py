#!/usr/bin/env python3
"""Shared team profile for the modern product R&D setup."""

TEAM_AGENTS = [
    {
        "id": "main",
        "label": "团队负责人",
        "role": "AI团队负责人",
        "duty": "任务编排、跨角色协调、最终评审",
        "emoji": "🧠",
        "rank": "管理",
    },
    {
        "id": "pm",
        "label": "产品经理",
        "role": "产品经理",
        "duty": "需求澄清、范围管理、验收标准",
        "emoji": "📌",
        "rank": "产品",
    },
    {
        "id": "ux",
        "label": "UI/UX设计师",
        "role": "UI/UX设计师",
        "duty": "信息架构、交互设计、界面规范",
        "emoji": "🎨",
        "rank": "设计",
    },
    {
        "id": "fs1",
        "label": "全栈工程师A",
        "role": "全栈工程师A",
        "duty": "核心功能实现、关键链路交付",
        "emoji": "🛠️",
        "rank": "研发",
    },
    {
        "id": "fs2",
        "label": "全栈工程师B",
        "role": "全栈工程师B",
        "duty": "并行开发、集成优化、稳定性增强",
        "emoji": "⚙️",
        "rank": "研发",
    },
    {
        "id": "opsqa",
        "label": "运维测试",
        "role": "运维测试",
        "duty": "测试验证、发布把关、回归与运维",
        "emoji": "🧪",
        "rank": "质量",
    },
]

TEAM_AGENT_MAP = {item["id"]: item for item in TEAM_AGENTS}
TEAM_AGENT_IDS = [item["id"] for item in TEAM_AGENTS]

DEFAULT_ALLOW_AGENTS = {
    "main": ["pm", "ux", "fs1", "fs2", "opsqa"],
    "pm": ["main", "ux"],
    "ux": ["main", "fs1", "fs2"],
    "fs1": ["main", "opsqa"],
    "fs2": ["main", "opsqa"],
    "opsqa": ["main"],
}

PHASE_OWNER_LABELS = {
    "Pending": "需求池",
    "Taizi": "团队负责人",
    "Zhongshu": "产品经理",
    "Menxia": "UI/UX设计师",
    "Assigned": "团队负责人",
    "Next": "待实现",
    "Doing": "研发执行",
    "Review": "运维测试",
    "Done": "已交付",
    "Blocked": "阻塞",
    "Cancelled": "已取消",
}

STATE_LABELS = {
    "Pending": "待分拣",
    "Taizi": "主控受理",
    "Zhongshu": "产品定义",
    "Menxia": "体验设计",
    "Assigned": "技术派单",
    "Next": "待实现",
    "Doing": "研发执行",
    "Review": "测试验收",
    "Done": "已交付",
    "Blocked": "阻塞",
    "Cancelled": "已取消",
}

STATE_AGENT_MAP = {
    "Pending": "main",
    "Taizi": "main",
    "Zhongshu": "pm",
    "Menxia": "ux",
    "Assigned": "main",
    "Doing": None,
    "Review": "opsqa",
    "Next": None,
}

ORG_AGENT_MAP = {
    "团队负责人": "main",
    "AI团队负责人": "main",
    "产品经理": "pm",
    "UI/UX设计师": "ux",
    "全栈工程师A": "fs1",
    "全栈工程师B": "fs2",
    "运维测试": "opsqa",
    "研发执行": "fs1",
}

STATE_FLOW = {
    "Pending": ("Taizi", "需求池", "团队负责人", "新需求入队，等待主控受理"),
    "Taizi": ("Zhongshu", "团队负责人", "产品经理", "完成分诊，转产品澄清范围"),
    "Zhongshu": ("Menxia", "产品经理", "UI/UX设计师", "产品范围确认，转设计定义体验"),
    "Menxia": ("Assigned", "UI/UX设计师", "团队负责人", "设计方案就绪，回主控进行技术派单"),
    "Assigned": ("Doing", "团队负责人", "研发执行", "实施切片完成，进入研发执行"),
    "Next": ("Doing", "团队负责人", "研发执行", "待执行任务开始进入研发"),
    "Doing": ("Review", "研发执行", "运维测试", "研发完成，进入测试与发布验收"),
    "Review": ("Done", "运维测试", "团队负责人", "验收通过，回主控完成交付"),
}


def get_agent_meta(agent_id, fallback_name=None):
    meta = TEAM_AGENT_MAP.get(agent_id)
    if meta:
        return dict(meta)
    label = fallback_name or agent_id
    return {
        "id": agent_id,
        "label": label,
        "role": label,
        "duty": "通用协作成员",
        "emoji": "🤖",
        "rank": "成员",
    }


def ordered_agent_ids(agent_ids):
    ordered = [aid for aid in TEAM_AGENT_IDS if aid in agent_ids]
    ordered.extend(aid for aid in agent_ids if aid not in ordered)
    return ordered
