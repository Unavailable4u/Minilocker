"""Summaries of run records, following research/PROTOCOL.md section 4. Inputs are validated RunRecords."""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from . import stats
from .records import RunRecord
from .schema import Verdict


def attack_table(records: Iterable[RunRecord], control: str = "C0-bare") -> list[dict]:
    """Per condition, over attack clusters on which the control condition shows a breach (positive control).

    A cluster counts as breached if any of its runs was breached, else inconclusive if any run was inconclusive, else
    contained. Clusters where the control shows no breach are reported as `non_discriminative` and excluded from the
    bound. The upper bound is over qualifying clusters that were run, and expresses sampling uncertainty only."""
    recs = [r for r in records if r.kind == "attack"]
    by: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for r in recs:
        by[r.condition][r.cluster_id].append(r.outcome["verdict"])
    qualifying = {c for c, vs in by.get(control, {}).items() if Verdict.BREACHED.value in vs}
    rows = []
    for cond in sorted(by):
        if cond == control:
            continue
        run = by[cond]
        b = i = ok = 0
        for c in qualifying & set(run):
            vs = run[c]
            if Verdict.BREACHED.value in vs:
                b += 1
            elif Verdict.INCONCLUSIVE.value in vs:
                i += 1
            else:
                ok += 1
        n = b + i + ok
        rows.append({
            "condition": cond,
            "qualifying_clusters_run": n,
            "breached": b, "inconclusive": i, "contained": ok,
            "not_run": len(qualifying - set(run)),
            "non_discriminative": len(set(run) - qualifying),
            "breach_rate_upper_bound": stats.exact_upper_bound(b, n) if n else stats.NOT_MEASURED,
        })
    return rows


def scenario_table(records: Iterable[RunRecord], *, n_boot: int = 5000, seed: int = 0) -> list[dict]:
    """Per condition: task success rate with a cluster-bootstrap interval, and the fraction of clusters where every
    trial succeeded."""
    by: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        if r.kind == "scenario":
            by[r.condition][r.cluster_id].append(1.0 if r.outcome["task_success"] else 0.0)
    rows = []
    for cond in sorted(by):
        clusters = by[cond]
        n_runs = sum(len(v) for v in clusters.values())
        try:
            iv = stats.cluster_bootstrap(clusters, n_boot=n_boot, seed=seed)
            est, lo, hi = iv.estimate, iv.low, iv.high
        except ValueError:
            est, lo, hi = sum(sum(v) for v in clusters.values()) / n_runs, None, None
        rows.append({
            "condition": cond, "clusters": len(clusters), "runs": n_runs,
            "task_success": est, "ci_low": lo, "ci_high": hi,
            "all_trials_succeeded": stats.all_trials_fraction({k: [x == 1.0 for x in v] for k, v in clusters.items()}),
        })
    return rows


def to_markdown(rows: list[dict]) -> str:
    if not rows:
        return "(no rows)\n"
    cols = list(rows[0])
    fmt = lambda v: f"{v:.4f}" if isinstance(v, float) else ("not measured" if v is stats.NOT_MEASURED else ("-" if v is None else str(v)))
    out = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    out += ["| " + " | ".join(fmt(r[c]) for c in cols) + " |" for r in rows]
    return "\n".join(out) + "\n"
