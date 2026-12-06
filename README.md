# makefun-news-image-20261206-01

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/icandoitone/makefun-news-image-20261206-01/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/icandoitone/makefun-news-image-20261206-01/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

One image summing up the world news of Sunday 6 December 2026, drawn as a newspaper front page: the Fort Hood shooter executed by firing squad — the first US military execution in over 65 years; militants attack the Reko Diq gold mine in Pakistan, killing eight; a truck fire in a Fujian expressway tunnel kills 26; a US F-16 goes down near the Strait of Hormuz and its pilot is rescued by an unmanned drone boat; and Trump names Mike Waltz as the next White House press secretary. The footer adds John Bolton's six-month prison sentence, Premier League results, and Isack Hadjar's first F1 pole in Abu Dhabi. Sources: BBC, CNN, The Wall Street Journal, Associated Press, Reuters (via Xinhua), as reported 5–6 December 2026. No figures are invented: only numbers reported by those outlets are shown.

## Run it

```sh
mkdir -p output && MAKEFUN_OUTPUT_DIR=output python3 main.py
```

`main.py` uses only the Python standard library (`os`, `struct`, `zlib`): it contains its own 5×7 bitmap font, its own drawing routines, and its own PNG encoder. It needs no network and writes byte-identical output on every run — a 1024×1024 PNG, well under the 1 MiB limit.

---

<sub>Entered on [make.fun](https://make.fun/?ref=icandoitone&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
