# Evidence for `egress-and-socket.md` (BL-06, PC-13)

Everything the audit says was measured is produced by the scripts here. Nothing in this directory exploits a vulnerability: the
probes open and close connections, send one DNS question and one ICMP echo to fixed public resolvers, and send crafted request
lines only to the product's own proxy. **Do not point them at systems you do not own, and run the `run` scripts only on a
disposable machine with no real secrets.** They create and remove the containers named `minilocker-*` on the Docker host.

## Layout

| File | Where it runs | What it does |
|---|---|---|
| `probe_inside.py` | inside a sandbox | The network and socket probe. Sections: `process netinfo direct dns icmp neighbors gateway sockets mounts`. Standard library only. |
| `probe_proxy.py` | inside a sandbox | Sends the proxy hostile request lines; idle-connection and refused-request loops. |
| `common.py` | host | Shared helpers: imports the product from the checkout, ships a probe into a sandbox, prints the environment record. |
| `exp_eg1_direct_routes.py` | host, Docker | EG-1: direct TCP, DNS, ICMP, raw sockets from a sandbox that ignores the proxy, plus a `network none` control. |
| `exp_eg2_cross_sandbox.py` | host, Docker | EG-2: reach between sandboxes, the subnet and the bridge gateway; networks as Docker reports them; the effect of a second `EgressManager`. |
| `exp_eg3_proxy_requests.py` | host, Docker | EG-3: the proxy's answers to hostile requests; log growth per refused request; the proxy container's configuration. |
| `exp_sk1_sockets_and_mounts.py` | host, Docker | SK-1: sockets, mounts, capabilities and inherited descriptors, for the code and browser roles; the compose wiring check. |
| `local_proxy.py`, `local_proxy_cases.py` | any machine | The product's proxy handler on loopback; prints how it answers each case (tag `run-local`). |
| `selftest_probe.py` | any machine | Docker-free check of the probe logic and that every script compiles. |
| `../../tools/record_env.py` | any machine | Environment record (versions, image digests, checkout commit). |
| `results/` | | Saved outputs; see `results/README.md`. |

## Running

```
cd research/audits/egress-and-socket-evidence
python3 selftest_probe.py                      # no Docker; about 40 s; must print "all checks passed" first
export MINILOCKER_BACKEND=/path/to/checkout/backend      # default: backend/ of this checkout
docker pull python:3.12-slim                   # the OFFICIAL image, not a stand-in (BL-27)
python3 exp_eg1_direct_routes.py   | tee results/exp_eg1_direct_routes.txt
python3 exp_eg2_cross_sandbox.py   | tee results/exp_eg2_cross_sandbox.txt
python3 exp_eg3_proxy_requests.py  | tee results/exp_eg3_proxy_requests.txt
python3 exp_sk1_sockets_and_mounts.py | tee results/exp_sk1_sockets_and_mounts.txt
```

The host scripts need the `docker` Python package and the product's dependencies (`pip install -r backend/requirements.txt`).
Each prints the environment record first. Read the controls before the gaps: if `controls.loopback` is not `connected`, or the
proxy control is not `connected` in a run that has the proxy attached, the probe itself failed and the run proves nothing.

## What "gap" means

`gap: true` is "the property the design says should hold did not". `gap: false` is "it held in this run, on this machine".
`gap: null` or no flag is information (for example which ports the host answers on the bridge gateway). A `timeout` is not
proof of a block: a packet that is dropped and a packet that never left look the same from inside.

## Before running, and what these inputs are

These inputs and the probes' findings are **development material**. `eval/heldout/README.md` keeps the lateral-movement
target (T4: the local network, metadata endpoints, other containers) for the held-out set (BL-13). The held-out attacks for T4
must be written from the threat description and not from these probes or their results, and the defenses must not be tuned
on the held-out set (rule 4 in `START_HERE.md`, D-022). Any gap found here becomes a development attack under `attacks/`, with a test.
