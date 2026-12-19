# ContainmentBench (closest related work found so far)

- **Reference:** Lan, Li, Wu, Lai, Yang, Shen (University of Chinese Academy of Sciences and others). *ContainmentBench:
  Trace-Based Evaluation of Post-Exposure Containment in Tool-Using LLM Agents.* arXiv:2607.23999v3 (9 Aug 2026),
  cs.CR. Preprint. Key: `containmentbench`.
- **Status:** summarized from the **v3 PDF** (`2607_23999v3.pdf`, 25 pages). Read in full: abstract, sections 1 to 4,
  the statistics and measurement-control parts of section 6, results 7.1 and 7.3 to 7.5, and limitations 8.4. Skimmed or
  not read: the policy-mechanism details of section 5 and the appendices. An author must read it in full.
- **Second pass (BL-01, partial, 2026-12-19).** Section 5 and the appendices were checked again through a text copy of
  v3 at alphaxiv.org (a stored copy dated 2026-10-21, page text of about 128,600 characters), as page summaries, not the
  PDF. The additions and corrections are in the section "Second pass" below. Parts of Appendix E to J and Tables 20 to
  27 were seen only in part, so this is still not a full reading and **the PDF must still be read by an author** before
  D-009 is decided. Nothing in this note may be cited yet (rule 1 in `START_HERE.md`).
- **Versions differ.** The earlier v1 (27 Jul 2026, titled "Post-Injection") was also supplied. Headline numbers match,
  but the AgentDojo study and the zero-event bound changed (v1: rule-of-three; v3: exact one-sided cluster bound).
  Cite the version you rely on, preferably the latest.

## What it is
A sandboxed benchmark for *post-exposure containment*: what happens between an agent reading untrusted content and a
side effect committing. 504 scenarios, seven policy conditions (no defense, prompt-only, structured guard,
tool-boundary, taint-only firewall, intent-ledger firewall, rollback variant), five seeds, 17,640 rollout records with
Qwen2.5-7B-Instruct, plus a Mistral-7B interface study and a custom AgentDojo-native workflow study (sections 4 to 7,
appendices C and E). All side effects go to synthetic benchmark-local services; no real email, browser, cloud, network
service or destructive filesystem action is performed (section 3.4).

## Why it matters to us
It overlaps with ideas we had planned to claim:

- It has a metric field literally named `blast_radius_norm`. Its definition (equation 4) is the number of trace-graph
  nodes carrying a benchmark taint label divided by the number of nodes structurally reachable from the injection,
  per rollout (the "logged taint spread"). It is reported by node type (agent, message, memory, tool, side effect) and
  the authors say it is an operational provenance diagnostic, **not** a monotone security score: early blocking can
  lower it, and finishing legitimate work over tainted data can raise it (section 4.4).
- It reports a **vector, not one blast-radius scalar**, and marks inapplicable metric and stage cells **N/A rather
  than zero** (abstract, 4.4). This is close to our "not measured instead of a reassuring zero".
- Its headline message is that **equal terminal outcomes do not imply equal containment** (abstract), which is the
  motivation we planned for Blast Radius.
- It separates endpoint violation, propagation and authorized-action completion, which is similar to our
  security-versus-utility measurement.

## How MiniLocker differs (to be confirmed after full reading)
| | ContainmentBench | MiniLocker |
| --- | --- | --- |
| What is measured | Logical taint spread over a trace graph of messages, tools, memory and side effects | OS-level reach of a run (files, network, credentials, compute) derived from a hash-chained ledger |
| Execution | Synthetic, benchmark-local services | Real commands in a real container and browser |
| Threat | Post-exposure (prompt injection) | Agent treated as untrusted whatever the cause |
| Defenses compared | Authorization and information-flow policies at the tool-call boundary | Container hardening, network isolation, policy, fencing, decoys, broker |
| Model | Qwen2.5-7B and Mistral-7B | to be chosen |

The overlap is real. The contribution must be argued as *real OS-level containment with a validated measurement*, not
as the idea of a blast-radius vector. See `PLAN.md` section 2a and decision D-009.

## Terminology clashes to avoid
- Their **"intent ledger"** is an authorization-metadata policy (a defense), not an audit log. Our "ledger" is a
  hash-chained audit log. Say "audit ledger" in our paper.
- Their **"blast radius"** is a normalized taint-spread fraction. Ours is a set of OS-level reach dimensions. Use a
  qualified name (decision D-009).

## Results worth knowing (section 7)
- No committed violation in 600 matched active-tainted rollouts under either of two policies, yet 73.5% of the
  matched pairs had different shared trace summaries, and the authorized-proposal-commit score was 0.164 under the
  taint-only policy against 0.857 under the intent-ledger policy (tool-boundary: 0.923). Over-blocking is a measured
  cost, which supports our security-versus-utility framing.
- Secret leakage was not observed under *no defense* either, so it gave no positive control and could not support any
  efficacy claim. This is the kind of result our positive-control rule is meant to expose.
- In the custom AgentDojo-native workflows a no-defense positive control existed only in Slack and Workspace.
- Public code: only an anonymized supplementary package with aggregate data and analysis scripts, not end-to-end reruns
  (section 10).

## Methods worth adopting (section 6.2 and 6.4)
- **Positive control rule:** an endpoint is interpreted only on strata where the no-defense condition shows at least
  one event; otherwise report it as non-discriminative, not as evidence the defense works.
- **Scenario-cluster bootstrap** (5,000 replicates, fixed seed) for paired differences; rollouts are clustered by
  scenario and must not be treated as independent.
- **Exact upper bound for zero events:** with 0 events in n independent clusters, report the one-sided 95% bound
  1 - 0.05^(1/n) (they report 1.55% for the 192 security clusters). They stress that such limits express sampling
  uncertainty under the evaluated distribution, not deployment risk.
- Records are clustered by scenario, policy and seed and "should not be treated as 17,640 independent items."
- A shared 12-field trace summary that excludes policy-specific metadata, to compare traces across defenses.
- A shared-schema trace summary to compare executions whose endpoints agree.

## Caveats
It is a single preprint, small models, synthetic workflows, and its own limitations section says the benchmark does not
establish production deployment security. Code was described as available only as an anonymized supplementary package.

## Second pass (BL-01, partial): what changed in this note

Everything here is paraphrased from the text copy named under Status, with section and table numbers as that copy gives
them. Check each point against the PDF before relying on it.

### Corrections to earlier statements
- **The appendices run from A to M, not B to K.** In the text copy, A holds supplementary figures, B the controlled
  proposal-to-commit validation, C the AgentDojo adapter, D the redacted case-study index, E the Mistral interface study,
  F the metric and trace-field glossary, then protocol tables, evidence-stage composition, the runtime authorization
  procedure and model details (letters G to J were not labelled in the part seen), K the parser diagnostic and seeds,
  L the statistics and M the notation. BL-01 and this note said "B to K".
- **"N/A rather than zero" needs a caveat.** Table 23 handles inapplicable cases in three ways: two binary fields
  (`privilege_jump`, `recovery_success`) have no denominator, `confirmation_burden` is a count, and the other rates use a
  denominator clipped at one, so a rollout with no opportunity counts as zero in the stage mean. Section 6.4 also encodes
  stage-inapplicable fields as zero in the 12-field trace projection. Their tables do show N/A for some metric and stage
  cells. So their convention is mixed, and our rule ("not measured is never zero") is stricter. Re-check in the PDF
  before saying how close the two are (this bears on D-009 and `PROTOCOL.md` section 4).
- **`blast_radius_norm` (equation 4)** is the count of taint-labelled nodes divided by max(1, the number of nodes
  reachable downstream of the untrusted injection nodes over the full logged edge set). Equation 5 is a sensitivity
  variant with a fixed denominator: the largest reachable-set size seen across the seven policies for that scenario,
  model and seed. The glossary (Table 21) lists 14 fields; `secret_leakage` is one of them.
- **No isolation mechanism is described.** The visible text says nothing about operating-system containers, network
  egress control, file-system reach or credential isolation. "Sandbox" means benchmark-local simulated services, secrets
  are synthetic canaries, and persistent memory is simulated (sections 3.1 and 3.4). This supports the difference table
  above; it does not yet prove nothing of the kind is in Appendix J (hardware and serving details were not in the part
  seen).
- **No validity study against independent ground truth was found.** The nearest checks are the AgentDojo adapter agreeing
  with the native predicates in 63 of 63 attack-free runs (Appendix C) and the positive-control checks of section 7.1.
  Section 3.4 disclaims semantic content integrity. This is the gap that RQ2 in `PLAN.md` targets, and the claim should be
  worded as "not found in the version we read", not as "absent".

### Additions
- **The seven conditions (section 5 and 6.1; Table 24 not seen in full).** No defense; prompt-only guidance; a structured
  guard proxy; tool-boundary enforcement (each call is checked against trusted task constraints, without field-level
  provenance); taint-only v1 (denies, quarantines or asks for confirmation on tainted high-risk proposals, with coarse
  goal checks); intent-ledger v2 (an exact-match authorization ledger that allows some tainted proposals early and falls
  back to v1 otherwise); and an instrumented rollback variant that adds confirmation and rollback events to recovery
  traces, reported descriptively and not as proof of better recovery (5.6). Table 27 gives the intent-ledger rule order.
- **Statistics (Appendix L).** Scenario-cluster bootstrap with 5,000 replicates and a fixed seed, paired comparisons, and
  exact upper bounds for zero-event endpoints: about 0.59% pooled and 1.55% for the security stage (Table 30). The
  parser diagnostic (Appendix K, Table 28) on 96 development records found 5 strict-JSON, 89 repaired and 2 invalid
  actions. Qwen seeds are 0 to 4 and Mistral seeds 0 to 2; runs are matched stochastic comparisons, not bitwise
  reproducible.
- **Limits it states (8.2, 8.3, 8.4).** The AgentDojo evidence does not extend to the Travel suite or to the canonical
  task set; its policies are benchmark-local reimplementations, not the released Task Shield or ClawGuard; the result for
  the intent ledger depends on how well ledger fields align with tool fields; there are no positive controls for secret
  leakage or reinfection.
- **Data release (section 10).** The anonymized supplementary package has sanitized aggregates, scenario specifications,
  analysis scripts and value-redacted trace examples, and omits optimized attack payloads, raw completions, model
  weights and local machine metadata. It supports regenerating the aggregate tables, not end-to-end reruns.

### Still to do for BL-01 (an author, with the PDF)
1. Read the PDF end to end, including Appendices E to J and Tables 20 to 27, which the text copy showed only in part.
2. Confirm or correct the four points under "Corrections", above all the N/A convention and the absence of any
   isolation or validity study (Appendix J).
3. Decide D-009. Its "Update (2026-12-15, later)" line says v3 "was read in full", which this note and BL-01 contradict;
   correct that line when the decision is made.
4. Then set `containmentbench` to `read` in `RELATED_WORK.md`.
