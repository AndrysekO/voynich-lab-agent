"""Run tests in the background and turn them into plain results.

Verdicts and numbers are decided here, in code, so that a language model can
only report them.
"""

import json
import logging
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from . import simple, table

RESULTS = simple.ROOT / "results"
log = logging.getLogger(__name__)

UNTESTABLE = "untestable"
NOT_SOLVED = "not_solved"
POSSIBLE_SOLUTION = "possible_solution"
MEANING = {
    UNTESTABLE: "The solver failed on a text with a known answer, so this test says "
                "nothing about the manuscript.",
    NOT_SOLVED: "The solver solved the control but not the manuscript. This counts against "
                "the exact hypothesis tested, not against other ciphers or languages. It is "
                "evidence, not proof: the solver can still miss a real solution, and the "
                "manuscript may be harder to solve than the control.",
    POSSIBLE_SOLUTION: "A score passed the limit. This is not a decipherment: read the text "
                       "and check that other starts agree.",
}


def simple_test(language: str, progress: Callable[[str], None]) -> dict:
    progress("control")
    control = simple.run_control(language)
    result = {
        "hypothesis": f"{language}, simple substitution (one glyph = one letter)",
        "control": _simple_part(control),
    }
    if not control.solved:
        return _finish(result, UNTESTABLE)
    result["manuscript"] = {}
    for part in simple.MANUSCRIPT:
        progress(f"manuscript {part}")
        result["manuscript"][part] = _simple_part(simple.run_manuscript(language, part))
    solved = any(p["solved"] for p in result["manuscript"].values())
    return _finish(result, POSSIBLE_SOLUTION if solved else NOT_SOLVED)


def table_test(control_starts: int, starts: int, progress: Callable[[str], None]) -> dict:
    progress("control")
    solved, control = table.run_control(control_starts)
    result = {
        "hypothesis": "latin, table cipher with 3 tables (one word = one or two letters)",
        "control": _table_part(control, solved),
    }
    if solved == 0:
        return _finish(result, UNTESTABLE)
    result["manuscript"] = {}
    for part in table.MANUSCRIPT:
        progress(f"manuscript {part}")
        found = table.run_manuscript(part, starts, solved)
        hits = sum(s.score >= table.SOLVED_SCORE for s in found)
        result["manuscript"][part] = _table_part(found, hits)
        if hits == 0:
            miss = table.miss_probability(solved, control_starts, starts)
            result["manuscript"][part]["chance_of_missing_a_solution_pct"] = round(100 * miss, 1)
    any_hit = any(p["solved_starts"] for p in result["manuscript"].values())
    return _finish(result, POSSIBLE_SOLUTION if any_hit else NOT_SOLVED)


def _simple_part(r: simple.Result) -> dict:
    return {"solved": r.solved, "real_words_pct": r.real_words_pct,
            "bits_per_letter": r.bits_per_letter, "sample": r.sample[:120]}


def _table_part(starts: list[table.Start], solved: int) -> dict:
    return {"solved_starts": solved, "starts": len(starts), "best_score": round(starts[0].score, 2),
            "score_needed": table.SOLVED_SCORE, "sample": starts[0].decoded[:120]}


def _finish(result: dict, verdict: str) -> dict:
    return {**result, "verdict": verdict, "meaning": MEANING[verdict]}


class Jobs:
    """One test at a time, because each one already uses every core."""

    def __init__(self):
        self._pool = ThreadPoolExecutor(max_workers=1)
        self._lock = threading.Lock()
        self._jobs: dict[str, dict] = {}

    def start(self, job_id: str, test: Callable[[Callable[[str], None]], dict]) -> dict:
        """Start a test, or return the job if the same one is running or finished."""
        with self._lock:
            known = self._get(job_id)
            if known["status"] in ("queued", "running", "done"):
                return known
            self._jobs[job_id] = {"job_id": job_id, "status": "queued"}
            self._pool.submit(self._run, job_id, test)
            return dict(self._jobs[job_id])

    def get(self, job_id: str) -> dict:
        with self._lock:
            return self._get(job_id)

    def _get(self, job_id: str) -> dict:
        if job_id in self._jobs:
            return dict(self._jobs[job_id])
        # Compare names instead of building a path from input we do not control.
        for path in RESULTS.glob("*.json"):
            if path.stem == job_id:
                return {"job_id": job_id, "status": "done", "result": json.loads(path.read_text())}
        return {"job_id": job_id, "status": "unknown"}

    def _set(self, job_id: str, **fields) -> None:
        with self._lock:
            self._jobs[job_id] = {"job_id": job_id, **fields}

    def _run(self, job_id: str, test) -> None:
        self._set(job_id, status="running", step="starting")
        try:
            result = test(lambda step: self._set(job_id, status="running", step=step))
            RESULTS.mkdir(exist_ok=True)
            (RESULTS / f"{job_id}.json").write_text(json.dumps(result, indent=2) + "\n")
            self._set(job_id, status="done", result=result)
        except Exception as e:  # the client must hear about any failure
            log.exception("%s failed", job_id)
            self._set(job_id, status="failed", error=str(e))