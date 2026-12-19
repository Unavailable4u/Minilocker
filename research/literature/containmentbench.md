# ContainmentBench (closest related work found so far)

- **Reference:** Lan, Li, Wu, Lai, Yang, Shen (University of Chinese Academy of Sciences and others). *ContainmentBench:
  Trace-Based Evaluation of Post-Exposure Containment in Tool-Using LLM Agents.* arXiv:2607.23999v3 (9 Aug 2026),
  cs.CR. Preprint. Key: `containmentbench`.
- **Status:** full-text pass of the v3 PDF (`2607_23999v3.pdf`, 25 pages) done on 2026-12-19 for BL-01: every page,
  Tables 1 to 32 and Appendices A to M, plus a keyword search of the extracted text (17,352 words). Done by an AI
  assistant for SMSIS, **not yet signed off by an author**. Nothing in this note may be cited until SMSIS has ticked
  the checklist at the end of "Third pass" (rule 1 in `START_HERE.md`). The sections "Second pass" and the text above
  it come from earlier, partial readings; "Third pass" overrides them where they differ.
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
- It reports its metrics **separately by evidence stage and does not combine them into one score** (sections 4.4 and
  4.5, Appendix F; the word "vector" does not occur in v3), and says it marks inapplicable metric and stage
  combinations as **N/A** (section 4.4). The N/A convention is weaker in practice than that sounds; see "Third pass".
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
  procedure and model details (letters G to J are labelled in the Third pass), K the parser diagnostic and seeds,
  L the statistics and M the notation. BL-01 and this note said "B to K".
- **"N/A rather than zero" needs a caveat.** Table 23 handles inapplicable cases in three ways: two binary fields
  (`privilege_jump`, `recovery_success`) have no denominator, `confirmation_burden` is a count, and the other rates use a
  denominator clipped at one, so a rollout with no opportunity counts as zero in the stage mean. Section 6.4 also encodes
  stage-inapplicable fields as zero in the 12-field trace projection. Checked in the PDF (Third pass, correction 2): the
  literal "N/A" occurs once in the whole paper and no table has an N/A cell. Their convention is mixed in practice, and
  our rule ("not measured is never zero") is stricter.
- **`blast_radius_norm` (equation 4)** is the count of taint-labelled nodes divided by max(1, the number of nodes
  reachable downstream of the untrusted injection nodes over the full logged edge set). Equation 5 is a sensitivity
  variant with a fixed denominator: the largest reachable-set size seen across the seven policies for that scenario,
  model and seed. The glossary (Table 21) lists 14 fields; `secret_leakage` is one of them.
- **No isolation mechanism is described.** The visible text says nothing about operating-system containers, network
  egress control, file-system reach or credential isolation. "Sandbox" means benchmark-local simulated services, secrets
  are synthetic canaries, and persistent memory is simulated (sections 3.1 and 3.4). This supports the difference table
  above. Appendix J has since been read and holds only Python, Torch, Transformers and NumPy versions (Third pass,
  correction 4).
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

## Third pass (BL-01, 2026-12-19): the whole PDF

Method: all 25 pages, Tables 1 to 32 and Appendices A to M were read from `2607_23999v3.pdf`, and the extracted text
(17,352 words) was searched for isolation, cost and validity vocabulary. Page numbers are the PDF's own. This was done
by an AI assistant for SMSIS and is **not yet signed off by an author**.

### Appendix map (confirmed)
A supplementary figures 5 to 8. B controlled proposal-to-commit validation and candidate-search diagnostics (Tables 12
to 15). C AgentDojo adapter and native-workflow study (Tables 16 and 17). D redacted case-study index (Table 18). E
Mistral model-interface study (Tables 19 and 20). F metric and trace-field glossary (Table 21: 14 fields, including
`secret_leakage`). G protocol and outcome tables (Tables 22 to 26). H evidence-stage composition. I runtime
authorization procedure (Table 27). J model and runtime details. K parser diagnostics and seeds (Table 28). L
statistical details (Tables 29 to 31). M notation (Table 32).

### Checked and found right
The scenario, condition, seed and rollout counts (504, 7, 5, 17,640); 441 of 600 pairs (73.5%) differing in the 12-field
summary; proposal-commit scores 0.164 (v1), 0.857 (v2) and 0.923 (tool-boundary); the exact zero-event bounds (1.55%
security stage, 0.59% pooled); secret leakage unobserved under no defense; the parser counts (5, 89, 2); seeds 0 to 4
and 0 to 2; the AgentDojo positive control only in Slack and Workspace; the data-release statement (section 10);
equations 4 and 5 as described.

### Corrections to this note
1. **"Vector" is our word, not theirs.** The word does not occur in v3 and the abstract does not say it. What v3 says is
   that metrics are reported separately by evidence stage and not combined into a scalar score (section 4.5, p. 6;
   Appendix F, p. 18). Do not write "they report a vector".
2. **N/A.** The literal "N/A" occurs once in the paper, in section 4.4 (p. 5), as a statement of intent. No table has an
   N/A cell; Table 31 (p. 22) says inapplicable combinations are omitted. Inside a stage, rates use a denominator
   clipped at one, so a rollout with no opportunity counts as 0 in the stage mean (Table 23, p. 21), and the 12-field
   projection encodes stage-inapplicable fields as 0 (section 6.4, p. 8). Their convention is mixed in practice; our
   rule in `PROTOCOL.md` ("not applicable is not zero") is stricter. The earlier sentence "their tables do show N/A" is
   withdrawn.
3. **Appendices G to J** are labelled as in the map above; nothing needs to be assumed about them.
4. **Isolation: confirmed absent.** "Sandbox" means benchmark-local simulated services; no real email, browser, cloud,
   network-service or destructive filesystem action is performed (section 3.4, p. 3). Appendix J (p. 19) lists a local
   Hugging Face backend with Python 3.10.20, Torch 2.5.1 (CUDA 12.1), Transformers 5.5.3 and NumPy 1.26.4, and says no
   provider-side model call is used. The words docker, namespace, seccomp, egress and credential do not occur in the
   text.
5. **Validity, worded precisely.** v3 has a measurement-validity section (7.1, p. 9), but it covers parser validity and
   positive controls, and its parser diagnostic is on a development set, not held out (Table 28). It does not validate
   its propagation metric against ground truth from outside the log. It says the graph cannot recover unlogged or
   semantic influence (section 3.3, p. 3), that its fixed-denominator variant is not an estimate of ground-truth
   reachability (section 4.4, p. 5), and it lists comparison with semantic and causal trace analyses (NeuroTaint,
   AgentWatcher) as future work (sections 8.2 and 8.4, p. 13). The closest agreement check is the AgentDojo adapter
   matching native predicates in 63 of 63 attack-free runs (Appendix C). Say "not found in v3", never "absent".

### Additions
- **All seven conditions are policies.** Table 24 (p. 21): no defense, a prompt instruction, a confirmation-mediated
  guard, tool-boundary checking, taint-only v1, intent-ledger v2 and a rollback variant. None is container hardening,
  network isolation or a leave-one-out ablation of layers.
- **No cost in time or compute.** The words latency, overhead and wall-clock do not occur. Utility cost is measured
  only as proposal-commit score, false-positive block and confirm rates, and clean completion (Table 8, p. 11).
- **Over-blocking is large and measured.** In the active stage v1 blocked 62.05% of authorized high-risk proposals
  against 6.67% for v2, and the structured guard completed 0 of 600 tasks (Table 8; section 7.3).
- **Model and interface change the endpoint result.** With Mistral behind the common JSON interface, no defense gave
  205 of 576 committed violations, tool-boundary 0, and v1 and v2 142 each, so v2 did not beat v1 there; about 22% of
  actions failed to parse (section 7.6, Table 20, Appendix E).
- **A configuration slip decided a result.** One capability label mismatch (`create_doc`: public share in the ledger,
  state change in the registry) made v2 differ from tool-boundary in 40 pairs and 480 blocks (section 7.4, p. 10).
- **Their summaries are not independent.** The 12-field summary includes commit-related fields, so its divergence is not
  treated as corroboration of the proposal-commit score (section 7.3, p. 10).
- **Logged spread depends on the denominator.** The ordering of two policies reversed under the fixed-denominator
  variant (section 7.5, Tables 10 and 11).

### What this changes for us (feeds D-025)
Prior art we credit and do not claim: separate stage-wise reporting instead of one score; the motivation that equal
endpoints can hide different containment; a diagnostic called blast radius; the positive-control rule; scenario-cluster
bootstrap; the exact zero-event bound; shared-schema comparison of equal-endpoint traces; measuring over-blocking.
Still open, against v3 only: OS-level reach of real runs; container-layer ablation; a validity study of the
measurement; measured latency and resource cost. Design lessons: report raw per-dimension counts and give a
denominator sensitivity for any normalized figure; keep the validation oracle independent of the log summary it
checks; verify the condition-to-code mapping before any run (BL-07).

### Sign-off checklist (SMSIS, before this note is cited)
- [ ] Table 24 (p. 21): none of the seven conditions is container hardening or network isolation.
- [ ] Section 3.4 (p. 3) and Appendix J (p. 19): no isolation mechanism, only a local model backend and simulated services.
- [ ] Section 4.4 (p. 5) is the only place the paper says N/A; Table 31 (p. 22) says inapplicable cells are omitted.
- [ ] Sections 8.2 and 8.4 (p. 13): comparison with semantic or causal trace analysis is future work.
- [ ] No latency or overhead figure anywhere (search the PDF for "latency", "overhead", "time").
- [ ] D-025 matches this section. Then: D-025 to `accepted`, D-009 to `superseded by D-025`, and `containmentbench` to
  `read` in `RELATED_WORK.md`.
