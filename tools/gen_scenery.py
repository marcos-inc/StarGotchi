#!/usr/bin/env python3
"""The sector landscapes of the scenery pack, drawn in code by tools/worlds.py:
tools/assets/scenery/<sector>_<d|t|n>.png (233 x 156, shown doubled above the care panel), packed
onto the card by tools/pack_scenery.py.

    python3 tools/gen_scenery.py && python3 tools/pack_scenery.py

Three moods per sector: d day, t golden hour (the first two hours of the day and the last two
before night), n night -- the firmware picks one by the clock (scenery.h: sceneryVariant).
The top rows carry the name and the clock, so they are eased toward white (or black at night).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from worlds import SECTOR_KEYS, paint, mix   # noqa: E402

OUT = os.path.join(HERE, "assets", "scenery")
OUT_W, OUT_H = 233, 156              # half size; the firmware doubles it
COLORS = 48                          # the card format allows 64
REGIONS = [(k, k.upper()) for k in SECTOR_KEYS]   # in sector order: bg<n> is sector n-1

FADE_ROWS = 46
FADE_MAX = 0.34


def fade_top(im, mood):
    px = im.load()
    to = (0, 0, 0) if mood == "n" else (255, 255, 255)
    for y in range(FADE_ROWS):
        t = FADE_MAX * (1.0 - y / FADE_ROWS) ** 2
        for x in range(im.width):
            px[x, y] = mix(px[x, y], to, t)
    return im


def main():
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    for key, _ in REGIONS:
        for mood in "dtn":
            im = fade_top(paint(key, mood, OUT_W, OUT_H), mood)
            im = im.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            im.save(os.path.join(OUT, "%s_%s.png" % (key, mood)))
    print("%d landscapes -> %s" % (len(REGIONS) * 3, os.path.relpath(OUT, HERE)))


if __name__ == "__main__":
    main()
