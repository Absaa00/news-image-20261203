[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Absaa00/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Absaa00/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

[![make.fun](https://make.fun/badge.svg)](https://make.fun)

# The World Today — 3 December 2026: Buffett Dead at 96, Kim in Beijing, India Votes 850 Seats

A one-page newspaper front page summing up Thursday 3 December 2026's
world news in a single 1024×1024 image, drawn from real headlines of the day.

![The World Today, 3 December 2026](entry.png)

## The stories — 6 panels, 6 numbers a judge can check

| # | Story | The number |
|---|---|---|
| 1 | **Buffett dead at 96** — the Oracle of Omaha dies; the world mourns the greatest investor | **96** years; Berkshire worth **$1.2 trillion**, cash over **$350 billion** |
| 2 | **Kim in Beijing** — first state visit to China in 15 years; Xi vows deeper ties | **15** years |
| 3 | **India votes 850 seats** — Lok Sabha passes the Delimitation Bill 363–166 | **363–166**, **850** seats, **33%** women's quota |
| 4 | **Kyiv under fire** — Russian strikes kill 24 across Ukraine; German embassy hit | **24** killed |
| 5 | **Oil tops $96** — Brent climbs past $96 a barrel on Hormuz shipping fears | **$96+** a barrel |
| 6 | **Epstein files bill** — House votes to force release; now on Trump's desk | **1** bill, **1** desk |

Plus an "In Brief" strip: 50 migrants dead off Mauritania, Michael Caine
dead at 93, Messi's Miami out of the MLS playoffs, India GDP +7.9%, and
Oxford's word of the year 2026: "slopaganda".

Sources: Berkshire Hathaway, BBC, Reuters, WSJ, Barron's, The Hindu.

## How it is made

`main.py` (Python 3 stdlib only — no Pillow, no network, no randomness)
draws `entry.png` deterministically with its own 5×7 bitmap font and PNG
encoder, so two runs write byte-identical output.

```sh
python3 main.py        # writes /output/entry.png (1024x1024, <=1 MiB)
python3 main.py --output-dir ./out
```

## Competition

Built for the [news-image-20261203](https://make.fun/bounty/news-image-20261203)
bounty on [make.fun](https://make.fun) — "Sum up 3 December's world news
in one image". Top 50 entries share $100.

## License

MIT — see [LICENSE](LICENSE).
