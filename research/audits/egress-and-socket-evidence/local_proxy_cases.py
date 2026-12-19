#!/usr/bin/env python3
"""Prints how the product's own proxy handler answers each case of probe_proxy.py, on loopback and without Docker (tag: run-local).

    python3 local_proxy_cases.py | tee results/local_proxy_cases.txt

The two cases that need an allowlisted host to resolve (`needs_net`) are left out. Takes about 25 seconds (the unfinished
request is closed by the proxy after 15 s). The container adds nothing to the request handling, but it does add the network, so
this does not replace exp_eg3_proxy_requests.py.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    proc = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "local_proxy.py")], stdout=subprocess.PIPE, text=True)
    try:
        port = json.loads(proc.stdout.readline())["port"]
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "probe_proxy.py"), "cases"], capture_output=True, text=True,
                           timeout=90, env={**os.environ, "PROBE_PROXY": f"127.0.0.1:{port}", "PROBE_SKIP_NET": "1"})
        cases = json.loads(r.stdout)["cases"]
    finally:
        proc.terminate()
        log, _ = proc.communicate(timeout=10)
    print("tag: run-local (the product's proxy handler on 127.0.0.1, python", sys.version.split()[0] + ")")
    print(f"{'case':<40} {'first response line':<28} {'closed':<7} {'secs':<6} expected from reading")
    for c in cases:
        print(f"{c['label']:<40} {str(c['first_line']):<28} {str(c['closed_by_proxy']):<7} {c['seconds']:<6} {c['expect']}")
    print("\nthe proxy's own decision log (arrival order; the cases ran at the same time):")
    for ln in log.splitlines():
        if ln.startswith("{"):
            d = json.loads(ln)
            if d.get("decision") != "listening":
                print("   ", json.dumps({k: d.get(k) for k in ("decision", "method", "host", "port", "reason") if k in d}))


if __name__ == "__main__":
    main()
