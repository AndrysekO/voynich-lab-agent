import sys

import pytest

from voynich_lab import cli, simple

MANUSCRIPT_FILES = [simple.DATA / f for f in simple.MANUSCRIPT.values()]
needs_manuscript = pytest.mark.skipif(
    not all(f.exists() for f in MANUSCRIPT_FILES),
    reason="manuscript files missing; run: uv run python tools/prepare_manuscript.py",
)


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """A copy of the project layout with the solver and the control texts, but no manuscript."""
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "hc3").symlink_to(simple.ROOT / "bin" / "hc3")
    data = tmp_path / "data" / "simple"
    data.mkdir(parents=True)
    for code in simple.LANGUAGES.values():
        for name in (f"{code}.train", f"text_{code}"):
            (data / name).symlink_to(simple.DATA / name)
    monkeypatch.setattr(simple, "ROOT", tmp_path)
    monkeypatch.setattr(simple, "DATA", data)
    return tmp_path


@pytest.mark.parametrize("language", simple.LANGUAGES)
def test_control_is_solved(language):
    assert simple.run_control(language).solved


@needs_manuscript
def test_manuscript_is_not_simple_latin():
    assert not simple.run_manuscript("latin", "A").solved


def test_manuscript_refused_without_passing_control(lab, monkeypatch):
    (simple.DATA / "voyA_q_gly").write_text("a _\na _\n")
    monkeypatch.setattr(simple, "run_control", lambda *a: simple.Result(5.0, 3, ""))
    with pytest.raises(simple.ControlNotPassed):
        simple.run_manuscript("latin", "A")


def test_missing_solver_says_to_build(lab):
    (lab / "bin" / "hc3").unlink()
    with pytest.raises(simple.MissingInput, match="bin/hc3(.|\n)*sh build.sh"):
        simple.run_control("latin")


def test_missing_manuscript_says_to_prepare(lab):
    with pytest.raises(simple.MissingInput,
                       match="voyA_q_gly(.|\n)*uv run python tools/prepare_manuscript.py"):
        simple.run_manuscript("latin", "A")


def test_control_runs_without_manuscript(lab):
    result = simple.run_control("latin", restarts=1, iters=1000)
    assert 0 <= result.real_words_pct <= 100


def test_cli_reports_missing_manuscript_and_exits_1(lab, monkeypatch, capsys):
    monkeypatch.setattr(simple, "run_control", lambda *a: simple.Result(2.4, 64, "sample"))
    monkeypatch.setattr(sys, "argv", ["voynich-lab", "simple", "latin"])
    with pytest.raises(SystemExit) as exit_info:
        cli.main()
    message = str(exit_info.value.code)
    assert "voyA_q_gly" in message and "tools/prepare_manuscript.py" in message
    assert "control" in capsys.readouterr().out  # the control ran and was shown first


def test_cli_reports_missing_solver_and_exits_1(lab, monkeypatch):
    (lab / "bin" / "hc3").unlink()
    monkeypatch.setattr(sys, "argv", ["voynich-lab", "simple", "latin"])
    with pytest.raises(SystemExit) as exit_info:
        cli.main()
    assert "sh build.sh" in str(exit_info.value.code)
