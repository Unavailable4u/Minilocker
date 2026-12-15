# Agent Security is a Systems Problem

- **Reference:** Christodorescu, Fernandes, Hooda, Jha, Rehberger, Chaudhuri, Fu, Shams. *Agent Security is a Systems
  Problem.* arXiv:2605.18991v2 (20 May 2026), cs.CR; listed on neurips.cc for 2026. An earlier version appeared as
  *Systems Security Foundations for Agentic Computing*, arXiv:2512.01295 (Dec 2025). Key: `sysproblem`.
- **Status:** summarized from search results (abstract and conclusion pages) only; the full paper is not read. It is also
  cited as reference [1] of `sidekernel.md`. An author must obtain and read it.

## What the search results say (verify against the paper)
A position paper: treat the model as an untrusted component and enforce security properties at the system level. It
names three mechanisms: provable separation of instructions and data, verifiable least-privilege sandboxing and policy
generation, and information-flow control. It analyses eleven real attacks on agents.

## Use in our plan
Motivation and framing for the introduction: it supports our stance that the container, not the model, is the
trusted boundary. It lists research challenges, among them sandboxing policy generation, that we can cite as context.
