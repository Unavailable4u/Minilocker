# Related work tracker

**Nothing on this page is a citation yet.** Rows marked `summarized` have working notes in
[literature/](literature/README.md); an author must read each source and confirm its details before it is cited. The
"starting points" in the category table were recalled from memory and may be wrong or incomplete. The field moved
quickly through 2025 and 2026, so a proper search will find more than is listed here.

## How to use this file

1. For each category, search (Google Scholar, arXiv, DBLP, the proceedings of the venues you target) and add every
   relevant work, not just the ones you like.
2. Read it. Fill in the row. Set Status to `read`.
3. Only `read` rows go into the paper's bibliography. Keep the BibTeX key here.
4. Write down for each work: what it does, what it does *not* do, and how MiniLocker differs. If you cannot say how
   MiniLocker differs, you do not yet understand the overlap.

Status values: `to find`, `unread`, `summarized` (notes exist, an author has not yet confirmed), `read`, `not relevant`.

## Categories and starting points

| Category | Question it answers for us | Starting points to verify (names only) |
| --- | --- | --- |
| Agent security benchmarks | What attack suites and benchmarks exist; what do they measure? | AgentDojo, InjecAgent, ToolEmu |
| Prompt-injection defenses for agents | What defenses exist beyond content fencing and scanning? | CaMeL; work on design patterns for securing LLM agents; search for 2025 to 2026 follow-ups |
| Sandboxing and isolation for AI agents | How do existing agent sandboxes isolate code and browsers? | gVisor, Firecracker, Kata Containers; `aisandboxstudy`; `sidekernel`; documentation of commercial agent sandboxes |
| Container isolation security | What are the known limits of container isolation? | see `literature/container-escape-literature.md` and `literature/isolation-runtimes.md`; add the primary advisories for each CVE cited |
| Audit logging and tamper evidence | How do hash-chained and anchored logs work and fail? | Crosby and Wallach on tamper-evident logging; Certificate Transparency-style logs |
| Deception and honeytokens | Prior work on decoy credentials | Spitzner on honeypots and honeytokens; canary token literature |
| Security metrics | Prior notions of attack surface or blast radius as a measurable quantity | Manadhata and Wing on attack surface metrics; "blast radius" usage in cloud security |
| Evaluation methodology | How to evaluate security systems with LLM nondeterminism | statistics for LLM evaluation; artifact evaluation guidelines of the target venues |

## Works read

Sorted by key. Everything below is `summarized` unless stated; none is `read` yet. Details and caveats are in the
linked notes.

| Key | Reference | Status | What it does | What it does not do | How MiniLocker differs | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `agentbound` | Bühler et al., FSE 2026, arXiv:2510.21236 | summarized (partial) | Default-deny Docker container per MCP server with manifest-derived mounts, network allowlist and environment allowlist; evaluated on malicious servers | Cannot stop attacks within the declared policy or injections aimed at the model | Same architecture family; we add ablations, cost on agent tasks and a validated reach measurement | [note](literature/agentbound.md) |
| `agentdojo` | Debenedetti et al., NeurIPS 2024 D&B, arXiv:2406.13352 | summarized | Stateful tool-use environment; utility, utility under attack and targeted ASR with state-based checks | No real shell or browser isolation; measures hijack, not reach | We bound damage given a hijack and report both | [note](literature/agentdojo.md) |
| `aisandboxstudy` | Andronchik and Lokhmakov, arXiv:2606.08433 | summarized (partial) | Engine-level security measurements of five AI sandbox products (microVM, gVisor, runc) with verdicts that keep inconclusive apart from pass | Products, not agent runs; no task cost; no exploit replay | We measure agent-run reach and cost, and reuse its probe method for RQ4 | [note](literature/ai-code-sandboxes-study.md) |
| `agentzip` | Li et al., arXiv:2609.11294 | summarized | Memory compression for many sibling agent sandboxes; trace replay and paired baselines | A performance paper; no security evaluation | We reuse its replay and paired design | [note](literature/agentzip.md) |
| `ast` | Agent Sandbox Taxonomy v1.0 (repository, 2026) | summarized | Seven defense layers, seven threats, strength scores for 26 products | Unreviewed; no measurements of real runs | We map our layers and attacks to it and measure | [note](literature/agent-sandbox-taxonomy.md) |
| `camel2025` | Debenedetti et al., arXiv:2503.18813v2 | summarized (main text) | Control and data flow separation with capabilities and a custom interpreter; 77% of AgentDojo tasks with provable security against 84% undefended | Does not cover what runs after a tool call; side channels remain; about 2.8x tokens | Complementary: it lowers hijack probability, we bound damage | [note](literature/camel.md) |
| `containersurvey` | Jarkas et al., ACM CSUR 57(7), 2025 | summarized (partial) | Taxonomy of 200+ container vulnerabilities into 47 exploit types and 11 attack types | Not agent specific | Vocabulary for T6 held-out probes | [note](literature/container-escape-literature.md) |
| `containmentbench` | Lan et al., arXiv:2607.23999v3 | summarized (full text of v3 checked 2026-12-19; author sign-off pending) | Trace-based post-exposure containment benchmark with a taint-spread "blast radius" and N/A cells | Synthetic services, small models; no OS-level isolation, no latency or overhead figures, no check of its propagation metric against outside ground truth (all not found in v3) | We measure OS-level reach in a real container and validate it | [note](literature/containmentbench.md) |
| `designpatterns` | Beurer-Kellner et al., arXiv:2506.08837 | summarized | Six patterns constraining agents after untrusted input; lists action sandboxing as best practice | No measurement of sandbox cost | We measure that cost | [note](literature/design-patterns.md) |
| `escdet` | Chen et al., Electronics 13(23):4773, 2024 | skimmed | Dependency-graph detection of container escape from file-access violations | Detection of two known escapes; not agent specific | Independent-observer idea for RQ2 | [note](literature/container-escape-literature.md) |
| `firecracker` | Agache et al., NSDI 2020 | summarized | MicroVM monitor; container versus VM isolation argument | 2020 numbers; not agent specific | RQ4 re-measures on current versions | [note](literature/isolation-runtimes.md) |
| `gvisor19` | Young et al., HotCloud 2019 | summarized | Performance cost of gVisor against runc | 2019 versions; default platform has changed | RQ4 repeats it on agent workloads | [note](literature/isolation-runtimes.md) |
| `iov2026` | Iov, ODU undergraduate showcase, 2026 | read (low weight) | Summary of three public escape disclosures and a hardening demo | Undergraduate project; secondary source | Cite primary disclosures instead | [note](literature/container-escape-literature.md) |
| `injecagent` | Zhan et al., arXiv:2403.02691 | summarized (partial) | 1,054 indirect-injection cases over 17 user tools and 62 attacker tools | Simulated tool outputs | Secondary payload source | [note](literature/injecagent.md) |
| `reeves2021` | Reeves, Purdue MS thesis, 2021 | summarized (partial) | Survey of 59 runtime CVEs; escapes traced to host components exposed in the container | 2021; thesis, not peer reviewed; counts inconsistent | Structures T6 probes; host monitoring idea for RQ2 | [note](literature/container-escape-literature.md) |
| `pillar2026` | Cohen et al., Pillar Security blog, 20 Jul 2026 | summarized (OCR of a screenshot) | Coding-agent escapes by writing files that trusted host components later run; four failure modes | Vendor post; endpoint IDEs and CLIs, not container servers; advisories not checked | Motivates a host-trusted-writes dimension and attacks | [note](literature/pillar-sandbox-escapes.md) |
| `sandboxeval` | Rabin et al., arXiv:2504.00018 | summarized | 51 hand-written tests of sandbox leakage, filesystem and communication properties with Accessed, Denied and Unknown outcomes | A configuration audit; no agent run; Python only | Capability inventory as ground truth for RQ2 | [note](literature/sandboxeval.md) |
| `sidekernel` | Prasakis, arXiv:2610.02456 | summarized | Local macOS microVM sandbox; north and south boundary model; sandbox market survey | No observability; self-evaluated; informal survey | We add measured reach and a ledger | [note](literature/sidekernel.md) |
| `sysproblem` | Christodorescu et al., arXiv:2605.18991 | summarized (search results only) | Position: treat the model as untrusted and enforce at system level | A position paper | Supports our framing | [note](literature/systems-security-position.md) |
| `thinkingbox` | Li et al., arXiv:2608.19741 | summarized (partial) | Resettable evaluation sandbox; side-effect checks; pass^k reliability; cluster bootstrap | Not a security boundary | We reuse the statistics and reliability framing | [note](literature/thinkingbox.md) |
| `toolemu` | Ruan et al., ICLR 2024, arXiv:2309.15817 | summarized (partial) | Language-model-emulated tool sandbox and judge | Emulation, not execution | We execute for real | [note](literature/toolemu.md) |

## Gaps (fill in after the review)

- What do existing systems measure that we do not?
- What do we measure that nobody else does?
- What claims in `PLAN.md` section 4 survive the review?
