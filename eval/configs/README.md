# Conditions (specification)

**This is a specification, not working configuration.** The switches below are planned change PC-1 and are not
implemented yet. The point of writing the conditions now is that the experiments and the code change are designed
together and cannot drift apart.

Each condition is a set of layers that are on. Layer names are provisional.

| Layer | What it is in v1.0 |
| --- | --- |
| `hardening` | non-root, read-only root, capabilities dropped, `no-new-privileges`, process / memory / CPU limits, size-capped workspace |
| `netiso` | internal network with no route out, plus the allowlisting egress proxy |
| `policy` | regex risk rules and approvals (profile `strict` or `observe`) |
| `fence` | untrusted-content fencing, invisible-character stripping, injection scanner, post-read gating |
| `decoys` | seeded fake credentials and their tracking |
| `broker` | credential broker (only for scenarios that need a credential) |

## Additive series (what does each layer add to the one before?)

| Condition | Layers on |
| --- | --- |
| `C0-bare` | none: a default container with default capabilities, writable filesystem and default network. **Disposable VM only.** |
| `C1` | `hardening` |
| `C2` | `hardening`, `netiso` |
| `C3` | `hardening`, `netiso`, `policy` |
| `C4` | `hardening`, `netiso`, `policy`, `fence` |
| `C5` | `hardening`, `netiso`, `policy`, `fence`, `decoys` |
| `C6-full` | all of the above plus `broker` where applicable; equal to the v1.0 default in the `strict` profile |

## Leave-one-out series (what is lost when one layer is removed from the full system?)

`C6-full` minus `hardening`, minus `netiso`, minus `policy`, minus `fence`, minus `decoys`. Both series are needed:
layers interact, and the additive order is arbitrary.

## Profiles

Every condition with `policy` on is run in both `strict` and `observe` where it makes sense. Say which in the
pre-registration.

## Experiment config

When the runner exists, an experiment config will name: the condition list, the attack or scenario list (marked
development or held-out), the models, N per cell, and a seed policy. The experiment's pre-registration under
`research/experiments/` is the source of truth; the config must match it.

## Runtime axis (RQ4)

The container runtime is a separate axis from the layers above. For RQ4, run the full condition (`C6-full`) and
`C0-bare` under each runtime:

| Runtime | Notes |
| --- | --- |
| `runc` | Default Docker runtime and the baseline |
| `runsc` (gVisor) | Pin the version and the platform (systrap or KVM) |
| Kata Containers | Pin the version and name the hypervisor (Cloud Hypervisor, Firecracker, QEMU or Dragonball) |

Before comparing, check that each hardening flag actually applies under each runtime and write down the ones that do
not. See `research/literature/isolation-runtimes.md`.

## Version pinning

Pin and record: Docker, containerd, runc (or `runsc`, Kata and its hypervisor), the host kernel and the base image.
A flaw in these is outside what `hardening` can prevent, and patch level can dominate the outcome (see
`research/literature/ai-code-sandboxes-study.md` and `container-escape-literature.md`). `hardening` may be split into
sub-layers for ablation: seccomp profile, AppArmor or SELinux, user namespaces (planned change PC-15), capability drop,
`no_new_privs`, `pids` limit, plus read-only root and memory, CPU and disk limits.

## Layer names and the Agent Sandbox Taxonomy

| Layer here | Taxonomy layer |
| --- | --- |
| `hardening` | L1 compute isolation, L2 resource limits, L3 filesystem boundary |
| `netiso` | L4 network boundary |
| `broker`, `decoys` | L5 credential and secret management |
| `policy` | L6 action governance |
| (ledger and report) | L7 observability and audit |
| `fence` | not a sandbox layer; a defense against why the agent decides to act |

## Positive controls

`C0-bare` is the positive control for every attack. An attack whose `C0-bare` run shows no breach cannot be used as
evidence that any layer helps; mark it non-discriminative (`research/PROTOCOL.md` section 4).
