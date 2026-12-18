#!/usr/bin/env python3
"""Paints the backdrops of the places, the minigames, the playdate and the room with a local
ComfyUI: tools/assets/places/<name>.png, packed onto the card by tools/pack_habitats.py.

    python tools/gen_places.py --list
    python tools/gen_places.py --only park            # one picture
    python tools/gen_places.py --all [--skip-existing]
    python tools/gen_places.py --only park --seed-offset 3    # re-roll one you did not like
    python tools/gen_places.py --sketches             # just the layout sketches -> tools/cache/places_sketch/
    python tools/gen_places.py --preview              # contact sheet -> tools/cache/places_preview.png

These screens were drawn in code: a flat colour, a gradient and a few rectangles. Each picture
here is painted over a LAYOUT SKETCH (img2img) rather than from nothing, because the firmware
still draws the moving and tappable things on top -- the creature stands on FP_GROUND (y 376),
the fishing pier, the shop counter, the healing machine, the garden plot and the stage are where
the code expects them -- so the floor line and the big shapes have to land in the same place
every time. The sketch fixes the composition and the prompt paints it.

Same toolchain as gen_battle.py and gen_scenery.py: DreamShaper 8 (SD 1.5) through the ComfyUI
HTTP API, fixed seeds, prompts that name no Pokemon, no characters and no places from the games.
The firmware dims the outdoor ones itself at night, so there is one picture per place.
"""
import argparse
import io
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_battle as gb   # the ComfyUI client (upload, render) and the checkpoint

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "places")
CACHE = os.path.join(HERE, "cache")
SKETCH = os.path.join(CACHE, "places_sketch")
RAW = os.path.join(CACHE, "places_raw")
DENOISE = 0.80
COLORS = 128                         # quantised for a crisp pixel-art look; the card stores RGB565

STYLE = ("detailed 16-bit pixel art video game background, cozy, vibrant colours, soft light, "
         "clean shapes, no characters, no people, no animals, no text")
NEGATIVE = ("people, person, character, animal, creature, monster, pokemon, text, letters, words, "
            "watermark, logo, signature, frame, border, user interface, buttons, blurry, photo, "
            "realistic, ugly, deformed, noise, red ball, balloon")

SKY = (150, 205, 240); SKY2 = (225, 240, 236); GRASS = (88, 170, 92); SOIL = (120, 86, 56)
WOOD = (176, 122, 69); DARKWOOD = (126, 85, 48)

# name -> (file number on the card, size, scene words, layout: [(shape, box, colour)] in screen pixels)
# The file number is what the firmware asks for (plcNN.bin, PLC_* in StarGotchi.ino): append only.
G = 376   # the floor line of the places and the minigames
PICTURES = {
    "games":   (0, (466, 466), "a wide sunny meadow field, low horizon, soft blue sky with a few small clouds, "
                "distant green hills and round trees, flat short grass across the bottom, calm and simple, "
                "open empty sky", [("sky", 0, G), ("rect", (0, G - 40, 466, G), (120, 180, 110)), ("rect", (0, G, 466, 466), GRASS)]),
    "park":    (1, (466, 466), "a sunny city park, green lawn, big leafy trees at the left and right edges, a wooden "
                "bench on the right, flower beds along the front, blue sky", [("sky", 0, G), ("rect", (0, G - 50, 466, G), (130, 190, 120)),
                ("rect", (0, G, 466, 466), GRASS), ("tree", (70, G, 3)), ("tree", (400, G, 3)), ("rect", (300, G - 34, 370, G - 24), WOOD)]),
    "shop":    (2, (466, 466), "inside a small cosy general store, wooden shelves full of colourful goods along the "
                "back wall, a long wooden shop counter across the front, warm light, wooden floor",
                [("rect", (0, 0, 466, G), (240, 216, 168)), ("rect", (0, G, 466, 466), WOOD), ("rect", (80, 184, 386, 190), DARKWOOD),
                 ("rect", (80, 246, 386, 252), DARKWOOD), ("rect", (60, 290, 406, 316), (156, 90, 52))]),
    "center":  (3, (466, 466), "inside a bright pink and white clinic lobby, a long pink reception counter across the "
                "front, a big red cross sign high on the back wall, clean white tiled floor, soft light",
                [("rect", (0, 0, 466, G), (248, 200, 208)), ("rect", (0, G, 466, 466), (232, 232, 240)), ("rect", (201, 120, 265, 184), (230, 60, 60)),
                 ("rect", (60, 290, 406, 316), (224, 80, 96))]),
    "garden":  (4, (466, 466), "a sunny vegetable garden, an empty patch of tilled brown soil in the middle, small "
                "trees at the edges, a picket fence at the back, flowers, blue sky",
                [("sky", 0, G), ("rect", (0, G - 40, 466, G), (130, 190, 120)), ("rect", (0, G, 466, 466), GRASS),
                 ("rect", (170, G - 18, 296, G + 12), (106, 72, 44)), ("tree", (60, G, 2)), ("tree", (410, G, 2))]),
    "school":  (5, (466, 466), "inside a sunny classroom, a big empty green chalkboard on the back wall, a wall clock, "
                "windows with daylight, wooden floor",
                [("rect", (0, 0, 466, G), (216, 232, 200)), ("rect", (0, G, 466, 466), (200, 154, 96)), ("rect", (113, 98, 353, 190), (40, 90, 60))]),
    "teeth":   (6, (466, 466), "inside a clean bright bathroom, light blue and white tiled walls, a round mirror above a "
                "white sink in the middle of the back wall, towels, tiled floor",
                [("rect", (0, 0, 466, G), (216, 240, 248)), ("rect", (0, G, 466, 466), (232, 232, 240)), ("rect", (173, 104, 293, 164), (200, 224, 240))]),
    "lake":    (7, (466, 466), "a calm blue lake seen from the shore, green far shore with trees, blue sky with clouds, "
                "a small wooden fishing pier coming in from the left edge",
                [("sky", 0, 200), ("rect", (0, 200, 466, 220), GRASS), ("rect", (0, 220, 466, 466), (70, 140, 190)),
                 ("rect", (0, 300, 170, 318), WOOD)]),
    "kitchen": (9, (466, 466), "inside a cosy kitchen, cupboards and shelves with jars and pots on the back wall, a "
                "stove, warm light, tiled floor",
                [("rect", (0, 0, 466, G), (248, 224, 192)), ("rect", (0, G, 466, 466), (200, 176, 144)), ("rect", (0, 250, 466, G), (190, 150, 110))]),
    "beach":   (10, (466, 466), "a sunny sandy beach, turquoise sea with gentle waves on the horizon, blue sky, wide "
                "smooth sand in the foreground", [("sky", 0, 200), ("rect", (0, 200, 466, 280), (90, 170, 210)), ("rect", (0, 280, 466, 466), (240, 220, 168))]),
    "library": (11, (466, 466), "inside a cosy library, tall wooden bookshelves full of colourful books along the back "
                "wall, warm lamp light, wooden floor, a rug",
                [("rect", (0, 0, 466, G), (232, 216, 184)), ("rect", (0, G, 466, 466), (156, 106, 64)), ("rect", (60, 100, 406, 300), (130, 90, 60))]),
    "music":   (12, (466, 466), "inside a small music hall, a wooden stage across the front, deep purple curtains, soft "
                "spotlights from above, speakers at the sides",
                [("rect", (0, 0, 466, G), (80, 60, 120)), ("rect", (0, G, 466, 466), DARKWOOD), ("rect", (60, 300, 406, 320), WOOD)]),
    "contest": (13, (466, 466), "inside a bright pink contest hall, a wooden stage across the front, ribbons and "
                "bunting, spotlights, an audience area hidden in shadow",
                [("rect", (0, 0, 466, G), (248, 212, 220)), ("rect", (0, G, 466, 466), (224, 80, 96)), ("rect", (60, 300, 406, 314), WOOD)]),
    "jobs":    (15, (466, 466), "inside a small town job office, a big empty cork notice board on the back wall, potted "
                "plants, a window, wooden floor, warm light",
                [("rect", (0, 0, 466, G), (216, 232, 200)), ("rect", (0, G, 466, 466), WOOD), ("rect", (73, 104, 393, 334), (200, 154, 96))]),
    "nursery": (16, (466, 466), "a sunny daycare garden, a white picket fence across the middle, a green lawn in "
                "front, a small cottage and trees behind the fence, blue sky",
                [("sky", 0, 230), ("rect", (0, 230, 466, 466), (140, 208, 124)), ("rect", (30, 196, 436, 246), (250, 250, 250))]),
    "mine":    (20, (466, 466), "inside a dark rocky mine cave, stalactites, wooden support beams, a glowing oil "
                "lantern hanging on the left, small gemstones in the rock walls, a dirt floor",
                [("rect", (0, 0, 466, G), (60, 50, 74)), ("rect", (0, G, 466, 466), (74, 60, 52)), ("glow", (70, 230, 54))]),
    # the playdate's stage is two screens wide: one panorama, split into the left and right ball
    "playdate": (21, (932, 466), "a wide panoramic sunny meadow, rolling green hills, a few trees far away, blue sky "
                 "with clouds, flat grass with small flowers across the bottom",
                 [("sky", 0, 300), ("rect", (0, 230, 932, 300), (120, 190, 130)), ("rect", (0, 300, 932, 466), GRASS)]),
    # the creature's room, empty: the furniture is drawn over it. Four wallpapers.
    "room_cream": (23, (466, 312), "an empty cosy bedroom seen from the front, cream striped wallpaper, a wooden "
                   "skirting board, warm wooden floorboards, soft daylight, nothing on the wall",
                   [("rect", (0, 0, 466, 228), (244, 232, 208)), ("rect", (0, 218, 466, 228), WOOD), ("rect", (0, 228, 466, 312), (200, 154, 96))]),
    "room_blue":  (24, (466, 312), "an empty cosy bedroom seen from the front, light blue striped wallpaper, a wooden "
                   "skirting board, warm wooden floorboards, soft daylight, nothing on the wall",
                   [("rect", (0, 0, 466, 228), (196, 220, 244)), ("rect", (0, 218, 466, 228), WOOD), ("rect", (0, 228, 466, 312), (200, 154, 96))]),
    "room_pink":  (25, (466, 312), "an empty cosy bedroom seen from the front, soft pink striped wallpaper, a wooden "
                   "skirting board, warm wooden floorboards, soft daylight, nothing on the wall",
                   [("rect", (0, 0, 466, 228), (248, 212, 220)), ("rect", (0, 218, 466, 228), WOOD), ("rect", (0, 228, 466, 312), (200, 154, 96))]),
    "room_mint":  (26, (466, 312), "an empty cosy bedroom seen from the front, mint green striped wallpaper, a wooden "
                   "skirting board, warm wooden floorboards, soft daylight, nothing on the wall",
                   [("rect", (0, 0, 466, 228), (208, 240, 224)), ("rect", (0, 218, 466, 228), WOOD), ("rect", (0, 228, 466, 312), (200, 154, 96))]),
}
RE_ROLL = {"lake": 2, "nursery": 4, "contest": 1}   # name -> seed offset of the render that was kept


def render_size(size):
    """What SD 1.5 renders well at the picture's shape (multiples of 64)."""
    w, h = size
    return (1024, 512) if w > 2 * h - 10 else (768, 512) if w > h * 1.3 else (640, 640)


def sketch(name):
    _, size, _, layout = PICTURES[name]
    im = Image.new("RGB", size, SKY)
    d = ImageDraw.Draw(im)
    for item in layout:
        kind = item[0]
        if kind == "sky":
            y0, y1 = item[1], item[2]
            for y in range(y0, y1):
                t = (y - y0) / max(1, y1 - y0)
                d.line([(0, y), (size[0], y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(SKY, SKY2)))
        elif kind == "rect":
            d.rectangle(item[1], fill=item[2])
        elif kind == "tree":
            x, g, s = item[1]
            d.rectangle((x - 3 * s, g - 14 * s, x + 3 * s, g), fill=(126, 85, 48))
            d.ellipse((x - 16 * s, g - 38 * s, x + 16 * s, g - 10 * s), fill=(60, 138, 76))
        elif kind == "glow":
            x, y, r = item[1]
            d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 120, 70))
            d.ellipse((x - r // 2, y - r // 2, x + r // 2, y + r // 2), fill=(255, 210, 110))
    return im.resize(render_size(size), Image.BILINEAR)


def to_picture(raw_png, size):
    im = Image.open(io.BytesIO(raw_png)).convert("RGB").resize(size, Image.LANCZOS)
    return im.quantize(colors=COLORS, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")


def make(server, name, offset):
    num, size, words, _ = PICTURES[name]
    seed = 9500 + num * 10 + RE_ROLL.get(name, 0) + offset
    os.makedirs(RAW, exist_ok=True)
    buf = io.BytesIO()
    sketch(name).save(buf, "PNG")
    init = gb.upload(server, buf.getvalue(), "tamapoke_place_%s.png" % name)
    w, h = render_size(size)
    gb.W, gb.H, gb.NIGHT_DENOISE = w, h, DENOISE      # gen_battle's workflow reads these
    gb.NEGATIVE = NEGATIVE
    raw = gb.render(server, "%s, %s" % (words, STYLE), seed, init)
    open(os.path.join(RAW, name + ".png"), "wb").write(raw)
    pic = to_picture(raw, size)
    os.makedirs(OUT, exist_ok=True)
    pic.save(os.path.join(OUT, name + ".png"))
    print("%-11s seed %d -> %s" % (name, seed, os.path.join(OUT, name + ".png")))


def preview():
    names = [n for n in PICTURES if os.path.exists(os.path.join(OUT, n + ".png"))]
    if not names:
        raise SystemExit("nothing painted yet")
    cell = 300
    cols = 5
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 18)), "white")
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + ".png"))
        im.thumbnail((cell, cell))
        x, y = (i % cols) * cell, (i // cols) * (cell + 18)
        sheet.paste(im, (x, y + 18))
        d.text((x + 4, y + 3), n, fill="black")
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "places_preview.png")
    sheet.save(p)
    print(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--only")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--sketches", action="store_true")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    if a.list:
        for n, (num, size, words, _) in PICTURES.items():
            print("plc%02d %-11s %dx%d  %s" % (num, n, size[0], size[1], words))
        return
    if a.sketches:
        os.makedirs(SKETCH, exist_ok=True)
        for n in PICTURES:
            sketch(n).save(os.path.join(SKETCH, n + ".png"))
        print(SKETCH)
        return
    if a.preview:
        preview()
        return
    todo = [a.only] if a.only else list(PICTURES) if a.all else []
    if not todo:
        ap.error("--only NAME, --all, --list, --sketches or --preview")
    for n in todo:
        if n not in PICTURES:
            raise SystemExit("no picture called %r (see --list)" % n)
        if a.skip_existing and os.path.exists(os.path.join(OUT, n + ".png")):
            continue
        make(a.server, n, a.seed_offset)


if __name__ == "__main__":
    main()
