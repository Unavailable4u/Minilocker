# ContainmentBench (closest related work found so far)

- **Reference:** Lan, Li, Wu, Lai, Yang, Shen (University of Chinese Academy of Sciences and others). *ContainmentBench:
  Trace-Based Evaluation of Post-Exposure Containment in Tool-Using LLM Agents.* arXiv:2607.23999v3 (9 Aug 2026),
  cs.CR. Preprint. Key: `containmentbench`.
- **Status:** summarized from the **v3 PDF** (`2607_23999v3.pdf`, 25 pages). Read in full: abstract, sections 1 to 4,
  the statistics and measurement-control parts of section 6, results 7.1 and 7.3 to 7.5, and limitations 8.4. Skimmed or
  not read: the policy-mechanism details of section 5 and appendices B to K. An author must read it in full.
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
