# voynich-lab

Tests hypotheses about the Voynich manuscript, with controls first.

A hypothesis such as "the manuscript is Latin written in a simple substitution
cipher" is tested by running a solver on the manuscript. On its own, a failed
solve says little: the solver may simply be too weak. So every test first runs
the same solver, with the same settings, on a control: a real text in the
hypothesised language, enciphered with a key we know. The manuscript is only
attempted after the control is solved. If the control fails, the result is
reported as untestable.

A failed solve on the manuscript rules out only what the control shows the
solver can detect. It does not disprove the hypothesis in general, and nothing
here claims to have decoded the manuscript.

## Sample output

    $ uv run voynich-lab latin
    control         2.42 bits/letter   64% real words  SOLVED
                   superposita sunt ciliis que idcirco pilis uestita sunt ut oc
    manuscript A    4.57 bits/letter    3% real words  not solved
                   i cis uicli t ura o eta icis urnem icricret urinuet oa oem b
    manuscript B    4.81 bits/letter    6% real words  not solved
                   duin incla em igulta iculta is eulita pin plta adra tem teta

The control (Latin enciphered with a known key) is solved: 64% of its words
with 4+ letters are real Latin words. The two manuscript samples (Currier
languages A and B) are not solved by the same settings.

## Setup

Needs [uv](https://docs.astral.sh/uv/) and a C++17 compiler. On a Mac,
Apple's Clang is enough (`xcode-select --install` if it is missing).

    git clone <this repository> voynich-lab
    cd voynich-lab
    sh build.sh                                    # builds the solvers into bin/
    uv run python tools/prepare_manuscript.py      # downloads the transliteration
    uv run voynich-lab latin                       # or: czech
    uv run pytest

`tools/prepare_manuscript.py` downloads the ZL transliteration from
voynich.nu, checks its SHA-256 and builds the manuscript samples. It is not
included in this repository because it has no stated licence. Without it, the
controls still run, `voynich-lab` stops with a message after the control, and
the tests that need the manuscript are skipped.

## Layout

- `src/voynich_lab/` the Python package and the `voynich-lab` command.
  `simple.py` is the pattern for the next tests.
- `solvers/` C++ solvers: `hc3` simple substitution, `hinit` table cipher with
  free splitting, `hsyl` table cipher by syllables.
- `tools/` `prepare_manuscript.py` builds the manuscript samples; `score.py`
  scores a decoding against the known plaintext.
- `data/` control texts and their sources, see [data/README.md](data/README.md).
- `tests/` pytest tests.

## Status

- **Simple substitution** (one glyph stands for one letter): works today, with
  Latin and Old Czech controls. Both controls are solved; manuscript A and B
  are not.
- **Table cipher test**: planned. The solvers exist and can be run by hand on
  the Latin control (below), but there is no test or command for it yet.
- **MCP server**: planned, not started.
- **LLM agent** that proposes and runs tests: planned, not started.

## Table cipher by hand (3 tables, Latin control)

    FREE=1 INIT=1.0 bin/hinit data/table/la.lm data/table/laF3.tok - 1 800000 702 x 2 > out.txt
    tail -1 out.txt | tr -d ' ' > decoded.txt
    python3 tools/score.py data/table/laF3.truth decoded.txt

702 is the random start. This one solves the control (about 97% match); many
others do not, so a real test runs a batch of starts.

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The texts in `data/` have
their own licences, see [data/README.md](data/README.md).
