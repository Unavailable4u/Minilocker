# AgentBound

- **Reference:** Bühler, Biagiola, Di Grazia, Salvaneschi (University of St. Gallen). *AgentBound: Securing Execution
  Boundaries of AI Agents.* Proc. ACM Softw. Eng. 3, FSE, Article FSE096 (FSE 2026, Montreal), July 2026.
  doi:10.1145/3808103; arXiv:2510.21236v3 (24 Apr 2026). CC BY 4.0. Artifact DOI listed in the paper:
  10.5281/zenodo.19571298. Peer reviewed. Key: `agentbound`.
- **Status:** summarized from the full PDF (`2510_21236v3.pdf`, 25 pages). Read: abstract, introduction, section 3.2 on
  enforcement, section 4.2 on security, 4.3 on overhead, section 5 on limitations. Not read in detail: the policy
  generation pipeline and its accuracy analysis. An author must read it.

## What it is
An access-control framework for **MCP servers** (tool servers for agents). Two parts: *AgentManifest*, a declarative
capability policy inspired by the Android permission model, with an LLM-based generator that drafts manifests from
source code (abstract: 80.9% accuracy on a dataset of the 296 most popular MCP servers; later sections report higher
figures on manual subsets, so check which measure you quote); and *AgentBox*, an enforcement engine that runs each
server in its own Docker container, default-deny, with read-only or scoped mounts for files, `iptables` rules for a
network allowlist installed by a dedicated entrypoint, and an environment-variable allowlist, after user consent
(section 3.2).

## Facts we can use
- **Evaluation (4.2):** a custom malicious server tested in three modes (native, network blocked, fully sandboxed,
  A.1 to A.3, a small ablation), four servers from a public dataset (B.1 to B.4) and ten from a public challenge set
  (C.1 to C.10). It stopped all nine attacks that target system resources and cross the declared boundary.
- **What it cannot stop:** attacks that stay within the declared policy (a poisoned tool that changes the parameters
  of a permitted call; a SQL injection in a server that legitimately talks to its database) and prompt injections aimed
  at the model (section 4.2, section 5). The authors say so plainly.
- **Cost (4.3):** about 0.6 ms average overhead per call after startup; container startup adds roughly 150 to 300 ms
  on macOS and up to about 400 ms on Debian.
- **Trusted computing base (section 5):** Docker, the kernel features that implement isolation (namespaces, cgroups,
  `iptables`) and the language runtimes; a Docker vulnerability would bypass it, and they suggest AppArmor or SELinux as
  additional hardening.

## Use in our plan
- It is a peer-reviewed architectural neighbor: default-deny Docker container, scoped mounts, network allowlist,
  environment allowlist, consent. Our container-plus-proxy design is therefore *not* novel in itself; say so.
- Its failure classes give us a category our evaluation must include: **within-boundary attacks** (harm achieved using
  only permitted capabilities). Report them as not containable by design, separately from escapes, so containment is
  not oversold (decision D-018).
- Its network rules are installed inside the container's network namespace by an entrypoint; check whether
  MiniLocker's boundary (internal network plus proxy) is stronger, as planned change PC-13 asks.
- Its overhead figures (startup of 150 to 400 ms, sub-millisecond per call) are a reference point for RQ3.
