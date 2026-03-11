# Operating Principles

This skill applies two ideas to the local OpenClaw team.

From Anthropic's "Effective harnesses for long-running agents":

- Fresh sessions do not remember prior sessions well enough to trust chat history alone.
- The first session should initialize durable project memory for later sessions.
- Later sessions should make incremental progress and leave structured artifacts for the next session.
- The environment should end every session in a clean, mergeable state instead of a half-finished hidden state.
- A complete feature list and progress log reduce the chance that a later session stops early or redoes old work.

From GitHub's "Multi-agent workflows often fail. Here's how to engineer ones that don't.":

- Treat multi-agent workflows like distributed systems, not chat flows.
- Validate every agent boundary with explicit schemas or contracts.
- Constrain allowed actions so downstream automation does not guess intent.
- Log intermediate state and expect retries, partial failures, and repair loops.
- Reliability comes from structure at boundaries, not from adding more agents.

Repo-specific interpretation:

- `.agent-os/FEATURE_STATUS.json` is the durable feature list plus current truth state.
- `.agent-os/NEXT_ACTION.json` is the typed handoff contract between owners.
- `.agent-os/HANDOFF.md` is the human-readable supplement that records files, commands, evidence, and blockers.
- `.agent-os/RELEASE_CHECKLIST.md` is the final release gate.

Recommended `FEATURE_STATUS.json` item shape:

```json
{
  "id": "F-001",
  "title": "User can complete sign-in",
  "category": "feature",
  "owner": "fs1",
  "status": "planned",
  "validation": [
    "Automated test name or manual check"
  ],
  "evidence": [],
  "blockers": [],
  "dependsOn": []
}
```

Recommended `NEXT_ACTION.json` shape:

```json
{
  "updatedAt": "2026-03-11T00:00:00Z",
  "from": "pm",
  "to": "ux",
  "taskId": "M1-FLOW-01",
  "objective": "Define onboarding flow and states",
  "allowedActions": [
    "design-flow",
    "escalate-blocker"
  ],
  "requiredOutputs": [
    "Updated MILESTONE_PLAN.md",
    "Updated FEATURE_STATUS.json",
    "Flow spec linked in HANDOFF.md"
  ],
  "validation": [
    "All empty/loading/error states covered"
  ],
  "blockingIssues": [],
  "files": [],
  "commands": [],
  "status": "ready"
}
```

Allowed `status` values:

- `planned`
- `in-progress`
- `blocked`
- `passed`
- `failed`
- `deferred`

Recommended `allowedActions` values for `NEXT_ACTION.json`:

- `clarify-scope`
- `design-flow`
- `implement-slice`
- `run-verification`
- `prepare-release`
- `escalate-blocker`
- `no-action`
