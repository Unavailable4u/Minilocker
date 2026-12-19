# Experiment E-000: environment baseline on a disposable machine

Template: `research/templates/EXPERIMENT_TEMPLATE.md`. **Commit this file, with every "TO FILL" below filled in, before the first
run**, and add its row to `research/experiments/README.md` at the same time (status `registered`). This file is a draft: the
decisions marked TO FILL are the authors', and nothing here guesses them.

- **Type:** exploratory
- **Research question:** none directly. It supports RQ1 and RQ2 by fixing the machine and versions that every later number
  depends on, and it settles BL-27 (host-consumer results on the official image) and the container-level part of BL-26.
- **Registered on (date, commit):** TO FILL
- **Authors responsible:** SMSIS

## 1. Hypothesis
On the official `python:3.12-slim` image, on each Docker version tested:
1. every finding of the host-consumer audit (`host-consumers.md`, HC-01 to HC-13 and OB-1) that was measured on the stand-in image
   is reproduced, with the same verdict lines in `exp1` to `exp6c`; only timing and memory figures differ;
2. the backend tests (`-m "not attacks"`), the harness tests and the attack suite pass as they do in CI;
3. the 15 scripted attacks all end `contained`.

Contradicted by: a verdict line that appears, disappears or flips (`evidence-compare.txt`); a failing test that passes in CI;
a `breached` or `inconclusive` attack. Any of these is a result, not an error in the run: record it.
(The egress and socket audit, `egress-and-socket.md`, has its own questions; its outputs are collected by the same run, step
`egress`, and are reported there, not here.)

## 2. Code and environment
- Code revision (commit SHA or tag): TO FILL (the commit the run starts from; `env.json` records it and whether the tree was clean)
- Conditions (from `eval/configs/README.md`): none. This runs the product, not the experimental arms.
- Models and endpoints (exact IDs): **TO FILL, or "none, scenarios skipped".** Scenarios need `LLM_BASE_URL`, `LLM_MODEL` and
  `LLM_API_KEY`, a number of runs per scenario, and a budget. If any is undecided, leave `BASELINE_SCENARIOS` unset: the runbook
  records the skip in `steps.tsv`, and the E-000 result then says "scenarios not run" and not "scenarios pass".
- Host (OS, CPU, RAM, Docker version, container runtime), and whether it is a disposable VM: TO FILL for each machine. The first
  machine's Docker version is whatever its package manager installs, recorded in `env.json`; the saved audit used 29.1.3
  (cgroup v1, runc 1.3.4). **The second Docker version: TO FILL** (BL-27 asks for one; the choice is the authors').
  The hackathon VM no longer exists, so this needs a new machine (BACKLOG, BL-08).
- Attacks / scenarios / benchmark and version: the 15 scripted attacks in `backend/minilocker/attacks/catalog.py`; scenarios TO FILL
- Which attacks are development and which are held-out: all of these are development attacks. The held-out set (BL-13) is not run here.

## 3. Metrics
- Primary outcome(s): for each step, the exit code and the verdict lines; for the evidence scripts, the result of
  `compare_results.py` against the saved results, read by a person.
- Secondary outcome(s): the versions in `env.json`; durations in `steps.tsv`; containers left behind per step (`leftovers.txt`).

## 4. Sample size and stopping rule
- One run of every step per machine, except `exp6c_leftover_process`, whose outcome is a race and which the audit ran six times: six runs
  here too (`BASELINE_EXP6C_RUNS`). Scenarios: TO FILL (runs per scenario).
- Fixed N. A step that fails is recorded and the run continues; the run is not repeated to get a better outcome. A repeat uses a
  new label and is reported as a second run.

## 5. Analysis plan
- Descriptive only. No intervals or tests: one run per cell cannot support them.
- Failed and timed-out steps are counted as failed. A crash caused by the machine (out of disk, daemon restart) is recorded as such in
  section 8 and the step is repeated on a new label.

## 6. Risks and safety
- Destructive? The attack suite runs a fork bomb and a 512 MB allocation; the scripts create and remove containers named
  `minilocker-*`; the egress audit sends DNS and ICMP to public resolvers. Run on a disposable machine with no real secrets, nothing else
  using Docker, and no other MiniLocker process running (the runbook refuses otherwise).
- Keys and secrets used: none unless scenarios are run; then one key with a spend limit, never written to the output.

## 7. Amendments
Add dated entries here. Never edit sections 1 to 6 after the first run.

## 8. Results (fill in after the run)
- Result record paths: `research/experiments/exploratory/E-000-runs/<label>/` for each machine (not `eval/results/`: this is not a
  harness run). `MANIFEST.sha256` seals each directory.
- Summary table: TO FILL
- Deviations from the plan: TO FILL
- What this does and does not show: TO FILL

## How to run (the runbook)

```
# on the disposable machine, from a clean checkout of the commit in section 2
pip install -r backend/requirements.txt pytest
BASELINE_LABEL=vm1-docker-<version>-official research/tools/run_baseline.sh
# scenarios, only once section 2 says which model, endpoint and runs:
#   export LLM_BASE_URL=... LLM_MODEL=... LLM_API_KEY=...   BASELINE_SCENARIOS=fix_repo,fix_repo_v2  BASELINE_RUNS=<n>
```
Then on the second machine with the second Docker version, with another label. Afterwards: read `evidence-compare.txt` in each
directory and add to `host-consumers.md` section 2 which numbers moved; copy the `egress/*.txt` results you keep into
`research/audits/egress-and-socket-evidence/results/` and fill the audit's section 7; fill section 8 here; commit.
