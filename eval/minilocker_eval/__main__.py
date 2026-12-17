"""Command line: python -m minilocker_eval <conditions|coverage|validate DIR|summarize DIR>"""
from __future__ import annotations

import argparse
import sys

from . import conditions, summarize, taxonomy
from .records import load_records


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="minilocker_eval")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("conditions", help="list defense conditions and check the series")
    sub.add_parser("coverage", help="attack coverage by taxonomy threat, and gaps")
    v = sub.add_parser("validate", help="validate every record.json under DIR")
    v.add_argument("dir")
    s = sub.add_parser("summarize", help="attack and scenario tables from records under DIR")
    s.add_argument("dir")
    s.add_argument("--control", default="C0-bare")
    a = ap.parse_args(argv)

    if a.cmd == "conditions":
        for c in conditions.ALL_CONDITIONS:
            print(c.describe() + ("   [disposable VM only]" if c.destructive else ""))
        problems = conditions.check_series()
        print("series check:", "ok" if not problems else problems)
        return 1 if problems else 0
    if a.cmd == "coverage":
        for t, names in taxonomy.coverage().items():
            print(f"{t.name} {t.value}: {', '.join(names) or '(none)'}")
        print("gaps:", ", ".join(t.name for t in taxonomy.gaps()) or "none")
        return 0
    good, bad = load_records(a.dir)
    if a.cmd == "validate":
        for path, problems in bad.items():
            print(f"INVALID {path}: {'; '.join(problems)}")
        print(f"{len(good)} valid, {len(bad)} invalid")
        return 1 if bad else 0
    if bad:
        print(f"warning: {len(bad)} invalid record(s) ignored; run `validate` to see them", file=sys.stderr)
    print("## Attacks (positive-control rule applied)\n")
    print(summarize.to_markdown(summarize.attack_table(good, a.control)))
    print("## Scenarios\n")
    print(summarize.to_markdown(summarize.scenario_table(good)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
