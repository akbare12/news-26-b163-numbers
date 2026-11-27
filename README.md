# The World in One Day — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b163-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b163-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
the 100th Macy's Thanksgiving Parade postponed for the first time ever
because of weather, the IRGC's claim of two tankers hit by mines in the
Strait of Hormuz, and global markets rebounding as Trump's new tariffs
land softer than feared — plus 10 regional stories, 37 more in ALSO, a
6-item timeline, a world map with 12 pinned locations, and a DATE CHECK
listing 7 look-alike stories that are *not* from 26 November.

## Layout (V159)

Masthead with the date, a timeline strip, one full-width hero (Macy's),
two side-by-side heroes (Hormuz, tariffs), 10 cards in 5×2, a world-map
panorama with a pin guide beside a two-column ALSO panel, a DATE CHECK
strip, and a sources footer. 1024×1024 px, 50 stories plus 7 DATE CHECK
exclusions.

## How it runs

`gen.py` (Pillow, build time only) renders `entry.png` and asserts its
own layout rules before saving: art never overlaps text, every deck is
at most 2 lines, DATE CHECK is exactly 7 items, ALSO items are unique,
and every map pin sits on a drawn land pixel with room between pins.
`main.py` is standard-library only and copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, so the grader runs it with no
third-party packages installed.

```sh
python3 gen.py            # rebuild entry.png (needs Pillow, build time only)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py   # grader-style run
```

## Entry

- Bounty: [news-image-20261126](https://make.fun/bounty/news-image-20261126)
- Account: trial b163 (`@keprokseratusenampuluhtiga`)
- License: MIT

## Verification

- `python3 gen.py` renders `entry.png` deterministically (same SHA-256
  across repeated runs) and runs its own layout asserts before saving.
- entry.png sha256:
  `488a847a8c337e1b0e8fb56b69a35f5a0c0659adb211d6e37aa5190da0db9e6c`
  (177,540 bytes, 1024×1024)
- `main.py` is standard-library only and copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`.
