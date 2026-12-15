# SideKernel

- **Reference:** Prasakis. *SideKernel: A Usable microVM Sandbox for AI Coding Agents on macOS.* arXiv:2610.02456v1
  (1 Oct 2026), cs.CR. Single author, Georgia Institute of Technology practicum project. Key: `sidekernel`.
- **Status:** summarized from the full PDF. Treat as an unreviewed preprint.

## What it is
A local, microVM-based macOS sandbox for terminal coding agents, a comparison of it with five similar sandboxes on 23
binary capability tests (file sharing, networking, environment provisioning), a market survey of about twenty sandboxes
(Table I), and an informal survey.

## Facts we can use
- **Threat-model vocabulary:** a *north boundary* (agent to the internet and other hosts; exfiltration and outbound
  attack) and a *south boundary* (sandbox to the host; protects the host). The agent itself is the adversary whatever
  the cause (section II-B). We can use these words in our threat model.
- **Classification of isolation primitives** into OS isolation (shared kernel), language-specific isolation and
  virtualization (separate kernel) (section I-B), citing Firecracker.
- **Adoption signal:** in an informal survey of 80 people (68 who use coding agents), 38.2% of those 68 currently use an
  isolation environment and 51.5% never have (section V). The author warns the sample is small, recruited from his
  network, security-aware, and not statistically generalizable, so adoption is probably lower in practice (section IX).
  Use only as motivation and say so.
- **A gap our work addresses:** SideKernel itself has no logging or observability (Table II lists agent-event logging
  and external-endpoint logging as not implemented) and says Docker Sandboxes offers DNS observability (section VII).
- It puts the model credential in a proxy on the host so no credentials exist inside the sandbox (section VI), the same
  idea as MiniLocker's broker.

## Cautions
- The author is both developer and evaluator of the comparison and says so (section IX): a warning for our own
  evaluation, and a reason for the held-out and independent-author rules in `PROTOCOL.md`.
- Binary "built-in mechanism exists" scoring measures capability, not security or usability.
- Its reference list cites several 2026 sources not yet checked (for example an OpenAI and Hugging Face incident report,
  ceLLMate on browser agents, arXiv:2512.12594). Verify any of them yourself before using it.
