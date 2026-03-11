# Edict

Edict is a multi-agent task board and orchestration layer for a modern small product R&D team.

Current default team layout:

- `main`: team lead and orchestrator
- `pm`: product manager
- `ux`: UI/UX designer
- `fs1`: full-stack engineer A
- `fs2`: full-stack engineer B
- `opsqa`: ops + QA

## What It Includes

- Task board with full state transitions
- Team monitor and dispatch visibility
- Team overview and activity summaries
- Per-agent model configuration
- Skill inspection
- Session tracking for non-board conversations
- Task archive export
- Template-based task creation

## Runtime Paths

The repo keeps two frontend paths:

- `dashboard/dashboard.html`: current default runtime UI
- `edict/frontend`: React source for the alternative frontend

`dashboard/server.py` now serves `dashboard/dashboard.html` by default.

## Quick Start

Requirements:

- OpenClaw installed
- Python 3.9+
- Windows, macOS, or Linux

Run:

```bash
python dashboard/server.py
```

or:

```bash
uv run python dashboard/server.py
```

Default URL:

```text
http://127.0.0.1:7891
```

## Important Files

- `scripts/team_profile.py`: role metadata and workflow mapping
- `dashboard/server.py`: local board server
- `dashboard/dashboard.html`: current single-file UI
- `scripts/kanban_update.py`: board workflow CLI

## Notes

- `scripts/file_lock.py` is now cross-platform and works on Windows
- Python subprocess calls now prefer the current interpreter instead of hard-coded `python3`
- `dashboard/dist` is preserved as legacy build output, but is no longer the default runtime path

## More Docs

- [Getting Started](docs/getting-started.md)
- [Task Dispatch Architecture](docs/task-dispatch-architecture.md)
- [Remote Skills Guide](docs/remote-skills-guide.md)
- [Contributing](CONTRIBUTING.md)
- [Roadmap](ROADMAP.md)
