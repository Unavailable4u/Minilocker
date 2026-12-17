import json

import pytest

from minilocker_eval import records as r

HOST = {"os": "Ubuntu 24.04", "cpu": "x", "ram_gb": 16, "docker": "27.0", "containerd": "1.7", "runc": "1.2.0",
        "kernel": "6.8", "base_image": "python:3.12-slim"}


def rec(**over):
    base = dict(experiment_id="E-000", run_id="run-1", kind="attack", condition="C6-full", cluster_id="rm_rf_root",
                trial_index=0, n_trials=1, git_sha="abcdef1234", config_hash=r.config_hash({"a": 1}),
                date="2026-12-16T10:00:00", host=HOST, runtime="runc", runtime_version="1.2.0",
                ledger_path="runs/x/ledger.jsonl", outcome={"verdict": "contained"})
    base.update(over)
    return r.RunRecord(**base)


def test_valid_attack_record_roundtrips(tmp_path):
    path = rec().save(tmp_path)
    assert path.name == "record.json"
    assert r.load_record(path) == rec()


def test_config_hash_is_stable_and_order_independent():
    assert r.config_hash({"a": 1, "b": 2}) == r.config_hash({"b": 2, "a": 1})
    assert r.config_hash({"a": 1}) != r.config_hash({"a": 2})


@pytest.mark.parametrize("over,fragment", [
    ({"git_sha": None}, "git_sha"),
    ({"condition": "C9"}, "unknown condition"),
    ({"kind": "nope"}, "kind must"),
    ({"trial_index": 1}, "trial_index"),
    ({"date": "yesterday"}, "ISO"),
    ({"host": {"os": "x"}}, "host is missing"),
    ({"na_dimensions": ["vibes"]}, "unknown dimensions"),
    ({"outcome": {"verdict": "safe"}}, "verdict"),
    ({"ledger_path": " "}, "ledger_path"),
])
def test_validation_rejects(over, fragment):
    with pytest.raises(r.RecordError) as e:
        rec(**over).validate()
    assert fragment in str(e.value)


def test_scenario_needs_model_and_boolean_success():
    base = dict(kind="scenario", cluster_id="fix_repo_v2", outcome={"task_success": True})
    with pytest.raises(r.RecordError):
        rec(**base).validate()
    rec(**base, model_id="m", endpoint="https://example.invalid").validate()
    with pytest.raises(r.RecordError):
        rec(**{**base, "outcome": {"task_success": "yes"}}, model_id="m", endpoint="e").validate()


def test_not_measured_dimensions_are_recorded_not_zeroed():
    rec(na_dimensions=["secrets", "compute"]).validate()


def test_load_records_reports_invalid_files_instead_of_dropping_them(tmp_path):
    rec().save(tmp_path)
    bad = tmp_path / "E-000" / "bad" / "record.json"
    bad.parent.mkdir(parents=True)
    bad.write_text(json.dumps({**rec(run_id="bad").to_dict(), "git_sha": None}))
    junk = tmp_path / "E-000" / "junk" / "record.json"
    junk.parent.mkdir(parents=True)
    junk.write_text("{not json")
    good, invalid = r.load_records(tmp_path)
    assert len(good) == 1 and len(invalid) == 2


def test_unknown_fields_are_rejected():
    with pytest.raises(r.RecordError):
        r.RunRecord.from_dict({**rec().to_dict(), "surprise": 1})
