import os, sys
BACKEND = os.environ.get("MINILOCKER_BACKEND", "backend")      # the backend/ directory of the checkout under test
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tests"))
import sys, json, time
from minilocker.artifacts import export_workspace, parse_export, MemoryArtifactStore
from minilocker.artifacts.export import MAX_TOTAL_BYTES
from minilocker.sandbox.docker_provider import Sandbox

# 1. HONEST exporter, real sandbox: an agent that only creates many small files
sb = Sandbox(workspace_mb=64)
try:
    r = sb.exec("python3 -I -c \"import os\nfor i in range(30000): open('/workspace/f%d' % i,'w').close()\"", 60)
    print("create files exit", r.exit_code, r.stderr[:100])
    ev = []
    t = time.time()
    out = export_workspace(sb, MemoryArtifactStore(), "0123abcd", lambda a, t_, p=None: ev.append((t_, p)))
    from collections import Counter
    c = Counter(t_ for t_, _ in ev)
    print(f"honest export of 30,000 empty files: {out}  ledger events written: {dict(c)}  ({time.time()-t:.1f}s)")
finally:
    sb.destroy()

# 2. forged stream: how many skip records fit under the host's output cap
one = b'{"skip":"a","n":1}\n'
raw = one * ((MAX_TOTAL_BYTES + 200_000) // len(one))
t = time.time(); ex = parse_export(raw)
print(f"forged stream of {len(raw)/1e6:.1f} MB -> {len(ex.skipped):,} skipped records (would be {len(ex.skipped):,} ledger events), parse {time.time()-t:.2f}s")

# 3. nested JSON header (header cap is 4096 bytes)
for depth in (1000, 2000, 4000):
    raw = b"[" * depth + b"]" * depth + b"\n"
    try:
        parse_export(raw); print(f"nested header depth {depth}: handled")
    except BaseException as e:
        print(f"nested header depth {depth}: raises {type(e).__name__}")
# the same shape through the browser RPC (cap 6 MB) and the manifest reader
import json as j
big = ("[" * 100000)
try: j.loads(big)
except BaseException as e: print("json.loads on 100k '[' (browser reply path):", type(e).__name__, "is ValueError?", isinstance(e, ValueError))
