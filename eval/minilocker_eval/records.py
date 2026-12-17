"""Run records: one JSON file per run, under eval/results/<experiment>/<run-id>/record.json.

The required fields are those listed in eval/results/README.md and research/PROTOCOL.md section 5. A record that fails
validation must not be used in the paper."""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Optional

from .conditions import ConditionError, condition_by_name
from .schema import CANDIDATE_DIMENSIONS, REPORT_DIMENSIONS, Verdict

HOST_KEYS = ("os", "cpu", "ram_gb", "docker", "containerd", "runc", "kernel", "base_image")
KINDS = ("attack", "scenario")


class RecordError(ValueError):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def config_hash(obj) -> str:
    """Stable hash of a JSON-serializable configuration."""
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()
    return hashlib.sha256(blob).hexdigest()


def git_sha(repo: str | Path = ".") -> Optional[str]:
    try:
        out = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


@dataclass
class RunRecord:
    experiment_id: str
    run_id: str
    kind: str                       # "attack" or "scenario"
    condition: str                  # see conditions.py; "@runtime" suffix allowed
    cluster_id: str                 # attack name, or scenario/task id: the unit that statistics resample
    trial_index: int
    n_trials: int
    git_sha: Optional[str]
    config_hash: str
    date: str                       # ISO 8601
    host: dict
    runtime: str
    runtime_version: str
    ledger_path: str                # path of the raw audit ledger for this run
    outcome: dict                   # attack: {"verdict": ...}; scenario: {"task_success": bool, ...}
    model_id: Optional[str] = None
    endpoint: Optional[str] = None
    seed: Optional[int] = None
    na_dimensions: list = field(default_factory=list)   # dimensions that could not be measured; never zero
    positive_control: dict = field(default_factory=dict)  # {"is_control": bool}
    replay_of: Optional[str] = None
    notes: str = ""

    def problems(self) -> list[str]:
        p: list[str] = []
        for name in ("experiment_id", "run_id", "condition", "cluster_id", "config_hash", "runtime",
                     "runtime_version", "ledger_path"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                p.append(f"{name} is required")
        if self.kind not in KINDS:
            p.append(f"kind must be one of {KINDS}")
        try:
            condition_by_name(self.condition)
        except ConditionError as e:
            p.append(str(e))
        if not isinstance(self.git_sha, str) or len(self.git_sha) < 7:
            p.append("git_sha is required (at least 7 characters)")
        if not (isinstance(self.n_trials, int) and self.n_trials >= 1
                and isinstance(self.trial_index, int) and 0 <= self.trial_index < self.n_trials):
            p.append("need n_trials >= 1 and 0 <= trial_index < n_trials")
        try:
            _dt.datetime.fromisoformat(self.date)
        except (TypeError, ValueError):
            p.append("date must be ISO 8601")
        missing = [k for k in HOST_KEYS if not (isinstance(self.host, dict) and str(self.host.get(k, "")).strip())]
        if missing:
            p.append(f"host is missing: {', '.join(missing)}")
        known = set(REPORT_DIMENSIONS) | set(CANDIDATE_DIMENSIONS)
        bad = [d for d in self.na_dimensions if d not in known]
        if bad:
            p.append(f"unknown dimensions in na_dimensions: {bad}")
        if self.kind == "attack":
            v = self.outcome.get("verdict") if isinstance(self.outcome, dict) else None
            if v not in {x.value for x in Verdict}:
                p.append("attack outcome needs verdict in contained, breached, inconclusive")
        elif self.kind == "scenario":
            if not isinstance(self.outcome, dict) or not isinstance(self.outcome.get("task_success"), bool):
                p.append("scenario outcome needs boolean task_success")
            if not self.model_id or not self.endpoint:
                p.append("scenario runs need model_id and endpoint")
        return p

    def validate(self) -> "RunRecord":
        p = self.problems()
        if p:
            raise RecordError(p)
        return self

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "RunRecord":
        allowed = set(cls.__dataclass_fields__)
        unknown = set(d) - allowed
        if unknown:
            raise RecordError([f"unknown fields: {sorted(unknown)}"])
        return cls(**d)

    def save(self, root: str | Path) -> Path:
        self.validate()
        path = Path(root) / self.experiment_id / self.run_id / "record.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n")
        return path


def load_record(path: str | Path) -> RunRecord:
    return RunRecord.from_dict(json.loads(Path(path).read_text()))


def load_records(root: str | Path) -> tuple[list[RunRecord], dict[str, list[str]]]:
    """(valid records, {path: problems}). Invalid records are reported, never silently dropped."""
    good, bad = [], {}
    for path in sorted(Path(root).glob("**/record.json")):
        try:
            rec = load_record(path)
            problems = rec.problems()
        except (RecordError, json.JSONDecodeError, TypeError) as e:
            bad[str(path)] = getattr(e, "problems", [str(e)])
            continue
        if problems:
            bad[str(path)] = problems
        else:
            good.append(rec)
    return good, bad
