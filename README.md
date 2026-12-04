# ONE DAY ON EARTH — v1 "The World in One Day"

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/musemosmouses/news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/musemosmouses/news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

One image that sums up the world news of Friday 4 December 2026:
48 dated stories across 12 regions, drawn from scratch in Python
(stdlib + Pillow).

The lead story is the third straight day of Russian strikes on Kyiv —
at least 10 killed on Thursday, a shopping centre in Obolon hit, the
German embassy damaged — plus Nvidia chief Jensen Huang telling the
Senate he now believes his AI chips are being smuggled into China, Kim
Jong Un ending his first state visit to China, India passing the
women's reservation bills 177-65, rain flooding Gaza's tent camps, and
Gukesh drawing Game 8 to trail Sindarov 3-5, with 42 more stories, a
six-box BY THE NUMBERS strip, a 12-region strip, a day-part timeline,
18 drawn scenes, a DATE CHECK footer stating the verification rule, and
a SATURDAY WATCH forward look.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, deterministic: two runs produce
byte-identical output). No network, no clock; the grain is seeded. If
Pillow is unavailable, the program copies the bundled `entry.png`
instead.
