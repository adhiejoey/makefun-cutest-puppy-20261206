# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/adhiejoey/makefun-cutest-puppy-20261206/rank.svg)](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/adhiejoey/makefun-cutest-puppy-20261206/reward.svg)](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws one cute puppy image with code, for the
[make.fun bounty](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8).

## The puppy

A golden-cream puppy portrait drawn procedurally in pure Python: huge glossy eyes
with double highlights, floppy dark-brown ears, a **heart-shaped nose**, a pink
bow, blush cheeks, a little tongue peeking out, toe-bean front paws, and floating
hearts — built to make the viewer say "aww" at first glance.

## Run

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

- Python 3.13, **stdlib only** — no third-party imports, no network, no files read.
- Output: one PNG, 900×900, well under the 1 MiB / 1024×1024 gate.
- Fully deterministic: two runs produce byte-identical output.
- Fail-fast guard: the program validates the PNG header and size after writing
  and exits non-zero if the output is broken.

## Files

- `main.py` — the whole program (drawing + pure-Python PNG writer)
- `STRATEGY.md` — the WOW idea and composition plan
- `SESSION-BUILDER.md` — build notes and gate checklist
