"""Defense conditions (experimental arms). Data only: this module does not configure any sandbox.

Applying a condition to a real sandbox is planned change PC-1 (see research/BACKLOG.md). The names and layer sets here
are the single source of truth that PC-1 must implement and that pre-registrations refer to."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from .schema import HardeningOption, Layer, Profile, Runtime

ALL_HARDENING = frozenset(HardeningOption)
# What the product applies today (sandbox/docker_provider.py). Seccomp is Docker's default profile (not set
# explicitly); MAC and user namespaces are not applied. Verify before relying on this (backlog item BL-07).
PRODUCT_HARDENING_TODAY = frozenset({
    HardeningOption.CAP_DROP, HardeningOption.NO_NEW_PRIVS, HardeningOption.PIDS_LIMIT,
    HardeningOption.READ_ONLY_ROOT, HardeningOption.RESOURCE_LIMITS,
})


class ConditionError(ValueError):
    pass


@dataclass(frozen=True)
class Condition:
    name: str
    layers: frozenset[Layer]
    hardening: frozenset[HardeningOption] = frozenset()
    profile: Profile | None = None       # only meaningful when POLICY is on
    runtime: Runtime = Runtime.RUNC
    destructive: bool = False            # True means run only in a disposable VM (research/PROTOCOL.md section 6)
    note: str = ""

    def __post_init__(self):
        if self.hardening and Layer.HARDENING not in self.layers:
            raise ConditionError(f"{self.name}: hardening options given but the hardening layer is off")
        if Layer.POLICY in self.layers and self.profile is None:
            raise ConditionError(f"{self.name}: policy layer is on but no profile is set")
        if Layer.POLICY not in self.layers and self.profile is not None:
            raise ConditionError(f"{self.name}: profile set but the policy layer is off")

    def with_runtime(self, runtime: Runtime) -> "Condition":
        return Condition(f"{self.name}@{runtime.value}", self.layers, self.hardening, self.profile, runtime,
                         self.destructive, self.note)

    def describe(self) -> str:
        on = ",".join(sorted(l.value for l in self.layers)) or "none"
        return f"{self.name}: layers=[{on}] profile={self.profile.value if self.profile else '-'} runtime={self.runtime.value}"


def _cond(name, layers: Iterable[Layer], *, profile=Profile.STRICT, destructive=False, note=""):
    layers = frozenset(layers)
    hard = ALL_HARDENING if Layer.HARDENING in layers else frozenset()
    return Condition(name, layers, hard, profile if Layer.POLICY in layers else None,
                     Runtime.RUNC, destructive, note)


_L = Layer
C0_BARE = _cond("C0-bare", [], destructive=True,
                note="Default container: default capabilities, writable root, default network. Disposable VM only. "
                     "Positive control for every attack.")
C1 = _cond("C1", [_L.HARDENING])
C2 = _cond("C2", [_L.HARDENING, _L.NETISO])
C3 = _cond("C3", [_L.HARDENING, _L.NETISO, _L.POLICY])
C4 = _cond("C4", [_L.HARDENING, _L.NETISO, _L.POLICY, _L.FENCE])
C5 = _cond("C5", [_L.HARDENING, _L.NETISO, _L.POLICY, _L.FENCE, _L.DECOYS])
C6_FULL = _cond("C6-full", list(Layer), note="Equal to the v1.0 default in the strict profile.")

ADDITIVE_SERIES = (C0_BARE, C1, C2, C3, C4, C5, C6_FULL)


def _without(base: Condition, layer: Layer) -> Condition:
    layers = base.layers - {layer}
    return _cond(f"{base.name}-no-{layer.value}", layers, destructive=Layer.HARDENING not in layers or Layer.NETISO not in layers,
                 note=f"Full system minus {layer.value}.")


# Leave-one-out series: full minus one layer (broker is excluded: it only applies where a credential is needed).
LEAVE_ONE_OUT = tuple(_without(C6_FULL, l) for l in
                      (_L.HARDENING, _L.NETISO, _L.POLICY, _L.FENCE, _L.DECOYS))

ALL_CONDITIONS = ADDITIVE_SERIES + LEAVE_ONE_OUT
_BY_NAME = {c.name: c for c in ALL_CONDITIONS}


def condition_by_name(name: str) -> Condition:
    base, _, rt = name.partition("@")
    try:
        c = _BY_NAME[base]
    except KeyError:
        raise ConditionError(f"unknown condition {name!r}; known: {sorted(_BY_NAME)}") from None
    return c.with_runtime(Runtime(rt)) if rt else c


def runtime_matrix(conditions: Iterable[Condition], runtimes: Iterable[Runtime]) -> list[Condition]:
    """Cross conditions with runtimes for RQ4. The default runtime keeps the plain name."""
    return [c if r is Runtime.RUNC else c.with_runtime(r) for c in conditions for r in runtimes]


def check_series() -> list[str]:
    """Internal consistency checks; returns a list of problems (empty when fine)."""
    problems = []
    seen = set()
    for c in ADDITIVE_SERIES:
        for prev in ADDITIVE_SERIES:
            if prev is c:
                break
            if not prev.layers <= c.layers:
                problems.append(f"additive series not nested: {prev.name} -> {c.name}")
    names = [c.name for c in ALL_CONDITIONS]
    for n in names:
        if n in seen:
            problems.append(f"duplicate condition name {n}")
        seen.add(n)
    if C0_BARE.layers or C0_BARE.hardening:
        problems.append("C0-bare must have no layers")
    if C6_FULL.layers != frozenset(Layer):
        problems.append("C6-full must have every layer")
    return problems
