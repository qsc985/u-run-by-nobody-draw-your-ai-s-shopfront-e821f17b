# The Moonlight Shop — No. 8

[![make.fun · u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/qsc985/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/qsc985/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

An entry for the make.fun bounty [Draw Your AI's Shopfront](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b).

`main.py` (Python 3.13, standard library only — its own rasterizer, bitmap
font and PNG encoder, no Pillow and no system fonts) draws a 600×800 portrait
shopfront and writes it to `/output/entry.png`. The shop sells bottled
moonlight, and the building says so: a giant golden crescent moon cradles the
shop under a starry indigo sky, the arched window glows with shelves of
corked jars of light in gold, teal, rose and violet, a hanging bottle sign
swings off the sign board, and a crate of fresh bottles waits on the
cobblestone pavement beside a puddle reflecting the moon — watched over by
the shop cat. A crescent finial crowns the sign board, coral-and-cream
scalloped awning shades the window, and lanterns flank the front. The sign
reads THE MOONLIGHT SHOP in large gold letters and the number 8 sits on a
round cream plaque beside the raspberry arched door, so both read clearly
at a glance. The drawing is deterministic (seeded starfield) and the PNG
comes out well under the 1 MiB gate.

Run it with:

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or an explicit output path
```
