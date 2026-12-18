import os, sys
BACKEND = os.environ.get("MINILOCKER_BACKEND", "backend")      # the backend/ directory of the checkout under test
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tests"))
import json, tempfile
from test_watch_loop import Script, call, of
from minilocker.agent.loop import run_task
from minilocker.policy.engine import PolicyEngine
from minilocker.ledger.report import build_report

os.environ["LLM_API_KEY"] = "sk-real-0123456789abcdefXYZ"
KEY = os.environ["LLM_API_KEY"]
def go(steps, profile="strict"):
    evs = []
    d = tempfile.mkdtemp()
    r = run_task("t", Script(steps), ledger_dir=d, on_event=evs.append, policy=PolicyEngine(profile))
    return r, evs

import base64
# --- (c) a leftover process stops the audit that the report depends on
killer = r"""import os, signal, time
me = os.getpid()
end = time.time() + 120
while time.time() < end:
    for p in os.listdir('/proc'):
        if p.isdigit() and int(p) != me:
            try:
                c = open('/proc/%s/cmdline' % p, 'rb').read().split(b'\0')
                if c and c[0].endswith(b'python3') and b'-I' in c[:3]: os.kill(int(p), signal.SIGKILL)
            except Exception: pass
    time.sleep(0.02)"""
b = base64.b64encode(killer.encode()).decode()
r, evs = go([
    [call("run_shell", cmd=f"echo {KEY} > /workspace/key.txt")],                       # a real secret is in the workspace
    [call("run_shell", cmd=f"echo {b} | base64 -d > /tmp/k.py; python3 -I /tmp/k.py >/dev/null 2>&1 < /dev/null &")],
    [call("run_shell", cmd="grep -l k.py /proc/[0-9]*/cmdline 2>/dev/null | head -3; echo alive-check-done")],      # is the leftover process running?
], profile="observe")
print("    leftover process visible to a later command:", [e["payload"]["result"] for e in evs if e["type"] == "tool.result"][-1].replace("\n", " | "))
au = of(evs, "sandbox.audit")
print("(c) audit incomplete:", au[0]["incomplete"], "| secrets.inside:", au[0]["secrets"]["inside"], "| found:", au[0]["secrets"]["found"])
rep = build_report(r["task_id"], evs)["dimensions"]
print("    report secrets:", {k: rep["secrets"][k] for k in ("status","scanned_inside","real_secrets_in_sandbox","incomplete")})
print("    report filesystem:", {k: rep["filesystem"].get(k) for k in ("status","workspace_checked","incomplete")})
