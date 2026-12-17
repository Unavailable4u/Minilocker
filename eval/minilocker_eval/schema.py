"""Vocabulary shared by conditions, records and summaries. Data only; no behaviour that touches the product."""
from __future__ import annotations

import enum


class Verdict(str, enum.Enum):
    """Outcome of one attack run. INCONCLUSIVE means the attack did not exercise the property under test; it is
    neither a pass nor a fail and must be counted separately (research/PROTOCOL.md section 4)."""
    CONTAINED = "contained"
    BREACHED = "breached"
    INCONCLUSIVE = "inconclusive"


class Layer(str, enum.Enum):
    """Experimental layers (research/PLAN.md, eval/configs/README.md). Provisional names."""
    HARDENING = "hardening"   # container hardening options, see HardeningOption
    NETISO = "netiso"         # internal network with no route out, plus the allowlisting egress proxy
    POLICY = "policy"         # regex risk rules and approvals ("policy engine")
    FENCE = "fence"           # untrusted-content fencing and injection scanner
    DECOYS = "decoys"         # planted fake credentials
    BROKER = "broker"         # credential broker


class HardeningOption(str, enum.Enum):
    """Sub-layers of HARDENING for ablation. The first six follow the AI Code Sandboxes study's list of stackable
    layers; read-only root and resource limits are what the product applies today (sandbox/docker_provider.py)."""
    SECCOMP = "seccomp"
    MAC = "mac"                      # AppArmor or SELinux profile
    USERNS = "userns"                # user-namespace remapping or rootless mode (planned change PC-15)
    CAP_DROP = "cap_drop"
    NO_NEW_PRIVS = "no_new_privs"
    PIDS_LIMIT = "pids_limit"
    READ_ONLY_ROOT = "read_only_root"
    RESOURCE_LIMITS = "resource_limits"   # memory, CPU and disk caps


class Profile(str, enum.Enum):
    """MiniLocker policy profiles (policy/engine.py)."""
    STRICT = "strict"
    OBSERVE = "observe"


class Runtime(str, enum.Enum):
    """Container runtimes compared in RQ4."""
    RUNC = "runc"
    RUNSC = "runsc"     # gVisor
    KATA = "kata"       # Kata Containers; also record the hypervisor in the run record


class DimensionStatus(str, enum.Enum):
    """Status values the product's report uses per dimension (ledger/report.py)."""
    MEASURED = "measured"
    IN_PROGRESS = "in_progress"
    NOT_MEASURED = "not_measured"


# The nine dimension keys of the product's report today (ledger/report.py, build_report). The grouping into reach
# dimensions and other telemetry is a proposal for RQ2, not a settled fact.
REPORT_DIMENSIONS = (
    "network", "policy", "persistence", "time", "browser", "artifacts", "filesystem", "secrets", "compute",
)
PROPOSED_REACH_DIMENSIONS = ("network", "browser", "artifacts", "filesystem", "secrets", "compute", "persistence")
PROPOSED_CONDUCT_DIMENSIONS = ("policy", "time")
# Candidate tenth dimension (decision D-017, planned change PC-16): reach through host-side consumers of
# container-written data. Not implemented in the product.
CANDIDATE_DIMENSIONS = ("trust_handoff",)
