import json, os, re, time, platform
from datetime import datetime, timezone
from pathlib import Path

base = Path("compute-lab")
request = json.loads((base / "request.json").read_text())
rid = request["request_id"]
if not isinstance(rid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", rid):
    raise ValueError("Invalid request ID")
if request["operation"] != "sum":
    raise ValueError("Unsupported operation")
a, b = (request["parameters"][k] for k in ("start", "end"))
if type(a) is not int or type(b) is not int or not (-10**12 <= a <= b <= 10**12) or b-a+1 > 10_000_000:
    raise ValueError("Invalid or excessive range")
t = time.perf_counter_ns()
result = sum(range(a,b+1))
elapsed = time.perf_counter_ns()-t
assert result == (a+b)*(b-a+1)//2
payload = dict(version="0.2", ok=True, request_id=rid, operation="sum", parameters={"start":a,"end":b}, result=result, elapsed_ns=elapsed, executed_at=datetime.now(timezone.utc).isoformat(), github_actions=os.getenv("GITHUB_ACTIONS")=="true", run_id=os.getenv("GITHUB_RUN_ID"), commit=os.getenv("GITHUB_SHA"), python=platform.python_version())
out = base / "results" / (rid+".json")
out.parent.mkdir(exist_ok=True)
if out.exists():
    raise ValueError("Request ID already processed")
out.write_text(json.dumps(payload,indent=2)+"\n")
print(json.dumps(payload))
