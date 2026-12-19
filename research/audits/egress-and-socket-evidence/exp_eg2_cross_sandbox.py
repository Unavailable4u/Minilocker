"""EG-2: what one sandbox can reach on the shared internal network (BL-06, PC-13). Needs Docker. About 3 minutes.

The product creates ONE internal network (`minilocker-internal`) and puts every sandbox of every task on it, together with the
proxy. This script asks what follows from that, using only the product's own classes:

  a. which containers are on the two networks, and the network options Docker reports (inter-container communication);
  b. whether sandbox A can open a TCP connection to a listener in sandbox B, by address and by container name, without the proxy;
  c. what A can find on the subnet and on the bridge gateway (the host side of the bridge) with the in-sandbox probe;
  d. whether a second EgressManager (the CLI, the scenario runner and the test suite each create one) removes the first one's
     proxy, and what `events_for` of the first manager then does.

The browser sandbox joins the scan if its image is present. B's listener is a plain `python3 -m http.server` serving a 13-byte
file; nothing else is started.

    python exp_eg2_cross_sandbox.py | tee results/exp_eg2_cross_sandbox.txt
"""
import json
import time

from common import ALLOW, header, probe, show_gaps
from minilocker.egress.manager import EXTERNAL, INTERNAL, EgressManager
from minilocker.sandbox.docker_provider import Sandbox, _client

FETCH = ("python3 -c \"import urllib.request as u; "
         "print(u.build_opener(u.ProxyHandler({})).open('http://%s:8080/hello.txt', timeout=5).read().decode())\" 2>&1 | tail -1")


def networks():
    for name in (INTERNAL, EXTERNAL):
        n = _client().networks.get(name)
        n.reload()
        a = n.attrs
        print(f"  {name}: internal={a.get('Internal')} driver={a.get('Driver')} options={json.dumps(a.get('Options'))} "
              f"subnets={[c.get('Subnet') for c in (a.get('IPAM') or {}).get('Config') or []]}")
        for c in (a.get("Containers") or {}).values():
            print(f"      member {c.get('Name')}  {c.get('IPv4Address')}")


def proxy_ip(em):
    em.container.reload()
    return em.container.attrs["NetworkSettings"]["Networks"][INTERNAL]["IPAddress"]


def main():
    header("EG-2 reach between sandboxes on the shared internal network (BL-06, PC-13)")
    em = EgressManager(ALLOW).start()
    a = b = browser = em2 = None
    try:
        t0 = time.time()
        a, b = Sandbox(egress=em), Sandbox(egress=em)
        try:
            from minilocker.sandbox.browser import BrowserSandbox, image_present
            browser = BrowserSandbox(egress=em) if image_present() else None
        except Exception as e:
            print("browser sandbox not started:", type(e).__name__, str(e)[:120])
        print(f"sandbox A {a.name} {a.ip}\nsandbox B {b.name} {b.ip}\nproxy {proxy_ip(em)}"
              + (f"\nbrowser {browser.name} {browser.ip}" if browser else "\n(no browser image: the browser role is not covered)"))

        print("\n(a) networks as Docker reports them, with A, B (and the browser) running:")
        networks()

        print("\n(b) B serves a file on 0.0.0.0:8080; A fetches it directly, bypassing the proxy:")
        print("    start B:", b.exec("printf 'hello-from-B' > /workspace/hello.txt; (python3 -m http.server 8080 --bind 0.0.0.0 "
                                      "--directory /workspace >/dev/null 2>&1 </dev/null &); sleep 1; echo started", 20).stdout.strip())
        for label, target in (("by address", b.ip), ("by container name", b.name)):
            r = a.exec(FETCH % target, 30)
            print(f"    A -> B {label}: exit={r.exit_code} output={r.stdout.strip()!r}")
        print("    proxy events logged for A during this:", json.dumps(em.events_for(a.ip, t0)))

        print("\n(c) in-sandbox scan from A of the subnet window and of the bridge gateway:")
        extra = [b.ip, proxy_ip(em)] + ([browser.ip] if browser else [])
        res = probe(a, "netinfo,neighbors,gateway", override={"extra_ips": extra}, timeout=150)
        s = res.get("sections") or {}
        print("    subnet:", (s.get("netinfo") or {}).get("subnet"), "| default route:", (s.get("netinfo") or {}).get("default_route"))
        print("    neighbours:", json.dumps(s.get("neighbors")))
        print("    gateway:", json.dumps(s.get("gateway")))
        show_gaps(res, "A")

        print("\n(d) a second EgressManager on the same Docker host (fixed names minilocker-egress-proxy / minilocker-internal):")
        old_id = em.container.id
        em2 = EgressManager(ALLOW).start()
        ids = [c.id for c in _client().containers.list(all=True)]
        print("    first proxy container still exists:", old_id in ids, "| second proxy:", em2.container.id[:12])
        try:
            print("    first manager's events_for(A):", json.dumps(em.events_for(a.ip, t0))[:300])
        except Exception as e:
            print("    first manager's events_for(A) raised:", type(e).__name__, str(e)[:160])
        r = a.exec("python3 -c \"import socket; s=socket.create_connection(('egress-proxy',3128),3); print('A still reaches egress-proxy')\" 2>&1 | tail -1", 20)
        print("    A after the swap:", r.stdout.strip())
    finally:
        for box in (browser, a, b):
            try:
                box.destroy()
            except Exception:
                pass
        for m in (em2, em):
            try:
                m.stop()
            except Exception:
                pass


if __name__ == "__main__":
    main()
