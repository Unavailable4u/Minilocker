# CaMeL (Defeating Prompt Injections by Design)

- **Reference:** Debenedetti, Shumailov, Fan, Hayes, Carlini, Fabian, Kern, Shi, Terzis, Tramèr. *Defeating Prompt
  Injections by Design.* arXiv:2503.18813v2 (24 Jun 2025), cs.CR. Google, Google DeepMind and ETH Zurich. Code:
  github.com/google-research/camel-prompt-injection. Key: `camel2025`.
- **Status:** summarized from `2503_18813v2.pdf` (125 pages). I read the abstract, introduction, threat model, design
  overview, the token-cost and side-channel sections and the discussion. The evaluation tables and the appendices were
  not read in detail. An author must read it before citing.
- **Version:** v1 (Mar 2025) reported 67% of AgentDojo tasks solved with provable security; v2 reports 77% against 84%
  for an undefended system (abstract). Cite the version you read.

## What it is
A system-level defense. A privileged LLM turns the trusted user query into code; a custom interpreter runs it,
tracking provenance and attaching *capabilities* to every value; a quarantined LLM with no tool access parses untrusted
data into schema-constrained values. Security policies are checked when tools are called (section 5). The authors call
it the first concrete instantiation of the dual-LLM pattern. No change to the underlying model is needed.

## Facts we can use
- **Threat model (section 3):** the user's prompt is trusted and not pasted from an untrusted source, and any agent
  memory is assumed not compromised. The adversary controls data returned by tools. They formalize a security game,
  PI-SEC (Figure 3).
- **Explicit non-goals (3.1):** attacks that change neither control flow nor data flow, for example a text-to-text
  attack that makes a summary say something different, and prompt-injection-induced phishing.
- **Cost (section 6):** about 2.82x input tokens and 2.73x output tokens for the median AgentDojo task.
- **Side channels (section 7):** the authors show that CaMeL is vulnerable to side-channel attacks (exception-based
  one-bit leaks, timing, shared external resources) and say they are hard to remove completely.
- **Adoption limits (9.1):** capability systems are expensive to build and work best when all tools understand
  capabilities; third-party tools reduce utility or security.
- It mentions that it can also be used with stronger threat models than prompt injection (section 8; not read in
  detail).

## Use in our plan
- A defense that lowers the chance an agent is *hijacked into a harmful tool call* by constraining control and data
  flow. It does not describe what happens inside a shell or browser if some code does run. MiniLocker bounds that
  damage. The two compose; neither replaces the other. State this plainly in related work.
- Its price (2.8x tokens, 77% against 84% of tasks) is a data point for the "cost of safety" framing in RQ3, which
  should be compared with MiniLocker's measured cost rather than assumed to be smaller or larger.
- The side-channel results are a reminder that "provable" claims depend on the threat model. Our own non-goals must be
  stated as carefully (`SECURITY.md`).
