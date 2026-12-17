# AI Code Sandboxes: A Comparative Security Study (Part 1 of 2)

- **Reference:** Andronchik, Lokhmakov. *AI Code Sandboxes: A Comparative Security Study. Part 1 of 2: Engine-Level
  Properties (Attack Surface, Leakage, Stackability, CVE History, Patch Cadence, Fuzzing).* arXiv:2606.08433v1
  (7 Jun 2026), cs.CR. Companion repository (Apache-2.0): github.com/orbitalab/RnD-ai-sandboxes-sec-study-part-1.
  License CC BY 4.0. Key: `aisandboxstudy`.
- **Status:** summarized from `A_Comparative_Security_Study__Part_1_of_2...pdf` (61 pages). I read the abstract,
  background, methodology, the product table, the attack-surface, leakage and stackability axes, the cross-axis section
  3.1, the threat-model qualification matrix (section 4) and the limitations. The CVE-history, patch-cadence and fuzzing
  axes and the per-product portraits were not read in detail. A search found no Part 2 yet. An author must read it. Unreviewed preprint.

## What it is
An engine-level measurement of how five AI-sandbox products isolate guest code from the host kernel, grouped by
engine class: microVM (arrakis on Cloud Hypervisor, e2b on Firecracker, microsandbox on libkrun), userspace kernel
(gVisor `runsc`) and OCI container (daytona on runc). Six axes: host attack surface, information leakage, stackability
of defense-in-depth layers, public CVE history, patch cadence, upstream fuzzing posture.

## Facts we can use (verify against the paper before quoting)
- **Threat model:** AISI T0.H2.N2, a single-tenant operator running untrusted code on its own infrastructure. Out of
  scope: multi-tenant isolation, microarchitectural side channels, orchestrator attacks, live exploitation of unpublished
  bugs. This is close to MiniLocker's setting.
- **Verdict semantics:** pass, fail, partial, inconclusive, skipped, with the hard rule that *inconclusive is neither
  pass nor fail*, a section titled "unmeasured is not safe", and **no composite score** (methodology and section 3.5).
  Our three-valued verdict and "not measured" convention therefore have prior art here too.
- **Probe-based host attack surface (2.1):** distinct host syscalls observed with `strace` on a fixed workload (light
  tier): arrakis 5, e2b 13, microsandbox 22, gVisor 33, runc-based product 57 (heavy tier: 8, 13, 25, 41, 62), and
  reachability of 14 host-kernel primitives (runc: all but three; gVisor: 5 of 14).
- **Cross-axis finding (3.1):** a small attack surface is necessary but not sufficient for few escape CVEs. Firecracker
  has the tightest seccomp ceiling in their set (55 allowed syscalls) yet both in-window CVEs they list for it are
  escape-class; the bug was in a path the filter still allows.
- **Patch cadence:** "product pin policy" is the dominant operator-facing variable; downstream lag spans 0 days to
  471+ days, and one product's default orchestrator pin of Firecracker was 399 days behind (their data, as of their
  snapshot).
- **Information leakage (2.2):** 28 probes per product (140 sub-checks) of what guest code can learn about the host
  (for example `/proc/cpuinfo`, `/sys/block`, network interfaces). Leaks found: container-based product 10, gVisor 2, one
  microVM 1, two microVMs 0. Cells that cannot distinguish host from guest are marked inconclusive, not pass.
- **Stackability (2.3):** tests whether seven hardening layers can be added to each engine: seccomp, AppArmor, SELinux,
  user namespaces, capability drop, `no_new_privs` and `pids.max`. This is a ready-made list for decomposing MiniLocker's
  `hardening` layer for ablation (planned change PC-1).
- **Method choices:** one pinned bare-metal host and kernel, version-pinned SDKs, product defaults, and a deliberate
  decision *not* to replay CVEs (a single PoC tests one bug, not a class).
- It disambiguates "sandbox" as engine-level isolation versus LM-emulated environments (ToolEmu), as we plan to do.

## Caveats
Observational cross-axis reads, no live exploits, time-bounded data, one threat model, and CVE identifiers and counts
that we have not independently checked. Two authors outside a university (fellows.tech, orbitalab.dev).

## Use in our plan
- **RQ4 method:** measure MiniLocker's hardened container with the same kind of probe (observed host syscalls and
  primitive reachability) under runc, `runsc` and Kata. See planned change A14.
- **Record versions.** If patch level dominates, every result must record runc, Docker, kernel and runtime versions
  (see `eval/results/README.md`).
- **Positioning:** it measures engine properties of *products*; MiniLocker measures what an *agent run* reached and
  what containment costs on agent tasks. Complementary.
- Related work it cites and that we have not read (names recalled from its text): SandboxEval (arXiv:2504.00018),
  AgentBound (arXiv:2510.21236), a transactional sandboxing paper for coding agents (arXiv:2512.12806), and the UK AISI
  guidance on sandboxing for AI evaluations.
