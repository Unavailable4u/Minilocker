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
