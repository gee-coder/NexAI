---
name: milestone-operating-system
description: Keep long-running multi-agent software delivery reliable across many sessions. Use when an agent is working on a feature, bugfix, refactor, release, or milestone that will span multiple context windows or multiple agents, and it must leave durable project memory, explicit contracts, bounded next actions, and release evidence instead of relying on chat memory.
---

Use this skill at the start of any new milestone and any time `.agent-os/` is missing or stale.

Initialize project memory first:

```bash
python scripts/bootstrap_agent_os.py --repo <project-root>
```

Operate from artifacts, not memory:

- `.agent-os/MILESTONE_PLAN.md`: scope, non-goals, slice order, owners, and release target.
- `.agent-os/FEATURE_STATUS.json`: typed list of required outcomes. This is the completion source of truth.
- `.agent-os/NEXT_ACTION.json`: machine-checkable handoff contract for the next owner.
- `.agent-os/HANDOFF.md`: short narrative handoff with commands, files, branch, and blockers.
- `.agent-os/DECISIONS.md`: irreversible or surprising decisions with rationale.
- `.agent-os/RELEASE_CHECKLIST.md`: release evidence, rollout notes, rollback notes, and go/no-go.

Follow these rules in every role:

1. Never start broad coding before the milestone artifacts exist.
2. Work one bounded slice at a time. Do not leave half-finished invisible work.
3. Validate every boundary. If a payload, file, branch, or requirement is ambiguous, repair or escalate instead of guessing.
4. Update `FEATURE_STATUS.json` and `NEXT_ACTION.json` whenever ownership or status changes.
5. End every session in a clean state: tests green and artifacts updated, or blocker precisely recorded with the exact next owner.
6. Do not declare a milestone done until required entries in `FEATURE_STATUS.json` are `passed` and `RELEASE_CHECKLIST.md` is green.

Role guidance:

- `main`: initialize the artifact set, assign one owner per slice, reject vague handoffs, and keep `NEXT_ACTION.json` current.
- `pm`: turn the request into exhaustive milestone requirements, acceptance criteria, non-goals, and rollout order before engineering starts.
- `ux`: define states, transitions, edge cases, and implementation constraints so engineering never has to guess behavior.
- `fs1` and `fs2`: implement only the assigned slice, return evidence, and leave the tree mergeable.
- `opsqa`: verify the candidate against `FEATURE_STATUS.json` and `RELEASE_CHECKLIST.md`, then issue a clear go/no-go decision.

Use the completion bar below before ending a session:

- Was a bounded slice shipped, verified, or explicitly blocked?
- Did I update `.agent-os/FEATURE_STATUS.json`?
- Did I write the next owner and exact next action into `.agent-os/NEXT_ACTION.json`?
- Did I leave commands, files, and evidence in `.agent-os/HANDOFF.md`?

Load `references/operating-principles.md` if you need the rationale behind this workflow or the exact contract shapes.
