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
