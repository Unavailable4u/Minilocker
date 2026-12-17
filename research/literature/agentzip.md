# AgentZip (memory compression for high-fanout agent sandboxes)

- **Reference:** Li, Xu, Zhang, Yu, Sun, Mai, Xie (HKUST). *Memory Compression for High-Fanout Agent Sandboxes.*
  arXiv:2609.11294v1 (10 Sep 2026), cs.AI. Key: `agentzip`.
- **Status:** summarized from the full PDF. An author must read it before citing.

## What it is
A systems paper, not a security paper. Sibling sandboxes cloned from one template (built on Zeroboot, which forks
Firecracker memory snapshots) are largely redundant in memory; AgentZip compresses them using template deltas and
shared dictionaries, schedules compression while sandboxes wait for the LLM, and prefetches pages on restore. Reported:
up to 8.7x lower sandbox-owned memory (abstract) at about 1.4x wall-time slowdown on its rollout workload.

## Facts and methods we can use
- **Trace replay:** each trace of tool actions with recorded LLM think-time is generated once and replayed
  identically across all configurations (section 5.3), giving a paired comparison free of model variance.
- **Paired baselines:** every result is a ratio against the same trace run with no compression (5.4, 5.5).
- Motivation relevant to experiment planning: with many concurrent sandboxes, host memory runs out before CPU because
  sandboxes spend much of their time blocked on model output (section 1).
- Sandbox interface: an E2B-compatible gateway, so E2B is a de facto interface for agent sandboxes (4.5).
- It namespaces dictionary and predictor state by tenant to avoid sharing across mutually untrusted users (4.5),
  a reminder that cross-sandbox sharing is an isolation concern.

## Use in our plan
- **Planned change PC-10 (record and replay):** record an agent's tool-call trajectory once and replay it under every
  ablation condition, to measure containment without LLM variance. Replay is non-adaptive (the agent cannot react to a
  block), so use it for containment and run live agents for utility.
- Budget host memory when running many sandboxes in parallel.
