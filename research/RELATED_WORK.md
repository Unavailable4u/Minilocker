# Related work tracker

**Nothing on this page is a citation yet.** The names below were recalled from memory by an AI assistant when this
file was created and may be wrong or incomplete. The field moved quickly through 2025 and 2026, so a proper search
will find more than is listed here. A work becomes citable only when an author has read it and filled in its row.

## How to use this file

1. For each category, search (Google Scholar, arXiv, DBLP, the proceedings of the venues you target) and add every
   relevant work, not just the ones you like.
2. Read it. Fill in the row. Set Status to `read`.
3. Only `read` rows go into the paper's bibliography. Keep the BibTeX key here.
4. Write down for each work: what it does, what it does *not* do, and how MiniLocker differs. If you cannot say how
   MiniLocker differs, you do not yet understand the overlap.

Status values: `to find`, `unread`, `read`, `not relevant`.

## Categories and starting points

| Category | Question it answers for us | Starting points to verify (names only) |
| --- | --- | --- |
| Agent security benchmarks | What attack suites and benchmarks exist; what do they measure? | AgentDojo, InjecAgent, ToolEmu |
| Prompt-injection defenses for agents | What defenses exist beyond content fencing and scanning? | CaMeL; work on design patterns for securing LLM agents; search for 2025 to 2026 follow-ups |
| Sandboxing and isolation for AI agents | How do existing agent sandboxes isolate code and browsers? | gVisor, Firecracker, Kata Containers; documentation of commercial agent sandboxes |
| Container isolation security | What are the known limits of container isolation? | container escape literature; the Docker and runc CVE history |
| Audit logging and tamper evidence | How do hash-chained and anchored logs work and fail? | Crosby and Wallach on tamper-evident logging; Certificate Transparency-style logs |
| Deception and honeytokens | Prior work on decoy credentials | Spitzner on honeypots and honeytokens; canary token literature |
| Security metrics | Prior notions of attack surface or blast radius as a measurable quantity | Manadhata and Wing on attack surface metrics; "blast radius" usage in cloud security |
| Evaluation methodology | How to evaluate security systems with LLM nondeterminism | statistics for LLM evaluation; artifact evaluation guidelines of the target venues |

## Works read

Copy this row for each work. Keep the table sorted by key.

| Key | Reference (authors, title, venue, year) | Status | What it does | What it does not do | How MiniLocker differs | Link |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Gaps (fill in after the review)

- What do existing systems measure that we do not?
- What do we measure that nobody else does?
- What claims in `PLAN.md` section 4 survive the review?
