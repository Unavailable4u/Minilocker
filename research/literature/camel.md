# CaMeL (Defeating Prompt Injections by Design)

- **Reference:** Debenedetti, Shumailov, Fan, Hayes, Carlini, Fabian, Kern, Shi, Terzis, Tramèr. *Defeating Prompt
  Injections by Design.* arXiv:2503.18813 (v1 24 Mar 2025; v2 24 Jun 2025). Code:
  github.com/google-research/camel-prompt-injection.
- **Status:** **not obtained.** The file uploaded as `CaMeL.pdf` is a different paper (see below). Facts here come from
  the arXiv abstract page and other pages found by search, not from the paper itself.
- **Key:** `camel2025`

## Wrong file
`CaMeL.pdf` is *CAMEL: Communicative Agents for "Mind" Exploration of Large Language Model Society* (Li et al., KAUST,
NeurIPS 2023, arXiv:2303.17760), a multi-agent role-playing framework. It shares a name with the security paper but is
unrelated. Do not cite it for our purposes. **Action:** obtain arXiv:2503.18813 and replace the note below with one
written from the full text.

## What the search results say (verify against the paper)
- A defense that extracts control flow and data flow from the trusted user query, so untrusted data cannot change the
  program flow, and attaches *capabilities* to values to restrict data flows (abstract, v1).
- Evaluated on AgentDojo. The abstract of **v1** reports 67% of tasks solved with provable security; the abstract of
  **v2** reports 77% (compared with 84% for an undefended system). Cite the version you read.
- It uses a privileged LLM and a quarantined LLM and a custom Python interpreter that enforces policies at tool-call
  time.

## Use in our plan
System-level defense category in related work. It lowers the chance that the agent is hijacked into a harmful tool
call; MiniLocker limits what a hijacked agent can do. Composition of the two is a natural discussion point.
