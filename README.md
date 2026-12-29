# voynich-lab

Tests hypotheses about the Voynich manuscript. Every test must first solve a
text with a known answer (the control) before it may run on the manuscript.

## Run

    sh build.sh
    uv run voynich-lab latin      # or: czech
    uv run pytest

Needs uv and a C++17 compiler. On a Mac, Apple's Clang is enough
(`xcode-select --install` if it is missing).

## Layout

- `src/voynich_lab/` the clean package. `simple.py` is the pattern for the next tests.
- `solvers/` C++ solvers: `hc3` simple substitution, `hinit` table cipher with
  free splitting, `hsyl` table cipher by syllables, `vb.c` fixed verbose cipher.
- `legacy/` research scripts, for reference. They expect the old working folder,
  so port them one by one instead of running them as they are.
- `data/` texts. Ignored by git until each licence is checked.

## Table cipher by hand (3 tables, Latin control)

    FREE=1 INIT=1.0 bin/hinit data/table/la.lm data/table/laF3.tok - 1 800000 702 x 2 > out.txt
    tail -1 out.txt | tr -d ' ' > decoded.txt
    python3 legacy/score.py data/table/laF3.truth decoded.txt

702 is the random start. This one solves the control (about 96% match); many
others do not, so a real test runs a batch of starts.

## Data sources (check licences before publishing)

- `ZL3b-n.txt`: Zandbergen-Landini transliteration, voynich.nu
- `la`: The Latin Library corpus (Isidore and others)
- `cs`: Old Czech Bible, medieval-czech repositories, CC BY-SA 4.0 (credit them,
  share alike)
