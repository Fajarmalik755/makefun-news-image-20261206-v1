# Sunday 6 December 2026: 40 dated stories, 7 regions

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Fajarmalik755/makefun-news-image-20261206-v1/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Fajarmalik755/makefun-news-image-20261206-v1/reward.svg)](https://make.fun/bounty/news-image-20261206)

[Competition](https://make.fun/bounty/news-image-20261206)

One 1024x1024 newspaper poster summing up Sunday 6 December 2026 in
40 dated stories across 7 regions: a giant masthead, a UTC timeline strip,
a KPI strip, 3 hero stories, 10 cards, a numbered world map, 27 more
stories, a DATE CHECK box and a HOW SURE legend. Every story is dated
6 December 2026 and carries a status pill — OFFICIAL, REPORTED or CLAIM.

Headlines: Israel kills Hamas military chief Nafez Sbeih in Gaza; Barrick
suspends the Reko Diq mine after 8 hostages are killed; Gambia's count
puts Barrow ahead at 49.9%.

`main.py` is standard-library Python only (os, struct, sys, zlib, math).
It draws the poster with code — flat vector shapes, a 5x7 bitmap font —
and writes `entry.png` deterministically: run it twice and the bytes
are identical. Run:

```
python3 main.py entry.png
```

or set `MAKEFUN_OUTPUT_DIR` and it writes `entry.png` there.
