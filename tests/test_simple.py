import pytest

from voynich_lab import simple


@pytest.mark.parametrize("language", simple.LANGUAGES)
def test_control_is_solved(language):
    assert simple.run_control(language).solved


def test_manuscript_is_not_simple_latin():
    assert not simple.run_manuscript("latin", "A").solved


def test_manuscript_refused_without_passing_control(monkeypatch):
    monkeypatch.setattr(simple, "run_control", lambda *a: simple.Result(5.0, 3, ""))
    with pytest.raises(simple.ControlNotPassed):
        simple.run_manuscript("latin", "A")
