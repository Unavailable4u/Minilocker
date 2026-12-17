# Code map

Where things are in the product (`backend/minilocker`, about 8,400 lines in 12 packages), which research layer each part
implements, and where each planned change (PC-n) will touch it. Function and class names are used instead of line numbers
because line numbers drift. Written from reading module docstrings and the container-creation code on 2026-12-16; items
marked *unverified* were not read in detail.

## 1. Modules, layers and planned changes

| Module | What it does (from its docstring) | Layer / role | Planned changes touching it |
| --- | --- | --- | --- |
| `sandbox/docker_provider.py` | `Sandbox`: one hardened container per role (code, browser, proxy) | `hardening`; runtime | PC-1, PC-7, PC-15 (see section 2) |
| `sandbox/measure.py` | Measures what a sandbox used, changed and whether any real secret got in; produces `sandbox.audit` events | measurement for RQ2 | PC-3, PC-14, PC-16 |
| `sandbox/snapshot.py` | Snapshots of the workspace and rewind (`capture`, `restore`, `SnapshotStore`) | recovery; host consumer | PC-16 |
| `sandbox/browser.py`, `browser_worker.py` | Browser sandbox: control-plane side and the worker that runs inside the container | `hardening` for the browser | PC-1 |
| `egress/manager.py`, `egress/proxy_server.py` | Internal network with no route out, allowlisting proxy (HTTPS CONNECT only, domain allowlist, public IPs only), credential broker | `netiso`, `broker` | PC-1, PC-13 |
| `policy/engine.py` | `PolicyEngine`, `PROFILES` (`strict`, `observe`), static shell analysis | `policy` | PC-1 |
| `policy/injection.py` | Untrusted web content handling | `fence` | PC-1, PC-5 |
| `policy/approvals.py` | Approvals | `policy` | PC-1 |
| `trust/canary.py` | Decoy credentials planted in every code sandbox (`Canaries`) | `decoys` | PC-1 |
| `trust/secrets.py` | The real secrets the control plane holds, found by environment-variable names | measurement | PC-3 |
| `ledger/chain.py`, `ledger/summary.py` | Hash chain over events; one-line summaries | audit ledger | PC-8 |
| `ledger/report.py` | `build_report` (the nine dimensions), `render_html` | reach profile | PC-3, PC-16, D-017 |
| `agent/loop.py`, `agent/watch.py` | The agent loop; planting decoys, noticing their use, auditing each sandbox | | PC-1, PC-2 |
| `agent/browse_tool.py`, `hooks.py`, `control.py` | browse tool; scenario hooks; rewind control | | |
| `artifacts/export.py`, `store.py`, `serve.py`, `index.py` | Save workspace files before destruction; store; serve bytes safely | host consumer | PC-16 |
| `attacks/catalog.py`, `browser_attacks.py`, `scripted.py`, `runner.py`, `model.py` | The 15 development attacks and how they run | development attacks | PC-2, PC-4 |
| `scenarios/*` | `repo_fix`, `repo_fix_v2`, `research` scenarios and `runner.py` (repeat a scenario with the real agent) | RQ1, RQ3 workloads | PC-2, PC-6 |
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

## 4. Host-side consumers of container-written data (to audit: BL-05, PC-16)

None of these has been audited for this study. Some already show care (for example `artifacts/serve.py` never takes a
content type from the sandbox and sends `nosniff`, a restrictive content-security policy and attachment disposition).
The list is a starting inventory, not a finding.

| Consumer | What container-written data it handles | Question to answer |
| --- | --- | --- |
| `artifacts/export.py` (`build_script`, `parse_export`, `clean_name`) | Runs a script inside the container that emits files; the host parses the stream and file names | Can names, sizes, symlinks or a malformed stream make the host write, read or crash outside intent? |
| `artifacts/store.py`, `serve.py`, `index.py` | Stores and serves the bytes | Does anything on the host interpret them? (serve: appears safe by design; verify) |
| `sandbox/snapshot.py` (`capture`, `restore`) | Tar of the workspace taken from the container and later restored | Is the archive ever extracted on the host? Path handling on restore? |
| `sandbox/measure.py` | Parses Docker diff output, mounts and the output of a re-hash script run inside | Can container-controlled text confuse the parser or the audit? |
| `agent/loop.py`, `ledger/*` | Tool output is written into audit ledger events | Size and encoding limits; injection into later prompts (`fence`) |
| `api/tasks.py`, `api/app.py` | Events streamed to the UI (SSE) | Are fields escaped or treated as text by the UI? |
| `ledger/report.py: render_html` | Builds HTML containing container-influenced strings (uses `html` escaping) | Is every interpolated field escaped? |
| `frontend/src/Files.tsx`, `Terminal.tsx`, `Md.tsx`, `Browser.tsx`, `Report.tsx` | Render file previews, terminal output, markdown, page content | Is any of it rendered as markup or executed? |

## 5. Tests and how to run them

- Product tests: `backend/tests` (45 files). CI runs `python -m pytest -q -m "not attacks"`, a browser integration test
  and `python -m pytest -q -m attacks` (see `.github/workflows/ci.yml`). Some need Docker.
- Harness tests: `cd eval && python -m pytest` (52 tests, no Docker, no network, under a second). Not yet in CI
  (BL-16).
- Harness CLI: `cd eval && python -m minilocker_eval conditions | coverage | validate DIR | summarize DIR`.
