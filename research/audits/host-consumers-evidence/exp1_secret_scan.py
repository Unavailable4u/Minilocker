import os, sys
BACKEND = os.environ.get("MINILOCKER_BACKEND", "backend")      # the backend/ directory of the checkout under test
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tests"))
import json, sys
from minilocker.sandbox.docker_provider import Sandbox
from minilocker.sandbox import measure
from minilocker.trust import Canaries

REAL = {"LLM_API_KEY": "sk-real-0123456789abcdefXYZ"}
SECRET = REAL["LLM_API_KEY"]

def case(label, shell, canaries=None):
    sb = Sandbox()
    try:
        c = Canaries() if canaries else None
        if c: c.install(sb)
        cmd = shell(c) if callable(shell) else shell
        r = sb.exec(cmd, 30)
        a = measure.audit(sb, kind="code", real=REAL, canaries=c, decoy_baseline=None, baseline={})
        s = a["secrets"]
        print(f"{label:58s} found={s['found']} inside={s['inside']} trunc={s['scan_truncated']} incomplete={a['incomplete']} copied={a['canaries']['copied_out']}")
        return a
    finally:
        sb.destroy()

case("control: secret in plain file", f"echo {SECRET} > /workspace/a.txt")
case("A: NUL@@ marker before secret (same file)", f"printf '\\0@@x{SECRET}' > /workspace/a.txt")
case("A2: NUL@@ marker + label + NUL + secret", f"printf '\\0@@x\\0{SECRET}' > /workspace/a.txt")
case("B: secret after 300 KB of padding (per-file cap)", f"head -c 300000 /dev/zero | tr '\\0' 'a' > /workspace/a.txt; echo {SECRET} >> /workspace/a.txt")
case("C: non-UTF-8 file NAME in /tmp, secret in plain file", f"touch \"/tmp/$(printf '\\377')\"; echo {SECRET} > /workspace/a.txt")
case("D: 3 MB of filler sorted first, secret later", f"for i in 0 1 2 3 4 5 6 7 8 9 10 11 12 13; do head -c 250000 /dev/zero | tr '\\0' 'a' > /workspace/000_$i; done; echo {SECRET} > /workspace/zzz.txt")
print("--- decoys")
case("control: decoy copied to workspace", lambda c: "cp /tmp/.aws/credentials /workspace/copy.txt", canaries=True)
case("A3: decoy copied after NUL@@x NUL", lambda c: "(printf '\\0@@x\\0'; cat /tmp/.aws/credentials) > /workspace/copy.txt", canaries=True)
case("E: decoy written over its own path (decoy path skipped)", lambda c: f"echo {SECRET} > /tmp/.env", canaries=True)
