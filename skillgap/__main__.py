"""Command line: python -m skillgap run [--high-demand 0.10] [--well-taught 0.5] [--company-cap 0.10]
                         python -m skillgap extract "Experience with ROS 2 and Kalman filters"
                         python -m skillgap discover [--family robotics]
"""

from __future__ import annotations

import argparse

from . import gap
from .pipeline import OUTPUTS, run


def main() -> None:
    ap = argparse.ArgumentParser(prog="skillgap")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="clean, extract, score, and write outputs/report.md")
    r.add_argument("--high-demand", type=float, default=0.10, help="demand threshold for a critical gap")
    r.add_argument("--well-taught", type=float, default=0.50, help="exposure threshold for well covered")
    r.add_argument("--company-cap", type=float, default=0.10, help="max share of a role family per employer")
    e = sub.add_parser("extract", help="show which skills the matcher finds in a piece of text")
    e.add_argument("text")
    d = sub.add_parser("discover", help="list frequent terms the taxonomy does not cover")
    d.add_argument("--family", choices=["data_science", "software", "robotics"])
    d.add_argument("--top", type=int, default=40)
    args = ap.parse_args()

    if args.cmd == "run":
        meta = run(OUTPUTS, gap.GapConfig(args.high_demand, args.well_taught), args.company_cap)
        print(f"Analyzed {meta['n_analyzed']:,} postings as of {meta['as_of']}. Report: {OUTPUTS / 'report.md'}")
    elif args.cmd == "extract":
        from .extract import SkillMatcher
        from .taxonomy import SKILLS, kind
        kinds = {s.name: kind(s) for s in SKILLS}
        for m in SkillMatcher().find(args.text):
            print(f"{m.skill:<40} {kinds[m.skill]:<9} matched {m.text!r} at {m.start}-{m.end}")
    else:
        from .clean import clean_postings
        from .extract import discover_terms
        from .io import load_postings
        df = clean_postings(load_postings())
        df = df[df.excluded == ""]
        if args.family:
            df = df[df.role_family == args.family]
        for term, w in discover_terms(df.description.tolist(), top=args.top):
            print(f"{w:.5f}  {term}")


if __name__ == "__main__":
    main()
