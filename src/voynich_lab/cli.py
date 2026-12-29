import argparse

from .simple import LANGUAGES, ControlNotPassed, run_control, run_manuscript


def show(name, r):
    print(f"{name:14} {r.bits_per_letter:5.2f} bits/letter  {r.real_words_pct:3d}% real words  "
          f"{'SOLVED' if r.solved else 'not solved'}\n{'':14} {r.sample[:60]}")


def main():
    p = argparse.ArgumentParser(prog="voynich-lab")
    p.add_argument("language", choices=LANGUAGES)
    lang = p.parse_args().language
    show("control", run_control(lang))
    try:
        for part in "AB":
            show(f"manuscript {part}", run_manuscript(lang, part))
    except ControlNotPassed as e:
        print("UNTESTABLE:", e)
