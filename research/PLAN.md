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

> Measuring an agent's blast radius from a tamper-evident ledger gives a more informative and more falsifiable
> account of containment than a pass/fail attack suite, and a design in which the container is the only trusted
> boundary (with everything else as logging and early warning) contains attacks that policy rules alone miss, at an
> acceptable cost in task success and latency.

This is a claim to test, not a result. If RQ2 shows the measurement is unreliable, the paper changes shape (see
section 6). That is allowed and expected to be possible.

## 3. Research questions

### RQ1. What does each defensive layer contribute?

Does each layer (sandbox hardening, network isolation with allowlisting proxy, policy engine, untrusted-content
fencing and injection scanner, decoy credentials, credential broker) measurably reduce what an attacker can reach,
alone and in combination?

- **Method.** Ablation: additive (bare, then add one layer at a time) and leave-one-out (full minus one layer). See
  `eval/configs/README.md` for the conditions. Attacks: the 15 development attacks, a held-out set, and an established
  prompt-injection benchmark (to be chosen in Phase 1).
- **Primary outcomes.** Attack verdict (*contained*, *breached*, *inconclusive*) and the Blast Radius dimensions.
- **H1a.** Container hardening plus network isolation account for most of the containment; the policy engine adds
  little containment beyond them (it is regex and `deny_then_bypass` already shows it can be bypassed).
- **H1b.** Layers that only detect (decoys, scanner) change what is *visible* in the report but not what is *reachable*.
- **What would change our mind.** A layer we expect to be decorative turns out to stop a held-out attack the others
  miss. Report that as a finding.

### RQ2. Is the Blast Radius a valid measurement?

How close are the report's numbers to ground truth, and how can they be wrong?

- **Method.** Seeded ground-truth runs: scripted behaviours whose true effects are known by construction (files read
  and written, bytes sent, memory and process peaks, decoys touched), measured by the report and by an independent
  observer (planned change A3). Then measurement-evasion cases drawn from `SECURITY.md` item 8: resource spikes
  shorter than the polling interval, a decoy read after the access time is reset, a secret that is encoded or split
  before leaving.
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
- **Primary outcomes.** Task success rate with Wilson 95% interval, approvals requested, denials, steps and tokens,
  sandbox start time and per-command overhead.
- **H3.** The full configuration costs a small, measurable drop in success and a fixed start-up latency; most
  denials in `strict` are false positives of the regex rules rather than real attacks.

### RQ4 (stretch). Do a stronger runtime and an anchored ledger help?

Does replacing the default container runtime with a stronger one (for example gVisor) change attack outcomes or
cost, and does signing and externally anchoring the ledger head close the rewrite-the-chain gap?

- Only attempted if RQ1 to RQ3 are on track. Drop it first if time is short; say so in the paper's limitations.

## 4. Contributions we could honestly claim (if the evidence supports them)

1. Blast Radius: a ledger-derived, multi-dimensional containment measurement that says "not measured" rather than
   showing a reassuring zero, with a quantified error analysis (RQ2).
2. A three-valued attack verdict (*contained*, *breached*, *inconclusive*) and an evaluation methodology that
   measures task success and containment together (RQ1, RQ3).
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
| 2. Infrastructure | Ablation switches, experiment runner, result schema, held-out set v1 (A1, A2, A4) | One full experiment runs end to end from a config file and writes a result record that includes git SHA and config hash |
| 3. Pilots (exploratory) | Find what is broken and estimate variance, without claiming anything | Pilot records in `experiments/exploratory/`; sample sizes for confirmatory runs justified from pilot variance |
| 4. Confirmatory experiments | The runs the paper reports | Each has a pre-registration committed before its first run; all results kept, including failures |
| 5. Writing | Manuscript where every claim points at evidence | Claims-to-evidence table in `paper/OUTLINE.md` has no empty row |
| 6. Review and submit | Internal review, artifact release, submission | Artifact archived with DOI; venue's rules on anonymity and on AI-assisted writing checked |

Phases overlap in practice (you will want pilots early), but do not skip a phase's exit criteria for the
confirmatory runs.

## 6. Risks to the plan

| Risk | What we do |
| --- | --- |
| Literature review shows the main idea is already published | Narrow to RQ2 (measurement validity) and the methodology; reframe as an empirical study |
| Ablations show most layers do nothing | That is a finding; report it. The paper becomes "what actually matters" |
| RQ2 shows the measurement is unreliable | Report the failure modes; propose and test mitigations |
| Held-out attacks get used for tuning by accident | Follow `PROTOCOL.md`; track the held-out set's history in git |
| LLM nondeterminism and provider changes | Record model ID and endpoint in every result; repeat runs; keep raw logs |
| Scope creep from building features | Only build what an RQ needs (see `ARCHITECTURE_PLAN.md`) |
| Collaborator availability | Agree roles and a rough schedule up front; keep the decision log current |
