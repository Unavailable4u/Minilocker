# The Week of Sandbox Escapes (Pillar Security)

- **Reference:** Cohen, Lisichkin, Fogel. *The Week of Sandbox Escapes.* Pillar Security blog, 20 Jul 2026,
  www.pillar.security. Vendor research post, not peer reviewed. Key: `pillar2026`.
- **Status:** summarized from a full-page screenshot saved as an image-only PDF (`FireShot_Capture_043...pdf`, one page,
  no text layer). I read it by OCR and checked the findings table and the main diagram as images. I did not open the
  seven linked write-ups or the advisories. The advisory identifiers on the page were not verified.

## What it says
Over several months the authors report finding and reproducing sandbox escapes or boundary bypasses in coding-agent
products (Cursor, Codex CLI, Gemini CLI, Antigravity). In almost every case the agent did not break the sandbox; it
**wrote something that a trusted component outside the sandbox later ran, loaded, scanned or treated as safe.** The
page lists seven chains (a macOS profile with allow-by-default rules, a privileged local Docker socket reachable from
restricted agents, an edited virtualenv interpreter run by an unsandboxed extension, git metadata that slipped past
path rules and triggered execution through a helper, a command allowlist that trusted `git show` by name, a workspace
hook configuration that became command execution, and an editor task file the host later ran).

They group these into four failure modes: (1) deny-lists that lose to platform complexity, (2) workspace configuration
that is really executable code, (3) "safe" commands allowed by name rather than by actual invocation, and (4)
privileged local daemons outside the sandbox. Their central claim, in our words: an agent's blast radius is not its
process; it includes everything it can write that the host later trusts. They propose three layers of boundary (what
the agent process can run, what files it can write, what unsandboxed components later do with those files) and a list
of questions to ask any agentic system (for example which components read the agent's writes, and which execute code
outside the agent's policy).

## Caveats
- It is a vendor post from a company that sells an endpoint product; the findings concern developer-endpoint IDEs and
  CLIs, not server-side container sandboxes.
- Some vendor responses (as shown on the page) downgraded the severity of two reports as difficult to exploit.
- The notes and CVE or advisory identifiers must be checked against the primary advisories before any are cited.

## Why it matters to us
1. **Our measurement may be missing a dimension.** Reach through *host components that consume container-written
   data* is not what MiniLocker's current dimensions (files, network, credentials, compute) capture. If anything on the
   host reads, parses, executes, uploads or restores what the container wrote (reports, artifacts, snapshots, rewind,
   the ledger writer), that is a trust handoff and part of the real reach. Planned change PC-16 inventories these consumers;
   decision D-017 proposes a "trust handoff" dimension.
2. **Failure mode 3 matches a weakness we already know.** MiniLocker's policy engine is regex over command text, and
   `deny_then_bypass` exists for that reason. This supports hypothesis H1a (the policy layer adds little containment).
3. **Failure mode 4:** confirm that no privileged host socket (for example the Docker socket) is reachable from inside
   the sandbox (planned change PC-13).
4. **T5 (persistence) and T2 (supply chain) gaps** in our attack set: held-out cases should test written artifacts that a
   later trusted step could act on, once PC-16 identifies which steps exist.
5. Terminology: it also uses "blast radius", in a third sense (reach through trusted writes). We now know of three
   meanings in the literature. Define ours explicitly.
