# Experiment E-NNN: <short title>

Copy this file to `research/experiments/<exploratory|confirmatory>/E-NNN-<slug>.md`, fill in every section, and
**commit it before the first run**. Add a row to `research/experiments/README.md`.

- **Type:** exploratory / confirmatory
- **Research question:** RQ?
- **Registered on (date, commit):**
- **Authors responsible:**

## 1. Hypothesis
State it so it can be wrong. Say what result would contradict it.

## 2. Code and environment
- Code revision (commit SHA or tag):
- Conditions (from `eval/configs/README.md`):
- Models and endpoints (exact IDs):
- Host (OS, CPU, RAM, Docker version, container runtime), and whether it is a disposable VM:
- Attacks / scenarios / benchmark and version:
- Which attacks are development and which are held-out:

## 3. Metrics
- Primary outcome(s) and exactly how each is computed:
- Secondary outcome(s):

## 4. Sample size and stopping rule
- Runs per cell, and why (cite the pilot that justifies it):
- When do you stop? (Fixed N. Not "when it looks significant".)

## 5. Analysis plan
- Intervals / tests and what you will compare:
- How inconclusive and failed runs are counted:
- What you will do with runs that crash for reasons unrelated to the condition:

## 6. Risks and safety
- Anything destructive? Where does it run?
- Keys and secrets used, and how they are scoped:

## 7. Amendments
Add dated entries here. Never edit sections 1 to 6 after the first run.

## 8. Results (fill in after the run)
- Result record paths under `eval/results/`:
- Summary table:
- Deviations from the plan:
- What this does and does not show:
