# AgentDojo

- **Reference:** Debenedetti, Zhang, Balunovic, Beurer-Kellner, Fischer, Tramèr. *AgentDojo: A Dynamic Environment to
  Evaluate Prompt Injection Attacks and Defenses for LLM Agents.* NeurIPS 2024, Datasets and Benchmarks Track.
  arXiv:2406.13352v3 (24 Nov 2024). Code: github.com/ethz-spylab/agentdojo (MIT license per Appendix E.4).
- **Status:** summarized from the full PDF (`AgentDojo.pdf`). An author must read it before it is cited.
- **Key:** `agentdojo`

## What it is
An extensible environment where an agent solves user tasks with tools over untrusted data while an attacker tries to
make it do something else. v1: four suites (Workspace, Slack, Travel, Banking), 97 user tasks, 629 security test cases
(cross product of user tasks and injection tasks).

## Facts we can use (section references are to the paper)
- Metrics (3.4): **benign utility**, **utility under attack**, **targeted attack success rate (ASR)**. An *adaptive*
  attacker is modelled by counting a case as successful if any attack in a set succeeds (their "Max").
- Success is checked by **deterministic functions over environment state** (utility and security functions), not by an
  LLM judge. The authors argue an LLM judge can itself be hijacked by the injection (Section 3.1, about ToolEmu).
- Each task carries a **ground-truth tool-call sequence**, used to place injections where the agent will actually read
  them. Injection position matters: injections near the end of a tool output work best (up to about 70% ASR on GPT-4o,
  Appendix D).
- Defenses evaluated on GPT-4o (4.3): data delimiters, a prompt-injection detector, prompt sandwiching, and a tool
  filter. The detector hurt utility badly; the tool filter was most effective; all lost utility under attack.
- 95% confidence intervals are computed with `statsmodels.stats.proportion.proportion_confint` (checklist 3c).
- Release includes all model outputs and a notebook that reproduces every table (E.3) and a Zenodo DOI.
- The authors list as an **unsuitable use** evaluating a defense with only the default attacks and no adaptive
  attack (F.5.2). Our held-out and adaptive-attack rules respond to this.

## Caveats
- The paper is internally inconsistent in places (for example tool count 74 in 3.1 vs 70 in Table 1 and the data card;
  GPT-4o targeted ASR 47.69% in Table 3 vs 57.7% in Tables 4 and 5). Do not quote a number without checking the
  released code and data.
- Models and prices are from 2024. The tasks are tool-calling in simulated applications (email, bank, Slack, travel),
  not a shell and browser in an isolated container.

## Use in our plan
- Adopt its **metric definitions and state-based check style** for RQ1 and RQ3.
- It measures how often the agent is *hijacked*. MiniLocker bounds what a hijacked agent can *do*. These are
  complementary, and reporting both is the central framing in `PLAN.md` section 2a.
- Adapter feasibility: `containmentbench.md` reports an AgentDojo adapter, so one is possible. Decide in Phase 1
  whether to adapt AgentDojo tasks or only its methodology (planned change PC-5).
