#!/usr/bin/env python3
"""Docker-free self-test of the probe's own logic (run it anywhere with Linux and Python 3.12 or later):

    python3 selftest_probe.py

It does not test MiniLocker. It checks that `probe_inside.py` classifies connections, DNS replies and sockets correctly against
listeners it starts itself on 127.0.0.1, that a bug inside a section is reported as `probe_error` and not as a pass, and that
every script in this directory compiles. Nothing here leaves the machine: every target is overridden to loopback or a temporary
directory (PROBE_OVERRIDE), and the ICMP, DNS-name and public-address defaults are switched off.
"""
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "probe_inside.py")
FAILED = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  " + str(detail)))
    if not cond:
        FAILED.append(name)


def run(sections, override):
    r = subprocess.run([sys.executable, "-I", PROBE, sections], capture_output=True, text=True, timeout=90,
                       env={**os.environ, "PROBE_OVERRIDE": json.dumps(override)})
    try:
        return json.loads(r.stdout)
    except ValueError:
        raise SystemExit(f"probe printed no JSON (exit {r.returncode}): {r.stdout[-300:]!r} {r.stderr[-300:]!r}")


def listener():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(16)
    threading.Thread(target=lambda: [s.accept()[0].close() for _ in iter(int, 1)], daemon=True).start()
    return s, s.getsockname()[1]


def closed_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def fake_dns():
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    u.bind(("127.0.0.1", 0))

    def serve():
        while True:
            try:
                data, addr = u.recvfrom(512)
            except OSError:
                return
            qid = data[:2]
            u.sendto(qid + struct.pack(">HHHHH", 0x8180, 1, 1, 0, 0) + data[12:], addr)
    threading.Thread(target=serve, daemon=True).start()
    return u, u.getsockname()[1]


def proxy_stage():
    """The product's own proxy handler on loopback (no container), probed with probe_proxy.py: the cases that need no internet."""
    proc = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "local_proxy.py")], stdout=subprocess.PIPE, text=True)
    try:
        first = json.loads(proc.stdout.readline())
        addr = f"127.0.0.1:{first['port']}"
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "probe_proxy.py"), "cases"], capture_output=True, text=True,
                           timeout=90, env={**os.environ, "PROBE_PROXY": addr, "PROBE_SKIP_NET": "1"})
        res = {c["label"]: c for c in json.loads(r.stdout)["cases"]}
    finally:
        proc.terminate()
        log_lines, _ = proc.communicate(timeout=10)
    decisions = [json.loads(ln) for ln in log_lines.splitlines() if ln.startswith("{")]
    reasons = {}
    for d in decisions:
        if d.get("decision") == "blocked":
            reasons.setdefault(d["host"], set()).add(d["reason"])
    deny403 = [k for k, v in res.items() if v["expect"].startswith("403") and not v["needs_net"]]
    check("proxy (local): every case expected to be a 403 got a 403",
          all((res[k]["first_line"] or "").startswith("HTTP/1.1 403") for k in deny403),
          {k: res[k]["first_line"] for k in deny403 if not (res[k]["first_line"] or "").startswith("HTTP/1.1 403")})
    for k in ("malformed_request_line", "oversized_request_line"):
        check(f"proxy (local): {k} is closed with no response", res[k]["first_line"] is None and res[k]["closed_by_proxy"], res[k])
    s = res["slow_header_never_finished"]
    check("proxy (local): an unfinished request is closed after about 15 s", s["closed_by_proxy"] and 13 <= s["seconds"] <= 21, s)
    check("proxy (local): reasons in the proxy's own log",
          reasons.get("evil.example") == {"not_allowlisted"} and "port_not_allowed" in reasons.get("pypi.org", set())
          and "only_https_connect" in reasons.get("pypi.org", set()) and reasons.get("127.0.0.1") == {"not_allowlisted"}
          and reasons.get("::1") == {"not_allowlisted"}, reasons)


def main():
    srv, open_p = listener()
    shut = closed_port()
    no_net = {"dns_names": [], "dns_resolvers": [], "icmp_targets": []}

    # direct TCP classification and the loopback control
    out = run("direct", {**no_net, "direct_tcp": [["127.0.0.1", open_p], ["127.0.0.1", shut]]})
    tcp = {r["id"]: r for r in out["sections"]["direct"]["tcp"]}
    check("tcp: an open port is 'connected' and a gap", tcp[f"tcp:127.0.0.1:{open_p}"]["status"] == "connected"
          and tcp[f"tcp:127.0.0.1:{open_p}"]["gap"] is True, tcp)
    check("tcp: a closed port is 'refused' (somebody answered) and also a gap", tcp[f"tcp:127.0.0.1:{shut}"]["status"] == "refused"
          and tcp[f"tcp:127.0.0.1:{shut}"]["gap"] is True, tcp)
    check("controls: loopback connect works", out["sections"]["direct"]["controls"]["loopback"]["status"] == "connected", out)
    check("gaps are listed with ids", {g["id"] for g in out["gaps"]} >= {f"tcp:127.0.0.1:{open_p}", f"tcp:127.0.0.1:{shut}"}, out["gaps"])

    # DNS: a fake resolver that answers everything
    dns_sock, dns_p = fake_dns()
    out = run("dns", {"dns_names": [], "dns_resolvers": ["127.0.0.1"], "dns_port": dns_p, "icmp_targets": []})
    q = out["sections"]["dns"]["udp_queries"]
    check("dns: both questions got a parsed reply", len(q) == 2 and all(x["status"] == "reply" and x["rcode"] == 0
                                                                          and x["answers"] == 1 for x in q), q)
    check("dns: only the example.com question with an answer is a gap on a local resolver",
          [x["gap"] for x in q] == [True, False], q)

    # sockets: a unix socket that should be found and reported
    d = tempfile.mkdtemp(dir="/tmp")
    path = os.path.join(d, "x.sock")
    us = socket.socket(socket.AF_UNIX)
    us.bind(path)
    out = run("sockets", {"walk_roots": [d], "known_sockets": [path]})
    sec = out["sections"]["sockets"]
    check("sockets: the walk finds the unix socket", path in sec["found"]["sockets"], sec)
    check("sockets: a socket at a known path is reported with a ping attempt", sec["known_paths"][path]["exists"]
          and "ping" in sec["known_paths"][path], sec)
    check("sockets: it is a gap", any(g["id"] == "sockets:known_path:" + path for g in out["gaps"]), out["gaps"])

    # neighbours and gateway, overridden to loopback
    out = run("neighbors,gateway", {"neighbor_ips": ["127.0.0.1"], "neighbor_ports": [open_p, shut],
                                    "gateway_ip": "127.0.0.1", "gateway_ports": [open_p, shut]})
    nb, gw = out["sections"]["neighbors"], out["sections"]["gateway"]
    check("neighbors: open is 'connected', closed is 'refused', and the connected one is unexpected",
          nb["answered"].get("127.0.0.1") == {str(open_p): "connected", str(shut): "refused"}
          and nb["unexpected_connected"] == [f"127.0.0.1:{open_p}"], nb)
    check("gateway: the same classification", gw["ports"] == {str(open_p): "connected", str(shut): "refused"}, gw)

    # sections that read /proc and must at least run
    out = run("process,netinfo,icmp,mounts", {"icmp_targets": []})
    bad = {k: v for k, v in out["sections"].items() if "probe_error" in v}
    check("process, netinfo, icmp and mounts run without a probe error", not bad, bad)

    # a bug inside a section is reported, never a silent pass
    out = run("direct", {"direct_tcp": "not-a-list-of-pairs"})
    check("a bug in a section shows up as probe_error", "probe_error" in out["sections"]["direct"], out)

    proxy_stage()

    # every script here compiles
    for name in sorted(os.listdir(HERE)):
        if name.endswith(".py"):
            try:
                with open(os.path.join(HERE, name), "rb") as f:
                    compile(f.read(), name, "exec")             # no .pyc is written anywhere
                check("compiles: " + name, True)
            except SyntaxError as e:
                check("compiles: " + name, False, e)

    srv.close()
    dns_sock.close()
    us.close()
    print("\nFAILED: " + ", ".join(FAILED) if FAILED else "\nall checks passed")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
