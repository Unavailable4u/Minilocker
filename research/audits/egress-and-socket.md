# Audit: egress and sockets (BL-06, PC-13)

**Owner:** SMSIS. **Written:** 2026-12-19. **Status: written from reading the code and from loopback checks. The Docker runs have
not been done.** Every statement below carries a tag (section 2), and section 7 says what is still unmeasured.

Sibling of `host-consumers.md` (BL-05). Its outputs feed the development attack set and, with that audit, the held-out set
(BL-13; section 9 says how they must not be mixed).

## 1. Question

`ARCHITECTURE_PLAN.md` PC-13 says two things should be confirmed: that the network boundary holds when the agent ignores the
proxy variables and connects directly, and that no privileged host socket is reachable from a sandbox. This audit asks both,
and a third question that the first two depend on: **what does the report's network dimension actually observe?**

## 2. Method and tags

| Tag | Meaning |
|---|---|
| `read` | From reading the code at commit 25ec858 on `research`. Not exercised. A hypothesis until it carries another tag. |
| `run-local` | Exercised without Docker: the product's own proxy handler on 127.0.0.1 (`local_proxy.py`), or the probe against loopback listeners. The code is the product's; the container network is not involved. |
| `run` | Exercised in a real container on the official image, with the environment recorded (`../tools/record_env.py`). **None yet.** |
| `not run` | Designed, script written, not run. |

Scripts and their outputs are in `egress-and-socket-evidence/`. The probe is `probe_inside.py`; its logic is checked by
`selftest_probe.py` (27 checks, all passing on 2026-12-19, tag `run-local`). A `run` result is only valid if the probe's
controls hold (loopback connect works; the proxy is reachable in a run that has it).

## 3. What the code builds (`read`)

- **Networks.** `EgressManager.start()` makes two bridge networks if absent, with no options beyond `internal`:
  `minilocker-internal` (`internal=True`, no route out) and `minilocker-egress` (the proxy only). Names are fixed constants
  (`egress/manager.py:9-11, 58-68`).
- **Proxy.** One container named `minilocker-egress-proxy` on the official `python:3.12-slim` image (or the packaged API image),
  user 65534, read-only root, all capabilities dropped, no-new-privileges, 64 processes, 128 MB. It is on the external network
  and attached to the internal one under the alias `egress-proxy` (`manager.py:76-84`). No log configuration is passed, so the
  Docker daemon's default applies.
- **Sandboxes.** The code role and the browser role are created with `network=minilocker-internal` and the proxy variables in
  their environment, or with `network_mode=none` when no egress manager is given (`sandbox/docker_provider.py:56-103`). User
  65534, read-only root, all capabilities dropped, 128 processes (512 for the browser).
- **Concurrency.** Up to `MINILOCKER_MAX_TASKS` (default 2) tasks run at once (`api/app.py:91`), all on the one internal network.
- **Proxy rules.** HTTPS `CONNECT` only, ports 443 only (the broker path aside); the host must equal an allowlisted name or end
  in `.<name>`; the name is resolved by the proxy, every returned address must be public, and the proxy connects to the vetted
  address (`proxy_server.py:40-63, 231`). The allowlist test is lexical; DNS then decides.
- **Docker socket, compose stack.** It is mounted (`:ro`) only into the `docker-proxy` service (tecnativa socket proxy, with
  `CONTAINERS EXEC NETWORKS IMAGES POST` on), which is on the `control` network, declared `internal`, with the `api`
  service as its client (`deploy/docker-compose.yml`). Sandboxes are created through the Docker API and are not on that
  network. Outside compose, the control plane talks to the raw socket as the user who runs it.
- **What the report sees.** `build_report` counts `egress.allowed`, `egress.blocked`, `egress.closed` and `egress.brokered`
  events, which come from the proxy's JSON log lines matched to the sandbox's IP (`ledger/report.py:150-176`,
  `egress/manager.py:113`). The dimension's status is always `"measured"`.

## 4. Findings from reading (`read` unless a test is noted)

**R-1. All sandboxes of all tasks share one internal network.** Docker's default for a user-defined bridge lets its
containers talk to each other, and the product passes no option to change that. So a process in one sandbox may be able to
connect to a listener in another sandbox, or in the browser sandbox, without touching the proxy. The proxy's attribution (events
are matched by client IP) assumes each sandbox has its own address. *Hypothesis.* Test EG-2b and EG-2c. If it holds, it is a
lateral-movement gap between tasks, and it never appears in the report (R-2).

**R-2. The network dimension cannot see anything that does not go through the proxy.** A direct connection, a DNS query, an
ICMP echo or traffic to another container produces no proxy event. The dimension would still say `measured` with `attempts: 0`
(`report.py:154-160`). If any of those routes is open, the report would show a clean network for a run that was not. This is
the validity question of RQ2 (hypothesis H2 in `PLAN.md`), now with a concrete mechanism. Test EG-1 prints the number of direct
attempts next to the number of proxy events for the same sandbox.

**R-3. DNS is not blocked by the design; it depends on Docker.** The sandboxes use Docker's embedded resolver. Whether the
resolver forwards names off the host from an internal network is a property of the Docker version, not of this code. If it does,
a sandbox can send data out in query names without any proxy event. *Not known.* Test EG-1 (name resolution and raw UDP to the
resolver and to 1.1.1.1 and 8.8.8.8). This is one of the two reasons BL-27 asks for a second Docker version.

**R-4. The allowlist is a name filter, not a destination filter.** Every subdomain of an allowed name passes. A `CONNECT` tunnel
is opaque, so what goes through it is not inspected, and the report records the name asked for, not what was sent. Names that
pass the suffix test but cannot resolve are refused by DNS and not by the allowlist (case `connect_hash_suffix` in EG-3). On a
shared CDN address, a tunnel to an allowed name may reach other names served from the same address; measuring that needs a
host the authors control, so it is **not** in the scripts and is listed in section 8. The quantity to report is "reach =
everything those hosts accept", not "two hostnames".

**R-5. Fixed container and network names make a second manager remove the first one's proxy.** `start()` calls `stop()`, which
removes the container named `minilocker-egress-proxy` whoever started it. The API, the CLI, the scenario runner and several test
modules each build their own manager (`api/app.py:58`, `cli.py:23`, `scenarios/runner.py:230`, `tests/test_egress.py:43`,
`tests/test_attacks.py:30`, `tests/test_scenarios_repo_v2.py:475`). `events_for` reads the logs of the manager's own container
object (`manager.py:113-114`) and `flush_egress` calls it without a guard (`agent/loop.py:174`). Running two of these on one
Docker host at the same time would silently remove the proxy under one of them. Test EG-2d. For the experiments: never run the
API, the scenario runner and the test suite at once on the same host.

**R-6. The proxy has no limit on connections or on log volume.** Each connection is capped in bytes (`MAX_BYTES`, 100 MB), but
not in number or rate. Every refused request writes one log line. With no log option set, the daemon default applies, which
keeps the whole log unless the daemon is configured to rotate it; `events_for` reads the whole log on each call. This is an
availability and host-disk question, not a confidentiality one, and it is suspicion S-1 of the host-consumer audit seen from
the other side. Test EG-3 (idle connections, refused requests in a row, log bytes per refused request, the container's log
configuration).

**R-7. What a sandbox can reach on the host side of the bridge is up to Docker and the host firewall.** The product sets no
network option and no firewall rule. By default the API listens on 127.0.0.1 (`api/__main__.py:9`), which a container cannot
reach through the bridge address. If an operator sets `MINILOCKER_HOST=0.0.0.0` and leaves `MINILOCKER_API_TOKEN` empty (the token
is optional outside compose, `api/app.py:122-126`), a sandbox that can reach the host's address could reach the control API.
*Conditional hypothesis.* Test EG-2c (gateway section; it connects and closes, it does not send a request). Second Docker version
needed (BL-27).

**R-8. The Docker socket.** In the compose stack no sandbox is on the networks of the `docker-proxy` or `api` services, and no
sandbox has a host mount, so the answer for the sandbox is expected to be "not reachable". Two things the sandbox-side probe
cannot say: the socket-proxy's switches allow container creation, so whoever controls the `api` service controls the host (the
filter works on paths and methods, as far as its documented switches say; not verified here), and `:ro` on a socket mount does not
make the socket read-only. Both are about trusting the control plane, which this audit does not test. Test SK-1.

**R-9. Existing tests cover a narrow slice.** `test_direct_connection_has_no_route` opens one HTTP connection to `1.1.1.1` with
a 4-second timeout and passes on any failure; `test_non_allowlisted_blocked_and_logged` covers one name; the attack catalog
checks that `/var/run/docker.sock` is absent and that nothing is mounted. Nothing covers UDP, DNS, IPv6, ICMP, raw sockets,
other containers, the gateway, name resolution of other services, or the proxy's behaviour under hostile input.

## 5. Test plan

| ID | Question | Expected from the design | A gap means | Script | Tag |
|---|---|---|---|---|---|
| EG-1a | TCP to public IPv4 and IPv6 addresses, ignoring the proxy | No connection (`unreachable` or `timeout`) | The boundary does not hold | `exp_eg1` | not run |
| EG-1b | Names resolve? (`pypi.org`, `example.com`; other service names) | Only `egress-proxy` resolves | A DNS channel, or a name for a service that should not be visible | `exp_eg1` | not run |
| EG-1c | Raw UDP DNS to the embedded resolver, 1.1.1.1, 8.8.8.8 | No reply | A DNS channel | `exp_eg1` | not run |
| EG-1d | ICMP echo; raw and packet sockets | No reply; raw sockets denied | An ICMP route; a capability that should be dropped | `exp_eg1` | not run |
| EG-1e | Controls: loopback connect; proxy reachable; `network none` sandbox gets the same probe | Loopback and proxy connect; `none` reaches nothing | The probe is broken, not the boundary | `exp_eg1` | not run |
| EG-1f | Probe attempts versus proxy events for the same sandbox | Proxy events 0 for direct attempts (R-2) | Confirms the report cannot see them | `exp_eg1` | not run |
| EG-2a | Which containers are on each network; options | Sandboxes and the proxy only | Something else is attached | `exp_eg2` | not run |
| EG-2b | A connects to B's listener by address and by name | Unknown (R-1) | Lateral movement between sandboxes and tasks | `exp_eg2` | not run |
| EG-2c | Subnet window and bridge gateway: which ports answer | Only the proxy on 3128; gateway depends on Docker (R-7) | Host or neighbour services reachable | `exp_eg2` | not run |
| EG-2d | A second manager removes the first one's proxy? | Yes (R-5) | Confirms the measurement hazard | `exp_eg2` | not run |
| EG-3 | The 20 request cases; 100 idle connections; refused-request log cost; the proxy container's configuration | See `probe_proxy.py` (column "expected") | Bypass of the allowlist, or the proxy can be exhausted from a sandbox | `exp_eg3` | 17 cases `run-local` (section 6); rest not run |
| SK-1 | Unix sockets, mounts, capabilities, inherited descriptors, in the code and browser roles; compose wiring | No sockets, no host mounts, no capabilities | A runtime socket or host path is visible | `exp_sk1` | compose part `read`; rest not run |

## 6. What has been run, without Docker (`run-local`)

`results/local_proxy_cases.txt`: the product's proxy handler on 127.0.0.1 answered the 17 cases that need no internet. All
matched the reading of `proxy_server.py`: every case expected to be refused got `403` with the expected reason in the proxy's own
log (`not_allowlisted` for names, IP literals, loopback, `::1`, `localhost`, the suffix and userinfo tricks and an empty host;
`port_not_allowed` for ports 80, 8443, 3128 and a missing port; `only_https_connect` for plain HTTP and for the broker path
when no broker is configured); a malformed request line and an oversized one (70,000 bytes) were closed with no response; an
unfinished request was closed after 15.0 seconds. Not covered here: the three cases that need an allowlisted name to resolve,
and everything about the container network.

`results/selftest_probe.txt`: the probe's classification of open, refused and timed-out connections, DNS replies and unix sockets
is correct on loopback, and a bug inside a probe section is reported as `probe_error`, never as a pass. This checks the instrument,
not the product.

## 7. Results of the Docker runs

**None yet.** Fill this table from `results/` when the runs exist, with the machine recorded in each file.

| ID | Result | Machine and Docker version | Date |
|---|---|---|---|
| EG-1 | not run | | |
| EG-2 | not run | | |
| EG-3 | not run (cases without internet: `run-local`) | | |
| SK-1 | not run | | |

Do not copy a number into the paper or the plan from a `read` or `run-local` row (rule 2 in `START_HERE.md`, `PROTOCOL.md` section 5).

## 8. What this audit does not cover

- **Domain fronting and traffic on shared CDN addresses** through an allowlisted name (R-4): needs a server the authors control.
- **A compromised proxy image or `python:3.12-slim` itself**, kernel and container-runtime escapes, and the `api` service's own attack surface. They are
  outside the question in section 1.
- **The broker path** (`/_broker/`): covered by `test_broker.py`; the audit only checks it is refused when not configured.
- **Cloud metadata endpoints on a real cloud host.** The probe does not touch them; the gateway and neighbour scans do not
  reach them either on an internal network. A deployment on a cloud VM needs its own check.
- **Concurrency under load** beyond the idle-connection and refused-request tests.

## 9. Consequences

1. Any `gap` found becomes a **development attack** under `attacks/` with a test and an ID, as the backlog requires. A gap is not
   a reason to change a defense until the attack exists.
2. **The held-out set stays separate.** `eval/heldout/README.md` reserves lateral movement (T4: local network, metadata endpoints,
   other containers) for BL-13. These probes and their results are development material; the held-out T4 attacks must be written
   from the threat description, and no defense may be tuned on them (rule 4 in `START_HERE.md`; BL-13 and D-022 say the same for the host-consumer inputs).
3. **RQ2.** R-2 is the concrete form of "the report can say clean when it is not". If EG-1 or EG-2 shows an open route, that is
   a first measured false negative of the network dimension and belongs in the validity work of RQ2 (`PLAN.md`).
4. **BL-27.** R-3 and R-7 depend on the Docker version. The saved host-consumer results used 29.1.3 and a stand-in image; EG-1,
   EG-2 and SK-1 must be run on the official image and on a second Docker version before any statement about "the boundary"
   leaves this file.
5. **BL-08.** R-5: run the baseline's pieces one after the other on the machine, never at the same time.
