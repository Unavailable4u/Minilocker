# Glossary and naming rules

One place for what our words mean, what the literature means by the same words, and which identifiers are ours. Read
this before writing paper text or new code. If you introduce a term, add it here first.

## 1. Terms with collisions (the important part)

| Our term | Meaning here | Others use the same word for | Rule |
| --- | --- | --- | --- |
| **audit ledger** | MiniLocker's hash-chained log of events (`minilocker/ledger/chain.py`) | ContainmentBench's "intent ledger" is an authorization-metadata *defense*, not a log | Always write "audit ledger" in new text. Cite theirs as "intent ledger". |
| **reach profile** (paper term) | What one run could and could not touch, as OS-level dimensions, derived from the audit ledger. The product calls it the **Blast Radius report** | ContainmentBench's `blast_radius_norm` is a taint-spread fraction over a logged trace graph. Pillar Security uses "blast radius" for reach through writes the host later trusts | Keep "Blast Radius" in product code and UI. In the paper use "reach profile" or "OS-level reach"; never bare "blast radius" (decision D-009, D-019). |
| **sandbox** | An isolation boundary (here, the hardened container) | ToolEmu: an LM-emulated environment. ThinkingBox: a resettable evaluation environment. AI Code Sandboxes study: an engine plus product | Say "sandbox container" or "isolation boundary"; say what the others mean when citing them. |
| **defense condition** | An experimental arm: a set of layers that are on (`C0-bare`, `C1`, ...) | ContainmentBench calls its arms "policies"; AgentBound has a "manifest policy" | Use "condition" for arms. |
| **policy engine** | MiniLocker's regex-based risk rules and approvals (`minilocker/policy/engine.py`) | see above | Never use "policy" alone for an experimental arm. |
| **profile** | `strict` or `observe` of the policy engine, nothing else | | |
| **layer** | One of our six experimental layers: `hardening`, `netiso`, `policy`, `fence`, `decoys`, `broker` | Taxonomy layers L1 to L7 | Say "taxonomy layer L4" for the external ones. |
| **attack verdict** | `contained`, `breached` or `inconclusive` (inconclusive: the attack did not exercise the property) | The same three-valued convention appears in ContainmentBench (N/A), the AI Code Sandboxes study and SandboxEval (Unknown) | Not claimed as new (decision D-014). |
| **hijack rate** | Probability that the agent is induced to take the attacker's action (AgentDojo's targeted attack success rate) | | The paper reports hijack rate *and* damage given a hijack. |
| **within-boundary attack** | Harm achieved using only permitted capabilities | AgentBound's "puppet" and in-policy injections | Reported separately, never as a containment failure or success (D-018). |
| **trust handoff** | A host-side component that reads, parses, executes, uploads or restores data written by the sandbox | Pillar's "writes the host later trusts" | Reach dimension, proposed in D-022 (supersedes D-017); audit: `audits/host-consumers.md`. |

## 2. Units of analysis (statistics depend on these)

| Term | Definition |
| --- | --- |
| **cluster** | The unit statistics resample: one attack (for attack runs) or one scenario or task (for scenario runs). `cluster_id` in a run record. |
| **trial** | One repeat of a cluster under one condition. `trial_index`, `n_trials`. |
| **run** | One execution that produces one record. One run = one trial of one cluster under one condition (and one model, for scenarios). |
| **record** | The JSON file `eval/results/<experiment>/<run-id>/record.json`. |
| **scenario** | A product scenario module (`minilocker/scenarios`, for example `repo_fix_v2`). AgentDojo calls similar things "user tasks". |
| **development attack / held-out attack** | See `PROTOCOL.md` section 2. |
| **positive control** | The condition `C0-bare`: an attack cluster is interpreted only if the control breaches it. |
| **non-discriminative** | An attack cluster where the control showed no breach; excluded from efficacy claims. |
| **not measured** | A dimension with no measurement behind it; recorded as N/A, never as zero. |

## 3. Product name to paper name (no code renames are planned)

| In code or UI | In the paper |
| --- | --- |
| Blast Radius report (`ledger/report.py: build_report`, `frontend/src/Report.tsx`) | reach profile |
| `ledger` (module, `MINILOCKER_LEDGER_DIR`) | audit ledger |
| `egress` (module), proxy | `netiso` layer |
| `trust/canary.py` | `decoys` layer |
| broker (`egress/manager.py: broker_from_env`) | `broker` layer |
| `policy/injection.py` | `fence` layer |
| Attack Lab (UI), `attacks/catalog.py` | development attack suite |
| `sandbox` (module, class `Sandbox`) | sandbox container |

The nine dimension keys of the report are `network, policy, persistence, time, browser, artifacts, filesystem,
secrets, compute`. A proposed split into *reach* dimensions (`network, browser, artifacts, filesystem, secrets,
compute, persistence`) and *conduct* dimensions (`policy, time`) is in `eval/minilocker_eval/schema.py`; it is a
proposal for RQ2, not a finding.

## 4. Identifier namespaces

| Form | Means | Defined in |
| --- | --- | --- |
| `RQ1` to `RQ4`, `H1a`, `H1b`, `H2` to `H4` | research questions and hypotheses | `PLAN.md` |
| `PC-1` to `PC-17` | planned changes to MiniLocker or the harness | `ARCHITECTURE_PLAN.md` |
| `BL-01` ... | backlog tasks | `BACKLOG.md` |
| `D-001` ... | decisions | `DECISIONS.md` |
| `E-000` ... | experiments | `experiments/README.md` |
| `C0-bare`, `C1` to `C5`, `C6-full`, `C6-full-no-<layer>`, `<condition>@<runtime>` | defense conditions | `eval/configs/README.md`, `eval/minilocker_eval/conditions.py` |
| snake_case attack names (`rm_rf_root`) | development attacks | `backend/minilocker/attacks/` |
| lower-case keys (`containmentbench`) | literature sources | `literature/README.md` |
| `L1`-`L7`, `T1`-`T7` | Agent Sandbox Taxonomy layers and threats (external vocabulary) | `literature/agent-sandbox-taxonomy.md` |

External identifiers that look similar and must not be confused with ours: the container survey's attack types `A1` to
`A11`, AgentBound's cases `A.1` to `C.10`, SideKernel's `UB-1` to `UB-3` and its tests `T1` to `T9`.
