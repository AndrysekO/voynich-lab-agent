# Data

The code in this repository is MIT licensed. The texts in this folder are not:
each source keeps its own licence, listed below.

| File | Source | Licence |
|---|---|---|
| `simple/la.train`, `simple/text_la` | Latin | public domain |
| `table/la.lm`, `table/laF3.tok`, `table/laF3.truth` | Latin | public domain |
| `simple/cs.train`, `simple/text_cs` | Old Czech | CC BY-SA 4.0 |
| `ZL3b-n.txt`, `simple/voy*`, `table/voy*` | Voynich manuscript | not redistributed |

The texts were changed for this project: lowercased, reduced to the letters
a–z and, for the `text_*` and `*.tok` files, enciphered with a known key so that
the solvers have a control with a known answer.

## Latin

[The Latin Library](https://www.thelatinlibrary.com/) corpus (Isidore of
Seville, Pliny the Elder and others). The texts are in the public domain.

## Old Czech

Old Czech Bible texts from the medieval-czech repositories of the Winter School
of Handwritten Text Recognition (Vienna), licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/):

- *HTR Winter School 2023/2024 - Medieval Czech - New Testament of Martin Lupáč
  (ONB Cod. 3304)*, https://github.com/HTR-School-Vienna/2023--medieval-czech
- *HTR Winter School 2024 - Medieval Czech - Prague Bible (1488)*,
  https://github.com/HTR-School-Vienna/2024--medieval-czech
- *HTR Winter School 2025 - Medieval Czech - Biblioteka Jagiellonska BJ Rkp 441 IV*,
  https://github.com/HTR-School-Vienna/2025--medieval-czech

The transcribers are listed in each repository's `CITATION.cff`. Under the
ShareAlike terms, `simple/cs.train` and `simple/text_cs` are shared under
CC BY-SA 4.0 as well.

## Voynich manuscript

ZL transliteration 3b by René Zandbergen and Gabriel Landini,
https://www.voynich.nu/data/ZL3b-n.txt. It has no stated licence, so it is not
included here. `tools/prepare_manuscript.py` downloads it, checks its SHA-256
and builds `simple/voyA_q_gly` and `simple/voyB_q_gly` from it.
