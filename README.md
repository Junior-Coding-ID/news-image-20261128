# The World in One Day — 28 November 2026

[![Rank](https://make.fun/badge/news-image-20261128/Junior-Coding-ID/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/Junior-Coding-ID/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)
[![Bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)

One image summing up the world's news of Saturday, 28 November 2026:
**39 verified stories, 9 global regions, 11 hand-drawn editorial scenes** in a
3-tier panorama (masthead + Lead + 2 Co-Leads + regional wires + footer).

- `main.ts` — the entry program (Node stdlib only): copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`. No rendering, no fonts, no network.
- `render.py` — the build-session renderer (Python + PIL, DejaVu fonts) that
  drew `entry.png` from the FINAL LOCK v28 design. It runs only on the build
  VM, never in the grader.
- `entry.png` — the rendered 1024×1024 image (JPEG, ≤ 1 MiB, deterministic).

## License

MIT — see [LICENSE](LICENSE).
