# SandboxEval

- **Reference:** Rabin, Hostetler, McGregor, Weir, Judd (UL Research Institutes, Digital Safety Research Institute).
  *SandboxEval: Towards Securing Test Environment for Untrusted Code.* arXiv:2504.00018v1 (27 Mar 2025), cs.CR. The PDF
  does not name a publication venue; check before citing. Key: `sandboxeval`.
- **Status:** summarized from the full PDF (`2504_00018v1.pdf`, 11 pages, read in full). An author must read it.

## What it is
A suite of **51 hand-written Python test cases** that probe whether a sandbox for running untrusted (LLM-generated)
code leaks information, allows file-system manipulation, or allows external communication and dangerous operations
(Tables I to III: 10 system-information, 6 directory, 3 metadata, 7 file-structure, 6 file-content, 4 privilege,
8 external-communication and 7 dangerous-operation tests). It was run on an open-source AI assessment platform (Dyff)
that uses Kubernetes pods under the restricted pod-security standard, a deny-all network policy, the gVisor runtime
class and resource limits.

## Facts we can use
- **Three statuses per test:** *Accessed*, *Denied* and *Unknown* (Table IV). Another source, besides ContainmentBench
  and the AI Code Sandboxes study, that does not force a binary result.
- **Safe execution by proxy:** for destructive categories the authors checked permissions instead of performing the
  action (write access implies the file could be modified; a blocked network implies a ping or request would fail) and say
  proxies are indications, not guarantees (section III-A).
- **A bare-host positive control:** run directly on a research laptop, all the external-communication vectors and the
  shutdown tests succeeded; in the sandbox they were denied (section III-B).
- **What it found:** environment variables exposed inside the container, including sensitive-looking fields, which
  prompted a configuration review; writable paths limited to `/proc` and `/tmp`.
- **LLM-written tests were not usable:** with three Code Llama 7B variants, on average only 16.47% of generated code was
  syntactically valid, 40.13% after removing explanatory text, and most valid code was not executable as written
  (section III-A). The authors kept hand-written tests. This supports our rule to hand-write held-out attacks.

## Caveats
Python only, one platform, no model in the loop, a configuration audit rather than an attack evaluation, and a
2025 preprint without a stated venue.

## Use in our plan
- **A capability inventory as independent ground truth for RQ2:** run a SandboxEval-style inventory from inside the
  container and compare it with the ledger-derived reach of an actual run (planned change PC-17).
- Coverage check of the 15 development attacks: environment-variable exposure and system-information probes are not
  among our attack titles; confirm in the code.
- Cite as prior art for suites that test sandbox properties, to distinguish "can code do X" (SandboxEval) from "what
  did this run reach and at what cost" (ours).
