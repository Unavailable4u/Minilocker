# eval/: experiment harness

Everything needed to run and record experiments for the paper. Nothing in here is part of the product; the product is
in `backend/` and `frontend/`.

```text
eval/
  minilocker_eval/  harness package: statistics, conditions, run records, summaries, taxonomy map, interfaces
  tests/            harness tests (52, no Docker, no network)
  configs/          conditions spec (prose) and experiment configs      -> see configs/README.md
  heldout/          attacks not used for tuning                         -> see heldout/README.md
  results/          result records, one directory per experiment run    -> see results/README.md
```

## What exists and what does not

| Exists (tested) | Planned (interfaces only, `minilocker_eval/interfaces.py`) |
| --- | --- |
| `stats.py`: cluster bootstrap, paired bootstrap, exact bounds, pass^k, N/A handling (PC-11) | Applying a condition to a real sandbox: ablation switches (PC-1, BL-11) |
| `conditions.py`: the arms `C0-bare` to `C6-full`, leave-one-out, runtime matrix | Executors that run attacks and scenarios and write records (PC-2, BL-12) |
| `records.py`: the run-record schema, validation, load and save | Independent observer and capability inventory (PC-3, PC-17) |
| `summarize.py`: attack table with the positive-control rule, scenario table with cluster intervals | Record and replay (PC-10) |
| `taxonomy.py`: taxonomy identifiers and the attack-to-threat map (a test checks it against the product catalog) | Host-consumer audit (PC-16) |

The harness does not import the product and the product does not import the harness. Nothing here changes what the
product does. Use the existing tools (`python -m minilocker.scenarios`, `pytest -m attacks`, the Attack Lab) for
exploratory work until PC-1 and PC-2 exist, and label it as exploratory.

```bash
cd eval && python -m pytest
cd eval && python -m minilocker_eval conditions | coverage | validate DIR | summarize DIR
```

Rules for everything run from here are in [../research/PROTOCOL.md](../research/PROTOCOL.md).

Note: the root `.gitignore` ignores any directory named `runs/`. Do not name an `eval/` directory `runs/`.
