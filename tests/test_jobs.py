import time

import pytest

from voynich_lab import jobs, simple, table

GOOD = simple.Result(2.4, 64, "sample")
BAD = simple.Result(4.7, 5, "sample")


@pytest.fixture(autouse=True)
def results(tmp_path, monkeypatch):
    monkeypatch.setattr(jobs, "RESULTS", tmp_path / "results")


def finish(runner, job_id):
    for _ in range(200):
        job = runner.get(job_id)
        if job["status"] not in ("queued", "running"):
            return job
        time.sleep(0.01)
    raise AssertionError("job did not finish")


def ignore(step):
    pass


def test_failed_control_is_untestable_and_skips_manuscript(monkeypatch):
    monkeypatch.setattr(simple, "run_control", lambda language: BAD)
    monkeypatch.setattr(simple, "run_manuscript", lambda *a: pytest.fail("manuscript was run"))
    result = jobs.simple_test("latin", ignore)
    assert result["verdict"] == jobs.UNTESTABLE
    assert "manuscript" not in result


def test_unsolved_manuscript(monkeypatch):
    monkeypatch.setattr(simple, "run_control", lambda language: GOOD)
    monkeypatch.setattr(simple, "run_manuscript", lambda *a: BAD)
    assert jobs.simple_test("latin", ignore)["verdict"] == jobs.NOT_SOLVED


def test_table_reports_chance_of_missing(monkeypatch):
    start = table.Start(1, 0.4, "eret")
    monkeypatch.setattr(table, "run_control", lambda n: (2, [start] * n))
    monkeypatch.setattr(table, "run_manuscript", lambda part, n, solved: [start] * n)
    result = jobs.table_test(20, 60, ignore)
    assert result["verdict"] == jobs.NOT_SOLVED
    assert result["manuscript"]["A"]["chance_of_missing_a_solution_pct"] == 1.6


def test_result_survives_a_restart_and_is_not_run_twice():
    runs = []
    runner = jobs.Jobs()
    runner.start("x", lambda progress: runs.append(1) or {"verdict": "v"})
    assert finish(runner, "x")["status"] == "done"
    after_restart = jobs.Jobs()
    assert after_restart.start("x", lambda progress: runs.append(1))["result"] == {"verdict": "v"}
    assert runs == [1]


def test_failure_is_reported_and_can_be_retried():
    def broken(progress):
        raise simple.MissingInput("missing bin/hc3")

    runner = jobs.Jobs()
    runner.start("x", broken)
    assert finish(runner, "x")["error"] == "missing bin/hc3"
    runner.start("x", lambda progress: {"verdict": "v"})
    assert finish(runner, "x")["status"] == "done"


def test_unknown_job():
    assert jobs.Jobs().get("../../etc/passwd")["status"] == "unknown"