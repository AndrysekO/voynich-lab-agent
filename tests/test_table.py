import pytest

from voynich_lab import simple, table


def test_known_good_start_solves_the_control():
    assert table.control_solved(table.run_start("laF3", 702))


def test_manuscript_refused_without_solved_control():
    with pytest.raises(simple.ControlNotPassed):
        table.run_manuscript("A", 1, control_solved_count=0)


def test_miss_probability():
    assert table.miss_probability(2, 20, 0) == 1
    assert table.miss_probability(2, 20, 60) == pytest.approx(0.0156, abs=0.0001)


def test_agreement_tells_repeated_solution_from_noise():
    same = [table.Start(1, 0.9, "isidorusetplinius"), table.Start(2, 0.9, "isidorusetplinius")]
    noise = [table.Start(1, 0.4, "eretinamusquitor"), table.Start(2, 0.4, "olsanibduceratpe")]
    assert table.agreement_pct(same) == 100
    assert table.agreement_pct(noise) < 25