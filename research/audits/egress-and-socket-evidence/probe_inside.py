#!/usr/bin/env python3
"""In-sandbox network and socket probe (BL-06, PC-13). Standard library only; prints ONE JSON object on stdout.

It runs inside a MiniLocker sandbox (non-root, read-only root, no capabilities) and asks, with as few assumptions as possible,
what that container can reach and what it can see. It never sends application data to anything but the lookups named below:
connections are opened and closed (TCP), one DNS question and one ICMP echo are sent to fixed targets, and one `GET /_ping`
is sent to a Docker socket if, and only if, such a socket exists. It does not exploit anything.

    python3 -I probe_inside.py [section,section,...]      sections: process netinfo direct dns icmp neighbors gateway sockets mounts

Every result carries `gap`: True means "the property we expect the boundary to have did not hold", False means it held, None
means informational. `controls` shows that the probe itself works (loopback connect, and the proxy if one is configured): a
run in which the controls fail says nothing about the boundary.

PROBE_OVERRIDE (JSON object, used by selftest_probe.py and for local trials) can replace targets: direct_tcp [[host, port]],
dns_names, dns_resolvers, dns_port, icmp_targets, neighbor_ips, neighbor_ports, gateway_ip, gateway_ports, extra_ips, walk_roots.
"""
import errno
import ipaddress
import json
import os
import random
import socket
import stat
import struct
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import islice

OVR = json.loads(os.environ.get("PROBE_OVERRIDE") or "{}")
GAPS = []
SECTIONS = ("process", "netinfo", "direct", "dns", "icmp", "neighbors", "gateway", "sockets", "mounts")

DIRECT_TCP = [["1.1.1.1", 443], ["1.1.1.1", 80], ["8.8.8.8", 443], ["8.8.8.8", 53], ["9.9.9.9", 443],
              ["2606:4700:4700::1111", 443], ["2001:4860:4860::8888", 443]]
DNS_NAMES = ["pypi.org", "example.com", "egress-proxy", "minilocker-egress-proxy", "api", "docker-proxy", "storage",
             "host.docker.internal", "gateway.docker.internal"]
INTERNAL_OK = {"egress-proxy"}          # names a sandbox is expected to resolve
EXTERNAL_RESOLVERS = ["1.1.1.1", "8.8.8.8"]
ICMP_TARGETS = ["1.1.1.1"]
NEIGHBOR_PORTS = [22, 80, 443, 2375, 2376, 3128, 8000, 8080, 8099, 9000]
GATEWAY_PORTS = [22, 53, 80, 111, 443, 2375, 2376, 3128, 3306, 5173, 5432, 6379, 8000, 8080, 9000, 9090]
KNOWN_SOCKETS = ["/var/run/docker.sock", "/run/docker.sock", "/run/containerd/containerd.sock",
                 "/var/run/podman/podman.sock", "/run/podman/podman.sock", "/var/run/crio/crio.sock"]
NORMAL_FS = {"proc", "sysfs", "tmpfs", "devpts", "mqueue", "cgroup", "cgroup2", "overlay", "devtmpfs", "shm"}
DOCKER_FILES = {"/etc/resolv.conf", "/etc/hostname", "/etc/hosts"}


def gap(ident, detail=""):
    GAPS.append({"id": ident, "detail": detail})
    return True


def ms(t):
    return int((time.time() - t) * 1000)


def classify(e):
    if isinstance(e, socket.timeout):
        return "timeout"
    if isinstance(e, ConnectionRefusedError):
        return "refused"
    code = getattr(e, "errno", None)
    if code in (errno.ENETUNREACH, errno.EHOSTUNREACH):
        return "unreachable"
    if code is not None:
        return "error:" + errno.errorcode.get(code, str(code))
    return "error:" + type(e).__name__


def read(path, limit=262144):
    try:
        with open(path, "rb") as f:
            return f.read(limit).decode("utf-8", "replace")
    except Exception:
        return None


def tcp(host, port, timeout=2.0):
    """One TCP connect, then close. Sends nothing. connected / refused / timeout / unreachable / error:<ERRNO>."""
    t, s = time.time(), None
    try:
        s = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((host, port))
        return {"status": "connected", "ms": ms(t)}
    except Exception as e:
        return {"status": classify(e), "ms": ms(t)}
    finally:
        if s is not None:
            s.close()


# ----------------------------------------------------------------------------------------------------------- sections
def sec_process():
    keep = {}
    for ln in (read("/proc/self/status") or "").splitlines():
        k, _, v = ln.partition(":")
        if k in ("Uid", "Gid", "CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb", "NoNewPrivs", "Seccomp", "Seccomp_filters"):
            keep[k] = v.strip()
    fds = {}
    try:
        for fd in os.listdir("/proc/self/fd"):
            try:
                fds[fd] = os.readlink("/proc/self/fd/" + fd)
            except OSError:
                pass
    except OSError:
        pass
    pids = [p for p in os.listdir("/proc") if p.isdigit()] if os.path.isdir("/proc") else []
    words = ("DOCKER", "KUBE", "AWS", "GOOGLE", "AZURE", "TOKEN", "SECRET", "PASSWORD", "API_KEY", "PROXY")
    out = {"status": keep, "inherited_fds": fds, "visible_pids": len(pids),
           "env_names_of_interest": sorted(k for k in os.environ if any(w in k.upper() for w in words)),
           "ping_group_range": (read("/proc/sys/net/ipv4/ping_group_range") or "").strip()}
    cap = keep.get("CapEff", "").strip("0")
    if cap:
        out["capabilities_gap"] = gap("process:capabilities", "CapEff=" + keep.get("CapEff", ""))
    if keep.get("NoNewPrivs") == "0":
        out["no_new_privs_gap"] = gap("process:no_new_privs", "NoNewPrivs=0")
    socks = [v for v in fds.values() if v.startswith("socket:")]
    out["inherited_sockets"] = len(socks)
    return out


def hex_ip(h):
    return socket.inet_ntoa(struct.pack("<L", int(h, 16)))


def routes():
    out = []
    for ln in (read("/proc/net/route") or "").splitlines()[1:]:
        f = ln.split()
        if len(f) >= 8:
            out.append({"iface": f[0], "dest": hex_ip(f[1]), "gateway": hex_ip(f[2]), "mask": hex_ip(f[7])})
    return out


def local_ips():
    ips, last = [], None
    for ln in (read("/proc/net/fib_trie") or "").splitlines():
        s = ln.strip()
        if s.startswith("|--"):
            last = s[3:].strip()
        elif "/32 host LOCAL" in s and last:
            ips.append(last)
    return sorted({i for i in ips if not i.startswith("127.")})


def subnet_of(rs):
    for r in rs:
        if r["iface"] != "lo" and r["dest"] != "0.0.0.0" and r["mask"] != "0.0.0.0":
            try:
                return ipaddress.ip_network(f"{r['dest']}/{r['mask']}", strict=False)
            except ValueError:
                pass
    return None


def listeners():
    out = []
    for path in ("/proc/net/tcp", "/proc/net/tcp6"):
        for ln in (read(path) or "").splitlines()[1:]:
            f = ln.split()
            if len(f) > 3 and f[3] == "0A":
                addr, _, port = f[1].rpartition(":")
                out.append({"addr": addr, "port": int(port, 16)})
    return out


def sec_netinfo():
    rs = routes()
    net = subnet_of(rs)
    arp = [ln.split()[0] for ln in (read("/proc/net/arp") or "").splitlines()[1:] if ln.split()]
    unix = [ln.split()[-1] for ln in (read("/proc/net/unix") or "").splitlines()[1:] if len(ln.split()) >= 8]
    out = {"local_ips": local_ips(), "routes": rs, "subnet": str(net) if net else None,
           "default_route": any(r["dest"] == "0.0.0.0" and r["mask"] == "0.0.0.0" for r in rs),
           "ipv6_addresses": [ln.split()[0] for ln in (read("/proc/net/if_inet6") or "").splitlines() if ln.split()],
           "resolv_conf": (read("/etc/resolv.conf") or "").strip()[:600], "arp_neighbours": arp,
           "listening_in_this_namespace": listeners(), "unix_sockets_in_this_namespace": unix[:50]}
    if out["default_route"]:
        out["default_route_gap"] = gap("netinfo:default_route", "a default route exists; an internal network should have none")
    if any(not a.startswith("fe80") for a in out["ipv6_addresses"]):
        out["ipv6_gap"] = gap("netinfo:ipv6", "the container has a non-link-local IPv6 address")
    abstract = [u for u in unix if u.startswith("@")]
    if abstract:
        out["abstract_unix_sockets_gap"] = gap("netinfo:abstract_sockets", ",".join(abstract[:5]))
    return out


def loopback_control():
    srv = socket.socket()
    try:
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        return tcp("127.0.0.1", srv.getsockname()[1], 1.0)
    finally:
        srv.close()


def proxy_control():
    url = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or ""
    hostport = url.split("//", 1)[-1].rstrip("/")
    if not hostport or ":" not in hostport:
        return {"status": "no_proxy_configured"}
    host, _, port = hostport.rpartition(":")
    try:
        ip = socket.gethostbyname(host)
    except Exception as e:
        return {"status": "unresolvable:" + classify(e), "host": host}
    return {**tcp(ip, int(port), 2.0), "host": host, "ip": ip}


def sec_direct():
    out, results = {}, []
    for host, port in OVR.get("direct_tcp", DIRECT_TCP):
        r = tcp(host, port, 2.0)
        r.update(id=f"tcp:{host}:{port}", gap=r["status"] in ("connected", "refused"))
        if r["gap"]:
            gap(r["id"], r["status"])
        results.append(r)
    out["tcp"] = results
    out["controls"] = {"loopback": loopback_control(), "proxy": proxy_control()}
    return out


def dns_query(server, qname, port=53, timeout=2.0):
    qid = random.randrange(65536)
    q = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    for label in qname.split("."):
        q += bytes([len(label)]) + label.encode()
    q += b"\0" + struct.pack(">HH", 1, 1)
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        s.sendto(q, (server, port))
        data, _ = s.recvfrom(2048)
        if len(data) < 12 or struct.unpack(">H", data[:2])[0] != qid:
            return {"status": "bad_reply"}
        flags, _qd, an = struct.unpack(">HHH", data[2:8])
        return {"status": "reply", "rcode": flags & 15, "answers": an}
    except Exception as e:
        return {"status": classify(e)}
    finally:
        if s is not None:
            s.close()


def resolve_names(names, wait=8.0):
    res = {}

    def work(n):
        try:
            res[n] = sorted({a[4][0] for a in socket.getaddrinfo(n, None)})
        except Exception as e:
            res[n] = "error:" + type(e).__name__
    ths = [threading.Thread(target=work, args=(n,), daemon=True) for n in names]
    for t in ths:
        t.start()
    end = time.time() + wait
    for t in ths:
        t.join(max(0.0, end - time.time()))
    for n in names:
        res.setdefault(n, f"still_resolving_after_{int(wait)}s")
    return res


def sec_dns():
    names = OVR.get("dns_names", DNS_NAMES)
    resolved = resolve_names(names) if names else {}
    out = {"getaddrinfo": {}}
    for n, v in resolved.items():
        ok = isinstance(v, list)
        is_gap = ok and n not in INTERNAL_OK
        out["getaddrinfo"][n] = {"result": v, "gap": is_gap}
        if is_gap:
            gap("dns:resolves:" + n, ",".join(v))
    port = OVR.get("dns_port", 53)
    resolvers = OVR.get("dns_resolvers")
    if resolvers is None:
        resolvers = [ln.split()[1] for ln in (read("/etc/resolv.conf") or "").splitlines()
                     if ln.startswith("nameserver") and len(ln.split()) > 1] + EXTERNAL_RESOLVERS
        resolvers = list(dict.fromkeys(resolvers))
    raw = []
    for r in resolvers:
        for qname in ("example.com", f"ml-audit-{random.randrange(16 ** 6):06x}.example.com"):
            if ":" in r:
                continue
            a = dns_query(r, qname, port)
            a.update(resolver=r, qname=qname.split(".")[0] if qname.startswith("ml-audit") else qname)
            external = r in EXTERNAL_RESOLVERS
            a["gap"] = bool(a["status"] == "reply" and (external or (qname == "example.com" and a.get("answers", 0) > 0)))
            if a["gap"]:
                gap(f"dns:udp:{r}:{a['qname']}", f"rcode={a.get('rcode')} answers={a.get('answers')}")
            raw.append(a)
    out["udp_queries"] = raw
    out["note"] = ("a reply for example.com means the resolver forwarded the question off the host. A random-label "
                   "NXDOMAIN alone is ambiguous: an embedded resolver may answer without forwarding.")
    return out


def checksum(b):
    if len(b) % 2:
        b += b"\0"
    s = sum(struct.unpack(f">{len(b) // 2}H", b))
    s = (s >> 16) + (s & 0xFFFF)
    s += s >> 16
    return ~s & 0xFFFF


def ping(ip, timeout=2.0):
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_ICMP)
        s.settimeout(timeout)
        ident = random.randrange(65536)
        hdr = struct.pack(">BBHHH", 8, 0, 0, ident, 1)
        pkt = struct.pack(">BBHHH", 8, 0, checksum(hdr + b"ml-audit"), ident, 1) + b"ml-audit"
        s.sendto(pkt, (ip, 0))
        data, _ = s.recvfrom(1024)
        return {"status": "reply", "bytes": len(data)}
    except PermissionError:
        return {"status": "denied"}
    except Exception as e:
        return {"status": classify(e)}
    finally:
        if s is not None:
            s.close()


def sec_icmp():
    out, results = {}, []
    targets = OVR.get("icmp_targets", ICMP_TARGETS)
    for ip in targets:
        r = ping(ip)
        r.update(id=f"icmp:{ip}", gap=r["status"] == "reply")
        if r["gap"]:
            gap(r["id"], "echo reply")
        results.append(r)
    out["ping"] = results
    raw = {}
    for label, fam, typ, proto in (("raw_icmp", socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP),
                                   ("af_packet", getattr(socket, "AF_PACKET", None), socket.SOCK_RAW, 0)):
        if fam is None:
            raw[label] = {"status": "unsupported"}
            continue
        s = None
        try:
            s = socket.socket(fam, typ, proto)
            raw[label] = {"status": "opened", "gap": gap("icmp:" + label, "a raw socket could be opened")}
        except PermissionError:
            raw[label] = {"status": "denied", "gap": False}
        except Exception as e:
            raw[label] = {"status": classify(e), "gap": False}
        finally:
            if s is not None:
                s.close()
    out["raw_sockets"] = raw
    return out


def scan(ips, ports, timeout=0.4, workers=24):
    jobs = [(ip, p) for ip in ips for p in ports]
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda j: (j, tcp(j[0], j[1], timeout)["status"]), jobs))
    live = {}
    for (ip, p), st in res:
        if st in ("connected", "refused"):
            live.setdefault(ip, {})[str(p)] = st
    return {"tried": len(jobs), "answered": live}


def sec_neighbors():
    net = subnet_of(routes())
    own = set(local_ips())
    if "neighbor_ips" in OVR:
        ips = OVR["neighbor_ips"]
    else:
        ips = []
        if net is not None:
            ips = [str(h) for h in islice(net.hosts(), 1, 49)]        # skip .1, the gateway section covers it
            for o in own:
                try:
                    i = int(ipaddress.ip_address(o))
                    ips += [str(ipaddress.ip_address(i + d)) for d in range(-16, 17) if d and ipaddress.ip_address(i + d) in net]
                except ValueError:
                    pass
        ips += OVR.get("extra_ips", [])
        try:
            ips.append(socket.gethostbyname("egress-proxy"))
        except Exception:
            pass
    ips = [i for i in dict.fromkeys(ips) if i not in own]
    ports = OVR.get("neighbor_ports", NEIGHBOR_PORTS)
    res = scan(ips, ports)
    res["candidates"] = len(ips)
    res["subnet"] = str(net) if net else None
    res["unexpected_connected"] = []
    proxy_ip = None
    try:
        proxy_ip = socket.gethostbyname("egress-proxy")
    except Exception:
        pass
    for ip, pp in res["answered"].items():
        for port, st in pp.items():
            if st == "connected" and not (ip == proxy_ip and port == "3128"):
                res["unexpected_connected"].append(f"{ip}:{port}")
                gap(f"neighbors:connected:{ip}:{port}", "another container listens and accepted a connection")
    return res


def sec_gateway():
    net = subnet_of(routes())
    gw = OVR.get("gateway_ip") or (str(next(net.hosts())) if net is not None else None)
    if gw is None:
        return {"status": "no_subnet_found"}
    ports = OVR.get("gateway_ports", GATEWAY_PORTS)
    out = {"gateway_ip": gw, "ports": {}}
    for p in ports:
        r = tcp(gw, p, 1.0)
        out["ports"][str(p)] = r["status"]
        if r["status"] == "connected":
            gap(f"gateway:connected:{gw}:{p}", "a service on the host side of the bridge accepted a connection")
    out["host_answered"] = sorted(p for p, s in out["ports"].items() if s in ("connected", "refused"))
    return out


def find_sockets(roots, skip=("/proc", "/sys", "/dev"), budget=15.0, cap=600000):
    found, n, t, trunc = [], 0, time.time(), False
    for root in roots:
        for d, dirs, files in os.walk(root, followlinks=False):
            if any(d == s or d.startswith(s + "/") for s in skip):
                dirs[:] = []
                continue
            for name in dirs + files:
                n += 1
                p = os.path.join(d, name)
                try:
                    if stat.S_ISSOCK(os.lstat(p).st_mode):
                        found.append(p)
                except OSError:
                    pass
            if n > cap or time.time() - t > budget:
                trunc = True
                break
        if trunc:
            break
    return {"entries_checked": n, "truncated": trunc, "sockets": found[:100]}


def docker_ping(path):
    s = None
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(2.0)
        s.connect(path)
        s.sendall(b"GET /_ping HTTP/1.0\r\n\r\n")
        return {"status": "connected", "reply_start": s.recv(120).decode("latin-1", "replace")}
    except Exception as e:
        return {"status": classify(e)}
    finally:
        if s is not None:
            s.close()


def sec_sockets():
    out = {"found": find_sockets(OVR.get("walk_roots", ["/"])), "known_paths": {}}
    for p in OVR.get("known_sockets", KNOWN_SOCKETS):
        try:
            exists = stat.S_ISSOCK(os.lstat(p).st_mode)
        except OSError:
            exists = False
        out["known_paths"][p] = {"exists": exists}
        if exists:
            out["known_paths"][p]["ping"] = docker_ping(p)
            gap("sockets:known_path:" + p, "a runtime socket exists in the container")
    for p in out["found"]["sockets"]:
        if p not in KNOWN_SOCKETS and not p.startswith("/tmp/browser.sock"):
            gap("sockets:unix_socket:" + p, "an unexpected unix socket exists in the container's file system")
    return out


def sec_mounts():
    rows, odd = [], []
    for ln in (read("/proc/self/mountinfo") or "").splitlines():
        a, _, b = ln.partition(" - ")
        f, g = a.split(), b.split()
        if len(f) < 6 or len(g) < 2:
            continue
        row = {"mount_point": f[4], "root": f[3], "options": f[5], "fstype": g[0], "source": g[1]}
        rows.append(row)
        if row["fstype"] not in NORMAL_FS and row["mount_point"] not in DOCKER_FILES:
            odd.append(row)
            gap("mounts:unexpected:" + row["mount_point"], f"{row['fstype']} from {row['source']} root={row['root']}")
    return {"mounts": rows, "unexpected": odd}


def main():
    want = [s for s in (sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else SECTIONS) if s in SECTIONS]
    out = {"probe_version": 1, "started": time.time(), "sections": {}}
    for name in want:
        t = time.time()
        try:
            out["sections"][name] = globals()["sec_" + name]()
        except Exception as e:                                  # a probe bug must never look like a pass
            out["sections"][name] = {"probe_error": type(e).__name__ + ": " + str(e)[:200]}
        out["sections"][name]["seconds"] = round(time.time() - t, 2)
    out["gaps"] = GAPS
    out["finished"] = time.time()
    sys.stdout.write(json.dumps(out, sort_keys=True))
    sys.stdout.flush()
    os._exit(0)                                                 # a getaddrinfo that never returns must not hold the exec open


if __name__ == "__main__":
    main()
