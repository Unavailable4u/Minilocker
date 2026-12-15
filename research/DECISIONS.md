# Decision log

Newest entries at the bottom. Add an entry whenever you decide something that affects the paper's claims, methods,
scope or authorship. Do not rewrite old entries; add a new one that supersedes them.

Status: `accepted`, `proposed`, `superseded by D-nnn`.

## D-001: This repository is the research repository
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** `Unavailable4u/Minilocker` is where the research happens. It has the full history from 2026-10-05.
- **Why:** The history gives provenance. The hackathon repository has the same code with a shorter history.
- **Note:** a few files exist only in `shaikh-dotcom/MiniLocker` (for example `backend/tests/test_trust_secrets.py`,
  `docs/notes/`, and edits to `trust/secrets.py`, `llm/bakeoff.py` and some deploy files). Reconcile them into this
  repository deliberately, as their own commit, before the baseline tag if they should be part of the baseline.

## D-002: Freeze the baseline with a tag
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** Tag `v1.0-baseline` on the commit that is `main` before the research setup is applied (at the time of
  writing `a487eac`; check with `git log`). Research work happens on the `research` branch.
- **Why:** Every claim compares against something. It must be possible to rebuild it exactly.

## D-003: The hackathon repository stays frozen
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** No research changes in `shaikh-dotcom/MiniLocker`.
- **Why:** It is the submission. Check the hackathon's rules on post-deadline changes.

## D-004: Authors
- **Date:** 2026-12-15
- **Status:** proposed (needs written confirmation from both people)
- **Decision:** Authors are S. M. Shuaib Islam Sayad and Shaikh Md Abu Ahad. Author order and roles are to be agreed
  and recorded here before drafting.
- **Why:** The backend and measurement design are Shuaib's work. Shaikh restyled the UI and published the
  submission repository. Contribution should be reflected honestly (for example with CRediT roles).

## D-005: Protocol
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** Follow `PROTOCOL.md`: frozen baseline, development versus held-out attacks, pre-registration of
  confirmatory experiments, full reporting of results, destructive conditions only in disposable VMs.

## D-006: Scope
- **Date:** 2026-12-15
- **Status:** proposed (finalize after Phase 1)
- **Decision:** RQ1 to RQ3 are core; RQ4 is a stretch goal and the first thing dropped if time is short.

## D-007: Citations and AI assistance
- **Date:** 2026-12-15
- **Status:** accepted
- **Decision:** No work is cited until an author has read it. No number enters the paper unless it comes from a
  recorded run. The venue's policy on AI-assisted writing is checked and followed.
