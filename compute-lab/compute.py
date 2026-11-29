import json, os, platform, time
from datetime import datetime, timezone
from pathlib import Path

started = time.perf_counter_ns()
result = sum(range(1, 10001))
assert result == 50005000
payload = dict(ok=True, operation='sum', start=1, end=10000, result=result, elapsed_ns=time.perf_counter_ns()-started, executed_at=datetime.now(timezone.utc).isoformat(), github_actions=os.getenv('GITHUB_ACTIONS') == 'true', run_id=os.getenv('GITHUB_RUN_ID'), commit=os.getenv('GITHUB_SHA'), python=platform.python_version())
Path('compute-lab/result.json').write_text(json.dumps(payload, indent=2)+'\n', encoding='utf-8')
print(json.dumps(payload))
