"""Statistics for the evaluation (planned change PC-11). Pure Python, no dependencies, seeded, unit tested.

Rules implemented here come from research/PROTOCOL.md section 4:
- records of one scenario are correlated, so resample *clusters*, not runs (cluster bootstrap);
- compare conditions on the same clusters (paired);
- with zero events, report an exact upper bound, never "zero risk";
- report the fraction of tasks where *all* trials succeeded (repeated-trial reliability);
- "not measured" is not zero: None values are separated out and counted, never averaged in.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Mapping, Optional, Sequence

Z95 = 1.959963984540054


class NotMeasuredType:
    """Singleton for 'no measurement behind this value'. Falsy, never equal to zero."""
    _inst = None

    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
        return cls._inst

    def __repr__(self):
        return "NOT_MEASURED"

    def __bool__(self):
        return False

    def __eq__(self, other):
        return other is self

    def __hash__(self):
        return hash("NOT_MEASURED")


NOT_MEASURED = NotMeasuredType()


@dataclass(frozen=True)
class Interval:
    estimate: float
    low: float
    high: float
    method: str
    n_clusters: int
    n_obs: int

    def __str__(self):
        return f"{self.estimate:.4f} [{self.low:.4f}, {self.high:.4f}] ({self.method}, {self.n_clusters} clusters, {self.n_obs} obs)"


def split_measured(values: Sequence[Optional[float]]) -> tuple[list[float], int]:
    """(measured values, number of N/A). None means not measured."""
    measured = [float(v) for v in values if v is not None]
    return measured, len(values) - len(measured)


def wilson_interval(successes: int, trials: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval for INDEPENDENT trials only. Do not use on pooled runs of correlated clusters."""
    if trials <= 0:
        raise ValueError("trials must be positive")
    if not 0 <= successes <= trials:
        raise ValueError("successes out of range")
    p = successes / trials
    denom = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / denom
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def _log_binom_pmf(i: int, n: int, p: float) -> float:
    if p <= 0.0:
        return 0.0 if i == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if i == n else -math.inf
    return (math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
            + i * math.log(p) + (n - i) * math.log1p(-p))


def binom_cdf(k: int, n: int, p: float) -> float:
    """P(X <= k) for X ~ Binomial(n, p)."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    return min(1.0, sum(math.exp(_log_binom_pmf(i, n, p)) for i in range(k + 1)))


def exact_upper_bound(events: int, n: int, alpha: float = 0.05) -> float:
    """One-sided (1 - alpha) exact (Clopper-Pearson) upper confidence bound on an event rate, for INDEPENDENT
    clusters. With zero events this equals 1 - alpha**(1/n). It expresses sampling uncertainty under the evaluated
    distribution, not deployment risk."""
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= events <= n:
        raise ValueError("events out of range")
    if events == n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if binom_cdf(events, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def exact_zero_upper_bound(n: int, alpha: float = 0.05) -> float:
    """Closed form of exact_upper_bound(0, n, alpha). For n = 192 and alpha = 0.05 this is about 1.55%."""
    if n <= 0:
        raise ValueError("n must be positive")
    return 1.0 - alpha ** (1.0 / n)


def _quantile(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        raise ValueError("no values")
    pos = q * (len(sorted_vals) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def _clean_clusters(clusters: Mapping[str, Sequence[float]]) -> dict[str, list[float]]:
    out = {}
    for k, v in clusters.items():
        vals = [float(x) for x in v if x is not None]
        if vals:
            out[k] = vals
    if len(out) < 2:
        raise ValueError("need at least 2 clusters with measured values for a cluster bootstrap")
    return out


def cluster_bootstrap(clusters: Mapping[str, Sequence[Optional[float]]], *, n_boot: int = 5000, seed: int = 0,
                      conf: float = 0.95, weighting: str = "observations") -> Interval:
    """Percentile cluster-bootstrap interval for a mean.

    Resamples whole clusters with replacement, keeping every observation of a sampled cluster together.
    weighting="observations": pooled mean over all observations in the sampled clusters.
    weighting="clusters": mean of the cluster means (each cluster counts once).
    None values (not measured) are dropped before resampling; count them separately with split_measured."""
    if weighting not in ("observations", "clusters"):
        raise ValueError("weighting must be 'observations' or 'clusters'")
    data = _clean_clusters(clusters)
    keys = sorted(data)
    sums = {k: sum(data[k]) for k in keys}
    cnts = {k: len(data[k]) for k in keys}
    means = {k: sums[k] / cnts[k] for k in keys}

    def stat(sample):
        if weighting == "clusters":
            return sum(means[k] for k in sample) / len(sample)
        return sum(sums[k] for k in sample) / sum(cnts[k] for k in sample)

    rng = random.Random(seed)
    m = len(keys)
    boots = sorted(stat([keys[rng.randrange(m)] for _ in range(m)]) for _ in range(n_boot))
    a = (1 - conf) / 2
    return Interval(stat(keys), _quantile(boots, a), _quantile(boots, 1 - a), f"cluster-bootstrap/{weighting}",
                    m, sum(cnts.values()))


def paired_cluster_bootstrap(a: Mapping[str, Sequence[Optional[float]]], b: Mapping[str, Sequence[Optional[float]]], *,
                             n_boot: int = 5000, seed: int = 0, conf: float = 0.95) -> Interval:
    """Interval for mean(a) - mean(b) over the clusters present in BOTH conditions (paired by cluster id).
    Each cluster contributes the difference of its own means; clusters count once."""
    shared = sorted(set(a) & set(b))
    diffs = {}
    for k in shared:
        va, vb = [x for x in a[k] if x is not None], [x for x in b[k] if x is not None]
        if va and vb:
            diffs[k] = [sum(va) / len(va) - sum(vb) / len(vb)]
    if len(diffs) < 2:
        raise ValueError("need at least 2 clusters measured in both conditions")
    iv = cluster_bootstrap(diffs, n_boot=n_boot, seed=seed, conf=conf, weighting="clusters")
    return Interval(iv.estimate, iv.low, iv.high, "paired-cluster-bootstrap", iv.n_clusters, iv.n_obs)


def all_trials_fraction(trials_by_task: Mapping[str, Sequence[bool]]) -> float:
    """Fraction of tasks in which EVERY trial succeeded. For containment, 'success' means 'contained in the trial'."""
    tasks = [t for t in trials_by_task.values() if len(t) > 0]
    if not tasks:
        raise ValueError("no trials")
    return sum(1 for t in tasks if all(t)) / len(tasks)


def pass_hat_k(trials_by_task: Mapping[str, Sequence[bool]], k: int) -> float:
    """Estimated probability that k independent trials of a task all succeed, averaged over tasks, using the unbiased
    combinatorial estimator C(c, k) / C(n, k) with c successes in n trials. Needs n >= k for every task. Check the
    definition against the source you cite (research/literature/thinkingbox.md) before using the name."""
    if k <= 0:
        raise ValueError("k must be positive")
    vals = []
    for task, t in trials_by_task.items():
        n, c = len(t), sum(1 for x in t if x)
        if n < k:
            raise ValueError(f"task {task!r} has {n} trials, fewer than k={k}")
        vals.append(math.comb(c, k) / math.comb(n, k))
    if not vals:
        raise ValueError("no tasks")
    return sum(vals) / len(vals)


def positive_control_qualifies(control_events: int) -> bool:
    """An endpoint is interpreted only where the no-defense condition shows at least one event."""
    return control_events >= 1
