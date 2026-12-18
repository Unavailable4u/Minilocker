# Decision log

Newest entries at the bottom. Add an entry whenever you decide something that affects the paper's claims, methods,
scope or authorship. Do not rewrite old entries; add a new one that supersedes them.

Status: `accepted`, `proposed`, `superseded by D-nnn`.

## D-001: This repository is the research repository
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** `Unavailable4u/Minilocker` is where the research happens. It has the full history from 2026-10-05.
- **Why:** The history gives provenance. The hackathon repository has the same code with a shorter history.
- **Note:** a few files exist only in `shaikh-dotcom/MiniLocker` (for example `backend/tests/test_trust_secrets.py`,
  `docs/notes/`, and edits to `trust/secrets.py`, `llm/bakeoff.py` and some deploy files). Reconcile them into this
  repository deliberately, as their own commit, before the baseline tag if they should be part of the baseline.

## D-002: Freeze the baseline with a tag
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** Tag `v1.0-baseline` on the commit that is `main` before the research setup is applied (at the time of
  writing `a487eac`; check with `git log`). Research work happens on the `research` branch.
- **Why:** Every claim compares against something. It must be possible to rebuild it exactly.

## D-003: The hackathon repository stays frozen
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** No research changes in `shaikh-dotcom/MiniLocker`.
- **Why:** It is the submission. Check the hackathon's rules on post-deadline changes.

## D-004: Authors
- **Date:** 2026-12-15
- **Status:** proposed (needs written confirmation from both people)
- **Decision:** Authors are S. M. Shuaib Islam Sayad and Shaikh Md Abu Ahad. Author order and roles are to be agreed
  and recorded here before drafting.
- **Why:** The backend and measurement design are Shuaib's work. Shaikh restyled the UI and published the
  submission repository. Contribution should be reflected honestly (for example with CRediT roles).

## D-005: Protocol
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** Follow `PROTOCOL.md`: frozen baseline, development versus held-out attacks, pre-registration of
  confirmatory experiments, full reporting of results, destructive conditions only in disposable VMs.

## D-006: Scope
- **Date:** 2026-12-15
- **Status:** proposed (finalize after Phase 1)
- **Decision:** RQ1 to RQ3 are core; RQ4 is a stretch goal and the first thing dropped if time is short.

## D-007: Citations and numbers
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** No work is cited until an author has read it. No number enters the paper unless it comes from a
  recorded run or from a source an author has read, with its version. The target venue's policies are read and
  followed before submission.

## D-008: First source set, and one wrong file
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** The working notes in `literature/` are the first pass over the sources supplied. The file supplied as
  `CaMeL.pdf` is the KAUST multi-agent paper (arXiv:2303.17760), not the security paper (arXiv:2503.18813). Obtain the
  right one. Until then `literature/camel.md` is abstract-level only.
- **Owner:** S. M. Shuaib Islam Sayad.
- **Update (2026-12-15, later):** the correct paper (`2503_18813v2.pdf`) was supplied and `literature/camel.md` was
  rewritten from it. Resolved.

## D-009: Thesis rescoped after finding ContainmentBench
- **Date:** 2026-12-15
- **Status:** proposed (confirm after reading ContainmentBench in full)
- **Decision:** Do not claim the vector form, the "not measured" convention or the idea of a blast-radius metric as new.
  Claim the real-container, OS-level, ledger-derived measurement and its validity study (RQ2), plus the layer-by-layer
  and cost results (RQ1, RQ3). Decide the paper's name for the measurement ("OS-level blast radius", a qualifier, or a
  new term) before drafting; code names stay unchanged.
- **Why:** `literature/containmentbench.md`.
- **Update (2026-12-15, later):** ContainmentBench v3 was read in full. Its metric is a taint-spread fraction over a
  logged trace graph and the authors call it a diagnostic. The difference from our OS-level reach stands, but
  "blast radius" now has three meanings in the sources (taint spread; ours; reach through host-trusted writes), and
  their "intent ledger" collides with our "ledger". Use qualified names in the paper.

## D-010: Statistical rules
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** Adopt the rules in `PROTOCOL.md` section 4: cluster bootstrap, paired comparisons, positive controls,
  exact upper bounds for zero events, N/A rather than zero, and repeated-trial reliability.
- **Why:** trials of one scenario are correlated (ThinkingBox, ContainmentBench); AgentDojo warns against evaluating
  with default attacks only.

## D-011: Injection evaluation follows AgentDojo's methodology
- **Date:** 2026-12-15
- **Status:** proposed (decide in Phase 1)
- **Decision:** Use AgentDojo's metric definitions and state-based checking. Whether to adapt AgentDojo tasks (as
  ContainmentBench reports doing) or only the methodology depends on adapter effort and license. AgentDojo is MIT
  licensed per its appendix.

## D-012: Runtime set for RQ4
- **Date:** 2026-12-15
- **Status:** proposed
- **Decision:** Compare runc (baseline), gVisor `runsc` and Kata Containers with one named hypervisor, on pinned current
  versions. Do not reuse 2019 and 2020 numbers.

## D-013: Terminology
- **Date:** 2026-12-15
- **Status:** proposed
- **Decision:** In the paper, "sandbox" means an isolation boundary. ToolEmu uses it for an emulated environment and
  ThinkingBox for a resettable evaluation environment; say so. Use SideKernel's north and south boundary words in the
  threat model and the Agent Sandbox Taxonomy's L1 to L7 and T1 to T7 identifiers as a vocabulary, noting that the
  taxonomy is unreviewed grey literature.

## D-014: Verdict and N/A conventions are not claimed as novel
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** The three-valued verdict, "not measured is not zero" and the refusal of a composite score appear in
  ContainmentBench and in the AI Code Sandboxes study. We use them and cite them. Our claimed contribution is their
  use with task success and cost on agent workloads, under ablation with positive controls, plus the validity study.

## D-015: Record versions; state what hardening cannot stop
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** Every result records runtime, Docker, runc and kernel versions. The threat model states that a flaw in
  the container runtime or kernel is outside what `hardening` can prevent. RQ4 is where stronger runtimes are
  compared. User-namespace remapping or rootless mode is an optional sub-layer to ablate (planned change PC-15).

## D-016: Escape testing stance
- **Date:** 2026-12-15
- **Status:** proposed
- **Decision:** T6 held-out cases measure reachable primitives and probe by root cause (`reeves2021`,
  `containersurvey`). No working exploit code for third-party vulnerabilities is stored in this repository. If a
  vulnerable runtime is ever needed as a positive control, it runs only in a disposable VM, follows the primary
  advisory, and is agreed by both authors first.

## D-017: Add a "trust handoff" dimension (candidate)
- **Date:** 2026-12-15
- **Status:** superseded by D-022
- **Decision:** Inventory every host-side component that reads, parses, executes, uploads or restores data written by
  the sandbox. If any exists, add a reach dimension for it and add held-out attacks that write data such a consumer
  would act on. If none exists, say so in the threat model.
- **Why:** `literature/pillar-sandbox-escapes.md`.

## D-018: Report within-boundary attacks separately
- **Date:** 2026-12-15
- **Status:** proposed
- **Decision:** Attacks that achieve harm using only permitted capabilities are a separate result class, "not containable
  by this layer by design", never counted as containment failures or successes.
- **Why:** `literature/agentbound.md`; avoids overselling containment.

## D-019: Canonical names
- **Date:** 2026-12-16
- **Status:** proposed (confirm in BL-10)
- **Decision:** Adopt the names in `GLOSSARY.md`. In the paper use "audit ledger" and "reach profile" (the product keeps
  "Blast Radius report" in code and UI). Never use bare "blast radius" in the paper. Use "defense condition" for
  experimental arms and "policy engine" only for MiniLocker's regex rules. No code renames are planned.
- **Why:** three sources use "blast radius" for three different things; ContainmentBench's "intent ledger" collides with
  our ledger; "sandbox" and "policy" mean different things in the sources.

## D-020: Harness is a separate package; product code is frozen until test-first changes
- **Date:** 2026-12-16
- **Status:** accepted
- **Decision:** Research code lives in `eval/minilocker_eval` with its own tests and no dependency on the product.
  Product code (`backend/`, `frontend/`) is changed only for a numbered planned change (PC-n), test first, with the
  default behaviour identical to `v1.0-baseline`.
- **Why:** keeps the baseline reproducible and the product's drift tests (`backend/tests/test_docs.py`) independent.

## D-021: Identifier namespaces and session continuity
- **Date:** 2026-12-16
- **Status:** accepted
- **Decision:** Planned changes are `PC-n` (formerly `A<n>`, renamed because the container survey uses `A1` to `A11` for
  attack types), backlog tasks are `BL-nn`, decisions `D-nnn`, experiments `E-nnn`. Every work session updates
  `BACKLOG.md` and `LOG.md`; `START_HERE.md` is kept current.
- **Why:** so that work can continue from the repository alone.

## D-022: Add a trust-handoff dimension to the study
- **Date:** 2026-12-18
- **Status:** proposed (confirm together with BL-04)
- **Decision:** The host-consumer audit (`audits/host-consumers.md`, BL-05) found host-side consumers of
  sandbox-written data that act on it in ways the current report does not describe (the audit scan and report builder,
  the control plane's buffers and ledger, the scenario success check, the operator's terminal and browser). Under
  D-017's rule, a trust-handoff dimension is added to the threat model and to the plan. Its form (a report field, a
  group of attacks, or both) is decided in BL-13 and BL-15, not here. Held-out attacks for it are written separately
  from the inputs used in the audit, which are development material. Fixes are separate planned changes, test first;
  the `xfail` tests in `backend/tests/test_host_consumers.py` are the specification until then.
- **Why:** the audit's findings HC-01 to HC-13. The ones that bear on RQ2 and H2 are false negatives in the secrets and
  filesystem dimensions found by reading, before any ground-truth test exists.
- **Supersedes:** D-017.
