# THE WORLD — Friday, 27 November 2026

[![THE WORLD — 27 November 2026](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Nadanese93/news-image-20261127-v2/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Nadanese93/news-image-20261127-v2/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A make.fun bounty entry: one 1024x1024 newspaper front page summing up world
news of Friday, 27 November 2026 — "Sum up 27 November's world news in one
image" ($100 USDC prize, top 50 share it).

## The page

- Lead: Cairo fuel-tanker fire kills at least 31.
- Second lead: a huge US storm postpones the 100th Macy's Thanksgiving Day
  Parade for the first time.
- Seven labelled sections: Europe, Middle East, Asia-Pacific, Americas,
  Markets, Sport, Science & Tech — about 35 dated stories and regions.
- IN BRIEF strip (9 items), a UTC timeline, a labelled world map (9 points),
  wire-reports footer (Reuters / AP / AFP).

## How it works

`main.py` (Python 3.13 stdlib only, no network, no external files) draws the
whole front page with its own PNG encoder (zlib) and its own 5x7 bitmap font.
All story data lives as constants in `main.py`. It writes
`/output/entry.png` (directory from `MAKEFUN_OUTPUT_DIR`, default `/output`).

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Deterministic: two runs write byte-identical output (verified, sha256
`4c8e3f6ec933229f34bb5c37a32742ec66f63755aadf66ed299df507a35145de`).
