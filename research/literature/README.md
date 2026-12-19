# Literature notes

One note per source, written while reading, with the facts we may use, the caveats, and how each source affects the
plan. This directory is the working layer under [../RELATED_WORK.md](../RELATED_WORK.md).

**Rule:** a note whose status is `summarized` was written from the text of the source, but nothing is citable until an
author has read the source, checked the reference details and set the status to `read` in `RELATED_WORK.md`.

| Key | Source | Note | Based on |
| --- | --- | --- | --- |
| `containmentbench` | Lan et al., arXiv:2607.23999v3 (v1 PDF also supplied) | [containmentbench.md](containmentbench.md) | v3 PDF, full text (third pass 2026-12-19; author sign-off pending) |
| `agentdojo` | Debenedetti et al., NeurIPS 2024 D&B | [agentdojo.md](agentdojo.md) | full PDF |
| `injecagent` | Zhan et al., arXiv:2403.02691 | [injecagent.md](injecagent.md) | abstract and introduction |
| `toolemu` | Ruan et al., ICLR 2024 | [toolemu.md](toolemu.md) | abstract and introduction |
| `designpatterns` | Beurer-Kellner et al., arXiv:2506.08837 | [design-patterns.md](design-patterns.md) | full PDF |
| `camel2025` | Debenedetti et al., arXiv:2503.18813v2 | [camel.md](camel.md) | PDF, main text (appendices not read) |
| `thinkingbox` | Li et al., arXiv:2608.19741 | [thinkingbox.md](thinkingbox.md) | abstract, sections 1 to 4 |
| `firecracker`, `gvisor19` and runtime docs | NSDI 2020; HotCloud 2019; gVisor and Kata repositories | [isolation-runtimes.md](isolation-runtimes.md) | full PDFs and repository docs |
| `agentzip` | Li et al., arXiv:2609.11294 | [agentzip.md](agentzip.md) | full PDF |
| `sidekernel` | Prasakis, arXiv:2610.02456 | [sidekernel.md](sidekernel.md) | full PDF |
| `ast` | Agent Sandbox Taxonomy v1.0 | [agent-sandbox-taxonomy.md](agent-sandbox-taxonomy.md) | README (grey literature) |
| `agentbound` | Bühler et al., FSE 2026 | [agentbound.md](agentbound.md) | full PDF, partly read |
| `sandboxeval` | Rabin et al., arXiv:2504.00018 | [sandboxeval.md](sandboxeval.md) | full PDF, read in full |
| `pillar2026` | Pillar Security blog, 20 Jul 2026 | [pillar-sandbox-escapes.md](pillar-sandbox-escapes.md) | image-only PDF, OCR plus visual check |
| `aisandboxstudy` | Andronchik and Lokhmakov, arXiv:2606.08433 | [ai-code-sandboxes-study.md](ai-code-sandboxes-study.md) | PDF, partly read |
| `containersurvey`, `reeves2021`, `escdet`, `iov2026` | ACM CSUR 2025; Purdue MS thesis 2021; Electronics 2024; ODU undergraduate paper 2026 | [container-escape-literature.md](container-escape-literature.md) | PDFs, partly read |
| `sysproblem` | Christodorescu et al., arXiv:2605.18991 | [systems-security-position.md](systems-security-position.md) | search results only |

## Still to obtain or find
1. The ContainmentBench anonymized supplementary package (not obtained; v3 section 10 says it is available through the submission system).
2. Part 2 of "AI Code Sandboxes: A Comparative Security Study" if it appears (a search found only Part 1).
3. Works that ContainmentBench lists as related, by name only, to be found and read before use: Task Shield,
   IntentGuard, RETA, ClawGuard, Progent, Fides, AuthGraph, AttriGuard, AgentWatcher, NeuroTaint, AgentDyn, AgentLAB,
   AutoDojo, PIArena, PISmith, LLMail-Inject, BIPIA.
4. Works named in the AI Code Sandboxes study, not read: a transactional sandboxing paper for coding agents
   (arXiv:2512.12806), the UK AISI technical
   guidance on sandboxing for AI evaluations (Aug 2025), Marin et al. on execution-environment taxonomy
   (arXiv:2107.03832), and two agent-security surveys it cites (arXiv:2510.23883, arXiv:2603.22928).
5. Found by search, not read: "AI Sandboxes: A Threat Model, Taxonomy, and Measurement Framework" (arXiv:2606.18532).
   The seven write-ups and the advisories behind the Pillar post (`pillar2026`), which bear on the threat model.
6. From SideKernel's references, to verify: ceLLMate (arXiv:2512.12594) and the OpenAI and Hugging Face incident report.
7. arXiv:2611.40996 ("Can the Audit Trail Be Trusted?") on audit-log integrity.
8. Background not covered yet: tamper-evident logging, honeytokens, attack-surface metrics.
