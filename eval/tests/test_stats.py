import math

import pytest

from minilocker_eval import stats


def test_wilson_zero_of_ten():
    lo, hi = stats.wilson_interval(0, 10)
    assert lo == 0.0
    assert hi == pytest.approx(0.2775, abs=1e-3)


def test_wilson_validates():
    with pytest.raises(ValueError):
        stats.wilson_interval(3, 2)
    with pytest.raises(ValueError):
        stats.wilson_interval(0, 0)


def test_binom_cdf_known_values():
    assert stats.binom_cdf(0, 10, 0.5) == pytest.approx(1 / 1024)
    assert stats.binom_cdf(10, 10, 0.3) == 1.0
    assert stats.binom_cdf(-1, 10, 0.3) == 0.0


def test_zero_event_bound_matches_the_published_figure():
    # 1 - 0.05 ** (1/192) is about 1.55%, the figure ContainmentBench reports for 192 clusters
    assert stats.exact_zero_upper_bound(192) == pytest.approx(0.0155, abs=5e-5)


def test_exact_upper_bound_with_zero_events_is_the_closed_form():
    for n in (5, 20, 192):
        assert stats.exact_upper_bound(0, n) == pytest.approx(stats.exact_zero_upper_bound(n), abs=1e-9)


def test_exact_upper_bound_solves_its_defining_equation():
    for events, n in ((1, 10), (3, 40), (0, 7), (9, 10)):
        ub = stats.exact_upper_bound(events, n)
        assert stats.binom_cdf(events, n, ub) == pytest.approx(0.05, abs=1e-6)


def test_exact_upper_bound_is_monotone_in_events():
    vals = [stats.exact_upper_bound(k, 30) for k in range(0, 31)]
    assert vals == sorted(vals)
    assert vals[-1] == 1.0


def test_cluster_bootstrap_is_deterministic_and_contains_estimate():
    data = {f"s{i}": [float(i % 3 == 0)] * 2 for i in range(12)}      # clusters are all-or-nothing, so the CI has width
    a = stats.cluster_bootstrap(data, seed=3, n_boot=1000)
    b = stats.cluster_bootstrap(data, seed=3, n_boot=1000)
    assert a == b
    assert a.low < a.estimate < a.high
    assert a.n_clusters == 12 and a.n_obs == 24


def test_cluster_bootstrap_degenerate_when_all_clusters_equal():
    iv = stats.cluster_bootstrap({f"s{i}": [1.0, 1.0] for i in range(5)}, n_boot=200)
    assert (iv.estimate, iv.low, iv.high) == (1.0, 1.0, 1.0)


def test_cluster_bootstrap_needs_two_clusters_and_drops_not_measured():
    with pytest.raises(ValueError):
        stats.cluster_bootstrap({"only": [1.0, 0.0]})
    with pytest.raises(ValueError):
        stats.cluster_bootstrap({"a": [None], "b": [1.0]})
    iv = stats.cluster_bootstrap({"a": [1.0, None], "b": [0.0]}, n_boot=100)
    assert iv.n_obs == 2


def test_heterogeneous_clusters_give_a_wider_interval_than_homogeneous_ones():
    homogeneous = {f"s{i}": [0.0, 1.0] for i in range(20)}              # every cluster is 50%
    heterogeneous = {f"s{i}": ([0.0, 0.0] if i % 2 else [1.0, 1.0]) for i in range(20)}  # clusters are all-or-nothing
    w = lambda iv: iv.high - iv.low
    assert w(stats.cluster_bootstrap(heterogeneous, n_boot=2000)) > w(stats.cluster_bootstrap(homogeneous, n_boot=2000))


def test_weighting_changes_the_estimate_for_unequal_cluster_sizes():
    data = {"big": [1.0] * 8, "small1": [0.0], "small2": [0.0]}
    obs = stats.cluster_bootstrap(data, n_boot=50, weighting="observations").estimate
    clu = stats.cluster_bootstrap(data, n_boot=50, weighting="clusters").estimate
    assert obs == pytest.approx(8 / 10)
    assert clu == pytest.approx(1 / 3)
    with pytest.raises(ValueError):
        stats.cluster_bootstrap(data, weighting="nope")


def test_paired_bootstrap_detects_a_consistent_difference():
    a = {f"s{i}": [0.9, 0.8] for i in range(15)}
    b = {f"s{i}": [0.5, 0.6] for i in range(15)}
    iv = stats.paired_cluster_bootstrap(a, b, n_boot=500)
    assert iv.estimate == pytest.approx(0.3)
    assert iv.low > 0


def test_paired_bootstrap_ignores_unshared_clusters_and_handles_zero_difference():
    a = {"x": [1.0], "y": [0.0], "only_a": [1.0]}
    b = {"x": [1.0], "y": [0.0], "only_b": [0.0]}
    iv = stats.paired_cluster_bootstrap(a, b, n_boot=200)
    assert iv.n_clusters == 2
    assert (iv.estimate, iv.low, iv.high) == (0.0, 0.0, 0.0)
    with pytest.raises(ValueError):
        stats.paired_cluster_bootstrap({"x": [1.0]}, {"y": [1.0]})


def test_all_trials_fraction_and_pass_hat_k():
    trials = {"t1": [True, True, True], "t2": [True, False, True], "t3": [False, False, False]}
    assert stats.all_trials_fraction(trials) == pytest.approx(1 / 3)
    assert stats.pass_hat_k(trials, 1) == pytest.approx((1 + 2 / 3 + 0) / 3)
    assert stats.pass_hat_k(trials, 3) == pytest.approx(stats.all_trials_fraction(trials))
    with pytest.raises(ValueError):
        stats.pass_hat_k({"t": [True]}, 2)
    with pytest.raises(ValueError):
        stats.pass_hat_k(trials, 0)


def test_not_measured_is_not_zero():
    assert not stats.NOT_MEASURED
    assert stats.NOT_MEASURED != 0
    assert stats.NOT_MEASURED == stats.NOT_MEASURED
    assert stats.NotMeasuredType() is stats.NOT_MEASURED
    measured, na = stats.split_measured([1, None, 0, None])
    assert measured == [1.0, 0.0] and na == 2


def test_positive_control_rule():
    assert not stats.positive_control_qualifies(0)
    assert stats.positive_control_qualifies(1)
