# Design Patterns for Securing LLM Agents against Prompt Injections

- **Reference:** Beurer-Kellner, Buesser, Creţu, Debenedetti, Dobos, Fabian, Fischer, Froelicher, Grosse, Naeff,
  Ozoani, Paverd, Tramèr, Volhejn. arXiv:2506.08837v3 (27 Jun 2025).
- **Status:** summarized from the full text (`Design_Patterns_for_Securing_LLM_Agents.pdf`). An author must read it.
- **Key:** `designpatterns`

## What it is
Six design patterns that constrain an agent *after* it has ingested untrusted input so that the input cannot trigger
consequential actions: action-selector, plan-then-execute, LLM map-reduce, dual LLM, code-then-execute and
context-minimization (section 3.1). Ten case studies (section 4). Its guiding principle: once an agent has ingested
untrusted input, it must be constrained so that input cannot trigger actions with negative side effects (section 3).

## Facts we can use
- It argues general-purpose agents are unlikely to get reliable guarantees from detection or training alone, and that
  application-specific agents built from these patterns are the realistic goal (sections 3 and 5).
- **Action sandboxing** is listed as a general best practice, separate from the six patterns, together with strict
  data formatting, user permissions and user confirmation (Appendix A).
- Case study 4.10 (software engineering agent) discusses three designs: user confirmation, action sandboxing, and a
  dual LLM with strict formatting. For sandboxing it says security "is enforced but also controlled by the design of
  the sandbox and the tools selected" and that usability is "significantly limited". That cost is stated
  qualitatively and not measured.

## Use in our plan
- MiniLocker is "action sandboxing" in this vocabulary; it does not change the agent's control flow. Positioning:
  complementary to these patterns, not a replacement.
- RQ3 puts numbers on the cost that case study 4.10 only describes.
