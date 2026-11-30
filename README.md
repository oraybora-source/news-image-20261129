# Sunday 29 November 2026: 46 dated stories, 13 regions — Spain's right wins 186 seats, Hormuz tanker claim, Zelensky ceasefire offer

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/oraybora-source/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/oraybora-source/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One-page newspaper image summing up the world's news of **Sunday 29 November 2026** — 46 dated stories across 13 regions, all of which happened or were first reported on that day in some time zone.

**The day's three biggest stories:**

- **Spain's right wins 186 of 350 seats** — the one giant hero: PP 132 + UPN 2, Vox 52, Others 48, PSOE 116; a majority is 176; 99.7% counted. Sánchez concedes.
- **Iran's Guards claim 3 tankers hit by mines in Hormuz** (CLAIM — unverified; the US says the main lanes are clear).
- **Zelensky offers a ceasefire on the current front line** — "a very big compromise".

The page also carries a world map with 13 numbered pins, a UTC time strip, a region strip with counts per region, a DATE CHECK box (what was *not* Sunday's news, plus the Kamchatka time-zone note), and a HOW SURE legend (OFFICIAL / CONFIRMED / REPORTED / CLAIM).

## How it is built

`main.py` (Python 3, standard library + Pillow when available) draws the whole page itself — every scene is a simple geometric drawing made by the program, no downloaded images, no network at run time, fully deterministic.

- With Pillow: full newspaper rendering with the bundled default font.
- Without Pillow: a pure-stdlib fallback renders the same page with a tiny built-in bitmap font and hand-encoded PNG.

Run it:

```sh
python3 main.py out/entry.png
```

With no argument the output goes to `$MAKEFUN_OUTPUT_DIR/entry.png`, then `/output/entry.png`, then `output/entry.png`.

## Entry

- Competition: `news-image-20261129` — "Sum up 29 November's world news in one image"
- Output: `entry.png` (1024 × 1024, under 1 MiB)
