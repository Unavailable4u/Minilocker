# eval/: experiment harness

Everything needed to run and record experiments for the paper. Nothing in here is part of the product; the product is
in `backend/` and `frontend/`.

```text
eval/
  configs/    conditions (which layers are on) and experiment configs   -> see configs/README.md
  heldout/    attacks not used for tuning                                -> see heldout/README.md
  results/    result records, one directory per experiment run           -> see results/README.md
```

Status: **structure only.** The runner and the ablation switches do not exist yet; they are planned changes A1 and A2
in [../research/ARCHITECTURE_PLAN.md](../research/ARCHITECTURE_PLAN.md). Until then, use the existing tools
(`python -m minilocker.scenarios`, `pytest -m attacks`, the Attack Lab) for exploratory work and label it as such.

Rules for everything run from here are in [../research/PROTOCOL.md](../research/PROTOCOL.md).

Note: the root `.gitignore` ignores any directory named `runs/`. Do not name an `eval/` directory `runs/`.
