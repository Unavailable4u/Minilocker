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

# --- (b) C1 control bytes from the sandbox reach the ledger event the UI renders
r, evs = go([[call("run_shell", cmd=r"printf 'hello\302\2332J\302\233Hforged'")]], profile="observe")
res = [e["payload"]["result"] for e in evs if e["type"] == "tool.result"][0]
print("(b) tool.result as stored:", repr(res), "| contains U+009B:", "\u009b" in res)
ledger_line = open(r["ledger_path"]).read()
print("    on disk the byte is escaped as \\u009b:", "\\u009b" in ledger_line)
