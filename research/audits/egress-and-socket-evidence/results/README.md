# Results of the egress and socket audit (BL-06)

| File | Tag | State |
|---|---|---|
| `selftest_probe.txt` | run-local | Done 2026-12-19. The probe's own logic checked against loopback listeners; no Docker. Says nothing about MiniLocker. |
| `local_proxy_cases.txt` | run-local | Done 2026-12-19. The product's proxy handler on 127.0.0.1 answering the cases of `probe_proxy.py` that need no internet. Same code as the proxy container; no container network. |
| `exp_eg1_direct_routes.txt` | run | **Not yet run.** Needs Docker. |
| `exp_eg2_cross_sandbox.txt` | run | **Not yet run.** Needs Docker. |
| `exp_eg3_proxy_requests.txt` | run | **Not yet run.** Needs Docker and, for two cases, internet at the Docker host. |

When a `run` file is added, record the machine it came from at the top (the scripts print `record_env.py` output there) and
update `../../egress-and-socket.md` section 7. Do not edit a result file by hand after it is saved; run it again.
