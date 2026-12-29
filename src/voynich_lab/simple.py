"""Simple substitution: one glyph stands for one letter."""

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "simple"
LANGUAGES = {"latin": "la", "czech": "cs"}
MANUSCRIPT = {"A": "voyA_q_gly", "B": "voyB_q_gly"}
# A text counts as solved when at least half of its longer words are real words.
SOLVED_WORDS_PCT = 50


@dataclass
class Result:
    bits_per_letter: float  # lower = closer to the language
    real_words_pct: int  # share of words with 4+ letters found in the corpus
    sample: str

    @property
    def solved(self) -> bool:
        return self.real_words_pct >= SOLVED_WORDS_PCT


class ControlNotPassed(RuntimeError):
    """The solver failed on a text whose answer is known."""


class MissingInput(RuntimeError):
    """The solver or one of its input files is missing."""


def _require(path: Path, fix: str) -> None:
    if not path.exists():
        raise MissingInput(f"missing {path.relative_to(ROOT)}\nTo fix it, run: {fix}")


def _check_inputs(language: str, text: str) -> None:
    """Fail with a clear message instead of letting the solver crash on a missing file."""
    _require(ROOT / "bin" / "hc3", "sh build.sh")
    _require(DATA / f"{LANGUAGES[language]}.train", "git checkout -- data/simple")
    fix = ("uv run python tools/prepare_manuscript.py" if text in MANUSCRIPT.values()
           else "git checkout -- data/simple")
    _require(DATA / text, fix)


def _solve(language: str, text: str, restarts: int, iters: int) -> Result:
    _check_inputs(language, text)
    out = subprocess.run(
        [str(ROOT / "bin" / "hc3"), str(DATA / f"{LANGUAGES[language]}.train"),
         str(DATA / text), str(restarts), str(iters)],
        capture_output=True, text=True, check=True,
    ).stdout
    m = re.search(r"test=([\d.]+).*?slova4\+=(\d+)%.*?\| (.*)", out)
    if not m:
        raise RuntimeError(f"unexpected solver output: {out!r}")
    return Result(float(m[1]), int(m[2]), m[3].strip())


def run_control(language: str, restarts: int = 8, iters: int = 200_000) -> Result:
    """Solve an enciphered text in the given language."""
    return _solve(language, f"text_{LANGUAGES[language]}", restarts, iters)


def run_manuscript(language: str, part: str, restarts: int = 8, iters: int = 200_000) -> Result:
    """Solve the manuscript, but only after the same settings pass the control."""
    _check_inputs(language, MANUSCRIPT[part])  # before spending time on the control
    if not run_control(language, restarts, iters).solved:
        raise ControlNotPassed(f"{language}: control failed, so this is untestable")
    return _solve(language, MANUSCRIPT[part], restarts, iters)
