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

# --- (a)
r, evs = go([
    [call("run_shell", cmd="cat /etc/shadow > /workspace/s1")],                                   # direct
    [call("write_file", path="/workspace/x'; cat /etc/shadow > /workspace/s2; echo '", content="x")],  # same command through a path
    [call("run_shell", cmd="ls /workspace")],
])
print("(a) policy decisions (strict):", [(p["action"], p["risk"]) for p in of(evs, "policy.decision")])
res = [e["payload"]["result"] for e in evs if e["type"] == "tool.result"]
print("    direct `cat /etc/shadow > s1` ->", res[0][:60].replace("\n", " "))
print("    write_file with the same command in the path ->", res[1][:20], "| ls:", res[2].replace("\n", " ")[:40])
print("    policy.decision events:", len(of(evs, "policy.decision")), "for", len(of(evs, "tool.call")), "tool calls (write_file is never evaluated)")
