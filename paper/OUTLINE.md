# Paper outline (draft)

Working title: to be decided. Likely shape: an empirical study of what contains an LLM agent, built around the Blast
Radius measurement. The final shape depends on the literature review and on RQ2 (see `research/PLAN.md`, section 6).

## Structure

1. **Abstract**
2. **Introduction.** The problem (agents with a shell and a browser can be manipulated), why existing answers fall
   short (to be established by the literature review), our approach, and a contributions list that matches
   `research/PLAN.md` section 4 only for the claims that survive.
3. **Background and related work.** One subsection per category in `research/RELATED_WORK.md`. Position against
   ContainmentBench explicitly and early (`literature/containmentbench.md`). Separate the sandbox terminology used by
   ToolEmu and ThinkingBox from ours. Treat hijack probability (AgentDojo, CaMeL, design patterns) and damage given a
   hijack (this work) as two distinct quantities.
4. **Threat model.** Adapted from `SECURITY.md`: what is protected, who is assumed hostile, what is out of scope. Use
   the north and south boundary vocabulary (`literature/sidekernel.md`) and the taxonomy's T1 to T7 identifiers
   (`literature/agent-sandbox-taxonomy.md`). State that the agent is treated as untrusted whatever the cause.
5. **System design.** The layers, with the container as the one trusted boundary. Keep it short; the evaluation is
   the contribution.
6. **Blast Radius.** Definition of each dimension, how it is measured, what "not measured" means, and known limits.
7. **Evaluation.**
   1. Method: conditions, attacks (development and held-out), scenarios, models, statistics, protocol.
   2. RQ1: layer contributions.
   3. RQ2: measurement validity.
   4. RQ3: cost of containment.
   5. RQ4 (if done): stronger runtime and anchored ledger.
8. **Discussion.** What the results mean, what surprised us, what did not work.
9. **Limitations and threats to validity.** Start from `SECURITY.md` section "Trade-offs and weak points".
10. **Ethics and responsible disclosure.**
11. **Conclusion.**
12. **Artifact availability.** Tagged release with DOI, how to reproduce each table.

## Claims-to-evidence table

Every claim in the abstract and introduction gets a row. A claim without evidence is removed or turned into future
work. Phase 5 is finished when no row is empty.

| # | Claim | Evidence (experiment ID, table or figure) | Status |
| --- | --- | --- | --- |
| 1 | | | |
