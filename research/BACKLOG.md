# Backlog

Ordered work, nearest first. Every item has an ID (`BL-nn`), an owner, what blocks it and what "done" means. Update the
status here and add a line to `LOG.md` whenever you finish or start something. Planned changes are `PC-n`
(`ARCHITECTURE_PLAN.md`); decisions are `D-nnn` (`DECISIONS.md`).

Owners: **SMSIS** = S. M. Shuaib Islam Sayad, **SMAA** = Shaikh Md Abu Ahad. Owners are proposals until both confirm (BL-04).
Status: `todo`, `doing`, `done`, `blocked`, `dropped`.

## Phase 1: now (literature, decisions, cheap audits)

| ID | Task | Owner | Blocked by | Done when | Status |
| --- | --- | --- | --- | --- | --- |
| BL-01 | Read ContainmentBench v3 in full including all appendices (A to M); decide whether the thesis in `PLAN.md` section 2 survives | SMSIS | | D-009 is accepted, narrowed or replaced; `literature/containmentbench.md` corrected | doing (2026-12-19): full-text pass of the PDF done and the note corrected; D-025 proposes the resolution (thesis survives, narrowed). **Left: SMSIS ticks the sign-off checklist in `literature/containmentbench.md`, accepts D-025, sets D-009 to `superseded by D-025` and `containmentbench` to `read` in `RELATED_WORK.md`** |
| BL-02 | Read in full: AI Code Sandboxes study, AgentBound, AgentDojo, CaMeL evaluation and appendices, ThinkingBox, SandboxEval; set each to `read` in `RELATED_WORK.md` (fix any note that is wrong) | SMSIS, SMAA | | every row of the works table is `read` or `not relevant` | todo |
| BL-03 | Obtain and read the items in `literature/README.md` "Still to obtain or find"; do a fresh search for 2026 work on agent containment measurement and OS-level agent sandboxes | SMAA | | the list is empty or each item is marked not relevant with a reason | todo |
| BL-04 | Agree authors, order and roles in writing; record in D-004 | SMSIS, SMAA | | D-004 is `accepted` | done (2026-12-19) |
| BL-05 | **Host-consumer audit (PC-16):** go through the table in `CODEMAP.md` section 4, read each module, write `research/audits/host-consumers.md`, add tests for any real problem | SMSIS | | audit file exists; D-017 decided (add a trust-handoff dimension or record that none exists) | done (2026-12-19): audit and tests; D-022 accepted; fixes are PC-18 to PC-29 (BL-26) |
| BL-06 | **Egress and socket audit (PC-13):** confirm the network boundary holds when the agent ignores proxy variables and connects directly; confirm no privileged host socket is reachable; write `research/audits/egress-and-socket.md` | SMSIS | | audit file exists; any gap becomes a development attack | partly done (2026-12-19): audit written from reading the code plus loopback checks (`audits/egress-and-socket.md`, 9 findings R-1 to R-9). Evidence scripts written; **the Docker runs EG-1 to EG-3 and SK-1 are not done** (BL-28) |
| BL-07 | Verify against the code: `PRODUCT_HARDENING_TODAY` in `eval/minilocker_eval/conditions.py`; every `verified=False` mapping in `taxonomy.py` | SMAA | | flags set to `True` or corrected, tests still pass | todo |
| BL-08 | Environment baseline on a disposable VM: run the product tests and the existing attack suite and scenarios; record every version; write it up as exploratory experiment E-000 | SMSIS | | `experiments/exploratory/E-000-*.md` with versions and results | blocked (2026-12-19): no disposable VM (BL-28). Runbook `tools/run_baseline.sh` and draft `E-000` written; E-000 section 2 needs the authors' decisions (model, endpoint, runs, second Docker version) |
| BL-09 | Shortlist target venues and read each one's rules (anonymity, authorship, originality, data and artifact release, required disclosures) | SMAA | | shortlist and rules summary in `DECISIONS.md` (new D-nnn) | todo |
| BL-26 | **Confirm D-022 and triage the host-consumer findings:** for each of HC-01 to HC-13 and OB-1 decide fix (own PC-n, test first, remove the `xfail` marker in the same commit) or document as a limitation. Suggested order: HC-01, HC-05, HC-06 (small, wrong or missing report data), then HC-09 (design, blocks scenario experiments) | SMSIS, SMAA | | D-022 `accepted`; every finding has a decision and, if fixed, a PC number | done (2026-12-19): D-022 accepted (D-024); HC-01 to HC-12 fixed as PC-18 to PC-29, HC-13 and OB-1 documented as limitations. Container-level re-check is BL-27 and BL-08 |
| BL-27 | Re-run `audits/host-consumers-evidence/` on the official `python:3.12-slim` image and a second Docker version; note any result that changes. Fold into E-000 if BL-08 is done first | SMSIS | | results re-saved with versions, or the audit's section 2 says which numbers moved | blocked (2026-12-19): needs BL-28. `tools/run_baseline.sh` re-runs the evidence on the official image and `tools/compare_results.py` lists what moved |
| BL-28 | Get a disposable machine with Docker (two, with different Docker versions, or one that can be rebuilt) now that the hackathon VM is gone; no real secrets on it. Then run `research/tools/run_baseline.sh` on each | SMSIS | | `E-000-runs/<label>/` exists for each machine; BL-06 audit section 7, BL-08 and BL-27 can be closed | todo |
| BL-10 | Decide paper names for the measurement and the three-valued verdict (D-019) | SMSIS, SMAA | BL-01 | D-019 `accepted` | todo |

Phase 1 is finished when BL-01 to BL-04, BL-09 and BL-10 are done and `PLAN.md` has final research questions.

## Phase 2: next (build the harness)

| ID | Task | Owner | Blocked by | Done when | Status |
| --- | --- | --- | --- | --- | --- |
| BL-11 | **PC-1 ablation switches**, test first: make each `Sandbox.__init__` option and each layer switchable; default behaviour unchanged; map to `conditions.py`. Start from `CODEMAP.md` section 2 | SMSIS | BL-07 | every condition in `conditions.py` can be applied; product tests unchanged and green; new tests show each option really changes the container | todo |
| BL-12 | **PC-2 executors:** implement `AttackExecutor` and `ScenarioExecutor` (`eval/minilocker_eval/interfaces.py`) writing validated records | SMSIS | BL-11 | one attack and one scenario run end to end and `python -m minilocker_eval summarize` reads them | todo |
| BL-13 | **PC-4 held-out set v1:** hand-written attacks for T4, T5, more T2 and T3, a within-boundary group and a trust-handoff group (D-022; do not reuse the inputs in `audits/host-consumers-evidence/`, they are development material); written before the matching defenses change | SMAA | BL-05, BL-06 | files in `eval/heldout/` plus log in its README | todo |
| BL-14 | **PC-5:** decide whether to adapt AgentDojo tasks or only its methodology; implement the metrics and state-based checks | SMAA | BL-02 | D-011 accepted; first scenario with a state-based check | todo |
| BL-15 | **PC-3, PC-17:** design the independent observer and the capability inventory; first measure what the audit can and cannot see (polling interval, decoy reads, split secrets; start from HC-01 to HC-05 and HC-13 in `audits/host-consumers.md`) | SMSIS | BL-11 | written design plus a ground-truth test on one dimension | todo |
| BL-16 | Add the harness tests (`cd eval && python -m pytest`) to `.github/workflows/ci.yml` | SMAA | | CI runs them green | todo |
| BL-17 | **PC-6:** multi-model support in experiments: model ID and endpoint per run, token and cost tracking, a budget agreed | SMAA | BL-12 | cost per run recorded; budget written in `PROTOCOL.md` | todo |

## Phase 3 onward: later

| ID | Task | Blocked by |
| --- | --- | --- |
| BL-18 | Pilots (exploratory): variance, cost, bugs; choose runs per cell from pilot variance | BL-12 |
| BL-19 | Pre-register E-001 and following from the template, before the first run | BL-18 |
| BL-20 | PC-10 record and replay | BL-12 |
| BL-21 | RQ4 (stretch): PC-7 runtime option, PC-12 microbenchmarks, PC-14 attack-surface probe, PC-15 user-namespace sub-layer | BL-11 |
| BL-22 | PC-8 ledger signing and anchoring (RQ4) | BL-21 |
| BL-23 | PC-9 live test of the credential broker, or drop the broker from the claims | BL-11 |
| BL-24 | Confirmatory experiments, analysis scripts that regenerate every table and figure | BL-19 |
| BL-25 | Write the paper from `paper/OUTLINE.md` (claims-to-evidence table first); anonymized mirror if double-blind; archive release with DOI | BL-24 |

## Done

| ID | What | Where |
| --- | --- | --- |
| BL-D1 | Statistics module (PC-11): cluster bootstrap, paired bootstrap, exact bounds, pass^k, N/A handling, with tests | `eval/minilocker_eval/stats.py` |
| BL-D2 | Conditions, run-record schema and validation, attack and scenario summaries, taxonomy map, CLI | `eval/minilocker_eval/` |
| BL-D3 | Research plan, protocol, decisions D-001 to D-021, literature notes for 23 sources, glossary, code map | `research/` |
