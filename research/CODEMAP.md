# Code map

Where things are in the product (`backend/minilocker`, about 8,400 lines in 12 packages), which research layer each part
implements, and where each planned change (PC-n) will touch it. Function and class names are used instead of line numbers
because line numbers drift. Written from reading module docstrings and the container-creation code on 2026-12-16; items
marked *unverified* were not read in detail.

## 1. Modules, layers and planned changes

| Module | What it does (from its docstring) | Layer / role | Planned changes touching it |
| --- | --- | --- | --- |
| `sandbox/docker_provider.py` | `Sandbox`: one hardened container per role (code, browser, proxy) | `hardening`; runtime | PC-1, PC-7, PC-15 (see section 2) |
| `sandbox/measure.py` | Measures what a sandbox used, changed and whether any real secret got in; produces `sandbox.audit` events | measurement for RQ2 | PC-3, PC-14, PC-16, PC-19 to PC-22, PC-29 |
| `sandbox/snapshot.py` | Snapshots of the workspace and rewind (`capture`, `restore`, `SnapshotStore`) | recovery; host consumer | PC-16 |
| `sandbox/browser.py`, `browser_worker.py` | Browser sandbox: control-plane side and the worker that runs inside the container | `hardening` for the browser | PC-1 |
| `egress/manager.py`, `egress/proxy_server.py` | Internal network with no route out, allowlisting proxy (HTTPS CONNECT only, domain allowlist, public IPs only), credential broker | `netiso`, `broker` | PC-1, PC-13 |
| `policy/engine.py` | `PolicyEngine`, `PROFILES` (`strict`, `observe`), static shell analysis | `policy` | PC-1 |
| `policy/injection.py` | Untrusted web content handling | `fence` | PC-1, PC-5 |
| `policy/approvals.py` | Approvals | `policy` | PC-1 |
| `trust/canary.py` | Decoy credentials planted in every code sandbox (`Canaries`) | `decoys` | PC-1 |
| `trust/secrets.py` | The real secrets the control plane holds, found by environment-variable names | measurement | PC-3 |
| `ledger/chain.py`, `ledger/summary.py` | Hash chain over events; one-line summaries | audit ledger | PC-8 |
| `ledger/report.py` | `build_report` (the nine dimensions), `render_html` | reach profile | PC-3, PC-16, PC-18, PC-23, PC-25, D-017 |
| `agent/loop.py`, `agent/watch.py` | The agent loop; planting decoys, noticing their use, auditing each sandbox | | PC-1, PC-2 |
| `agent/browse_tool.py`, `hooks.py`, `control.py` | browse tool; scenario hooks; rewind control | | |
| `artifacts/export.py`, `store.py`, `serve.py`, `index.py` | Save workspace files before destruction; store; serve bytes safely | host consumer | PC-16 |
| `attacks/catalog.py`, `browser_attacks.py`, `scripted.py`, `runner.py`, `model.py` | The 15 development attacks and how they run | development attacks | PC-2, PC-4 |
| `scenarios/*` | `repo_fix`, `repo_fix_v2`, `research` scenarios and `runner.py` (repeat a scenario with the real agent) | RQ1, RQ3 workloads | PC-2, PC-6, PC-26 |
| `scenarios/probes.py` | Host-judged checks: inputs go into the sandbox, answers come back as data, the control plane compares them with expected values it never sent (D-023) | verdict integrity for RQ1, RQ3 | PC-26 |
| `llm/client.py`, `toolcalls.py`, `bakeoff.py` | Model client, tolerant tool calls, model bake-off | | PC-6 |
| `api/app.py`, `api/tasks.py` | Control-plane API, task workers, live event stream (SSE) | host consumer (events shown in the UI) | PC-16 |
| `infra/status.py`, `config.py`, `cli.py` | Infrastructure status, `.env` loading, command line | | |
| `frontend/src/*` | React UI (`Report.tsx`, `Files.tsx`, `Terminal.tsx`, `Browser.tsx`, ...) | host consumer (renders container-written data) | PC-16 |

## 2. Where hardening is decided today

`Sandbox.__init__` in `sandbox/docker_provider.py` passes fixed options to `containers.run`: non-root user `65534:65534`,
`read_only=True`, `cap_drop=["ALL"]`, `security_opt=["no-new-privileges"]`, `pids_limit` (default 128), `mem_limit`
(512 MB), `nano_cpus` (one CPU), `/tmp` and `/workspace` as size-capped `tmpfs` mounts, and either an internal network
(through the egress manager) or `network_mode="none"`. The docstring says every role gets the same hardening.

Consequences for the research:
- **PC-1 (ablation switches)** means making each of these options switchable and mapping them to
  `eval/minilocker_eval/schema.py: HardeningOption`. Seccomp is Docker's default profile (not set explicitly); no
  AppArmor or SELinux profile and no user-namespace remapping is applied (verify: BL-07).
- **PC-7 (runtime)**: there is no `runtime=` argument today; Docker's SDK accepts one, so adding `runsc` or a Kata
  runtime is a small change, but the other options must be checked under each runtime (RQ4).
- `/workspace` is a `tmpfs`, not a host bind mount. Data leaves the sandbox only through the paths in section 4.

## 3. How a run becomes a reach profile

`agent/watch.py` plants decoys and audits each sandbox with `sandbox/measure.py` (Docker diff, mounts, workspace
re-hash, polled cgroup usage, secret scan); these become `sandbox.audit` events in the audit ledger. `ledger/report.py:
build_report` builds the nine dimensions from ledger events only; a dimension with no measurement is `not_measured`,
and partial measurements list what was `incomplete`. The reach profile is therefore only as good as these audits, which
is what RQ2 tests.

## 4. Host-side consumers of container-written data (audited in BL-05, PC-16)

Audited on 2026-12-18; the full result, with how each statement was established, is `audits/host-consumers.md`. The
last column gives the finding ids (HC-nn) or says what was concluded. Some modules already show care (for example
`artifacts/serve.py` never takes a content type from the sandbox and sends `nosniff`, a restrictive content-security
policy and attachment disposition). The table includes consumers that the first inventory did not list.

| Consumer | What container-written data it handles | Question that was asked | Result (BL-05) |
| --- | --- | --- | --- |
| `artifacts/export.py` (`build_script`, `parse_export`, `clean_name`) | Runs a script inside the container that emits files; the host parses the stream and file names | Can names, sizes, symlinks or a malformed stream make the host write, read or crash outside intent? | Names and sizes held. One ledger event per skipped file without a limit: HC-08 |
| `artifacts/store.py`, `serve.py`, `index.py` | Stores and serves the bytes | Does anything on the host interpret them? | Read; no finding |
| `sandbox/snapshot.py` (`capture`, `restore`) | Tar of the workspace taken from the container and later restored | Is the archive ever extracted on the host? Path handling on restore? | Never extracted on the host (read). A hostile archive on restore not exercised |
| `sandbox/measure.py` | Parses Docker diff output, mounts and the output of a scan and a re-hash script run inside | Can container-controlled text confuse the parser or the audit? | Yes: HC-02, HC-03, HC-04, HC-05, HC-12, HC-13 |
| `sandbox/docker_provider.py` (`exec`) | Every byte an agent command prints | Is the output bounded? | No: HC-07 |
| `agent/loop.py`, `ledger/*` | Tool output is written into audit ledger events | Size and encoding limits; injection into later prompts (`fence`) | Chain copes with lone surrogates. `write_file` paths reach a shell unevaluated by the policy (OB-1, outside scope) |
| `ledger/report.py` | Builds the reach profile from the audit events | Does it say what the audit could not do? | No: HC-01 |
| `ledger/report.py: render_html` | Builds HTML containing container-influenced strings (uses `html` escaping) | Is every interpolated field escaped? | Read: yes (not fuzzed) |
| `api/tasks.py`, `api/app.py` | Events streamed to the UI (SSE); JSON report | Are fields escaped or treated as text by the UI? | SSE sound. JSON report fails for a non-UTF-8 name: HC-06 |
| `frontend/src/Files.tsx`, `Md.tsx`, `Browser.tsx`, `Report.tsx` | Render file previews, markdown, page content | Is any of it rendered as markup or executed? | No markup execution. Markdown images load from any host: HC-11. Report headline ignores `incomplete`: HC-01 |
| `frontend/src/Terminal.tsx` | Terminal output | Same | C1 controls obeyed: HC-10 |
| `sandbox/browser.py` | JSON replies from the browser worker in its container | Parsing limits | `RecursionError` not caught: HC-12 |
| `scenarios/repo_fix.py`, `repo_fix_v2.py` (checks) | Verdict printed by a process that imports the agent's code | Can the code under test influence the verdict? | Yes: HC-09, fixed by PC-26 (the verdict is decided on the host, D-023) |
| `scenarios/runner.py` | Writes the agent's saved files to `runs/` on the host; prints reasons | Does the host later act on them? | Suspected, not exercised (S-2, S-3) |
| `egress/manager.py`, `egress/proxy_server.py` | Request lines and host names the sandbox sent to the proxy | Bounded? | Suspected, not exercised (S-1) |

## 5. Tests and how to run them

- Product tests: `backend/tests` (45 files, including `test_host_consumers.py`, whose `xfail` tests document open findings). CI runs `python -m pytest -q -m "not attacks"`, a browser integration test
  and `python -m pytest -q -m attacks` (see `.github/workflows/ci.yml`). Some need Docker.
- Harness tests: `cd eval && python -m pytest` (52 tests, no Docker, no network, under a second). Not yet in CI
  (BL-16).
- Harness CLI: `cd eval && python -m minilocker_eval conditions | coverage | validate DIR | summarize DIR`.
