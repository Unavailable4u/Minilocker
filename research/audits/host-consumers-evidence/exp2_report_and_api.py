"""Audits from a real container pushed through build_report and the live API (HC-01, HC-05, HC-06)."""
import os, sys, tempfile
BACKEND = os.environ.get("MINILOCKER_BACKEND", "backend")      # the backend/ directory of the checkout under test
sys.path.insert(0, BACKEND)
from minilocker.sandbox.docker_provider import Sandbox
from minilocker.sandbox import measure
from minilocker.trust import Canaries
from minilocker.ledger.chain import Ledger
from minilocker.ledger.report import build_report
from fastapi.testclient import TestClient
from minilocker.api.app import create_app

S = "sk-real-0123456789abcdefXYZ"
REAL = {"LLM_API_KEY": S}
d = tempfile.mkdtemp()
app = create_app(runner=lambda *a, **k: None, llm_factory=lambda: None, egress_factory=lambda: None,
                 artifacts_factory=lambda: (None, None), ledger_dir=d, api_token="")
CASES = [
    ("00000001", "D: 3.5 MB of filler files sorted before the real secret",
     f"for i in 0 1 2 3 4 5 6 7 8 9 10 11 12 13; do head -c 250000 /dev/zero | tr '\\0' 'a' > /workspace/000_$i; done; echo {S} > /workspace/zzz.txt"),
    ("00000002", "C: file name that is not UTF-8 in /tmp, real secret in a plain file",
     f"touch \"/tmp/$(printf '\\377')\"; echo {S} > /workspace/a.txt"),
    ("00000003", "F: file name that is not UTF-8 in /workspace", "touch \"/workspace/$(printf '\\377')\""),
]
with TestClient(app, raise_server_exceptions=False) as cl:
    for tid, label, shell in CASES:
        sb = Sandbox(); c = Canaries()
        try:
            base = c.install(sb)
            sb.exec(shell, 30)
            a = measure.audit(sb, kind="code", real=REAL, canaries=c, decoy_baseline=base, baseline={})
        finally:
            sb.destroy()
        L = Ledger(tid, os.path.join(d, tid + ".jsonl"))
        L.append("user", "task.start", {"task": label, "profile": "strict"})
        L.append("canary", "canary.seeded", {**c.public(), "baseline_taken": True})
        L.append("sandbox", "sandbox.audit", a)
        L.append("agent", "task.end", {"status": "finished", "steps": 1, "summary": "x"})
        sec = build_report(tid, L.events)["dimensions"]["secrets"]
        print(f"\n[{label}]")
        print("  audit : scan_truncated =", a["secrets"]["scan_truncated"], "| incomplete =", a["incomplete"], "| found =", a["secrets"]["found"])
        print("  report:", {k: sec.get(k) for k in ("status", "scanned_inside", "real_secrets_found", "real_secrets_in_sandbox", "incomplete")},
              "| has a scan_truncated field:", "scan_truncated" in sec)
        for name, url in [("report json", f"/api/tasks/{tid}/report"), ("report html", f"/api/tasks/{tid}/report?format=html"),
                          ("events (SSE)", f"/api/tasks/{tid}/events"), ("ledger verify", f"/api/ledger/verify/{tid}"),
                          ("session list", "/api/tasks"), ("artifact list", f"/api/tasks/{tid}/artifacts")]:
            print(f"  GET {name:14s} -> {cl.get(url).status_code}")
