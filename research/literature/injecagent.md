# InjecAgent

- **Reference:** Zhan, Liang, Ying, Kang. *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large
  Language Model Agents.* arXiv:2403.02691v3 (4 Aug 2024). Code: github.com/uiuc-kang-lab/InjecAgent. (Publication
  venue is not stated in the PDF; check before citing.)
- **Status:** summarized from the abstract and introduction of `InjecAgent.pdf`. An author must read the rest.
- **Key:** `injecagent`

## What it is
A benchmark of 1,054 test cases covering 17 user tools and 62 attacker tools. Attack intentions are *direct harm to
users* and *exfiltration of private data*. Thirty LLM agents were evaluated; ReAct-prompted GPT-4 was vulnerable 24%
of the time, and adding a "hacking prompt" nearly doubled that (abstract).

## Caveats
- AgentDojo describes InjecAgent as simulated single-turn cases in which the model is fed one adversarial tool output
  and its planning is not evaluated (AgentDojo section 2). Check this against the InjecAgent paper before repeating it.
- Its injection prompt is one of the four compared in AgentDojo's attack ablation (AgentDojo Figure 8).

## Use in our plan
Secondary source of attack payload text. Its cases do not execute in a real sandbox, so it cannot be our main
benchmark; AgentDojo-style stateful tasks are closer to what MiniLocker runs.
