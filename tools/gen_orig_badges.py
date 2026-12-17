#!/usr/bin/env python3
"""Original gym badges, drawn by code as pixel art: tools/assets/badges/<REGION>_<n>_<32|48>.png

    python3 tools/gen_orig_badges.py              # every region defined below
    python3 tools/gen_orig_badges.py --preview    # contact sheet -> tools/cache/orig_badges.png
    python3 tools/gen_badges.py                   # then: the PNGs -> badges.h

Our own designs, not copies of the games' badges: one per gym, themed on the leader's type,
all in one family -- a medal whose OUTLINE is the gym's own shape, a rim in the region's metal, an
enamel field in the type's colour, and the type's emblem raised in the middle. Every shape is
drawn at the target size with no anti-aliasing, so both sizes are crisp pixel art (the 48 px one is
the win screen's, drawn at 2x; the 32 px one sits 1:1 on the player card).

Light comes from the top left everywhere: the rim and the field each get a light, a mid and a dark
tone by how far a pixel is along that diagonal, then a one pixel near-black outline and two glints.
"""
import argparse
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "badges")
PREVIEW = os.path.join(HERE, "cache", "orig_badges.png")
INK = (30, 26, 38)

# region metal: (light, mid, dark)
METALS = {
    "KANTO":  ((255, 232, 140), (226, 178, 62), (150, 102, 34)),      # brass
    "JOHTO":  ((246, 248, 255), (186, 194, 212), (112, 120, 144)),    # silver
    "HOENN":  ((255, 196, 150), (214, 126, 76), (138, 70, 40)),       # copper
    "SINNOH": ((228, 246, 255), (150, 190, 214), (84, 116, 150)),     # platinum, cool
    "UNOVA":  ((170, 176, 196), (100, 106, 128), (54, 58, 76)),       # gunmetal
    "KALOS":  ((255, 214, 214), (224, 150, 150), (156, 88, 98)),      # rose gold
    "ALOLA":  ((255, 250, 236), (228, 214, 184), (166, 140, 110)),    # seashell
}

# type -> enamel (light, mid, dark) and emblem colour (light, dark)
TYPES = {
    "rock":     (((214, 190, 150), (170, 140, 100), (118, 92, 64)), ((250, 240, 220), (92, 70, 48))),
    "water":    (((130, 200, 255), (60, 140, 230), (32, 84, 170)), ((240, 250, 255), (20, 60, 130))),
    "electric": (((84, 96, 140), (52, 60, 100), (32, 36, 66)), ((255, 226, 70), (120, 70, 10))),
    "grass":    (((150, 226, 120), (80, 176, 80), (40, 116, 56)), ((240, 255, 220), (24, 80, 40))),
    "poison":   (((214, 150, 232), (160, 90, 196), (104, 50, 140)), ((250, 230, 255), (70, 30, 96))),
    "psychic":  (((255, 160, 200), (234, 90, 150), (170, 44, 100)), ((255, 240, 248), (110, 20, 60))),
    "fire":     (((255, 170, 100), (240, 100, 50), (176, 50, 30)), ((255, 240, 170), (120, 30, 20))),
    "ground":   (((206, 140, 96), (164, 100, 64), (112, 64, 40)), ((255, 236, 200), (96, 64, 30))),
    "flying":   (((180, 214, 255), (120, 160, 236), (76, 104, 186)), ((255, 255, 255), (50, 70, 140))),
    "bug":      (((200, 226, 90), (150, 184, 44), (96, 126, 24)), ((255, 250, 210), (60, 80, 10))),
    "normal":   (((236, 226, 200), (196, 184, 156), (140, 128, 104)), ((255, 250, 240), (100, 90, 70))),
    "ghost":    (((150, 130, 210), (100, 80, 160), (62, 48, 110)), ((240, 236, 255), (40, 28, 70))),
    "fighting": (((236, 120, 100), (196, 70, 56), (136, 40, 36)), ((255, 236, 210), (100, 30, 24))),
    "steel":    (((206, 214, 226), (150, 160, 180), (96, 104, 124)), ((250, 252, 255), (60, 66, 82))),
    "ice":      (((200, 244, 255), (130, 210, 236), (70, 150, 190)), ((255, 255, 255), (40, 100, 140))),
    "dragon":   (((150, 130, 255), (100, 76, 220), (60, 40, 150)), ((255, 226, 120), (40, 20, 90))),
    "fairy":    (((255, 196, 232), (240, 140, 200), (190, 84, 150)), ((255, 250, 255), (140, 40, 100))),
    "dark":     (((120, 110, 130), (76, 68, 86), (44, 38, 52)), ((255, 220, 120), (30, 24, 36))),
}

# gym -> (type, frame shape)
# Order = the ladder order in trainers.h; types are the leaders' specialities there.
REGIONS = {
    "KANTO":  [("rock", "octagon"), ("water", "drop"), ("electric", "star"), ("grass", "leaf"),
               ("poison", "hexagon"), ("psychic", "circle"), ("fire", "shield"), ("ground", "diamond")],
    "JOHTO":  [("flying", "kite"), ("bug", "circle"), ("normal", "star"), ("ghost", "drop"),
               ("fighting", "shield"), ("steel", "octagon"), ("ice", "hexagon"), ("dragon", "diamond")],
    "HOENN":  [("rock", "pentagon"), ("fighting", "shield"), ("electric", "diamond"), ("fire", "drop"),
               ("normal", "octagon"), ("flying", "kite"), ("psychic", "circle"), ("water", "hexagon")],
    "SINNOH": [("rock", "octagon"), ("grass", "leaf"), ("ghost", "heart"), ("fighting", "shield"),
               ("water", "drop"), ("steel", "hexagon"), ("ice", "star"), ("electric", "diamond")],
    "UNOVA":  [("normal", "circle"), ("poison", "hexagon"), ("bug", "leaf"), ("electric", "star"),
               ("ground", "pentagon"), ("flying", "kite"), ("dragon", "shield"), ("water", "drop")],
    "KALOS":  [("bug", "hexagon"), ("rock", "octagon"), ("fighting", "shield"), ("grass", "leaf"),
               ("electric", "star"), ("fairy", "heart"), ("psychic", "circle"), ("ice", "diamond")],
    "ALOLA":  [("normal", "circle"), ("water", "drop"), ("fire", "shield"), ("grass", "leaf"),
               ("electric", "star"), ("fairy", "heart"), ("dark", "pentagon"), ("ground", "diamond")],
}


# ---------- shapes, in a unit square (0..1), as polygons ----------

def poly_regular(n, rot=0.0, r=0.5, cx=0.5, cy=0.5):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n))
            for k in range(n)]


def frame(shape):
    if shape == "octagon":
        return poly_regular(8, math.pi / 8, 0.5)
    if shape == "hexagon":
        return poly_regular(6, math.pi / 6, 0.5)
    if shape == "diamond":
        return [(0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5)]
    if shape == "circle":
        return poly_regular(48, 0, 0.5)
    if shape == "pentagon":
        return poly_regular(5, -math.pi / 2, 0.52, 0.5, 0.54)
    if shape == "kite":
        return [(0.5, 0.0), (0.92, 0.36), (0.5, 1.0), (0.08, 0.36)]
    if shape == "heart":
        pts = []
        for k in range(40):
            t = 2 * math.pi * k / 40
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((0.5 + x / 34.0, 0.46 - y / 31.0))
        return pts
    if shape == "shield":
        pts = [(0.06, 0.04), (0.94, 0.04), (0.94, 0.48)]
        for k in range(1, 12):                       # the curved lower half to a point
            t = k / 12.0
            pts.append((0.94 - 0.44 * t, 0.48 + 0.52 * math.sin(t * math.pi / 2)))
        pts += [(0.5, 1.0)]
        pts += [(1.0 - x, y) for x, y in reversed(pts[2:-1])]
        return pts
    if shape == "drop":
        pts = []
        for k in range(33):                          # round bottom, pointed top
            a = math.pi * k / 32
            pts.append((0.5 + 0.40 * math.cos(a), 0.60 + 0.40 * math.sin(a)))
        pts.append((0.5, 0.0))
        return pts
    if shape == "star":
        pts = []
        for k in range(16):
            r = 0.5 if k % 2 == 0 else 0.36
            a = -math.pi / 2 + math.pi * k / 8
            pts.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
        return pts
    if shape == "leaf":
        pts = []
        for k in range(25):                          # two arcs meeting at the tips, tilted
            t = k / 24.0
            pts.append((t, 0.5 - 0.42 * math.sin(math.pi * t)))
        for k in range(1, 24):
            t = 1 - k / 24.0
            pts.append((t, 0.5 + 0.42 * math.sin(math.pi * t)))
        c, s = math.cos(-math.pi / 4), math.sin(-math.pi / 4)
        return [(0.5 + (x - 0.5) * c * 1.15 - (y - 0.5) * s * 1.15,
                 0.5 + (x - 0.5) * s * 1.15 + (y - 0.5) * c * 1.15) for x, y in pts]
    raise ValueError(shape)


# ---------- emblems, in the unit square, drawn on the field ----------

def emblem(draw, kind, box, fill):
    """Draws the type's emblem into box = (x0, y0, x1, y1) with no anti-aliasing."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    P = lambda pts: [(x0 + x * w, y0 + y * h) for x, y in pts]
    if kind == "rock":
        draw.polygon(P([(0.2, 0.75), (0.32, 0.35), (0.55, 0.2), (0.8, 0.4), (0.85, 0.75)]), fill=fill)
    elif kind == "water":
        pts = [(0.5 + 0.28 * math.cos(math.pi * k / 16), 0.62 + 0.28 * math.sin(math.pi * k / 16)) for k in range(17)]
        draw.polygon(P(pts + [(0.5, 0.1)]), fill=fill)
    elif kind == "electric":
        draw.polygon(P([(0.58, 0.05), (0.22, 0.55), (0.48, 0.55), (0.38, 0.95), (0.8, 0.4), (0.53, 0.4)]), fill=fill)
    elif kind == "grass":                            # a leaf on a short stem, tip to the top right
        pts = [(0.12 + 0.76 * t, 0.88 - 0.76 * t - 0.30 * math.sin(math.pi * t)) for t in [k / 12.0 for k in range(13)]]
        pts += [(0.12 + 0.76 * t, 0.88 - 0.76 * t + 0.30 * math.sin(math.pi * t)) for t in [1 - k / 12.0 for k in range(1, 12)]]
        draw.polygon(P(pts), fill=fill)
    elif kind == "poison":
        draw.ellipse(P([(0.2, 0.15), (0.8, 0.7)]), fill=fill)
        draw.ellipse(P([(0.62, 0.68), (0.82, 0.88)]), fill=fill)
        draw.ellipse(P([(0.18, 0.74), (0.32, 0.88)]), fill=fill)
    elif kind == "psychic":
        draw.ellipse(P([(0.08, 0.28), (0.92, 0.72)]), fill=fill)
    elif kind == "fire":
        draw.polygon(P([(0.5, 0.05), (0.72, 0.4), (0.8, 0.7), (0.65, 0.92), (0.35, 0.92), (0.2, 0.7),
                        (0.3, 0.45), (0.42, 0.55)]), fill=fill)
    elif kind == "ground":
        draw.polygon(P([(0.1, 0.8), (0.4, 0.25), (0.55, 0.5), (0.68, 0.35), (0.9, 0.8)]), fill=fill)
    elif kind == "flying":                           # a wing, feathers to the lower left
        draw.polygon(P([(0.9, 0.15), (0.75, 0.55), (0.45, 0.85), (0.1, 0.9), (0.3, 0.7), (0.15, 0.68),
                        (0.4, 0.5), (0.3, 0.45), (0.6, 0.3)]), fill=fill)
    elif kind == "bug":                              # a beetle: body, head, antennae
        draw.ellipse(P([(0.22, 0.3), (0.78, 0.92)]), fill=fill)
        draw.ellipse(P([(0.36, 0.12), (0.64, 0.38)]), fill=fill)
        draw.line(P([(0.42, 0.16), (0.3, 0.04)]), fill=fill)
        draw.line(P([(0.58, 0.16), (0.7, 0.04)]), fill=fill)
    elif kind == "normal":                           # a plain four-point star
        draw.polygon(P([(0.5, 0.05), (0.62, 0.38), (0.95, 0.5), (0.62, 0.62), (0.5, 0.95), (0.38, 0.62),
                        (0.05, 0.5), (0.38, 0.38)]), fill=fill)
    elif kind == "ghost":                            # a sheet ghost with a wavy hem
        draw.ellipse(P([(0.2, 0.1), (0.8, 0.7)]), fill=fill)
        draw.polygon(P([(0.2, 0.4), (0.8, 0.4), (0.8, 0.9), (0.68, 0.78), (0.56, 0.92), (0.44, 0.78),
                        (0.32, 0.92), (0.2, 0.8)]), fill=fill)
    elif kind == "fighting":                         # a fist: knuckles and a thumb
        draw.rectangle(P([(0.2, 0.3), (0.8, 0.8)]), fill=fill)
        draw.rectangle(P([(0.15, 0.4), (0.3, 0.7)]), fill=fill)
    elif kind == "steel":                            # a nut: hexagon
        draw.polygon(P(poly_regular(6, 0, 0.46)), fill=fill)
    elif kind == "ice":                              # a snowflake: three crossing bars
        wd = max(1, int(round(w / 7.0)))
        for a in (0, math.pi / 3, 2 * math.pi / 3):
            draw.line(P([(0.5 - 0.45 * math.cos(a), 0.5 - 0.45 * math.sin(a)),
                         (0.5 + 0.45 * math.cos(a), 0.5 + 0.45 * math.sin(a))]), fill=fill, width=wd)
    elif kind == "dragon":                           # a fang / claw
        draw.polygon(P([(0.25, 0.1), (0.8, 0.2), (0.7, 0.5), (0.45, 0.92), (0.4, 0.5)]), fill=fill)
    elif kind == "fairy":                            # a sparkle
        draw.polygon(P([(0.5, 0.0), (0.6, 0.4), (1.0, 0.5), (0.6, 0.6), (0.5, 1.0), (0.4, 0.6),
                        (0.0, 0.5), (0.4, 0.4)]), fill=fill)
        draw.ellipse(P([(0.36, 0.36), (0.64, 0.64)]), fill=fill)
    elif kind == "dark":                             # a crescent moon
        draw.ellipse(P([(0.12, 0.12), (0.88, 0.88)]), fill=fill)


def emblem_detail(draw, kind, box, dark, light):
    """A second colour on top of the emblem where the shape needs it to read."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    P = lambda pts: [(x0 + x * w, y0 + y * h) for x, y in pts]
    if kind == "rock":                               # facets
        draw.line(P([(0.55, 0.2), (0.5, 0.5), (0.2, 0.75)]), fill=dark)
        draw.line(P([(0.5, 0.5), (0.85, 0.75)]), fill=dark)
    elif kind == "grass":                            # the vein
        draw.line(P([(0.16, 0.84), (0.8, 0.2)]), fill=dark)
    elif kind == "psychic":                          # the eye's pupil
        draw.ellipse(P([(0.36, 0.3), (0.64, 0.7)]), fill=dark)
    elif kind == "poison":                           # the skull-ish drop gets two eyes
        draw.rectangle(P([(0.34, 0.36), (0.44, 0.48)]), fill=dark)
        draw.rectangle(P([(0.56, 0.36), (0.66, 0.48)]), fill=dark)
    elif kind == "fire":                             # the hot core
        draw.polygon(P([(0.5, 0.45), (0.62, 0.7), (0.56, 0.86), (0.44, 0.86), (0.38, 0.7)]), fill=light)
    elif kind == "dark":                             # bite the crescent out of the disc
        draw.ellipse(P([(0.34, 0.04), (1.0, 0.7)]), fill=(0, 0, 0, 0))
    elif kind == "fighting":                         # finger lines
        for fx in (0.4, 0.55, 0.7):
            draw.line(P([(fx, 0.3), (fx, 0.5)]), fill=dark)
    elif kind == "steel":                            # the hole
        draw.ellipse(P([(0.36, 0.36), (0.64, 0.64)]), fill=dark)
    elif kind == "ghost":                            # eyes
        draw.rectangle(P([(0.36, 0.34), (0.44, 0.48)]), fill=dark)
        draw.rectangle(P([(0.56, 0.34), (0.64, 0.48)]), fill=dark)
    elif kind == "bug":                              # wing seam
        draw.line(P([(0.5, 0.36), (0.5, 0.9)]), fill=dark)
    elif kind == "dragon":                           # glint along the fang
        draw.line(P([(0.32, 0.18), (0.48, 0.6)]), fill=light)
    elif kind == "ground":                           # snow cap
        draw.polygon(P([(0.4, 0.25), (0.48, 0.4), (0.32, 0.4)]), fill=light)


# ---------- the badge ----------

def mask_of(pts, size, inset=0.0):
    """A hard-edged mask of a unit polygon at size px, shrunk toward the centre by inset (0..0.5)."""
    m = Image.new("L", (size, size), 0)
    k = (size - 1) * (1 - 2 * inset)
    off = (size - 1) * inset
    ImageDraw.Draw(m).polygon([(off + x * k, off + y * k) for x, y in pts], fill=255)
    return m


def shade(m, tones, size):
    """Paints mask m in three tones by position along the top-left -> bottom-right diagonal."""
    lt, md, dk = tones
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px, mp = im.load(), m.load()
    lx, ly = 0.28 * (size - 1), 0.24 * (size - 1)      # where the light hits
    for y in range(size):
        for x in range(size):
            if mp[x, y]:
                t = math.hypot(x - lx, y - ly) / float(size - 1)
                px[x, y] = (lt if t < 0.30 else md if t < 0.62 else dk) + (255,)
    return im


def badge(region, slot, size):
    kind, shape = REGIONS[region][slot]
    metal = METALS[region]
    enamel, (em_l, em_d) = TYPES[kind]
    pts = frame(shape)
    rim = 2 if size <= 32 else 3
    outer = mask_of(pts, size, 1.0 / size)            # leave room for the outline
    inner = mask_of(pts, size, (1.0 + rim) / size + 0.06)
    im = shade(outer, metal, size)
    field = shade(inner, enamel, size)
    im.alpha_composite(field)
    # the raised emblem, with a one pixel drop shadow toward the bottom right
    eb = int(size * 0.25), int(size * 0.25), int(round(size * 0.75)), int(round(size * 0.75))
    sh = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sbox = (eb[0] + 1, eb[1] + 1, eb[2] + 1, eb[3] + 1)
    emblem(sd, kind, sbox, enamel[2] + (255,))
    emblem_detail(sd, kind, sbox, enamel[2] + (255,), enamel[2] + (255,))   # cut-outs apply to the shadow too
    im.alpha_composite(Image.composite(sh, Image.new("RGBA", sh.size, (0, 0, 0, 0)), inner))
    em = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(em)
    emblem(d, kind, eb, em_l + (255,))
    emblem_detail(d, kind, eb, em_d + (255,), em_l + (255,))
    im.alpha_composite(em)
    # outline: every transparent pixel touching the badge
    a = im.split()[3].point(lambda v: 255 if v else 0)
    ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (size, size), INK + (255,)), (0, 0), ring)
    out.alpha_composite(im)
    # two glints on the rim, top left
    px = out.load()
    for y in range(size):
        hit = [x for x in range(size) if px[x, y][3] and px[x, y][:3] == metal[0]]
        if hit and y > size * 0.12:
            px[hit[0] + 1, y] = (255, 255, 255, 255)
            if size > 32:
                px[hit[0] + 2, y] = (255, 255, 255, 255)
            break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    made = []
    for region in REGIONS:
        for i in range(8):
            for size in (32, 48):
                im = badge(region, i, size)
                im.save(os.path.join(OUT, "%s_%d_%d.png" % (region, i, size)))
            made.append((region, i))
    print("%d badges -> %s" % (len(made), os.path.relpath(OUT, HERE)))
    if a.preview:
        # each badge at 3x (32) and 2x (48), on the light card and on the night background
        cell = 110
        sheet = Image.new("RGB", (8 * cell + 10, len(REGIONS) * 2 * cell + 10), (242, 239, 225))
        dd = ImageDraw.Draw(sheet)
        for ri, region in enumerate(REGIONS):
            for i in range(8):
                for row, (size, k, bg) in enumerate(((32, 3, (242, 239, 225)), (48, 2, (20, 24, 40)))):
                    im = Image.open(os.path.join(OUT, "%s_%d_%d.png" % (region, i, size)))
                    im = im.resize((size * k, size * k), Image.NEAREST)
                    x, y = 10 + i * cell, 10 + (ri * 2 + row) * cell
                    dd.rectangle((x - 3, y - 3, x + 99, y + 99), fill=bg)
                    sheet.paste(im, (x, y), im)
        os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
        sheet.save(PREVIEW)
        print("preview ->", os.path.relpath(PREVIEW, HERE))


if __name__ == "__main__":
    main()
