import argparse
import sys

from . import simple, table
from .simple import ControlNotPassed, MissingInput


def show(name, r):
    print(f"{name:14} {r.bits_per_letter:5.2f} bits/letter  {r.real_words_pct:3d}% real words  "
          f"{'SOLVED' if r.solved else 'not solved'}\n{'':14} {r.sample[:60]}")


def run_simple(args):
    show("control", simple.run_control(args.language))
    for part in "AB":
        show(f"manuscript {part}", simple.run_manuscript(args.language, part))


def show_starts(starts):
    print(f"{'':14} {starts[0].decoded[:60]}")
    if len(starts) > 1:
        print(f"{'':14} two best starts agree on {table.agreement_pct(starts):.0f}% of the text")


def run_table(args):
    solved, starts = table.run_control(args.control_starts)
    print(f"control        {solved} of {len(starts)} starts solved, best score {starts[0].score:.2f}")
    show_starts(starts)
    for part in "AB":
        found = table.run_manuscript(part, args.starts, solved)
        hits = sum(s.score >= table.SOLVED_SCORE for s in found)
        print(f"manuscript {part}   {hits} of {len(found)} starts solved, best score {found[0].score:.2f}")
        show_starts(found)
        if hits == 0:
            miss = table.miss_probability(solved, len(starts), len(found))
            print(f"{'':14} chance we missed a real solution: {100 * miss:.1f}%")


def main():
    parser = argparse.ArgumentParser(prog="voynich-lab")
    tests = parser.add_subparsers(dest="test", required=True)
    p = tests.add_parser("simple", help="one glyph stands for one letter")
    p.add_argument("language", choices=simple.LANGUAGES)
    p.set_defaults(run=run_simple)
    p = tests.add_parser("table", help="Latin, one word stands for 1-2 letters, 3 tables")
    p.add_argument("--control-starts", type=int, default=20)
    p.add_argument("--starts", type=int, default=60, help="starts per manuscript part")
    p.set_defaults(run=run_table)
    args = parser.parse_args()
    try:
        args.run(args)
    except ControlNotPassed as e:
        print("UNTESTABLE:", e)
    except MissingInput as e:
        sys.exit(f"error: {e}")