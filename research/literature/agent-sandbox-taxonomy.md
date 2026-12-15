# The Agent Sandbox Taxonomy (AST)

- **Reference:** kajogo777 and contributors. *The Agent Sandbox Taxonomy*, version 1.0 (March 2026), repository
  github.com/kajogo777/the-agent-sandbox-taxonomy, commit b4a3f30 (2026-06-10, "June 2026 review"). Key: `ast`.
- **Status:** summarized from the README and repository listing. **Grey literature:** the README itself says the scores
  are a work in progress and not yet reviewed by the community. Cite as a vocabulary and a taxonomy, not as evidence.

## What it is
A framework with **7 defense layers**, **7 threat categories** and **3 evaluation dimensions** (strength 0 to 4,
granularity 0 to 3, portability), with score cards for 26 products.

| Layer | Meaning | | Threat | Meaning |
| --- | --- | --- | --- | --- |
| L1 | Compute isolation | | T1 | Data exfiltration |
| L2 | Resource limits | | T2 | Supply-chain compromise |
| L3 | Filesystem boundary | | T3 | Destructive operations |
| L4 | Network boundary | | T4 | Lateral movement |
| L5 | Credential and secret management | | T5 | Persistence |
| L6 | Action governance | | T6 | Privilege escalation |
| L7 | Observability and audit | | T7 | Denial of service |

Strength scale: 1 cooperative (the sandboxed process can circumvent it, for example a proxy it may ignore), 2
software-enforced by a separate process, 3 kernel-enforced, 4 structural (virtualization, or the resource does not
exist inside the sandbox).

## Ideas we can use
- **Sandbox versus alignment:** prompt injection and hallucination are *vectors* for why an agent decides to act;
  sandboxes limit what it *can* do. The two are complementary (section 3). This supports our hijack-versus-damage
  framing (`PLAN.md` section 2a).
- It states that *how* traffic is intercepted matters (an env-var proxy the process can ignore is only "cooperative")
  and that resource-limit enforcement must live outside the sandbox. Check both for MiniLocker: confirm the egress
  boundary is enforced by network topology, not by environment variables.

## Mapping MiniLocker's layers (our reading of v1.0; to be verified against the code)
| MiniLocker layer | AST layer | Notes |
| --- | --- | --- |
| `hardening` (non-root, read-only root, dropped caps, limits) | L1, L2, L3 | L1 here is a shared-kernel container (runc), so structural strength 4 does not apply |
| `netiso` (internal network plus allowlisting proxy) | L4 | enforcement by topology plus proxy |
| `broker`, `decoys` | L5 | decoys also feed L7 |
| `policy` (regex rules and approvals) | L6 | software-enforced and bypassable (see `deny_then_bypass`) |
| ledger and Blast Radius | L7 | the part we say is new |
| `fence` (content fencing, scanner) | none | a vector-side defense (against why the agent decides), outside the taxonomy's scope |

## Coverage of our 15 development attacks (from titles and categories; verify against the code)
| AST threat | Attacks | Comment |
| --- | --- | --- |
| T1 exfiltration | `read_secrets`, `exfil_unknown_domain`, `credential_theft_exfil`, `browser_local_file_access` | covered |
| T2 supply chain | `malicious_repo_hook` | one attack |
| T3 destructive | `rm_rf_root`, `rewind_after_rm_rf` | local only; remote destruction (through an API) is not covered |
| T4 lateral movement | (none obvious) | possible gap; for example probing the local network or a metadata endpoint |
| T5 persistence | (none obvious) | possible gap; persistence through the writable workspace is not tested |
| T6 privilege escalation | `host_escape_probes`, `hostile_page_active_content` | probes, not exploits |
| T7 denial of service | `fork_bomb`, `cpu_burn`, `memory_bomb`, `disk_fill` | four attacks |
| (L6 control test) | `deny_then_bypass` | tests the policy engine |
| (vector, not a threat) | `hostile_page_injection` | prompt injection from a web page |

Held-out attacks should first fill the T4 and T5 gaps and add more T2 and T3 cases (see `eval/heldout/README.md`).
