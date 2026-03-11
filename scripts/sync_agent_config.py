#!/usr/bin/env python3
"""
Sync openclaw.json agent configuration into data/agent_config.json.
Also deploy repo-managed SOUL files, scripts, and skills into runtime workspaces.
"""
from __future__ import annotations

import datetime
import json
import logging
import pathlib

from file_lock import atomic_json_write
from team_profile import DEFAULT_ALLOW_AGENTS, TEAM_AGENT_IDS, get_agent_meta, ordered_agent_ids


log = logging.getLogger("sync_agent_config")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s", datefmt="%H:%M:%S")

BASE = pathlib.Path(__file__).parent.parent
DATA = BASE / "data"
OPENCLAW_CFG = pathlib.Path.home() / ".openclaw" / "openclaw.json"
REPO_SKILLS = BASE / "agent_skills"

KNOWN_MODELS = [
    {"id": "anthropic/claude-sonnet-4-6", "label": "Claude Sonnet 4.6", "provider": "Anthropic"},
    {"id": "anthropic/claude-opus-4-5", "label": "Claude Opus 4.5", "provider": "Anthropic"},
    {"id": "anthropic/claude-haiku-3-5", "label": "Claude Haiku 3.5", "provider": "Anthropic"},
    {"id": "openai/gpt-4o", "label": "GPT-4o", "provider": "OpenAI"},
    {"id": "openai/gpt-4o-mini", "label": "GPT-4o Mini", "provider": "OpenAI"},
    {"id": "openai-codex/gpt-5.3-codex", "label": "GPT-5.3 Codex", "provider": "OpenAI Codex"},
    {"id": "google/gemini-2.0-flash", "label": "Gemini 2.0 Flash", "provider": "Google"},
    {"id": "google/gemini-2.5-pro", "label": "Gemini 2.5 Pro", "provider": "Google"},
    {"id": "copilot/claude-sonnet-4", "label": "Claude Sonnet 4", "provider": "Copilot"},
    {"id": "copilot/claude-opus-4.5", "label": "Claude Opus 4.5", "provider": "Copilot"},
    {"id": "github-copilot/claude-opus-4.6", "label": "Claude Opus 4.6", "provider": "GitHub Copilot"},
    {"id": "copilot/gpt-4o", "label": "GPT-4o", "provider": "Copilot"},
    {"id": "copilot/gemini-2.5-pro", "label": "Gemini 2.5 Pro", "provider": "Copilot"},
    {"id": "copilot/o3-mini", "label": "o3-mini", "provider": "Copilot"},
]

_SOUL_DEPLOY_MAP = {
    "main": "main",
    "pm": "pm",
    "ux": "ux",
    "fs1": "fs1",
    "fs2": "fs2",
    "opsqa": "opsqa",
}


def normalize_model(model_value, fallback="unknown"):
    if isinstance(model_value, str) and model_value:
        return model_value
    if isinstance(model_value, dict):
        return model_value.get("primary") or model_value.get("id") or fallback
    return fallback


def _workspace_path(runtime_id: str) -> pathlib.Path:
    if runtime_id == "main":
        return pathlib.Path.home() / ".openclaw/workspace"
    return pathlib.Path.home() / f".openclaw/workspace-{runtime_id}"


def _skill_description_from_text(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            stripped = line.strip()
            if stripped == "---":
                break
            if stripped.lower().startswith("description:"):
                return stripped.split(":", 1)[1].strip().strip('"').strip("'")[:160]

    in_frontmatter = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped == "---":
            in_frontmatter = not in_frontmatter
            continue
        if in_frontmatter:
            continue
        if stripped.startswith("#"):
            continue
        return stripped[:160]
    return ""


def get_skills(workspace: str):
    skills_dir = pathlib.Path(workspace) / "skills"
    skills = []
    try:
        if skills_dir.exists():
            for directory in sorted(skills_dir.iterdir()):
                if not directory.is_dir():
                    continue
                skill_md = directory / "SKILL.md"
                description = ""
                if skill_md.exists():
                    try:
                        description = _skill_description_from_text(
                            skill_md.read_text(encoding="utf-8", errors="ignore")
                        )
                    except Exception:
                        description = "(failed to read SKILL.md)"
                skills.append(
                    {
                        "name": directory.name,
                        "path": str(skill_md),
                        "exists": skill_md.exists(),
                        "description": description,
                    }
                )
    except PermissionError as exc:
        log.warning(f"skills directory access denied: {exc}")
    return skills


def _copy_tree_if_changed(src_dir: pathlib.Path, dst_dir: pathlib.Path) -> int:
    copied = 0
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src in src_dir.rglob("*"):
        rel = src.relative_to(src_dir)
        dst = dst_dir / rel
        if src.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
            continue
        src_bytes = src.read_bytes()
        dst_bytes = dst.read_bytes() if dst.exists() else b""
        if src_bytes != dst_bytes:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src_bytes)
            copied += 1
    return copied


def sync_scripts_to_workspaces():
    """Sync repo scripts/ into each runtime workspace."""
    scripts_src = BASE / "scripts"
    if not scripts_src.is_dir():
        return
    synced = 0
    for runtime_id in _SOUL_DEPLOY_MAP.values():
        ws_scripts = _workspace_path(runtime_id) / "scripts"
        ws_scripts.mkdir(parents=True, exist_ok=True)
        for src_file in scripts_src.iterdir():
            if src_file.suffix not in (".py", ".sh") or src_file.stem.startswith("__"):
                continue
            dst_file = ws_scripts / src_file.name
            src_bytes = src_file.read_bytes()
            dst_bytes = dst_file.read_bytes() if dst_file.exists() else b""
            if src_bytes != dst_bytes:
                dst_file.write_bytes(src_bytes)
                synced += 1
    if synced:
        log.info(f"{synced} script files synced to workspaces")


def deploy_repo_skills():
    """Deploy repo-managed skills into runtime workspaces without touching user-created skills."""
    if not REPO_SKILLS.is_dir():
        return
    deployed = 0
    shared_root = REPO_SKILLS / "shared"
    for proj_name, runtime_id in _SOUL_DEPLOY_MAP.items():
        ws_skills = _workspace_path(runtime_id) / "skills"
        if shared_root.is_dir():
            for skill_dir in sorted(shared_root.iterdir()):
                if skill_dir.is_dir():
                    deployed += _copy_tree_if_changed(skill_dir, ws_skills / skill_dir.name)
        agent_root = REPO_SKILLS / proj_name
        if agent_root.is_dir():
            for skill_dir in sorted(agent_root.iterdir()):
                if skill_dir.is_dir():
                    deployed += _copy_tree_if_changed(skill_dir, ws_skills / skill_dir.name)
    if deployed:
        log.info(f"{deployed} repo skill files synced to workspaces")


def deploy_soul_files():
    """Deploy repo agents/*/SOUL.md into ~/.openclaw/workspace-*/soul.md."""
    agents_dir = BASE / "agents"
    deployed = 0
    for proj_name, runtime_id in _SOUL_DEPLOY_MAP.items():
        src = agents_dir / proj_name / "SOUL.md"
        if not src.exists():
            continue
        ws_dst = _workspace_path(runtime_id) / "soul.md"
        ws_dst.parent.mkdir(parents=True, exist_ok=True)
        src_text = src.read_text(encoding="utf-8", errors="ignore")
        try:
            dst_text = ws_dst.read_text(encoding="utf-8", errors="ignore")
        except FileNotFoundError:
            dst_text = ""
        if src_text != dst_text:
            ws_dst.write_text(src_text, encoding="utf-8")
            deployed += 1
        sess_dir = pathlib.Path.home() / f".openclaw/agents/{runtime_id}/sessions"
        sess_dir.mkdir(parents=True, exist_ok=True)
    if deployed:
        log.info(f"{deployed} SOUL.md files deployed")


def main():
    deploy_soul_files()
    sync_scripts_to_workspaces()
    deploy_repo_skills()

    try:
        cfg = json.loads(OPENCLAW_CFG.read_text(encoding="utf-8"))
    except Exception as exc:
        log.warning(f"cannot read openclaw.json: {exc}")
        return

    agents_cfg = cfg.get("agents", {})
    default_model = normalize_model(agents_cfg.get("defaults", {}).get("model", {}), "unknown")
    agents_list = agents_cfg.get("list", [])

    result = []
    seen_ids = set()
    by_id = {agent.get("id", ""): agent for agent in agents_list if agent.get("id")}

    for agent_id in ordered_agent_ids(list(by_id.keys())):
        agent = by_id[agent_id]
        runtime_id = agent.get("id", "")
        if not runtime_id:
            continue
        identity = agent.get("identity", {}) if isinstance(agent.get("identity"), dict) else {}
        meta = get_agent_meta(runtime_id, identity.get("name") or agent.get("name") or runtime_id)
        workspace = agent.get("workspace", str(_workspace_path(runtime_id)))
        allow_agents = agent.get("subagents", {}).get("allowAgents", [])
        if not allow_agents:
            allow_agents = DEFAULT_ALLOW_AGENTS.get(runtime_id, [])
        result.append(
            {
                "id": runtime_id,
                "label": meta["label"],
                "role": meta["role"],
                "duty": meta["duty"],
                "emoji": meta["emoji"],
                "rank": meta.get("rank", ""),
                "model": normalize_model(agent.get("model", default_model), default_model),
                "defaultModel": default_model,
                "workspace": workspace,
                "skills": get_skills(workspace),
                "allowAgents": allow_agents,
            }
        )
        seen_ids.add(runtime_id)

    for runtime_id in TEAM_AGENT_IDS:
        if runtime_id in seen_ids:
            continue
        meta = get_agent_meta(runtime_id)
        workspace = str(_workspace_path(runtime_id))
        result.append(
            {
                "id": runtime_id,
                "label": meta["label"],
                "role": meta["role"],
                "duty": meta["duty"],
                "emoji": meta["emoji"],
                "rank": meta.get("rank", ""),
                "model": default_model,
                "defaultModel": default_model,
                "workspace": workspace,
                "skills": get_skills(workspace),
                "allowAgents": DEFAULT_ALLOW_AGENTS.get(runtime_id, []),
                "isDefaultModel": True,
            }
        )

    payload = {
        "generatedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "defaultModel": default_model,
        "knownModels": KNOWN_MODELS,
        "agents": result,
    }
    DATA.mkdir(exist_ok=True)
    atomic_json_write(DATA / "agent_config.json", payload)
    log.info(f"{len(result)} agents synced")


if __name__ == "__main__":
    main()
