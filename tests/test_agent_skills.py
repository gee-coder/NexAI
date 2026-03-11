"""tests for repo-managed long-running agent skills"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(
    0,
    str(
        ROOT
        / "agent_skills"
        / "shared"
        / "milestone-operating-system"
        / "scripts"
    ),
)

from sync_agent_config import _workspace_path, get_skills
from bootstrap_agent_os import bootstrap_repo, bootstrap_task_artifacts


def test_get_skills_uses_frontmatter_description(tmp_path):
    workspace = tmp_path / "workspace-main"
    skill_dir = workspace / "skills" / "demo-skill"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\n"
        "name: demo-skill\n"
        "description: Demo skill description for dashboard rendering.\n"
        "---\n\n"
        "Use this skill when something happens.\n",
        encoding="utf-8",
    )

    skills = get_skills(str(workspace))

    assert len(skills) == 1
    assert skills[0]["name"] == "demo-skill"
    assert skills[0]["description"] == "Demo skill description for dashboard rendering."


def test_bootstrap_repo_creates_agent_os_artifacts(tmp_path):
    result = bootstrap_repo(tmp_path)
    agent_os = tmp_path / ".agent-os"

    assert result["created"] == 6
    assert result["skipped"] == 0
    assert (agent_os / "MILESTONE_PLAN.md").exists()
    assert (agent_os / "HANDOFF.md").exists()

    feature_status = json.loads((agent_os / "FEATURE_STATUS.json").read_text(encoding="utf-8"))
    next_action = json.loads((agent_os / "NEXT_ACTION.json").read_text(encoding="utf-8"))

    assert feature_status["schemaVersion"] == 1
    assert "updatedAt" in feature_status
    assert next_action["status"] == "ready"


def test_workspace_path_uses_openclaw_root_for_main():
    assert _workspace_path("main").name == "workspace"
    assert _workspace_path("pm").name == "workspace-pm"


def test_bootstrap_task_artifacts_creates_task_bundle(tmp_path):
    result = bootstrap_task_artifacts(tmp_path, "JJC-20260311-001", "Ship milestone OS", force=False)
    task_root = tmp_path / ".agent-os" / "tasks" / "JJC-20260311-001"

    assert result["taskId"] == "JJC-20260311-001"
    assert pathlib.Path(result["root"]) == task_root
    assert (task_root / "MILESTONE_PLAN.md").exists()
    assert (task_root / "FEATURE_STATUS.json").exists()
    assert (task_root / "NEXT_ACTION.json").exists()

    feature_status = json.loads((task_root / "FEATURE_STATUS.json").read_text(encoding="utf-8"))
    next_action = json.loads((task_root / "NEXT_ACTION.json").read_text(encoding="utf-8"))

    assert feature_status["taskId"] == "JJC-20260311-001"
    assert feature_status["items"][0]["owner"] == "main"
    assert next_action["to"] == "main"
