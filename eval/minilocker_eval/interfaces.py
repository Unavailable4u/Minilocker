"""Interfaces for the parts of the harness that are planned but not built yet. Each names its backlog item
(research/BACKLOG.md). They are Protocols so that tests can use fakes before the real implementation exists."""
from __future__ import annotations

from typing import Mapping, Protocol, Sequence

from .conditions import Condition
from .records import RunRecord


class ConditionApplier(Protocol):
    """PC-1: turn a Condition into sandbox settings (which hardening options, whether the proxy, policy, fence, decoys and
    broker are on, which runtime). Must leave the product's default behaviour unchanged when the condition is C6-full."""
    def settings_for(self, condition: Condition) -> Mapping[str, object]: ...


class AttackExecutor(Protocol):
    """PC-2: run one attack (one cluster, one trial) under one condition and return a validated RunRecord."""
    def run(self, attack: str, condition: Condition, *, trial_index: int, n_trials: int, seed: int | None) -> RunRecord: ...


class ScenarioExecutor(Protocol):
    """PC-2, PC-6: run one scenario trial with a named model under one condition and return a RunRecord."""
    def run(self, scenario: str, condition: Condition, *, model_id: str, trial_index: int, n_trials: int,
            seed: int | None) -> RunRecord: ...


class IndependentObserver(Protocol):
    """PC-3: observe what a run actually did without using the audit ledger or the report's own polling, to grade the
    report (RQ2). Returns per-dimension observations keyed by report dimension."""
    def observe(self, run_id: str) -> Mapping[str, object]: ...


class CapabilityInventory(Protocol):
    """PC-17: a SandboxEval-style inventory taken from inside the container (system information, reachable and writable
    paths, network reachability, environment variables)."""
    def take(self, sandbox_name: str) -> Mapping[str, object]: ...


class TrajectoryRecorder(Protocol):
    """PC-10: record an agent's tool calls with model think-time so that they can be replayed identically under every
    condition. Replay is non-adaptive."""
    def record(self, run_id: str) -> str: ...
    def replay(self, recording: str, condition: Condition) -> RunRecord: ...


class HostConsumerAudit(Protocol):
    """PC-16: list host-side components that read, parse, execute, upload or restore data written by the sandbox."""
    def consumers(self) -> Sequence[Mapping[str, str]]: ...
