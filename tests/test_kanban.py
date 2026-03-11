"""tests for scripts/kanban_update.py"""
import json, pathlib, sys

# Ensure scripts/ is importable
SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import kanban_update as kb


def test_create_and_get(tmp_path):
    """kanban create + get round-trip."""
    tasks_file = tmp_path / 'tasks_source.json'
    tasks_file.write_text('[]', encoding='utf-8')

    # Patch TASKS_FILE
    original = kb.TASKS_FILE
    kb.TASKS_FILE = tasks_file
    try:
        kb.cmd_create('TEST-001', '测试任务创建和查询功能验证', 'Inbox', '产品经理', '产品经理')
        tasks = json.loads(tasks_file.read_text(encoding='utf-8'))
        assert any(t.get('id') == 'TEST-001' for t in tasks)
        t = next(t for t in tasks if t['id'] == 'TEST-001')
        assert t['title'] == '测试任务创建和查询功能验证'
        assert t['state'] == 'Inbox'
        assert t['org'] == '产品经理'
    finally:
        kb.TASKS_FILE = original


def test_move_state(tmp_path):
    """kanban move changes task state."""
    tasks_file = tmp_path / 'tasks_source.json'
    tasks_file.write_text(json.dumps([
        {'id': 'T-1', 'title': 'test', 'state': 'Inbox'}
    ]), encoding='utf-8')

    original = kb.TASKS_FILE
    kb.TASKS_FILE = tasks_file
    try:
        kb.cmd_state('T-1', 'Doing')
        tasks = json.loads(tasks_file.read_text(encoding='utf-8'))
        assert tasks[0]['state'] == 'Doing'
    finally:
        kb.TASKS_FILE = original


def test_block_and_unblock(tmp_path):
    """kanban block/unblock round-trip."""
    tasks_file = tmp_path / 'tasks_source.json'
    tasks_file.write_text(json.dumps([
        {'id': 'T-2', 'title': 'blocker test', 'state': 'Doing'}
    ]), encoding='utf-8')

    original = kb.TASKS_FILE
    kb.TASKS_FILE = tasks_file
    try:
        kb.cmd_block('T-2', '等待依赖')
        tasks = json.loads(tasks_file.read_text(encoding='utf-8'))
        assert tasks[0]['state'] == 'Blocked'
        assert tasks[0]['block'] == '等待依赖'
    finally:
        kb.TASKS_FILE = original


def test_create_attaches_agent_os_metadata(tmp_path):
    tasks_file = tmp_path / 'tasks_source.json'
    tasks_file.write_text('[]', encoding='utf-8')

    original_tasks_file = kb.TASKS_FILE
    original_save = kb.save
    original_bootstrap = kb.bootstrap_task_artifacts
    bundle = {
        "root": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS"),
        "updatedAt": "2026-03-11T00:00:00Z",
        "files": {
            "milestonePlan": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS" / "MILESTONE_PLAN.md"),
            "featureStatus": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS" / "FEATURE_STATUS.json"),
            "nextAction": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS" / "NEXT_ACTION.json"),
            "handoff": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS" / "HANDOFF.md"),
            "decisions": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS" / "DECISIONS.md"),
            "releaseChecklist": str(tmp_path / ".agent-os" / "tasks" / "TEST-AGENT-OS" / "RELEASE_CHECKLIST.md"),
        },
    }

    kb.TASKS_FILE = tasks_file
    kb.save = lambda tasks: None
    kb.bootstrap_task_artifacts = lambda repo, task_id, title, force=False: bundle
    try:
        kb.cmd_create('TEST-AGENT-OS', 'Create task agent os bundle', 'Inbox', 'product', 'product')
        tasks = json.loads(tasks_file.read_text(encoding='utf-8'))
    finally:
        kb.TASKS_FILE = original_tasks_file
        kb.save = original_save
        kb.bootstrap_task_artifacts = original_bootstrap

    assert tasks[0]['id'] == 'TEST-AGENT-OS'
    assert tasks[0]['agentOs']['featureStatus'].endswith('FEATURE_STATUS.json')
    assert tasks[0]['agentOs']['nextAction'].endswith('NEXT_ACTION.json')
