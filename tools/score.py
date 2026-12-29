"""Score a blind decoding against the known plaintext.

The score is the share of characters that fall in matching blocks of 4 or more
characters, comparing at most the first 4000 characters. Whitespace in the
truth file is ignored.

    python3 tools/score.py data/table/laF3.truth decoded.txt
"""

import argparse
import difflib
from pathlib import Path

MIN_BLOCK = 4
MAX_CHARS = 4000


def match_pct(truth: str, decoded: str) -> float:
    """Percent of characters covered by matching blocks of MIN_BLOCK or more."""
    n = min(len(truth), len(decoded), MAX_CHARS)
    if n == 0:
        return 0.0
    matcher = difflib.SequenceMatcher(None, truth[:n], decoded[:n], autojunk=False)
    matched = sum(b.size for b in matcher.get_matching_blocks() if b.size >= MIN_BLOCK)
    return 100 * matched / n


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("truth", type=Path, help="known plaintext (whitespace is ignored)")
    parser.add_argument("decoded", type=Path, help="solver output to score")
    args = parser.parse_args()
    truth = "".join(args.truth.read_text().split())
    decoded = args.decoded.read_text().strip()
    print(f"{args.decoded} match {match_pct(truth, decoded):.1f}% | {decoded[:90]}")


if __name__ == "__main__":
    main()
