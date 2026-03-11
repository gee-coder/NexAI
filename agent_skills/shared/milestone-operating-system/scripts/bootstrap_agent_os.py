#!/usr/bin/env python3
"""Bootstrap durable project memory for long-running multi-agent delivery."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_ROOT / "assets"
ARTIFACTS = (
    "MILESTONE_PLAN.template.md",
    "FEATURE_STATUS.template.json",
    "NEXT_ACTION.template.json",
    "HANDOFF.template.md",
    "DECISIONS.template.md",
    "RELEASE_CHECKLIST.template.md",
)
TASKS_DIR = "tasks"


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _render_template(name: str) -> str:
    source = ASSETS_DIR / name
    text = source.read_text(encoding="utf-8")
    if name.endswith(".json"):
        payload = json.loads(text)
        if "updatedAt" in payload:
            payload["updatedAt"] = _utc_now()
        return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    return text


def bootstrap_repo(repo: Path, force: bool = False) -> dict[str, int]:
    repo = repo.resolve()
    agent_os = repo / ".agent-os"
    agent_os.mkdir(parents=True, exist_ok=True)

    created = 0
    skipped = 0

    for template_name in ARTIFACTS:
        target_name = template_name.replace(".template", "")
        target = agent_os / target_name
        if target.exists() and not force:
            skipped += 1
            continue
        target.write_text(_render_template(template_name), encoding="utf-8")
        created += 1

    return {"created": created, "skipped": skipped}


def _task_artifact_paths(repo: Path, task_id: str) -> dict[str, Path]:
    task_root = repo.resolve() / ".agent-os" / TASKS_DIR / task_id
    return {
        "root": task_root,
        "milestonePlan": task_root / "MILESTONE_PLAN.md",
        "featureStatus": task_root / "FEATURE_STATUS.json",
        "nextAction": task_root / "NEXT_ACTION.json",
        "handoff": task_root / "HANDOFF.md",
        "decisions": task_root / "DECISIONS.md",
        "releaseChecklist": task_root / "RELEASE_CHECKLIST.md",
    }


def bootstrap_task_artifacts(repo: Path, task_id: str, title: str, force: bool = False) -> dict[str, object]:
    repo = repo.resolve()
    bootstrap_repo(repo, force=False)
    paths = _task_artifact_paths(repo, task_id)
    paths["root"].mkdir(parents=True, exist_ok=True)

    created = 0
    skipped = 0
    now = _utc_now()

    files = {
        "milestonePlan": (
            "# Milestone Plan\n\n"
            f"## Task\n\n- ID: `{task_id}`\n- Title: {title}\n\n"
            "## Goal\n\n- Clarify the milestone scope and convert it into bounded delivery slices.\n\n"
            "## Release Target\n\n- Pending owner decision\n\n"
            "## Success Criteria\n\n- Expand `FEATURE_STATUS.json` into a complete list of required outcomes.\n"
            "- Assign the first concrete owner and next action.\n\n"
            "## Non-Goals\n\n- Unplanned side quests\n- Hidden partial rewrites\n\n"
            "## Slice Order\n\n1. Scope and acceptance\n2. UX / implementation constraints\n3. Implementation slices\n4. Verification and release\n\n"
            "## Ownership\n\n- `main`: initialize and orchestrate\n- `pm`: define scope and acceptance\n- `ux`: define behavior and states\n- `fs1`: implement primary slice\n- `fs2`: implement parallel slice or hardening\n- `opsqa`: verify and gate release\n\n"
            "## Risks\n\n- Fill this section during the first planning pass.\n"
        ),
        "featureStatus": json.dumps(
            {
                "schemaVersion": 1,
                "taskId": task_id,
                "title": title,
                "updatedAt": now,
                "items": [
                    {
                        "id": f"{task_id}-BOOTSTRAP",
                        "title": "Expand milestone into explicit deliverables and acceptance criteria",
                        "category": "milestone",
                        "owner": "main",
                        "status": "planned",
                        "validation": [
                            "MILESTONE_PLAN.md updated",
                            "FEATURE_STATUS.json expanded",
                            "NEXT_ACTION.json assigned",
                        ],
                        "evidence": [],
                        "blockers": [],
                        "dependsOn": [],
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        "nextAction": json.dumps(
            {
                "updatedAt": now,
                "from": "system",
                "to": "main",
                "taskId": task_id,
                "objective": f"Initialize the milestone operating system for {title}",
                "allowedActions": ["clarify-scope", "escalate-blocker"],
                "requiredOutputs": [
                    "Updated MILESTONE_PLAN.md",
                    "Expanded FEATURE_STATUS.json",
                    "Updated HANDOFF.md",
                ],
                "validation": [
                    "Feature list is explicit and bounded",
                    "Next owner is named with exact next action",
                ],
                "blockingIssues": [],
                "files": [
                    str(paths["milestonePlan"]),
                    str(paths["featureStatus"]),
                    str(paths["nextAction"]),
                ],
                "commands": [],
                "status": "ready",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        "handoff": (
            "# Handoff\n\n"
            "## Current Owner\n\n- `system`\n\n"
            "## Next Owner\n\n- `main`\n\n"
            "## Exact Next Action\n\n"
            f"- Read this task bundle for `{task_id}`, expand the feature list, and assign the first bounded slice for `{title}`.\n\n"
            "## Commands\n\n```bash\n# add exact commands here\n```\n\n"
            "## Files\n\n"
            f"- `{paths['milestonePlan']}`\n- `{paths['featureStatus']}`\n- `{paths['nextAction']}`\n\n"
            "## Evidence\n\n- Task bundle auto-created at milestone intake.\n\n"
            "## Blockers\n\n- None yet.\n"
        ),
        "decisions": "# Decisions\n\n| Date | Decision | Reason | Impact |\n| --- | --- | --- | --- |\n",
        "releaseChecklist": (
            "# Release Checklist\n\n"
            f"## Task\n\n- ID: `{task_id}`\n- Title: {title}\n\n"
            "## Automated Checks\n\n- [ ] Unit / integration tests pass\n- [ ] Lint / typecheck pass\n- [ ] Critical path verification recorded\n\n"
            "## Manual Checks\n\n- [ ] Acceptance criteria mapped to evidence\n- [ ] Known risks documented\n- [ ] Rollback path documented\n\n"
            "## Rollout\n\n- Pending\n\n"
            "## Rollback\n\n- Pending\n\n"
            "## Final Decision\n\n- Go / No-Go:\n- Owner:\n- Evidence:\n"
        ),
    }

    for key, content in files.items():
        target = paths[key]
        if target.exists() and not force:
            skipped += 1
            continue
        target.write_text(content, encoding="utf-8")
        created += 1

    return {
        "created": created,
        "skipped": skipped,
        "taskId": task_id,
        "title": title,
        "root": str(paths["root"]),
        "files": {name: str(path) for name, path in paths.items() if name != "root"},
        "updatedAt": now,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create .agent-os artifacts for long-running multi-agent delivery."
    )
    parser.add_argument("--repo", default=".", help="Project root that should receive .agent-os/")
    parser.add_argument("--task-id", help="Create task-scoped artifacts under .agent-os/tasks/<task-id>/")
    parser.add_argument("--title", help="Human-readable title for the task-scoped artifact bundle.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing artifact files.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = Path(args.repo)
    if args.task_id:
        if not args.title:
            raise SystemExit("--title is required when --task-id is provided")
        result = bootstrap_task_artifacts(repo, args.task_id, args.title, force=args.force)
        print(
            f"bootstrapped task bundle {args.task_id} at {result['root']} "
            f"-> created={result['created']} skipped={result['skipped']}"
        )
    else:
        result = bootstrap_repo(repo, force=args.force)
        print(f"bootstrapped {repo.resolve()} -> created={result['created']} skipped={result['skipped']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
