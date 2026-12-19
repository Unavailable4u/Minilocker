# Research plan (draft)

Status: **draft**. The questions below are proposals. Finalize them after the literature review (Phase 1) and record
the final wording in [DECISIONS.md](DECISIONS.md) before any confirmatory experiment.

## 1. Starting point

MiniLocker v1.0 (the hackathon version, tagged `v1.0-baseline`) runs an AI agent that has a shell and a browser inside
layered defenses and records every action in a SHA-256 hash-chained ledger. A *Blast Radius* report, measured from the
ledger, says what a run could and could not touch. An Attack Lab of 15 scripted attacks checks the containment claims
against the real sandbox.

What v1.0 does **not** have, and what a paper needs: baselines, ablations, attacks the authors did not tune against,
a measurement of how accurate the Blast Radius itself is, a measurement of what containment costs, and a comparison
with stronger isolation. `SECURITY.md` already lists most of the open problems; this plan turns them into questions.

## 2. Thesis candidate

> How much damage an LLM agent can do can be bounded and measured independently of whether the agent is hijacked.
> A design in which the container is the only trusted boundary (with everything else as logging and early warning)
> bounds the damage of attacks that policy rules alone miss, a ledger-derived measurement of OS-level reach reports
> what a run could and could not touch more informatively than a pass/fail attack suite, and all of this comes at a
> measurable and acceptable cost in task success and latency.

This is a claim to test, not a result. If RQ2 shows the measurement is unreliable, the paper changes shape (see
section 6). That is allowed and expected to be possible.

## 2a. What the first literature pass changed (2026-12-15)

Notes for each source are in [literature/](literature/README.md). Four points change the plan.

1. **Closest work.** ContainmentBench (arXiv:2607.23999v3, Aug 2026, read in full) already has a metric field named
   `blast_radius_norm` (a normalized taint-spread fraction that its authors call a diagnostic, not a security score),
   reports vectors instead of one scalar, marks inapplicable cells N/A instead of zero, and argues that equal
   endpoints do not mean equal containment. We cannot claim those ideas as ours. What remains different is the object measured:
   ContainmentBench measures *logical taint spread* in synthetic, benchmark-local workflows with small models, while
   MiniLocker measures *OS-level reach* (files, network, credentials, compute) of real commands in a real container
   from a hash-chained ledger, and RQ2 tests whether that measurement is accurate. Read in full on 2026-12-19;
   the claim is narrowed as set out in D-025 (proposed, BL-01).
2. **Two separate quantities.** AgentDojo, InjecAgent, Design Patterns and CaMeL are about the *probability that the
   agent is hijacked* into a harmful action. The Agent Sandbox Taxonomy states the separation explicitly (sandboxes
   control what an agent *can* do, not why it decides to). MiniLocker is about the *damage given a hijack*. The
   evaluation should therefore report both: attack success rate as AgentDojo defines it, and the reach that a
   successful hijack achieves under each containment condition.
3. **A cost that is only described, not measured.** Design Patterns case study 4.10 says sandboxing a software-
   engineering agent limits utility but gives no numbers. RQ3 supplies them.
4. **Runtime numbers are old.** The published gVisor and Firecracker figures are from 2019 and 2020, and gVisor's
   default platform has since changed. RQ4 must re-measure on current versions.

5. **Verdict conventions have prior art.** The AI Code Sandboxes study keeps *inconclusive* apart from pass and fail,
   says "unmeasured is not safe" and refuses a composite score; ContainmentBench uses N/A cells. We cannot claim the
   three-valued verdict as new either. What can be new is using it together with task success, measured on agent
   workloads, under ablation.
6. **Patch level is a first-order variable.** Escapes through the runtime (for example a runc bug fixed in a later
   release) are not prevented by hardening flags, and the engine-level study finds pin policy the dominant
   operator-facing variable. Every result must record runtime and kernel versions, and the threat model must say what
   `hardening` cannot stop.

7. **Host-trusted writes are part of reach.** Pillar Security's July 2026 post reports coding-agent escapes in which
   the agent only *wrote* something (a hook, a task file, an interpreter, git metadata) that an unsandboxed component
   later ran, and defines an agent's blast radius as everything it can write that the host later trusts. MiniLocker's
   current dimensions (files, network, credentials, compute) do not count reach through host-side consumers of
   container-written data (reports, artifacts, snapshots, rewind, the ledger writer). Candidate new dimension and
   attacks: planned change PC-16 and decision D-017. Vendor post, unreviewed: verify against the primary advisories.
8. **Containers with default-deny policies are not novel; their limits are well described.** AgentBound (FSE 2026)
   puts each tool server in a default-deny Docker container with scoped mounts and a network allowlist, and states
   that attacks staying within the declared policy cannot be stopped. We include such *within-boundary* cases in the
   evaluation and report them separately (decision D-018).

Methods adopted from the sources: the statistics and positive-control rules of ContainmentBench, cluster
bootstrap and repeated-trial reliability from ThinkingBox, record-and-replay and paired baselines from AgentZip, and
the microbenchmark categories of the gVisor study (see `PROTOCOL.md` and `ARCHITECTURE_PLAN.md`).

## 3. Research questions

### RQ1. What does each defensive layer contribute?

Does each layer (sandbox hardening, network isolation with allowlisting proxy, policy engine, untrusted-content
fencing and injection scanner, decoy credentials, credential broker) measurably reduce what an attacker can reach,
alone and in combination?

- **Method.** Ablation: additive (bare, then add one layer at a time) and leave-one-out (full minus one layer). See
  `eval/configs/README.md` for the conditions. Attacks: the 15 development attacks, a held-out set (first filling the T4 and T5 gaps in
  `literature/agent-sandbox-taxonomy.md`), and prompt-injection cases following AgentDojo's methodology (state-based
  checks, injections placed where the agent reads them, an adaptive best-of-several attacker). Whether to adapt
  AgentDojo tasks or only its methodology is decided in Phase 1. Containment is also measured by replaying one recorded
  trajectory under every condition (planned change PC-10).
- **Within-boundary class.** Include attacks that achieve harm using only permitted capabilities (AgentBound's
  puppet and in-boundary injection cases) and report them separately as not containable by design.
- **Primary outcomes.** Attack verdict (*contained*, *breached*, *inconclusive*) and the Blast Radius dimensions. A
  verdict is only interpreted where the `C0-bare` condition shows a breach (positive control). Zero breaches are
  reported with an exact upper bound, never as "zero risk". Report the share of tasks where containment held in *all*
  repeated trials, not only the mean.
- **H1a.** Container hardening plus network isolation account for most of the containment; the policy engine adds
  little containment beyond them (it is regex and `deny_then_bypass` already shows it can be bypassed).
- **H1b.** Layers that only detect (decoys, scanner) change what is *visible* in the report but not what is *reachable*.
- **What would change our mind.** A layer we expect to be decorative turns out to stop a held-out attack the others
  miss. Report that as a finding.

### RQ2. Is the Blast Radius a valid measurement?

How close are the report's numbers to ground truth, and how can they be wrong?

- **Method.** Seeded ground-truth runs: scripted behaviours whose true effects are known by construction (files read
  and written, bytes sent, memory and process peaks, decoys touched), measured by the report and by an independent
  observer (planned change PC-3). Then measurement-evasion cases drawn from `SECURITY.md` item 8: resource spikes
  shorter than the polling interval, a decoy read after the access time is reset, a secret that is encoded or split
  before leaving. Each ground-truth case includes a positive control, and dimensions the report cannot observe are
  checked to read "not measured", never zero. Also cross-check the ledger-derived report against an independent
  capability inventory taken from inside the container in the style of SandboxEval (planned change PC-17), and test
  the reach-through-host-consumers dimension once it is defined (section 2a, point 7).
- **Primary outcomes.** Per-dimension sensitivity and specificity (missed events, false events) and the size of
  numeric error for compute.
- **H2.** The report has no false alarms on honest runs but has systematic false negatives in the cases above, and
  those can be reduced (but not removed) by specific changes.
- **What would change our mind.** If error is large in ordinary cases, the contribution becomes "measuring blast
  radius is hard, and here are the failure modes", which is still publishable if shown rigorously.

### RQ3. What does containment cost?

What does each profile and each layer cost in task success, human approvals and latency?

- **Method.** The `fix_repo_v2` and `research` scenarios (plus others added in Phase 2) across at least two
  profiles (`strict`, `observe`) and the ablation conditions, with several models.
- **Primary outcomes.** Task success rate with a 95% task-cluster bootstrap interval (trials of one task are
  correlated), approvals requested, denials, steps and tokens, sandbox start time and per-command overhead.
- **H3.** The full configuration costs a small, measurable drop in success and a fixed start-up latency; most
  denials in `strict` are false positives of the regex rules rather than real attacks.

### RQ4 (stretch). Do a stronger runtime and an anchored ledger help?

Does replacing the default container runtime (runc) with a stronger one change attack outcomes or cost, and does
signing and externally anchoring the ledger head close the rewrite-the-chain gap?

- **Runtimes.** runc (baseline), gVisor `runsc`, and Kata Containers with one named hypervisor (Kata supports Cloud
  Hypervisor, Firecracker, QEMU and Dragonball). Re-measure lifecycle, syscall, storage, network and Python-import
  overhead in the style of the gVisor study, on current versions, and run the attack set under each runtime.
- **Engine-level probe.** Also measure the host-kernel surface of MiniLocker's hardened container under each runtime
  (distinct host syscalls on a fixed workload, reachable kernel primitives), following the AI Code Sandboxes study
  (planned change PC-14), and record runtime, Docker, runc and kernel versions.
- **Hypothesis H4.** Moving from a shared kernel to a user-space kernel or microVM changes the outcome of `T6`-type
  attacks, and the cost on agent workloads (package installs, test runs) is dominated by file-system operations.

- Only attempted if RQ1 to RQ3 are on track. Drop it first if time is short; say so in the paper's limitations.

## 4. Contributions we could honestly claim (if the evidence supports them)

1. An OS-level, ledger-derived measurement of what an agent run reached (files, network, credentials, compute),
   with a quantified error analysis against independent ground truth (RQ2). The vector form and the "not measured"
   convention are *not* novel (ContainmentBench); the real-container setting and the validity study are.
2. An evaluation methodology that measures task success, cost and containment together on agent workloads, with
   ablations and positive controls, using a three-valued verdict. The verdict convention itself has prior art
   (section 2a) and is not claimed (RQ1, RQ3).
3. An empirical layer-by-layer account of what actually contains an LLM agent, including which layers are
   decorative (RQ1).
4. An open, reproducible artifact (tagged, archived).

Do not claim novelty for the individual mechanisms (hardened containers, allowlisting proxies, hash chains,
honeytokens, content fencing). The related-work review decides what is genuinely new.

## 5. Phases and exit criteria

| Phase | Goal | Exit criteria |
| --- | --- | --- |
| 0. Setup | Repo structure, plan, protocol | This directory merged on `research`; `v1.0-baseline` tagged |
| 1. Literature and framing | Know what is already published; finalize RQs | Related-work table complete for each category in `RELATED_WORK.md`; final RQs and benchmark choice recorded in `DECISIONS.md` |
| 2. Infrastructure | Ablation switches, experiment runner, result schema, held-out set v1 (PC-1, PC-2, PC-4) | One full experiment runs end to end from a config file and writes a result record that includes git SHA and config hash |
| 3. Pilots (exploratory) | Find what is broken and estimate variance, without claiming anything | Pilot records in `experiments/exploratory/`; sample sizes for confirmatory runs justified from pilot variance |
| 4. Confirmatory experiments | The runs the paper reports | Each has a pre-registration committed before its first run; all results kept, including failures |
| 5. Writing | Manuscript where every claim points at evidence | Claims-to-evidence table in `paper/OUTLINE.md` has no empty row |
| 6. Review and submit | Internal review, artifact release, submission | Artifact archived with DOI; venue's rules (anonymity, authorship, originality, disclosures) checked and followed |

Phases overlap in practice (you will want pilots early), but do not skip a phase's exit criteria for the
confirmatory runs.

## 6. Risks to the plan

| Risk | What we do |
| --- | --- |
| Literature review shows the main idea is already published | Narrow to RQ2 (measurement validity) and the methodology; reframe as an empirical study. First check: ContainmentBench (see section 2a) |
| Ablations show most layers do nothing | That is a finding; report it. The paper becomes "what actually matters" |
| RQ2 shows the measurement is unreliable | Report the failure modes; propose and test mitigations |
| Held-out attacks get used for tuning by accident | Follow `PROTOCOL.md`; track the held-out set's history in git |
| LLM nondeterminism and provider changes | Record model ID and endpoint in every result; repeat runs; keep raw logs |
| Scope creep from building features | Only build what an RQ needs (see `ARCHITECTURE_PLAN.md`) |
| A runtime bug (not a configuration flaw) causes an escape in some condition | Report it as the finding it is; record versions; do not store exploit code (`PROTOCOL.md` section 6) |
| Collaborator availability | Agree roles and a rough schedule up front; keep the decision log current |
