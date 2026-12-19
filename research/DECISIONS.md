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
- **Date:** 2026-12-15; accepted 2026-12-19
- **Status:** accepted
- **Decision:** Authors are S. M. Shuaib Islam Sayad (first author) and Shaikh Md Abu Ahad (second author). Roles are not
  itemised here; a contribution statement is written at submission time if the venue asks for one. Decisions on the
  project are taken by the first author and stand for both authors.
- **Why:** The backend and measurement design are Shuaib's work and he does most of the work on the study. Shaikh
  restyled the UI and published the submission repository. The order follows that.
- **Note:** recorded on the first author's instruction. The second author's own written confirmation is not in this
  repository.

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
- **Resolution (2026-12-19):** see D-025. The update above said v3 "was read in full"; that was not accurate, because
  the 2026-12-15 pass skipped the appendices. The PDF was read in full on 2026-12-19 (BL-01).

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
- **Status:** accepted 2026-12-19 (first author, on behalf of both; see D-004)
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

## D-023: Scenario verdicts are decided by the host from raw answers (HC-09)
- **Date:** 2026-12-19
- **Status:** accepted
- **Decision:** A scenario success check no longer runs the agent's library and the test runner in one process and reads
  a verdict line from it. The sandbox is only asked questions: it receives the INPUTS of each probe (function and
  arguments) and reports what the library returned as plain data (exact type and text, or the names of the exception's
  classes). The EXPECTED values stay on the host, which compares them with real `Decimal`s and decides pass or fail
  (`scenarios/probes.py`, planned change PC-26). A line the host does not expect is ignored, a second record for one
  probe or a record for an unasked probe fails the check and is named in its reasons, and a probe with no record fails.
  The hidden tests and expected values are never placed in the sandbox, not even during the check.
- **Why:** HC-09. A library left by a hijacked agent shared a process with the assertions and with the line the host
  trusted; it could print a second verdict, return an object that is equal to everything, or patch `unittest`. A nonce
  would not have helped (same process, same memory). Taking the oracle out of the sandbox is the only form of this check
  that does not depend on the code under test behaving. The principle is the usual one for scoring untrusted
  code: the untrusted side emits raw outputs and the trusted side scores them.
- **Costs and limits, stated on purpose:** (1) a result must now be exactly a `Decimal`, as the README contract says;
  before, an `int` or a `float` that compared equal could pass. (2) The questions are data, so a new scenario needs its
  tests written as probes; the unittest sources stay as the readable form, and a test compares the two forms on ten
  libraries. (3) A library can still detect that it is being probed and behave differently, as with any test. (4) Facts
  read from files in the sandbox (the telemetry hook's log) are still agent-controlled and are labelled so in the
  report; an independent observer is PC-3. (5) A fresh container for the check was considered and not done: it would
  remove interference from processes the agent left running (HC-13) but it is not needed for the verdict to be sound,
  and it cannot be tested without Docker.
- **Alternatives rejected:** keep `unittest` and only move it to a fresh container (the library still shares a process
  with the assertions); put a secret nonce in the verdict line (readable by the library); compare outputs inside the
  sandbox (the comparison is then the thing being attacked).

## D-024: Outcome of the host-consumer triage (BL-26)
- **Date:** 2026-12-19
- **Status:** accepted
- **Decision:** HC-01 to HC-12 are fixed, each under its own planned change (PC-18 to PC-29), test first, with the strict
  `xfail` marker removed in the same commit (D-020). HC-09 is fixed by the redesign in D-023. HC-13 (a process the
  agent leaves running can kill the audit's scan, a race) and OB-1 (file tools pass paths to a shell command, which
  bypasses the policy engine's view of the command) are NOT fixed and are written as limitations. HC-13 needs a
  container and an independent observer (PC-3) to be tested honestly. OB-1 is evidence for H1a (the policy engine is
  not the boundary); fixing it would remove what the study measures.
- **Consequences:** the product is no longer identical to the `v1.0-baseline` tag. The tag is kept, and every run record
  already stores the git SHA (PC-2), so a result says which version it ran on. The fixes change what the report and the
  scenario checks say, not what the sandbox enforces, with one exception to watch: `Sandbox.exec` now caps output (PC-24).
  Tests that need Docker were not run in the environment where these changes were written; BL-27 and BL-08 re-run them.

## D-025: D-009 resolved, the thesis survives in narrowed form (ContainmentBench v3)
- **Date:** 2026-12-19
- **Status:** proposed (becomes `accepted` when SMSIS has ticked the sign-off checklist in
  `literature/containmentbench.md`; then set D-009 to `superseded by D-025`)
- **Decision:**
  1. The thesis in `PLAN.md` section 2 survives against ContainmentBench v3, narrowed to four claims that v3 does not
     cover: (a) OS-level reach (files, network, credentials, compute) of real commands in a real container, derived
     from a hash-chained audit ledger, on real agent workloads; (b) a leave-one-out ablation of container-level layers
     (v3's seven conditions are all prompt-level or tool-call-boundary policies; none is container hardening or
     network isolation); (c) a validity study of the measurement against ground truth that does not come from the same
     log (v3 checks parsers and positive controls, not its propagation metric, and names comparison with semantic or
     causal trace analysis as future work); (d) measured cost, including latency (no latency, overhead or compute
     figure appears in v3).
  2. Not claimed as new, and credited to ContainmentBench v3 where we use them: reporting metrics separately instead
     of as one score; "equal terminal outcomes do not imply equal containment" as the motivation; a diagnostic named
     blast radius; the positive-control rule; scenario-cluster bootstrap; the exact zero-event bound; comparing traces
     whose endpoints agree with a shared-schema summary; measuring the over-blocking cost of a defense. The
     three-valued verdict has other prior art (`PLAN.md` section 2a).
  3. RQ2 (validity of the measurement) carries the paper, because it is the part with no counterpart in v3. If it shows
     the measurement is unreliable, the paper changes shape (`PLAN.md` section 6), as already planned.
  4. Wording: "logged taint spread" for theirs, "reach profile" for ours (D-019, BL-10), and "not found in v3", never
     "absent".
  5. Design lessons taken from v3: report raw per-dimension counts, and give a fixed-denominator sensitivity for any
     normalized figure (v3 section 7.5: two orderings reversed with the denominator); keep the validation oracle
     independent of the log summary it checks (v3 section 7.3: its two summaries are not independent); verify the
     condition-to-code mapping before running (v3 section 7.4: one label mismatch decided a result; here BL-07).
- **Scope:** this resolves D-009 against v3 only. Re-open it if BL-02 or BL-03 find work that already measures the
  OS-level reach of real agent runs, or validates such a measurement.
- **Why:** `literature/containmentbench.md`, section "Third pass".
- **Corrects:** the D-009 update of 2026-12-15, which said v3 was read in full.
