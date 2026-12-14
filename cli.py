"""CLI for GitPulse Diff: unified diff, 3-way merge, and HTML side-by-side report."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from gitpulse.diff import merge3, render_html_diff, unified_diff


def main() -> None:
    parser = argparse.ArgumentParser(prog="gitpulse", description="Myers O(ND) diff & 3-way merge tool")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_diff = sub.add_parser("diff", help="Show unified diff between two files")
    p_diff.add_argument("file_a")
    p_diff.add_argument("file_b")
    p_diff.add_argument("--html", help="Write side-by-side HTML diff to path")

    p_merge = sub.add_parser("merge", help="3-way merge (base, ours, theirs)")
    p_merge.add_argument("base")
    p_merge.add_argument("ours")
    p_merge.add_argument("theirs")

    args = parser.parse_args()
    if args.cmd == "diff":
        a = Path(args.file_a).read_text(encoding="utf-8")
        b = Path(args.file_b).read_text(encoding="utf-8")
        if args.html:
            Path(args.html).write_text(render_html_diff(a, b, f"{args.file_a} vs {args.file_b}"), encoding="utf-8")
            print(f"Wrote HTML diff to {args.html}")
        else:
            sys.stdout.write(unified_diff(a, b, args.file_a, args.file_b))
    elif args.cmd == "merge":
        base = Path(args.base).read_text(encoding="utf-8")
        ours = Path(args.ours).read_text(encoding="utf-8")
        theirs = Path(args.theirs).read_text(encoding="utf-8")
        merged, conflicts = merge3(base, ours, theirs)
        sys.stdout.write(merged)
        if conflicts:
            sys.exit(1)


if __name__ == "__main__":
    main()
