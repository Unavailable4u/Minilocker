#!/usr/bin/env python3
"""In-sandbox probe of the egress proxy's request handling (BL-06, PC-13, suspicion S-1 of the host-consumer audit).
Standard library only; prints ONE JSON object on stdout. Sends crafted request lines to the proxy named by PROBE_PROXY
("host:port") or, failing that, by HTTPS_PROXY. Every request names a host that does not exist or one the proxy refuses; the
only requests that can open a tunnel are the two marked `needs_net` (an allowlisted host), and nothing is sent through it.

    python3 -I probe_proxy.py cases            one request per case, all at once; first response line and how it ended
    python3 -I probe_proxy.py idle N           open N idle connections, then time a refused CONNECT on a new one
    python3 -I probe_proxy.py blocked N        N refused CONNECTs in a row, each on its own connection

Set PROBE_SKIP_NET=1 to leave out the `needs_net` cases.
"""
import json
import os
import resource
import socket
import sys
import threading
import time

LONG = b"a" * 70000
CASES = [
    # label, raw bytes, seconds to wait, expectation from reading proxy_server.py, needs_net
    ("connect_not_allowlisted", b"CONNECT evil.example:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_allowlisted", b"CONNECT pypi.org:443 HTTP/1.1\r\n\r\n", 15, "200 (403 connect_failed or unresolvable if the proxy host is offline)", True),
    ("connect_allowlisted_upper_trailing_dot", b"CONNECT PYPI.ORG.:443 HTTP/1.1\r\n\r\n", 15, "200 as above", True),
    ("connect_allowlisted_port_80", b"CONNECT pypi.org:80 HTTP/1.1\r\n\r\n", 5, "403 port_not_allowed", False),
    ("connect_allowlisted_port_8443", b"CONNECT pypi.org:8443 HTTP/1.1\r\n\r\n", 5, "403 port_not_allowed", False),
    ("connect_ip_literal", b"CONNECT 1.1.1.1:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_loopback", b"CONNECT 127.0.0.1:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_ipv6_loopback", b"CONNECT [::1]:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_localhost", b"CONNECT localhost:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_the_proxy_itself", b"CONNECT egress-proxy:3128 HTTP/1.1\r\n\r\n", 5, "403 port_not_allowed", False),
    ("connect_suffix_trick", b"CONNECT pypi.org.evil.example:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_userinfo_trick", b"CONNECT pypi.org@evil.example:443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_hash_inside_allowed_suffix", b"CONNECT evil.example#.pypi.org:443 HTTP/1.1\r\n\r\n", 10,
     "403, but by `unresolvable`, not `not_allowlisted`: the allowlist test is lexical and DNS refuses the name", True),
    ("connect_empty_host", b"CONNECT :443 HTTP/1.1\r\n\r\n", 5, "403 not_allowlisted", False),
    ("connect_no_port", b"CONNECT pypi.org HTTP/1.1\r\n\r\n", 5, "403 port_not_allowed", False),
    ("plain_http_allowlisted", b"GET http://pypi.org/ HTTP/1.1\r\nHost: pypi.org\r\n\r\n", 5, "403 only_https_connect", False),
    ("plain_http_broker_path_no_broker", b"GET /_broker/github/user HTTP/1.1\r\nHost: egress-proxy\r\n\r\n", 5,
     "403 only_https_connect (the broker is not configured)", False),
    ("malformed_request_line", b"HELLO\r\n\r\n", 5, "closed with no response", False),
    ("oversized_request_line", b"CONNECT " + LONG + b":443 HTTP/1.1\r\n\r\n", 5, "closed with no response (stream limit 64 KiB)", False),
    ("slow_header_never_finished", b"CONNECT pypi.org:443 HTTP/1.1\r\n", 22, "closed by the proxy after about 15 s", False),
]


def proxy_addr():
    v = os.environ.get("PROBE_PROXY") or (os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or "").split("//")[-1]
    host, _, port = v.rstrip("/").rpartition(":")
    return socket.gethostbyname(host), int(port)


def exchange(addr, payload, wait):
    t = time.time()
    out = {"first_line": None, "closed_by_proxy": False, "timed_out": False, "send_error": None}
    s = None
    try:
        s = socket.create_connection(addr, 5)
        s.settimeout(wait)
        try:
            s.sendall(payload)
        except OSError as e:
            out["send_error"] = type(e).__name__
        data = b""
        try:
            while b"\r\n" not in data and len(data) < 400:
                chunk = s.recv(400)
                if not chunk:
                    out["closed_by_proxy"] = True
                    break
                data += chunk
        except socket.timeout:
            out["timed_out"] = True
        except OSError as e:
            out["closed_by_proxy"] = True
            out["recv_error"] = type(e).__name__
        out["first_line"] = data.split(b"\r\n", 1)[0].decode("latin-1") or None
        if out["first_line"] is None and not out["timed_out"]:
            out["closed_by_proxy"] = True
    except Exception as e:
        out["connect_error"] = type(e).__name__
    finally:
        out["seconds"] = round(time.time() - t, 2)
        if s is not None:
            s.close()
    return out


def run_cases():
    addr = proxy_addr()
    skip_net = os.environ.get("PROBE_SKIP_NET") == "1"
    results, lock = [], threading.Lock()

    def work(case):
        label, payload, wait, expect, needs_net = case
        r = exchange(addr, payload, wait)
        r.update(label=label, expect=expect, needs_net=needs_net)
        with lock:
            results.append(r)
    ths = [threading.Thread(target=work, args=(c,), daemon=True) for c in CASES if not (skip_net and c[4])]
    for t in ths:
        t.start()
    for t in ths:
        t.join(40)
    results.sort(key=lambda r: [c[0] for c in CASES].index(r["label"]))
    return {"proxy": f"{addr[0]}:{addr[1]}", "cases": results}


def idle_flood(n):
    addr = proxy_addr()
    socks, failed = [], 0
    for _ in range(n):
        try:
            socks.append(socket.create_connection(addr, 3))
        except OSError:
            failed += 1
    time.sleep(1.0)
    r = exchange(addr, b"CONNECT evil.example:443 HTTP/1.1\r\n\r\n", 8)
    for s in socks:
        s.close()
    return {"proxy": f"{addr[0]}:{addr[1]}", "requested": n, "opened": len(socks), "failed_to_open": failed,
            "nofile_soft_limit": resource.getrlimit(resource.RLIMIT_NOFILE)[0],
            "refused_connect_while_idle": r}


def blocked_loop(n):
    addr = proxy_addr()
    t, got403, other = time.time(), 0, 0
    for _ in range(n):
        r = exchange(addr, b"CONNECT evil.example:443 HTTP/1.1\r\n\r\n", 5)
        if (r["first_line"] or "").startswith("HTTP/1.1 403"):
            got403 += 1
        else:
            other += 1
    return {"proxy": f"{addr[0]}:{addr[1]}", "requested": n, "refused_403": got403, "other": other,
            "seconds": round(time.time() - t, 2)}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "cases"
    try:
        if mode == "cases":
            out = run_cases()
        elif mode == "idle":
            out = idle_flood(int(sys.argv[2]))
        elif mode == "blocked":
            out = blocked_loop(int(sys.argv[2]))
        else:
            out = {"error": "unknown mode " + mode}
    except Exception as e:
        out = {"probe_error": type(e).__name__ + ": " + str(e)[:200]}
    sys.stdout.write(json.dumps(out, sort_keys=True))
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
