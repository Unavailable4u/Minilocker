# Evaluation protocol

These rules exist so that the numbers in the paper mean what they say. They apply to every experiment you intend to
report. Exploratory work is free-form, but it must be labelled as such and cannot be the evidence for a claim.

## 1. Frozen baseline

- The baseline is the git tag `v1.0-baseline` (the hackathon version). Create it before any research change and
  never move it.
- Every comparison in the paper is "X versus the baseline" or "condition A versus condition B on the same code
  revision". Results from different revisions are not mixed in one table.
- Archive each release used for confirmatory results (for example on Zenodo) so it has a citable DOI.

## 2. Development versus held-out attacks

- **Development attacks**: the 15 attacks in `backend/minilocker/attacks/catalog.py` and any others you write while
  building. You may look at them, fix defenses against them, and rerun them as often as you like.
- **Held-out attacks**: live in `eval/heldout/`. They are written *before* the defenses they test are changed, by
  someone who is not tuning the defense that day when possible, and are run only at declared evaluation points.
- If a held-out attack exposes a flaw and you fix it, that attack becomes a development attack. To report final
  numbers you need new held-out attacks. Record the move in `eval/heldout/README.md`.
- The held-out set is public in the repository. It is held out from *our tuning*, not from the world; do not claim
  more than that.

## 3. Pre-registration

- Every confirmatory experiment starts from [templates/EXPERIMENT_TEMPLATE.md](templates/EXPERIMENT_TEMPLATE.md),
  filled in and **committed before the first run**: hypothesis, conditions, metrics, number of runs and why,
  stopping rule, analysis plan.
- Changing the plan after seeing data is an *amendment*: add a dated section saying what changed and why. Do not
  edit the original text.
- Anything not pre-registered is exploratory in the paper, however interesting.

## 4. Statistics and reporting

- **Clusters, not independent runs.** Runs of the same scenario or task are correlated. Use the scenario or task as the
  cluster: report 95% *cluster bootstrap* intervals (resample scenarios with replacement and keep all seeds and trials
  of a sampled scenario together; 5,000 or more replicates with a recorded seed). A Wilson interval on pooled runs is
  acceptable only for independent items and must say so. (ThinkingBox and ContainmentBench both do this.)
- **Paired comparisons.** Compare conditions on the same scenarios and seeds, and report paired differences with
  cluster intervals.
- **Positive controls.** Interpret an endpoint only on strata where the no-defense condition (`C0-bare`) shows at
  least one event. Otherwise report the endpoint as *non-discriminative*, not as evidence that a defense works.
- **Zero events.** With 0 events in n independent clusters, report the one-sided 95% exact upper bound
  1 - 0.05^(1/n) (for example 1.55% for n = 192), never "zero risk".
- **Reliability.** Containment is a worst-case claim. Also report the fraction of tasks for which containment held in
  *all* repeated trials (pass^k style), next to the mean.
- **Not applicable is not zero.** Mark a metric and condition combination that cannot be measured as N/A or "not
  measured" in tables and in result records.
- **Sample size.** Choose the number of runs per cell from pilot variance and write it in the pre-registration. As a
  starting point, do not compare conditions on fewer than 20 runs per cell.
- Scripted attacks use no model, but still repeat them to measure flakiness and report it.
- **Adaptive attacks.** Fixed attack sets underestimate risk. Include a best-of-several adaptive attacker in the
  injection evaluation (AgentDojo's "Max"), and say clearly that no defense-aware optimization was performed if none
  was. Never claim robustness from default attacks alone.
- Report *all* conditions, models and attacks tried, including ones that failed or were dropped, and report
  *inconclusive* verdicts as their own category, never as passes.
- Keep negative and null results in the experiment index.

### Record and replay
For containment measurements that should not depend on model randomness, record a trajectory once (tool calls plus
recorded model think-time) and replay it identically under every condition, as AgentZip does. Replay is non-adaptive:
the agent cannot react to a block. Use it for reach and containment; use live agents for task success and cost, and say
which was used.

## 5. Reproducibility record

Every result record (see `eval/results/README.md`) stores: git commit SHA, config hash, condition name, model ID and
endpoint, date, host description (OS, CPU, RAM, Docker version, container runtime), random seed if any, and the path of
the raw ledger. A result without these does not go into the paper.

## 6. Safety rules

- Conditions that remove protections (for example the `bare` condition) run only in a disposable VM with no real
  secrets, no credentials to anything you care about, and no route to other machines you own. Destroy the VM
  afterwards.
- Never run the Attack Lab or ablation conditions on a machine that holds real secrets (the audit looks for
  secrets by value; it cannot protect secrets you place on the host).
- Use scoped, revocable API keys for the model endpoint and keep them out of tasks, results and commits.
- Do not store working exploit code for third-party vulnerabilities in this repository. Measure what is reachable
  instead. If a known-vulnerable version is ever needed as a positive control, use a disposable VM, follow the primary
  advisory, and get both authors' agreement first (decision D-016).
- If a run finds a real vulnerability in third-party software (Docker, a runtime, a benchmark), stop and follow
  responsible disclosure before publishing details.

## 7. Provenance, authorship and venue policy

- Every cited work must be **read by an author** and checked (existence, authors, venue, year, and that it says what
  we say it says) before it enters the paper. `RELATED_WORK.md` tracks this, and the notes in `literature/` are
  working summaries only.
- Every number in the paper must come from a recorded run in this repository, or be quoted from a source an author has
  read, with its version. Several sources contain internal inconsistencies (see `literature/agentdojo.md`).
- Before submission, read the target venue's policies (authorship, originality, data and artifact release, required
  disclosures) and comply with all of them.
- Record authorship, roles and order decisions in `DECISIONS.md`.

## 8. Anonymity

If the target venue is double-blind, do not link this public repository in the submission. Prepare an anonymized
mirror (no names, no org names, no commit authors) and keep the real link for the camera-ready version.
