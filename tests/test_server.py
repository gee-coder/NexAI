"""tests for dashboard/server.py route handling"""
import json, pathlib, sys, threading, time
from http.client import HTTPConnection

# Add project paths
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'dashboard'))
sys.path.insert(0, str(ROOT / 'scripts'))


def test_healthz(tmp_path):
    """GET /healthz returns 200 with status ok."""
    # Create minimal data dir
    data_dir = tmp_path / 'data'
    data_dir.mkdir()
    (data_dir / 'live_status.json').write_text('{}')
    (data_dir / 'agent_config.json').write_text('{}')

    # Import and patch server
    import server as srv
    srv.DATA = data_dir

    from http.server import HTTPServer
    port = 18971

    httpd = HTTPServer(('127.0.0.1', port), srv.Handler)
    t = threading.Thread(target=httpd.handle_request, daemon=True)
    t.start()

    time.sleep(0.1)
    conn = HTTPConnection('127.0.0.1', port, timeout=5)
    conn.request('GET', '/healthz')
    resp = conn.getresponse()
    body = json.loads(resp.read())
    conn.close()

    assert resp.status == 200
    assert body['status'] in ('ok', 'degraded')

    httpd.server_close()


def test_handle_create_task_seeds_agent_os_bundle(tmp_path):
    data_dir = tmp_path / 'data'
    data_dir.mkdir()
    tasks_file = data_dir / 'tasks_source.json'
    tasks_file.write_text('[]', encoding='utf-8')

    import server as srv

    original_data = srv.DATA
    original_load = srv.load_tasks
    original_save = srv.save_tasks
    original_dispatch = srv.dispatch_for_state
    original_bundle = srv.create_task_agent_os_bundle
    original_ensure = srv._ensure_scheduler
    original_snapshot = srv._scheduler_snapshot
    original_progress = srv._scheduler_mark_progress

    dispatched = []
    bundle = {
        'root': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001'),
        'updatedAt': '2026-03-11T00:00:00Z',
        'milestonePlan': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001' / 'MILESTONE_PLAN.md'),
        'featureStatus': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001' / 'FEATURE_STATUS.json'),
        'nextAction': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001' / 'NEXT_ACTION.json'),
        'handoff': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001' / 'HANDOFF.md'),
        'decisions': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001' / 'DECISIONS.md'),
        'releaseChecklist': str(tmp_path / '.agent-os' / 'tasks' / 'JJC-20260311-001' / 'RELEASE_CHECKLIST.md'),
    }

    srv.DATA = data_dir
    srv.load_tasks = lambda: json.loads(tasks_file.read_text(encoding='utf-8'))
    srv.save_tasks = lambda tasks: tasks_file.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding='utf-8')
    srv.dispatch_for_state = lambda *args, **kwargs: dispatched.append((args, kwargs))
    srv.create_task_agent_os_bundle = lambda task_id, title: dict(bundle, taskId=task_id, title=title)
    srv._ensure_scheduler = lambda task: None
    srv._scheduler_snapshot = lambda task, label: None
    srv._scheduler_mark_progress = lambda task, label: None

    try:
        result = srv.handle_create_task('Build autonomous milestone workflow', target_dept='fs1')
        stored = json.loads(tasks_file.read_text(encoding='utf-8'))
    finally:
        srv.DATA = original_data
        srv.load_tasks = original_load
        srv.save_tasks = original_save
        srv.dispatch_for_state = original_dispatch
        srv.create_task_agent_os_bundle = original_bundle
        srv._ensure_scheduler = original_ensure
        srv._scheduler_snapshot = original_snapshot
        srv._scheduler_mark_progress = original_progress

    assert result['ok'] is True
    assert result['agentOs']['featureStatus'].endswith('FEATURE_STATUS.json')
    assert stored[0]['agentOs']['nextAction'].endswith('NEXT_ACTION.json')
    assert stored[0]['targetDept'] == 'fs1'
    assert len(dispatched) == 1
