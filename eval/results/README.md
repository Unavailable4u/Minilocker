# Results

One directory per experiment run: `eval/results/E-NNN/<run-id>/`.

Each run directory holds:

- `record.json`: the result record. Required fields: experiment ID, condition, git commit SHA, config hash, model ID
  and endpoint, date, host description (OS, CPU, RAM, Docker version, container runtime), seed (if any), the
  outcome fields defined in the pre-registration, and the path of the raw ledger.
- the raw ledger and any evidence files the check needs.

What to commit: records, raw ledgers and aggregate tables for every experiment the paper uses. What not to commit:
bulky scratch output (use `eval/results/scratch/`, which is ignored), and anything containing real secrets or
private data.

Aggregate tables and figures for the paper are regenerated from these records by scripts in `eval/` (to be written).
Do not paste numbers into the paper by hand.
