# ContainmentBench (closest related work found so far)

- **Reference:** Lan, Li, Wu, Lai, Yang, Shen. *ContainmentBench: Trace-Based Evaluation of Post-Exposure Containment in
  Tool-Using LLM Agents.* arXiv:2607.23999v3 (9 Aug 2026), cs.CR. Preprint; license shown on arXiv: CC BY-NC-ND 4.0.
- **Status:** summarized from the HTML full text fetched from arXiv (not from an uploaded PDF). An author must read it
  and get the PDF. **Read this one first.**
- **Key:** `containmentbench`

## What it is
A sandboxed benchmark for *post-exposure containment*: what happens between an agent reading untrusted content and a
side effect committing. 504 scenarios, seven policy conditions (no defense, prompt-only, structured guard,
tool-boundary, taint-only firewall, intent-ledger firewall, rollback variant), five seeds, 17,640 rollout records with
Qwen2.5-7B-Instruct, plus a Mistral-7B interface study and a custom AgentDojo-native workflow study (sections 4 to 7,
appendices C and E). All side effects go to synthetic benchmark-local services; no real email, browser, cloud, network
service or destructive filesystem action is performed (section 3.4).

## Why it matters to us
It overlaps with ideas we had planned to claim:

- It has a metric field literally named `blast_radius_norm`: logged taint spread normalized by the realized
  reachable region of a trace graph (section 4.4). It says this is a diagnostic, not a monotone security score.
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

## Methods worth adopting (section 6.2 and 6.4)
- **Positive control rule:** an endpoint is interpreted only on strata where the no-defense condition shows at least
  one event; otherwise report it as non-discriminative, not as evidence the defense works.
- **Scenario-cluster bootstrap** (5,000 replicates, fixed seed) for paired differences; rollouts are clustered by
  scenario and must not be treated as independent.
- **Exact upper bound for zero events:** with 0 events in n independent clusters, report the one-sided 95% bound
  1 - 0.05^(1/n) (for example 1.55% for 192 clusters).
- A shared-schema trace summary to compare executions whose endpoints agree.

## Caveats
It is a single preprint, small models, synthetic workflows, and its own limitations section says the benchmark does not
establish production deployment security. Code was described as available only as an anonymized supplementary package.
