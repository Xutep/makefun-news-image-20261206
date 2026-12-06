# The World in One Picture — 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Xutep/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Xutep/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Entry for the [news-image-20261206 bounty on make.fun](https://make.fun/bounty/news-image-20261206) — sum up 6 December 2026's
world news in one image.

`main.py` (Python 3.13, standard library only) draws a 1024x1024 newspaper
front page — masthead, lead story and six stories across regions and fields —
and writes it to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`).
No network, no files read, no randomness: every run writes identical bytes.

Stories, all reported on 6 December 2026:

- **Lead — United States:** the US military executes Fort Hood gunman
  Nidal Hasan by firing squad, the first US military execution in 65 years.
- **China:** 26 killed in an expressway tunnel fire in eastern China.
- **Pakistan:** 8 killed in a militant attack on the Reko Diq gold mine.
- **Gaza:** a new storm threatens Gaza after earlier storms hit 220,000
  people and damaged 103,000 tents.
- **Ukraine:** Ukrainian missiles and drones hit the Redkino chemical
  plant in Tver.
- **United Kingdom:** the MI6 chief warns of AI-boosted Russian lies in
  an election year.
- **Sport:** Judd Trump faces Wu Yize in the UK Championship snooker final.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

License: MIT.
