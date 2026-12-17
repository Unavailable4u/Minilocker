# MiniLocker research workspace

This directory turns MiniLocker from a hackathon project into the subject of a research paper. Everything that is
about *the research* (questions, protocol, plans, decisions, experiment records) lives under `research/`. Code that
runs experiments lives under `eval/`, and the manuscript lives under `paper/`. The product code in `backend/` and
`frontend/` stays where it is.

| File | What it is | Read it when |
| --- | --- | --- |
| [START_HERE.md](START_HERE.md) | One-page orientation: state of play, reading order, rules, how to run things | first, and after any break |
| [GLOSSARY.md](GLOSSARY.md) | Our terms, the literature's terms, name collisions, identifier namespaces | before writing text or code |
| [BACKLOG.md](BACKLOG.md) | Ordered tasks with owners and done-criteria | to decide what to do next |
| [CODEMAP.md](CODEMAP.md) | Where things are in the product, which layer they implement, where changes go | before touching `backend/` |
| [LOG.md](LOG.md) | Short log of work sessions | at the start and end of a session |
| [PLAN.md](PLAN.md) | Thesis candidate, research questions, hypotheses, phases and exit criteria | you want to know what we are trying to show |
| [PROTOCOL.md](PROTOCOL.md) | The rules every experiment follows (baseline, held-out attacks, pre-registration, reporting) | before you run anything you may report |
| [ARCHITECTURE_PLAN.md](ARCHITECTURE_PLAN.md) | Planned changes to MiniLocker, each tied to a research question and a weakness in `SECURITY.md` | before you change `backend/` for research |
| [RELATED_WORK.md](RELATED_WORK.md) | Literature tracker. Nothing in it is cited until an author has read it | while doing the literature review |
| [literature/](literature/README.md) | One working note per source, with facts, caveats and use in our plan | before citing or relying on any source |
| [DECISIONS.md](DECISIONS.md) | Dated log of decisions and why | whenever you decide something that affects the paper |
| [templates/EXPERIMENT_TEMPLATE.md](templates/EXPERIMENT_TEMPLATE.md) | Pre-registration and record for one experiment | before each experiment |
| [experiments/](experiments/README.md) | Index and records of experiments (exploratory and confirmatory) | to see what has been run |

Related: [`eval/`](../eval/README.md) (experiment harness, conditions, held-out attacks, results) and
[`paper/`](../paper/README.md) (outline and manuscript).

## Status

Phase 0 (setup) is done when this directory is merged. Everything marked *draft* in these files is a proposal to be
revisited after the literature review, not a result.

## Authors

S. M. Shuaib Islam Sayad and Shaikh Md Abu Ahad. Author order and each person's role (for example CRediT roles) are
to be agreed in writing before drafting starts, and recorded in [DECISIONS.md](DECISIONS.md).

## Two repositories

`Unavailable4u/Minilocker` (this one) is the research repository. `shaikh-dotcom/MiniLocker` is the Vultr Agent Rush
submission and is kept frozen. Do not make research changes there.
