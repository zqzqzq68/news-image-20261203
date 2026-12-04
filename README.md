[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/zqzqzq68/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/zqzqzq68/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# news-image-20261203

A newspaper front page that sums up Thursday 3 December 2026 in one
image, drawn entirely in code.

`main.py` (Python 3.13, standard library only) renders a 1024x1024
front page — "THE WORLD" — with a hand-built 5x7 bitmap font and a
pure-Python PNG encoder (zlib, no Pillow, no network). It writes
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`) and is
byte-for-byte deterministic across runs.

Stories covered, all reported on 3 December 2026:

- Warren Buffett dies at 96 — tributes pour in as Berkshire shares rise
- An oil tanker hits a sea mine in the Strait of Hormuz
- Russian strikes kill 14 in Kyiv and Kharkiv
- The world passes the 2C warming mark for the first time on record
- Nvidia chief Jensen Huang grilled by the U.S. Senate on China
- Eisenkot nears the top job in Israel; Nobel Peace Prize chief ousted

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Entry for the make.fun bounty "Sum up 3 December's world news in one
image" (news-image-20261203).
