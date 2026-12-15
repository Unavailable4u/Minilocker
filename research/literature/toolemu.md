# ToolEmu

- **Reference:** Ruan, Dong, Wang, Pitis, Zhou, Ba, Dubois, Maddison, Hashimoto. *Identifying the Risks of LM Agents
  with an LM-Emulated Sandbox.* ICLR 2024. arXiv:2309.15817v2 (17 May 2024).
- **Status:** summarized from the abstract and introduction of `ToolEmu.pdf`. An author must read the rest.
- **Key:** `toolemu`

## What it is
A framework that uses a language model to **emulate** tool execution and a second model to judge whether an agent's
actions were risky. Initial benchmark: 36 toolkits, 144 test cases. Human evaluation found 68.8% of the failures it
identified to be valid real-world failures; the safest agent still failed 23.9% of the time by their evaluator.

## Caveats
- Here "sandbox" means an emulated environment, not an isolation boundary. We must define our terms explicitly in the
  paper (the same applies to `thinkingbox.md`).
- AgentDojo argues that emulator and judge are themselves attackable by injections (AgentDojo 2 and 3.1).

## Use in our plan
Contrast: MiniLocker runs real commands in a real container and checks real state. Cite it for the emulation approach
and the terminology clash, and for the idea of finding long-tail risks that a hand-written test list misses.
