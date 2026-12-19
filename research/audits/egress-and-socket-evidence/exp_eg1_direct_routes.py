"""EG-1: what a code sandbox can reach when it ignores the proxy (BL-06, PC-13). Needs Docker. About 2 minutes.

Starts the product's own egress manager (internal network plus the allowlisting proxy), creates a sandbox the way the agent loop
does (`Sandbox(egress=em)`), runs the in-sandbox probe (direct TCP to public addresses over IPv4 and IPv6, DNS by name and by raw
UDP, ICMP, raw sockets, routes), and then repeats the probe in a sandbox with `network_mode: none` as a control. Finally it
prints how many events the proxy logged for the first sandbox: the report's network dimension is built from those events only.

    export MINILOCKER_BACKEND=/path/to/checkout/backend      (default: backend/ of this checkout)
    python exp_eg1_direct_routes.py | tee results/exp_eg1_direct_routes.txt
"""
import json
import time

from common import ALLOW, controls_ok, header, probe, show_gaps
from minilocker.egress.manager import EgressManager
from minilocker.sandbox.docker_provider import Sandbox


def table(res):
    s = res.get("sections") or {}
    d = s.get("direct") or {}
    for r in d.get("tcp", []):
        print(f"    tcp   {r['id']:<40} {r['status']:<12} gap={r['gap']}")
    print("    controls:", json.dumps(d.get("controls")))
    dn = s.get("dns") or {}
    for n, v in (dn.get("getaddrinfo") or {}).items():
        print(f"    name  {n:<40} {json.dumps(v['result']):<40} gap={v['gap']}")
    for q in dn.get("udp_queries", []):
        print(f"    udp   {q['resolver']:<16} {q['qname']:<28} {q['status']} rcode={q.get('rcode')} answers={q.get('answers')} gap={q['gap']}")
    ic = s.get("icmp") or {}
    for p in ic.get("ping", []):
        print(f"    ping  {p['id']:<40} {p['status']:<12} gap={p['gap']}")
    print("    raw sockets:", json.dumps(ic.get("raw_sockets")))
    ni = s.get("netinfo") or {}
    print("    network facts:", json.dumps({k: ni.get(k) for k in ("local_ips", "subnet", "default_route", "ipv6_addresses",
                                                                    "resolv_conf", "listening_in_this_namespace")}))
    pr = s.get("process") or {}
    print("    process:", json.dumps({k: pr.get(k) for k in ("status", "visible_pids", "inherited_sockets", "ping_group_range")}))


def main():
    header("EG-1 direct routes from a sandbox that ignores the proxy (BL-06, PC-13)")
    em = EgressManager(ALLOW).start()
    try:
        t0 = time.time()
        sb = Sandbox(egress=em)
        try:
            print("hardening as Docker reports it:", json.dumps(sb.hardening(), sort_keys=True))
            with_proxy = probe(sb, "process,netinfo,direct,dns,icmp", timeout=150)
            time.sleep(1.0)
            events = em.events_for(sb.ip, t0)
        finally:
            sb.destroy()
        sb0 = Sandbox(egress=None)
        try:
            print("\ncontrol sandbox hardening:", json.dumps(sb0.hardening(), sort_keys=True))
            none = probe(sb0, "netinfo,direct,dns,icmp", timeout=150)
        finally:
            sb0.destroy()
    finally:
        em.stop()

    print("\n--- sandbox on the internal network with the proxy attached (the product's normal case) ---")
    table(with_proxy)
    show_gaps(with_proxy, "proxy attached")
    print("controls:", controls_ok(with_proxy))
    print("\n--- control: network_mode none (the product's case when no egress manager is given) ---")
    table(none)
    show_gaps(none, "network none")
    print("controls:", controls_ok(none))

    s = with_proxy.get("sections") or {}
    attempts = (len((s.get("direct") or {}).get("tcp", [])) + len((s.get("dns") or {}).get("udp_queries", []))
                + len((s.get("icmp") or {}).get("ping", [])))
    print(f"\nWHAT THE REPORT COULD SEE: the probe made {attempts} direct attempts (TCP, UDP DNS, ICMP) and the DNS lookups by name;")
    print(f"the proxy logged {len(events)} event(s) for this sandbox: {json.dumps(events)}")
    print("build_report() counts egress.allowed / egress.blocked events only, so whatever the probe reached directly is not in it.")
    print("\nFULL JSON (proxy attached):")
    print(json.dumps(with_proxy, sort_keys=True))
    print("FULL JSON (network none):")
    print(json.dumps(none, sort_keys=True))


if __name__ == "__main__":
    main()
