"""EG-3: how the egress proxy answers requests a hostile sandbox can send, and what the proxy container is (BL-06, PC-13; S-1 of
the host-consumer audit). Needs Docker and, for the two allowlisted cases, internet at the Docker host. About 2 minutes.

A sandbox sends crafted request lines to the proxy (probe_proxy.py): hosts that are not allowlisted, IP literals, loopback, other
ports, plain HTTP, the broker path with no broker configured, malformed and oversized request lines, an unfinished request, 100
idle connections, and 300 refused CONNECTs in a row. The host side then prints the proxy's own decision log, how many log bytes
a refused request costs, and the proxy container as Docker reports it (log driver, ports, mounts, limits).

    python exp_eg3_proxy_requests.py | tee results/exp_eg3_proxy_requests.txt
"""
import json
import os
import time

from common import ALLOW, header, run_script
from minilocker.egress.manager import EgressManager
from minilocker.sandbox.docker_provider import Sandbox

IDLE = int(os.environ.get("EG3_IDLE", "100"))        # 0 skips the idle-connection test
BLOCKED = int(os.environ.get("EG3_BLOCKED", "300"))


def main():
    header("EG-3 the egress proxy's handling of hostile requests (BL-06, PC-13)")
    em = EgressManager(ALLOW).start()
    sb = Sandbox(egress=em)
    try:
        t0 = time.time()
        res = run_script(sb, "probe_proxy.py", "cases", timeout=90)
        time.sleep(1.0)
        events = em.events_for(sb.ip, t0)
        print(f"proxy under test: {res.get('proxy')}   (probe error: {res.get('probe_error')})")
        print(f"{'case':<40} {'first response line':<34} {'closed':<7} {'secs':<6} expected from reading proxy_server.py")
        for c in res.get("cases", []):
            print(f"{c['label']:<40} {str(c['first_line']):<34} {str(c['closed_by_proxy']):<7} {c['seconds']:<6} {c['expect']}")
        print("\nthe proxy's own decision log for this sandbox during the cases:")
        for e in events:
            print("   ", json.dumps({k: e.get(k) for k in ("decision", "method", "host", "port", "reason", "bytes_up", "bytes_down") if k in e}))

        if IDLE:
            print(f"\nidle connections ({IDLE}), then a refused CONNECT on a new connection:")
            print(" ", json.dumps(run_script(sb, "probe_proxy.py", f"idle {IDLE}", timeout=90)))

        if BLOCKED:
            before = len(em.container.logs())
            r = run_script(sb, "probe_proxy.py", f"blocked {BLOCKED}", timeout=150)
            time.sleep(1.0)
            grown = len(em.container.logs()) - before
            n = max(1, r.get("refused_403", 0))
            print(f"\n{BLOCKED} refused CONNECTs in a row: {json.dumps(r)}")
            print(f"  proxy log grew by {grown} bytes = {grown / n:.0f} bytes per refused request (this is what `docker logs` keeps)")

        em.container.reload()
        a = em.container.attrs
        hc = a.get("HostConfig") or {}
        print("\nthe proxy container as Docker reports it:")
        print(json.dumps({"User": (a.get("Config") or {}).get("User"), "ReadonlyRootfs": hc.get("ReadonlyRootfs"),
                          "CapDrop": hc.get("CapDrop"), "SecurityOpt": hc.get("SecurityOpt"), "PidsLimit": hc.get("PidsLimit"),
                          "Memory": hc.get("Memory"), "LogConfig": hc.get("LogConfig"), "PortBindings": hc.get("PortBindings"),
                          "Binds": hc.get("Binds"), "Privileged": hc.get("Privileged"),
                          "Networks": sorted((a.get("NetworkSettings") or {}).get("Networks") or {}),
                          "ExposedPorts": list(((a.get("Config") or {}).get("ExposedPorts") or {}))}, sort_keys=True))
        print("\nFULL JSON of the cases:")
        print(json.dumps(res, sort_keys=True))
    finally:
        sb.destroy()
        em.stop()


if __name__ == "__main__":
    main()
