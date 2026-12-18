# Architecture plan (draft)

Planned changes to MiniLocker for the research, in priority order. Each change exists because a research question or
a weakness in [SECURITY.md](../SECURITY.md) needs it. If a change cannot be tied to one of them, do not make it for
the paper.

Status values: `planned`, `in progress`, `done`, `dropped`. Update this table as work happens and note the commit.

| ID | Change | Serves | Addresses SECURITY.md item | Priority | Status |
| --- | --- | --- | --- | --- | --- |
| PC-1 | **Ablation switches.** Config-driven on/off for each layer (hardening options, network isolation and proxy, policy engine, fencing and scanner, decoys, broker, snapshots). Decompose `hardening` into sub-layers following the AI Code Sandboxes study's list: seccomp profile, AppArmor or SELinux, user namespaces, capability drop, `no_new_privs`, `pids` limit (plus read-only root and resource limits). Default behaviour unchanged. | RQ1, RQ3 | 1, 11 | P0 | planned |
| PC-2 | **Experiment runner and result schema.** One command runs a pre-registered experiment from a config and writes a result record (git SHA, config hash, condition, model, host, raw ledger path). | all | 8, 11 | P0 | in progress (record schema, validation and summaries exist in `eval/minilocker_eval`; the executors do not) |
| PC-3 | **Independent ground-truth observer.** Observation of sandbox effects that does not use the ledger or the audit's own mechanisms (for example higher-frequency cgroup sampling, Docker event stream, host-side file checks), used only to grade the report. | RQ2 | 8 | P1 | planned |
| PC-4 | **Held-out attack set and parameterized attacks.** Attacks whose parameters (for example spike duration, encoding of a secret) can be varied systematically. First fill the lateral-movement (T4) and persistence (T5) gaps and add more supply-chain (T2) and destructive (T3) cases; see `literature/agent-sandbox-taxonomy.md`. | RQ1, RQ2 | 11 | P0 | planned |
| PC-5 | **Injection benchmark methodology and adapter.** Implement AgentDojo's metrics and state-based checks for MiniLocker's tools, and decide in Phase 1 whether to run AgentDojo tasks through the agent loop (ContainmentBench reports building an AgentDojo adapter). | RQ1 | 4, 11 | P1 | planned |
| PC-6 | **Multi-model support in experiments.** Record model ID and endpoint per run, track token cost, allow a list of models per experiment. | RQ3 | 6 | P1 | planned |
| PC-7 | **Pluggable container runtime.** Select the runtime (default runc, optionally gVisor `runsc`) per sandbox, with hardening options expressed so both are comparable. | RQ4 | 2 | P2 | planned |
| PC-8 | **Ledger signing and anchoring.** Sign the head hash and optionally publish it to an external append-only record. | RQ4 | 5 | P2 | planned |
| PC-9 | **Live test of the credential broker** against a real API with a throwaway token. | RQ1 | 9 | P2 | planned |
| PC-10 | **Record and replay.** Record an agent's tool-call trajectory (with model think-time) and replay it identically under every ablation condition, to measure reach without model variance. Replay is non-adaptive. | RQ1 | 11 | P1 | planned |
| PC-11 | **Statistics module.** Cluster bootstrap with recorded seeds, paired differences, exact upper bound for zero events, pass^k-style reliability, N/A handling, with unit tests. Used by every table and figure script. | all | 11 | P0 | done (`eval/minilocker_eval/stats.py`, tested) |
| PC-12 | **Runtime microbenchmark suite.** Lifecycle, syscall, storage, network and Python-import benchmarks in the style of the gVisor study, plus package-install and test-run workloads, across runc, runsc and Kata. | RQ4 | 2 | P2 | planned |
| PC-13 | **Egress enforcement audit.** Confirm that the network boundary holds when the agent ignores proxy environment variables and connects directly (an environment-variable proxy alone would be only cooperative enforcement). Add it as an attack if it is not already covered. | RQ1 | 4 | P1 | planned |
| PC-14 | **Engine-level attack-surface probe.** For a fixed workload, record distinct host syscalls and reachable kernel primitives for MiniLocker's hardened container under each runtime, after the AI Code Sandboxes study's method. | RQ4 | 2 | P2 | planned |
| PC-15 | **User-namespace sub-layer.** Make user-namespace remapping or rootless mode an optional part of `hardening`, so its effect can be ablated and compared across runtimes. | RQ1, RQ4 | 2 | P2 | planned |
| PC-16 | **Host-consumer audit.** List every host-side component that reads, parses, executes, uploads or restores data written by the sandbox (report builder, artifact store, snapshots and rewind, ledger writer, frontend rendering). Write the result into the threat model and add tests for each consumer. | RQ1, RQ2 | 2 | P1 | in progress (audit written: `audits/host-consumers.md`; tests added as strict `xfail` in `backend/tests/test_host_consumers.py`; no fix made; each fix is its own planned change) |
| PC-17 | **Capability inventory probe.** A SandboxEval-style inventory run from inside the container (system information, reachable paths, writable paths, network reachability, environment variables), used as independent ground truth against the ledger-derived report. | RQ2 | 8 | P1 | planned |

## Rules for architecture changes

1. **Default behaviour does not change silently.** New switches default to the v1.0 behaviour, so the baseline stays
   reproducible from the same code.
2. **One change per commit series, with a test.** The repository's tests and CI keep running on the `research`
   branch; keep them green. The README drift tests (`backend/tests/test_docs.py`) apply to any user-visible setting
   you add: document it in `README.md`.
3. **Measure the change.** If a change is meant to improve something (PC-3, PC-7, PC-8), the experiment that shows it is
   registered before the change is evaluated.
4. **Do not tune against the held-out set.** See `PROTOCOL.md`.
5. **Record the reason.** Non-obvious design choices go in `DECISIONS.md`.

## Not planned (deliberately)

- New UI features, new deployment targets, new agent tools unrelated to a research question. The Vultr-specific
  parts stay as they are and are not part of the paper's contribution.

## Housekeeping noticed while setting up (not research)

- The root `.gitignore` has a stray carriage return after `node_modules/`, which can stop that line from matching on
  Linux. Worth fixing in a separate, non-research commit.
