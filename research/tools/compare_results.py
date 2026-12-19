#!/usr/bin/env python3
"""Compares saved result files with new ones, file by file (BL-27: "note any result that changes").

    python3 research/tools/compare_results.py OLD_DIR NEW_DIR

For every `*.txt` in OLD_DIR it looks for the same file name in NEW_DIR and prints whether the two are the same after two
normalizations: comment lines (starting with `#`, which the authors write by hand in saved results) are dropped, and in lines that
carry a timing or size (`s`, `ms`, `MB`, `KB`, `RSS`, `seconds`, `bytes`) every number is replaced by `N`, because those figures
depend on the machine. It then prints the lines present only in the old file (`-`) and only in the new one (`+`), and, for lines
that match once the numbers are masked, the old and new figures side by side (`~`), because timings and memory are the
numbers that move with the host. A `~` line does not make a file "differ".

This is a starting point for a person, not a verdict: a changed line is a candidate for "this number moved" in the audit's
section 2.
"""
import os
import re
import sys

TIMING = re.compile(r"\b(ms|s|MB|KB|RSS|seconds|bytes)\b|\d(ms|s|MB|KB)\b")
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def lines(path):
    """[(normalized, raw)] for the non-comment lines of a file."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            ln = ln.rstrip("\n")
            if not ln.strip() or ln.lstrip().startswith("#"):
                continue
            out.append((NUMBER.sub("N", ln) if TIMING.search(ln) else ln, ln))
    return out


def main():
    if len(sys.argv) != 3 or not all(os.path.isdir(a) for a in sys.argv[1:]):
        sys.exit(__doc__)
    old_dir, new_dir = sys.argv[1:]
    same = changed = missing = 0
    for name in sorted(n for n in os.listdir(old_dir) if n.endswith(".txt")):
        new = os.path.join(new_dir, name)
        if not os.path.exists(new):
            print(f"{name}: NOT RUN in the new directory")
            missing += 1
            continue
        a, b = lines(os.path.join(old_dir, name)), lines(new)
        na, nb = {n for n, _ in a}, {n for n, _ in b}
        only_old = [r for n, r in a if n not in nb]
        only_new = [r for n, r in b if n not in na]
        moved = [(r, dict(b)[n]) for n, r in a if n in nb and dict(b)[n] != r]
        if not only_old and not only_new:
            print(f"{name}: same (comments ignored, timings masked)")
            same += 1
        else:
            changed += 1
            print(f"{name}: DIFFERS")
            for x in only_old:
                print("   - " + x[:240])
            for x in only_new:
                print("   + " + x[:240])
        for old, new_line in moved:
            print("   ~ old: " + old.strip()[:200] + "\n     new: " + new_line.strip()[:200])
    print(f"\n{same} same, {changed} differ, {missing} not run")


if __name__ == "__main__":
    main()
