"""Table cipher (Naibbe type): one manuscript word stands for one or two letters."""

import difflib
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from .simple import ROOT, ControlNotPassed, MissingInput

TABLE = ROOT / "data" / "table"
CONTROL = "laF3"  # Latin enciphered with 3 tables
MANUSCRIPT = {"A": "voyA", "B": "voyB"}
SOLVED_SCORE = 0.65  # failed starts end near 0.3-0.4, solved ones near 0.9
SOLVED_MATCH_PCT = 80


@dataclass
class Start:
    seed: int
    score: float
    decoded: str


def match_pct(truth: str, decoded: str) -> float:
    """Percent of characters covered by matching blocks of 4 or more."""
    n = min(len(truth), len(decoded), 4000)
    if n == 0:
        return 0.0
    blocks = difflib.SequenceMatcher(None, truth[:n], decoded[:n], autojunk=False).get_matching_blocks()
    return 100 * sum(b.size for b in blocks if b.size >= 4) / n


def run_start(text: str, seed: int) -> Start:
    """Run the solver once from one random starting point."""
    solver = ROOT / "bin" / "hinit"
    for path in (solver, TABLE / "la.lm", TABLE / f"{text}.tok"):
        if not path.exists():
            fix = ("sh build.sh" if path == solver
                   else "uv run python tools/prepare_manuscript.py" if text in MANUSCRIPT.values()
                   else "git checkout -- data/table")
            raise MissingInput(f"missing {path.relative_to(ROOT)}\nTo fix it, run: {fix}")
    out = subprocess.run(
        # "-" means no answer file: the solver must never see the solution.
        [str(solver), str(TABLE / "la.lm"), str(TABLE / f"{text}.tok"),
         "-", "1", "800000", str(seed), "x", "2"],
        env={**os.environ, "FREE": "1", "INIT": "1.0"},
        capture_output=True, text=True, check=True,
    ).stdout
    score = float(re.search(r"LLR/pismeno=(-?[\d.]+)", out)[1])
    return Start(seed, score, out.splitlines()[-1].replace(" ", ""))


def run_starts(text: str, count: int, first_seed: int = 701) -> list[Start]:
    """Run many starts in parallel, best score first."""
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as pool:
        starts = list(pool.map(lambda s: run_start(text, s), range(first_seed, first_seed + count)))
    return sorted(starts, key=lambda s: s.score, reverse=True)


def agreement_pct(starts: list[Start]) -> float:
    """How much the two best starts agree. Real solutions repeat, noise does not."""
    return match_pct(starts[0].decoded, starts[1].decoded)


def control_solved(start: Start) -> bool:
    """On the control we know the answer, so check the text as well as the score."""
    truth = "".join((TABLE / f"{CONTROL}.truth").read_text().split())
    return start.score >= SOLVED_SCORE and match_pct(truth, start.decoded) >= SOLVED_MATCH_PCT


def run_control(count: int = 20) -> tuple[int, list[Start]]:
    """Return the number of solved starts and all starts."""
    starts = run_starts(CONTROL, count)
    return sum(control_solved(s) for s in starts), starts


def run_manuscript(part: str, count: int, control_solved_count: int) -> list[Start]:
    """Run the manuscript, but only after the control was solved at least once."""
    if control_solved_count == 0:
        raise ControlNotPassed("table cipher: control failed, so this is untestable")
    return run_starts(MANUSCRIPT[part], count)


def miss_probability(solved: int, control_starts: int, starts: int) -> float:
    """Chance that every start fails although the hypothesis is true.

    The solve rate is only known from a small control sample, so this averages
    over all rates that fit the control (uniform prior).
    """
    p = 1.0
    for i in range(starts):
        p *= (control_starts - solved + 1 + i) / (control_starts + 2 + i)
    return p