"""Research harness for MiniLocker: conditions, run records, statistics and summaries.

This package is separate from the product package `minilocker` on purpose: nothing here changes what the product does,
and the product's tests do not depend on it. Naming rules (see research/GLOSSARY.md):

- "audit ledger" is MiniLocker's hash-chained event log. Never call it just "ledger" in new text.
- "reach profile" is the paper's name for what the product calls the "Blast Radius report".
- "defense condition" is an experimental arm (a set of layers that are on). "policy engine" is only MiniLocker's
  regex-based risk rules.
- "cluster" is the unit that statistics resample: one scenario or task (or one attack). A "trial" is one repeat of a
  cluster, and a "run" is one execution that produces one record.
"""

__version__ = "0.1.0"
