# Work log

Append one entry per work session, newest at the bottom: date, who, what changed, what is next. Keep entries short and
factual. Decisions go in `DECISIONS.md`, tasks in `BACKLOG.md`.

## 2026-12-15 (SMSIS)
- Created the research workspace on the `research` branch: plan, protocol, architecture plan, decision log, experiment
  template, `eval/` and `paper/` scaffolding.
- First literature pass over the supplied sources; found that the file named `CaMeL.pdf` was the wrong paper.
- Found the closest related work (ContainmentBench) and rescoped the claim (D-009, D-014).

## 2026-12-16 (SMSIS)
- Second and third literature passes: container-escape sources, AI Code Sandboxes study, SandboxEval, AgentBound, Pillar
  Security post; ContainmentBench v3 read.
- Added the harness package `eval/minilocker_eval` (statistics, conditions, run records, summaries, taxonomy map, CLI)
  with 52 tests. No product code was changed.
- Renamed planned-change IDs from `A<n>` to `PC-<n>` to avoid clashing with the container survey's attack types, and
  added the glossary, code map, backlog and this log (D-019 to D-021).
- Next: BL-01 (read ContainmentBench in full), BL-05 and BL-06 (audits), BL-04 (authors).

## 2026-12-18 (SMSIS)
- BL-05: audited the host-side consumers of sandbox-written data. Wrote `audits/host-consumers.md` (13 findings, 1
  observation outside scope, suspicions not exercised, limits) and the evidence in `audits/host-consumers-evidence/`.
  Results come from a real Docker daemon but a stand-in image (not the official `python:3.12-slim`), so exact numbers
  need re-checking (BL-27).
- Added `backend/tests/test_host_consumers.py`: 14 strict `xfail` tests covering HC-01 to HC-12 (HC-13 and OB-1 need a
  container, so they exist only as evidence scripts) and 9 controls. No product code was changed (D-020). Checked in a throwaway copy that 13 of the 14 `xfail`
  tests pass under a plausible fix; HC-09 needs a redesign.
- Corrected a first negative result for HC-13 (the stand-in image had no `setsid`, so the test process never started).
  Then found the corrected experiment is a race: in 6 runs the scan was killed in 5 and survived in 1.
- D-022 proposed (supersedes D-017). PC-16 set to in progress. Extended `CODEMAP.md` section 4. New tasks BL-26, BL-27.
- Not done: the product tests that take longest (`test_agent_loop.py`, `test_policy_loop.py`, most of
  `test_watch_loop.py`) did not finish in this environment.
- Next: BL-26, BL-06, BL-04.

## 2026-12-19 (SMSIS)
- BL-04: authors agreed, first author S. M. Shuaib Islam Sayad, second Shaikh Md Abu Ahad; the first author's decisions
  stand for both (D-004 accepted). D-022 accepted.
- BL-26: triaged HC-01 to HC-13 and OB-1 (D-024). Fixed HC-01 to HC-12, each as its own planned change (PC-18 to PC-29),
  test first, with the strict `xfail` removed in the same commit. HC-13 and OB-1 are limitations.
- HC-09 was a redesign, not a fix (D-023, PC-26): the scenario checks now send the sandbox only the inputs of each probe and
  the control plane decides pass or fail from the answers, so the expected values never enter the sandbox
  (`scenarios/probes.py`, `tests/test_probes.py`). A result must now be exactly a `Decimal`.
- The product no longer equals the `v1.0-baseline` tag. Results must name the commit they ran on.
- Suite without Docker: 914 passed, and the same 27 failures and errors as before the changes, all of them in tests that
  need a Docker daemon (this environment has none). The frontend edits were type-checked and exercised in node, not in a
  browser.
- Not done: the Docker-dependent tests, and a run of the audit's evidence scripts against the fixed code. Both wait for
  BL-27 and BL-08.

(later, 2026-12-19)
- BL-01, partly: read section 5 and the appendices of ContainmentBench v3 through a text copy (alphaxiv, stored 2026-10-21), as page
  summaries, not the PDF. Corrected `literature/containmentbench.md` (appendices run A to M, not B to K; the N/A convention is mixed;
  no isolation mechanism or validity study found in the part seen; `blast_radius_norm` and the seven conditions described). It is
  still not a full reading. D-009 stays proposed, and its "read in full" line is wrong until an author has read the PDF.
- BL-06, partly: wrote `audits/egress-and-socket.md` from reading the code (R-1 to R-9) and the evidence scripts in
  `audits/egress-and-socket-evidence/`. Run without Docker: the probe's own checks (27, pass) and the product's proxy handler
  on loopback (17 cases, all as read). **Not run: EG-1, EG-2, EG-3 (the rest) and SK-1; they need Docker.**
- BL-08, BL-27: the hackathon VM is gone, so both are blocked on a new machine (new BL-28). Wrote the runbook
  `tools/run_baseline.sh`, `tools/record_env.py`, `tools/compare_results.py` and a draft `experiments/exploratory/E-000-*.md`
  whose model, endpoint, run count and second Docker version are marked TO FILL. The scripts were checked for syntax and their
  refusal paths here; they have never run end to end.
- No product code changed.

## 2026-12-19, second session (SMSIS and an AI assistant)
- BL-01: read the whole ContainmentBench v3 PDF (25 pages, Tables 1 to 32, Appendices A to M) and searched its text.
  Corrected `literature/containmentbench.md`: "vector" is not their word; "N/A" appears once and in no table; Appendices
  G to J labelled; no isolation mechanism, latency figure or outside-ground-truth check of their propagation metric found.
- Wrote D-025 (proposed): the thesis survives against v3, narrowed to OS-level reach, container-layer ablation, a validity
  study and measured cost. Corrected the D-009 line that said v3 was "read in full" on 2026-12-15.
- Not done: author sign-off (checklist at the end of the note), BL-02 and BL-03 (other close works may change D-025).
- No product code changed.
