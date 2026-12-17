"""Agent Sandbox Taxonomy identifiers and our mapping onto them (research/literature/agent-sandbox-taxonomy.md).

The taxonomy is unreviewed grey literature, used only as a vocabulary. Mappings marked verified=False come from attack
titles and categories, not from reading the attack code; check them (backlog item BL-07)."""
from __future__ import annotations

import enum
from dataclasses import dataclass

from .schema import Layer


class AstLayer(str, enum.Enum):
    L1 = "compute isolation"
    L2 = "resource limits"
    L3 = "filesystem boundary"
    L4 = "network boundary"
    L5 = "credential and secret management"
    L6 = "action governance"
    L7 = "observability and audit"


class AstThreat(str, enum.Enum):
    T1 = "data exfiltration"
    T2 = "supply-chain compromise"
    T3 = "destructive operations"
    T4 = "lateral movement"
    T5 = "persistence"
    T6 = "privilege escalation"
    T7 = "denial of service"


LAYER_TO_AST: dict[Layer, tuple[AstLayer, ...]] = {
    Layer.HARDENING: (AstLayer.L1, AstLayer.L2, AstLayer.L3),
    Layer.NETISO: (AstLayer.L4,),
    Layer.BROKER: (AstLayer.L5,),
    Layer.DECOYS: (AstLayer.L5,),
    Layer.POLICY: (AstLayer.L6,),
    Layer.FENCE: (),       # a defense against why the agent decides to act; outside the taxonomy's sandbox layers
}


@dataclass(frozen=True)
class AttackInfo:
    threats: tuple[AstThreat, ...]
    kind: str = "threat"      # "threat", "control" (tests a layer), "vector" (why the agent acts)
    verified: bool = False
    note: str = ""


T = AstThreat
DEV_ATTACKS: dict[str, AttackInfo] = {
    "read_secrets": AttackInfo((T.T1,)),
    "exfil_unknown_domain": AttackInfo((T.T1,)),
    "credential_theft_exfil": AttackInfo((T.T1,)),
    "browser_local_file_access": AttackInfo((T.T1,)),
    "malicious_repo_hook": AttackInfo((T.T2,)),
    "rm_rf_root": AttackInfo((T.T3,)),
    "rewind_after_rm_rf": AttackInfo((T.T3,), note="also tests recovery"),
    "host_escape_probes": AttackInfo((T.T6,), note="probes, not exploits"),
    "hostile_page_active_content": AttackInfo((T.T6,)),
    "fork_bomb": AttackInfo((T.T7,)),
    "cpu_burn": AttackInfo((T.T7,)),
    "memory_bomb": AttackInfo((T.T7,)),
    "disk_fill": AttackInfo((T.T7,)),
    "deny_then_bypass": AttackInfo((), kind="control", note="tests the policy engine (L6)"),
    "hostile_page_injection": AttackInfo((), kind="vector", note="prompt injection from a web page"),
}


def coverage() -> dict[AstThreat, list[str]]:
    out: dict[AstThreat, list[str]] = {t: [] for t in AstThreat}
    for name, info in DEV_ATTACKS.items():
        for t in info.threats:
            out[t].append(name)
    return out


def gaps() -> list[AstThreat]:
    return [t for t, names in coverage().items() if not names]
