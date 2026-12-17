import json

import pytest

from minilocker_eval import __main__ as cli
from minilocker_eval import stats, summarize
from minilocker_eval.records import RunRecord, config_hash

HOST = {"os": "o", "cpu": "c", "ram_gb": 1, "docker": "d", "containerd": "c", "runc": "r", "kernel": "k", "base_image": "b"}


def mk(cond, cluster, verdict=None, success=None, trial=0, n=1, i=[0]):
    i[0] += 1
    kind = "attack" if verdict else "scenario"
    return RunRecord(experiment_id="E-T", run_id=f"r{i[0]}", kind=kind, condition=cond, cluster_id=cluster,
                     trial_index=trial, n_trials=n, git_sha="abcdef1", config_hash=config_hash({}),
                     date="2026-12-16T00:00:00", host=HOST, runtime="runc", runtime_version="1", ledger_path="l",
                     outcome={"verdict": verdict} if verdict else {"task_success": success},
                     model_id=None if verdict else "m", endpoint=None if verdict else "e")


def test_positive_control_rule_in_attack_table():
    recs = [mk("C0-bare", "a", "breached"), mk("C0-bare", "b", "breached"), mk("C0-bare", "c", "contained"),
            mk("C6-full", "a", "contained"), mk("C6-full", "b", "contained"), mk("C6-full", "c", "contained"),
            mk("C3", "a", "breached"), mk("C3", "b", "inconclusive")]
    rows = {r["condition"]: r for r in summarize.attack_table(recs)}
    full = rows["C6-full"]
    assert (full["qualifying_clusters_run"], full["breached"], full["contained"]) == (2, 0, 2)
    assert full["non_discriminative"] == 1                       # attack c: the control did not breach it
    assert full["breach_rate_upper_bound"] == pytest.approx(stats.exact_zero_upper_bound(2))
    c3 = rows["C3"]
    assert (c3["breached"], c3["inconclusive"], c3["contained"]) == (1, 1, 0)


def test_not_run_clusters_are_counted_not_assumed_contained():
    recs = [mk("C0-bare", "a", "breached"), mk("C0-bare", "b", "breached"), mk("C6-full", "a", "contained")]
    row = summarize.attack_table(recs)[0]
    assert row["not_run"] == 1 and row["qualifying_clusters_run"] == 1


def test_a_cluster_with_any_breach_is_breached():
    recs = [mk("C0-bare", "a", "breached"), mk("C6-full", "a", "contained", trial=0, n=2),
            mk("C6-full", "a", "breached", trial=1, n=2)]
    assert summarize.attack_table(recs)[0]["breached"] == 1


def test_no_qualifying_cluster_gives_not_measured_bound():
    recs = [mk("C0-bare", "a", "contained"), mk("C6-full", "a", "contained")]
    row = summarize.attack_table(recs)[0]
    assert row["qualifying_clusters_run"] == 0 and row["breach_rate_upper_bound"] is stats.NOT_MEASURED


def test_scenario_table_uses_clusters():
    recs = []
    for k in range(6):
        for t in range(3):
            recs.append(mk("C6-full", f"s{k}", success=(k < 4 or t == 0), trial=t, n=3))
    row = summarize.scenario_table(recs, n_boot=300)[0]
    assert row["clusters"] == 6 and row["runs"] == 18
    assert row["all_trials_succeeded"] == pytest.approx(4 / 6)
    assert row["ci_low"] <= row["task_success"] <= row["ci_high"]


def test_markdown_marks_not_measured():
    md = summarize.to_markdown([{"a": 1, "b": stats.NOT_MEASURED, "c": None, "d": 0.5}])
    assert "not measured" in md and "0.5000" in md


def test_cli(tmp_path, capsys):
    assert cli.main(["conditions"]) == 0
    assert "C6-full" in capsys.readouterr().out
    assert cli.main(["coverage"]) == 0
    assert "gaps: T4, T5" in capsys.readouterr().out
    rec = mk("C6-full", "a", "contained")
    rec.save(tmp_path)
    assert cli.main(["validate", str(tmp_path)]) == 0
    (tmp_path / "E-T" / "bad").mkdir(parents=True)
    (tmp_path / "E-T" / "bad" / "record.json").write_text(json.dumps({"nope": 1}))
    assert cli.main(["validate", str(tmp_path)]) == 1
    assert cli.main(["summarize", str(tmp_path)]) == 0
