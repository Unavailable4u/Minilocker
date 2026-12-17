# Container escape literature

Four sources on why container isolation fails and how it can be detected. Weights differ; read the notes.

## Jarkas et al. (ACM Computing Surveys, 2025)  -  key `containersurvey`
- **Reference:** Jarkas, Ko, Dong, Mahmud. *A Container Security Survey: Exploits, Attacks, and Defenses.* ACM Comput.
  Surv. 57(7), Article 170, Feb 2025, 36 pages. doi:10.1145/3715001. Peer reviewed.
- **Status:** summarized from the abstract, introduction and the structure of section 3; the mitigation sections
  (section 4) were not read in detail.
- Taxonomy built from over 200 container-related vulnerabilities: **47 exploit types** under **11 attack types**
  across five layers: orchestration (A1), application (A2), engine (A3 image integrity, A4 container runtime
  environment, A5 initialization and misconfiguration), host (A6 namespace, A7 system call exposure, A8 virtual file
  system such as procfs, A9 eBPF, A10 kernel modules) and hardware (A11).
- Use: a vocabulary for T6 (privilege escalation) held-out probes, so the held-out set covers different attack types
  instead of several variants of one.

## Reeves (Purdue MS thesis, 2021)  -  key `reeves2021`
- **Reference:** Reeves. *Investigating Escape Vulnerabilities in Container Runtimes.* MS thesis, Purdue University,
  May 2021. Not peer reviewed.
- **Status:** summarized from the abstract-level material, contributions, conclusion and section 6.2 only.
- Survey of 11 runtimes and 59 CVEs (2016 to March 2021); 28 had public proof-of-concept exploits; a seven-class
  exploit taxonomy; escapes were the largest class (about 46%). The conclusion attributes escapes mainly to
  **host components exposed inside the container** in three ways: file-descriptor mishandling, runtime components
  missing access control, and host execution in the container's context.
- It proposes user-namespace isolation and **host-side file monitoring** (for example with sysdig) as defenses.
- The thesis is internally inconsistent: the contributions section says 13 escape CVEs and nine exploits, the
  conclusion says twelve CVEs and eight exploits. Do not quote counts without checking.
- Use: the three root causes structure T6 probes; host-side monitoring is an independent-observer idea for planned
  change PC-3 (ground truth for RQ2).

## Chen et al. (Electronics, 2024)  -  key `escdet`
- **Reference:** Chen, Zhao, Guo, Gu, Han, Tang. *A Container Escape Detection Method Based on a Dependency Graph.*
  Electronics 13(23):4773, 2024. doi:10.3390/electronics13234773.
- **Status:** only skimmed (abstract, method outline, evaluation summary). The text layer of its later pages is
  garbled in my extraction, so the details are unverified.
- Builds a provenance (dependency) graph of system events, labels container processes by propagation, and flags escape
  from file-access violations; validated by reproducing two published escapes (CVE-2019-5736 in runc and CVE-2022-0847).
- Use: prior art for graph-based, host-side detection of what a container touched, relevant to RQ2's independent
  observer. Compare its approach with our ledger.

## Iov (ODU Cybersecurity Undergraduate Research Showcase, 2026)  -  key `iov2026`
- **Reference:** Iov. *Escaping Isolation: An Analysis of Virtual Machine and Container Breakout Vulnerabilities.*
  Cybersecurity Undergraduate Research Showcase, Old Dominion University, Spring 2026 (mentor: J. Takeshita).
- **Status:** read in full (9 pages). **Low weight:** an undergraduate project that summarizes three public disclosures
  (a runc working-directory escape, an ESXi escape, and an NVIDIA container toolkit escape) and a Docker demo.
  Cite the primary disclosures, not this paper.
- Observation worth keeping: the runc escape it demonstrates is a runtime bug triggered at container creation, fixed in a
  later runc release, and the paper reports that enabling user-namespace remapping made the demo fail. The usual
  hardening flags it lists (`--user`, `--read-only`, `--cap-drop=ALL`, `no-new-privileges`) are the same family as
  MiniLocker's `hardening` layer, but such flags do not remove a bug in the runtime itself. The fix is the patch level.

## What this changes for us
1. The threat model must name the runc, Docker and kernel versions and say that a shared-kernel escape is outside what
   `hardening` can prevent. That is what RQ4's runtimes address.
2. Treat user-namespace remapping or rootless mode as an optional sub-layer to ablate (planned change PC-15).
3. T6 held-out probes should be organized by root cause (`reeves2021` and `containersurvey`). Prefer measuring
   reachable primitives over writing exploits. Do not store working exploit code for third-party vulnerabilities in the
   repository (see `PROTOCOL.md` section 6).
