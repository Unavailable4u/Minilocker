# Literature notes

One note per source, written while reading, with the facts we may use, the caveats, and how each source affects the
plan. This directory is the working layer under [../RELATED_WORK.md](../RELATED_WORK.md).

**Rule:** a note whose status is `summarized` was written from the text of the source, but nothing is citable until an
author has read the source, checked the reference details and set the status to `read` in `RELATED_WORK.md`.

| Key | Source | Note | Based on |
| --- | --- | --- | --- |
| `containmentbench` | Lan et al., arXiv:2607.23999v3 | [containmentbench.md](containmentbench.md) | full text (HTML) |
| `agentdojo` | Debenedetti et al., NeurIPS 2024 D&B | [agentdojo.md](agentdojo.md) | full PDF |
| `injecagent` | Zhan et al., arXiv:2403.02691 | [injecagent.md](injecagent.md) | abstract and introduction |
| `toolemu` | Ruan et al., ICLR 2024 | [toolemu.md](toolemu.md) | abstract and introduction |
| `designpatterns` | Beurer-Kellner et al., arXiv:2506.08837 | [design-patterns.md](design-patterns.md) | full PDF |
| `camel2025` | Debenedetti et al., arXiv:2503.18813 | [camel.md](camel.md) | **not obtained** (wrong file uploaded) |
| `thinkingbox` | Li et al., arXiv:2608.19741 | [thinkingbox.md](thinkingbox.md) | abstract, sections 1 to 4 |
| `firecracker`, `gvisor19` and runtime docs | NSDI 2020; HotCloud 2019; gVisor and Kata repositories | [isolation-runtimes.md](isolation-runtimes.md) | full PDFs and repository docs |
| `agentzip` | Li et al., arXiv:2609.11294 | [agentzip.md](agentzip.md) | full PDF |
| `sidekernel` | Prasakis, arXiv:2610.02456 | [sidekernel.md](sidekernel.md) | full PDF |
| `ast` | Agent Sandbox Taxonomy v1.0 | [agent-sandbox-taxonomy.md](agent-sandbox-taxonomy.md) | README (grey literature) |
| `sysproblem` | Christodorescu et al., arXiv:2605.18991 | [systems-security-position.md](systems-security-position.md) | search results only |

## Still to obtain or find
1. **arXiv:2503.18813** (the real CaMeL paper). The uploaded `CaMeL.pdf` is a different paper.
2. The ContainmentBench PDF (only the HTML was read) and any released code.
3. Works that ContainmentBench lists as related, by name only, to be found and read before use: Task Shield,
   IntentGuard, RETA, ClawGuard, Progent, Fides, AuthGraph, AttriGuard, AgentWatcher, NeuroTaint, AgentDyn, AgentLAB,
   AutoDojo, PIArena, PISmith, LLMail-Inject, BIPIA.
4. From SideKernel's reference list, to verify: ceLLMate (arXiv:2512.12594) on browser agents, and the OpenAI and
   Hugging Face security-incident report it cites.
5. A search result that looks relevant to audit-log integrity, not yet read: arXiv:2611.40996 ("Can the Audit Trail Be
   Trusted?").
6. Related background not covered yet: tamper-evident logging, honeytokens, attack-surface metrics.
