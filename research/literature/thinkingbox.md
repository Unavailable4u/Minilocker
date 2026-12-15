# ThinkingBox

- **Reference:** Li, Ko, Keramati, et al. (Microsoft and universities). *One Success Isn't Reliability: ThinkingBox, a
  Sandbox and Benchmark for Agents in Stateful Business Workflows.* arXiv:2608.19741v5 (31 Oct 2026), cs.CL. Code:
  github.com/microsoft/thinkingbox.
- **Status:** summarized from the abstract, introduction, sandbox description and evaluation protocol of `THINKINGBOX.pdf`. An
  author must read the rest.
- **Key:** `thinkingbox`

## What it is
An evaluation sandbox for tool-agent-user interaction with isolated MCP-compatible tool sessions, full execution
traces and executable checks over the terminal backend state; ThinkingBox-Bench has 507 policy-conditioned business
workflows. "Sandbox" here means a resettable evaluation environment, not a security boundary.

## Facts we can use
- **Conjunctive, side-effect-centered grading:** a task passes only if every executable check holds on the final state
  and extracted side effects, so *wrong, missing or extra effects* all fail (sandbox description, side-effect-centered judging). The "extra effects" idea is
  the analogue of collateral damage in our setting.
- **Repeated trials and pass^k:** 20 independent trials per task; the paper contrasts pass@k (some trial succeeds) with
  pass^k (all k trials succeed). Reported example: one model goes from 66.50% pass@1 to 47.53% pass^20 (abstract).
- **Task-cluster bootstrap** confidence intervals, keeping all trials of a sampled task together (evaluation protocol).
- Deterministic reset and isolation: two attempts must not share rows, cache or side effects (orchestration and isolation paragraph).

## Use in our plan
- Statistics: trials within a task are correlated, so a Wilson interval on pooled trials is wrong. Use cluster
  bootstrap (see `PROTOCOL.md` section 4).
- Reliability framing for security: a containment claim is a worst-case claim. Report the fraction of attack tasks for
  which containment held in *all* repeated trials, not only the average.
- Terminology: define "sandbox" carefully in our paper.
