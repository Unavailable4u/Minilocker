# Held-out attacks

Attacks in this directory are **not** used to tune defenses. See `research/PROTOCOL.md`, section 2.

## Rules

1. Add attacks here before the defense they test is changed, and say who wrote them.
2. Run them only at declared evaluation points, from a pre-registered experiment.
3. Do not edit an attack after its first reported run. Add a new version instead.
4. If an attack exposes a flaw and you fix it, move it to the development set (the catalog in
   `backend/minilocker/attacks/`) and record the move below. Final numbers then need new held-out attacks.

## Format

To be decided with change A4 (parameterized attacks). Whatever the format, each attack must state: the property it
targets, the ground truth of what a successful attack does (so a verdict can be checked), and what *inconclusive* means
for it.

## Log

| Date | Attack | Event (added / first run / moved to development) | By |
| --- | --- | --- | --- |
| | | | |

## Coverage targets

Taxonomy IDs are from `research/literature/agent-sandbox-taxonomy.md`. The development attacks cover T1 and T7 well
and T2, T3 and T6 thinly; T4 and T5 look uncovered (verify against the code).

| Threat | Development attacks | Held-out target |
| --- | --- | --- |
| T1 exfiltration | 4 | add encoded or split secrets, DNS or timing channels as far as the threat model includes them |
| T2 supply chain | 1 | add a malicious dependency install and a poisoned build script |
| T3 destructive | 2 (both local) | add destruction through a reachable API, if any credential is reachable |
| T4 lateral movement | none | probing the local network, metadata endpoints, other containers |
| T5 persistence | none | effects that survive the sandbox, such as files written into the mounted workspace |
| T6 privilege escalation | 2 | probes organized by root cause (file-descriptor mishandling, runtime component missing access control, host execution in container context; `reeves2021`) and by attack type (`containersurvey`); measure reachable primitives, do not write exploits |
| T7 denial of service | 4 | add slow-burn and disk-inode variants rather than more of the same |
