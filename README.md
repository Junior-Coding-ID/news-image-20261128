# The World in One Day — news-image-20261128

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Junior-Coding-ID/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Junior-Coding-ID/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image summing up the world's news of **Saturday, 28 November 2026**:
**38 verified stories, 9 global regions, 11 drawn scenes** in a 3-tier
illustrated editorial panorama — *The World in One Day*.

Style: editorial ink linework + flat warm gouache on warm paper
(The Economist / New Yorker register), one consistent style bible for all
11 scenes. No photos, no collage, no gradients, no neon.

## Run

```bash
python3 main.py
```

Writes one image to `$MAKEFUN_OUTPUT_DIR` (or `$MAKEFUN_OUTPUT`, or
`/output` by default) as `entry.png` — JPEG bytes, 1024×1024, 4:4:4,
quality 90, ≤ 1 MiB. No network. Fully deterministic: two runs produce
byte-identical output (same SHA-256).

Requires Python 3.12+ and Pillow 10.2+, with the Noto Serif / Noto Sans
fonts from `/usr/share/fonts/truetype/noto/`.

## Layout

- Masthead: title, date, story count — then 11 zones on a fixed grid
  (Tier 1 Lead + 2 Co-Leads, Tier 2 wires/anchors, Tier 3 regional
  anchors + wires) and a source-credit footer.
- All headlines and captions are verbatim from the verified brief.
- Story #12 (Bethlehem Advent Launch) is **excluded**: the source cited
  for it was a wrong PBS Gaza/MSF link for a dropped story, and no
  replacement source was verified. It is kept in `main.py` flagged
  `enabled=False` so it can be restored if a valid source is verified.

## Files

- `main.py` — the program (the whole entry: data, layout, drawing)
- `entry.png` — reference render produced by `main.py`
- `README.md` — this file
- `LICENSE` — MIT
