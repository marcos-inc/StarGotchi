#!/usr/bin/env python3
"""The insignia, drawn by code as pixel art: insignia.h

    python3 tools/gen_insignia.py                  # write insignia.h
    python3 tools/gen_insignia.py --check          # exit 1 if insignia.h is out of date
    python3 tools/gen_insignia.py --sheet out.png  # contact sheet of all of them

Our own designs (docs/THEME.md: all art is original and drawn in code). There is one per
rung of every ladder: 8 per sector, 7 sectors, and a set PER SIDE, because the two sides
fight different ladders. Each is built from four parts:

  FRAME    one shape per rung (circle, shield, hexagon ... star), the same in every sector,
           so the n-th insignia of any sector is recognisably the n-th;
  METAL    one per sector (Tatooine sand-brass, Hoth frost-silver, Mustafar ember-copper..);
  ENAMEL   the colour of the rung's specialty affinity (sw_ladders.py), with that
           affinity's EMBLEM raised in the middle (saber, bolt, gear, flame, flake...);
  SIDE     Light insignia are WINGED medals, Dark ones are TOOTHED plaques. Generic
           heraldry of our own, not the Rebel or Imperial emblems.

Two sizes: 32 px (1:1 on the player card) and 48 px (2x on the win screen), both drawn
at size with no anti-aliasing. Stored 4 bits a pixel (15 = transparent, at most 15 colours),
so both sides together cost about what one 8-bit badge set did.
"""
import argparse
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sw_data import SECTORS  # noqa: E402
import sw_ladders as LD  # noqa: E402

OUT = os.path.join(HERE, '..', 'insignia.h')
INK = (26, 22, 34)
SIDES = ['light', 'dark']
SIZES = (32, 48)
TRANSPARENT = 15

# sector metal: (light, mid, dark)
METALS = {
    'tatooine':  ((255, 226, 150), (222, 172, 84), (146, 100, 44)),    # sand brass
    'naboo':     ((255, 244, 196), (232, 200, 96), (160, 124, 40)),    # palace gold
    'hoth':      ((240, 250, 255), (184, 200, 218), (108, 124, 148)),  # frost silver
    'endor':     ((214, 196, 156), (156, 128, 88), (96, 74, 46)),      # bronze, wood-dark
    'mustafar':  ((255, 186, 140), (214, 110, 64), (132, 54, 32)),     # ember copper
    'coruscant': ((226, 236, 250), (150, 168, 196), (82, 96, 124)),    # durasteel
    'korriban':  ((236, 200, 200), (176, 112, 112), (100, 56, 60)),    # tomb rose-iron
}

# affinity -> enamel (light, mid, dark), emblem (light, dark)
AFFS = {
    'light':   (((170, 220, 255), (104, 176, 240), (52, 112, 190)), ((255, 255, 240), (40, 80, 150))),
    'dark':    (((224, 92, 100), (176, 40, 56), (104, 20, 34)), ((255, 220, 200), (60, 10, 20))),
    'blaster': (((255, 200, 120), (236, 146, 48), (166, 90, 20)), ((255, 248, 220), (110, 50, 10))),
    'blade':   (((116, 132, 168), (72, 86, 124), (40, 48, 78)), ((236, 255, 255), (20, 22, 34))),
    'tech':    (((120, 210, 196), (52, 160, 146), (24, 100, 92)), ((236, 255, 250), (12, 60, 56))),
    'ion':     (((176, 166, 255), (122, 108, 236), (72, 58, 170)), ((255, 250, 170), (40, 30, 110))),
    'beast':   (((206, 164, 116), (160, 116, 68), (104, 72, 40)), ((255, 240, 214), (70, 44, 20))),
    'thermal': (((255, 156, 100), (232, 92, 48), (164, 44, 24)), ((255, 236, 150), (110, 24, 10))),
    'cold':    (((206, 240, 252), (156, 214, 240), (92, 156, 196)), ((255, 255, 255), (40, 100, 150))),
    'toxic':   (((178, 226, 110), (124, 192, 60), (70, 130, 30)), ((246, 255, 214), (40, 80, 10))),
}

# rung -> frame
FRAMES = ['circle', 'shield', 'hexagon', 'diamond', 'octagon', 'kite', 'pentagon', 'star']

# the side's trim
WING = ((250, 252, 255), (196, 214, 236), (120, 140, 176))
TOOTH = ((150, 150, 164), (96, 96, 112), (52, 52, 64))


# ---------------------------------------------------------------- shapes (unit square)
def regular(n, rot=0.0, r=0.5, cx=0.5, cy=0.5):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n))
            for k in range(n)]


def frame(shape):
    if shape == 'circle':
        return regular(48)
    if shape == 'hexagon':
        return regular(6, math.pi / 6)
    if shape == 'octagon':
        return regular(8, math.pi / 8)
    if shape == 'pentagon':
        return regular(5, -math.pi / 2, 0.53, 0.5, 0.55)
    if shape == 'diamond':
        return [(0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5)]
    if shape == 'kite':
        return [(0.5, 0.0), (0.94, 0.38), (0.5, 1.0), (0.06, 0.38)]
    if shape == 'star':
        return [(0.5 + (0.5 if k % 2 == 0 else 0.38) * math.cos(-math.pi / 2 + math.pi * k / 8),
                 0.5 + (0.5 if k % 2 == 0 else 0.38) * math.sin(-math.pi / 2 + math.pi * k / 8))
                for k in range(16)]
    if shape == 'shield':
        pts = [(0.08, 0.02), (0.92, 0.02), (0.92, 0.46)]
        for k in range(1, 12):
            t = k / 12.0
            pts.append((0.92 - 0.42 * t, 0.46 + 0.54 * math.sin(t * math.pi / 2)))
        pts.append((0.5, 1.0))
        pts += [(1.0 - x, y) for x, y in reversed(pts[2:-1])]
        return pts
    raise ValueError(shape)


# ---------------------------------------------------------------- emblems
def emblem(d, kind, box, fill, detail, hole):
    """The affinity's emblem in box, with its second colour (detail) and cut-outs (hole)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    P = lambda pts: [(x0 + x * w, y0 + y * h) for x, y in pts]
    lw = max(1, int(round(w / 7.0)))
    if kind == 'light':          # a radiant: four long rays, four short, a core
        d.polygon(P([(0.5, 0.0), (0.6, 0.4), (1.0, 0.5), (0.6, 0.6), (0.5, 1.0), (0.4, 0.6),
                     (0.0, 0.5), (0.4, 0.4)]), fill=fill)
        d.polygon(P([(0.18, 0.18), (0.5, 0.42), (0.82, 0.18), (0.58, 0.5), (0.82, 0.82), (0.5, 0.58),
                     (0.18, 0.82), (0.42, 0.5)]), fill=fill)
        d.ellipse(P([(0.38, 0.38), (0.62, 0.62)]), fill=detail if w > 14 else fill)
    elif kind == 'dark':         # an eclipse: a disc with a bite and a thin corona
        d.ellipse(P([(0.1, 0.1), (0.9, 0.9)]), fill=fill)
        d.ellipse(P([(0.32, 0.06), (0.98, 0.72)]), fill=hole)
    elif kind == 'blaster':      # a bolt: a long diamond streak, corner to corner
        d.polygon(P([(0.92, 0.08), (0.62, 0.62), (0.08, 0.92), (0.38, 0.38)]), fill=fill)
        d.line(P([(0.84, 0.16), (0.24, 0.76)]), fill=detail)
    elif kind == 'blade':        # a saber, lit, from the lower left to the upper right
        d.line(P([(0.36, 0.64), (0.9, 0.1)]), fill=fill, width=lw)
        d.line(P([(0.1, 0.9), (0.36, 0.64)]), fill=detail, width=lw + 1)
        d.line(P([(0.22, 0.5), (0.5, 0.78)]), fill=detail, width=lw)
    elif kind == 'tech':         # a gear: a toothed wheel with a hole
        for k in range(8):
            a = 2 * math.pi * k / 8
            cx, cy = 0.5 + 0.38 * math.cos(a), 0.5 + 0.38 * math.sin(a)
            d.rectangle(P([(cx - 0.1, cy - 0.1), (cx + 0.1, cy + 0.1)]), fill=fill)
        d.ellipse(P([(0.16, 0.16), (0.84, 0.84)]), fill=fill)
        d.ellipse(P([(0.36, 0.36), (0.64, 0.64)]), fill=hole)
    elif kind == 'ion':          # a lightning fork
        d.polygon(P([(0.62, 0.0), (0.18, 0.56), (0.46, 0.56), (0.34, 1.0), (0.84, 0.4), (0.56, 0.4)]), fill=fill)
    elif kind == 'beast':        # three claw rakes
        for k, fx in enumerate((0.16, 0.42, 0.68)):
            d.polygon(P([(fx, 0.08 + 0.04 * k), (fx + 0.2, 0.12), (fx + 0.12, 0.92 - 0.04 * k), (fx + 0.04, 0.6)]),
                      fill=fill)
    elif kind == 'thermal':      # a flame with a hot core
        d.polygon(P([(0.5, 0.0), (0.74, 0.38), (0.84, 0.7), (0.66, 0.96), (0.34, 0.96), (0.16, 0.7),
                     (0.28, 0.42), (0.42, 0.54)]), fill=fill)
        d.polygon(P([(0.5, 0.46), (0.64, 0.72), (0.58, 0.9), (0.42, 0.9), (0.36, 0.72)]), fill=detail)
    elif kind == 'cold':         # a snowflake: three crossing bars
        for a in (0, math.pi / 3, 2 * math.pi / 3):
            d.line(P([(0.5 - 0.48 * math.cos(a), 0.5 - 0.48 * math.sin(a)),
                      (0.5 + 0.48 * math.cos(a), 0.5 + 0.48 * math.sin(a))]), fill=fill, width=lw)
    elif kind == 'toxic':        # a drip and two droplets
        pts = [(0.5 + 0.3 * math.cos(math.pi * k / 16), 0.6 + 0.3 * math.sin(math.pi * k / 16)) for k in range(17)]
        d.polygon(P(pts + [(0.5, 0.02)]), fill=fill)
        d.ellipse(P([(0.04, 0.6), (0.2, 0.76)]), fill=fill)
        d.ellipse(P([(0.8, 0.68), (0.96, 0.84)]), fill=fill)
        if w > 14:
            d.rectangle(P([(0.38, 0.6), (0.46, 0.7)]), fill=detail)
            d.rectangle(P([(0.54, 0.6), (0.62, 0.7)]), fill=detail)
    else:
        raise ValueError(kind)


# ---------------------------------------------------------------- the insignia
def mask_of(pts, size, box):
    """A hard-edged mask of a unit polygon drawn into box = (x0, y0, x1, y1) of a size canvas."""
    m = Image.new('L', (size, size), 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(m).polygon([(x0 + x * (x1 - x0), y0 + y * (y1 - y0)) for x, y in pts], fill=255)
    return m


def shade(m, tones, size):
    """Paints mask m in three tones by distance from the top-left light."""
    lt, md, dk = tones
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    px, mp = im.load(), m.load()
    lx, ly = 0.28 * (size - 1), 0.22 * (size - 1)
    for y in range(size):
        for x in range(size):
            if mp[x, y]:
                t = math.hypot(x - lx, y - ly) / float(size - 1)
                px[x, y] = (lt if t < 0.30 else md if t < 0.62 else dk) + (255,)
    return im


def trim(side, size):
    """The side's mark, drawn BEHIND the frame: wings (Light) or cog teeth (Dark)."""
    m = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(m)
    s = size - 1
    if side == 'light':
        # two swept wings from the lower middle out to the upper corners
        for sgn in (-1, 1):
            cx = 0.5 * s
            pts = [(cx, 0.58 * s), (cx + sgn * 0.5 * s, 0.22 * s), (cx + sgn * 0.46 * s, 0.42 * s),
                   (cx + sgn * 0.38 * s, 0.44 * s), (cx + sgn * 0.42 * s, 0.58 * s),
                   (cx + sgn * 0.3 * s, 0.6 * s), (cx + sgn * 0.3 * s, 0.74 * s), (cx, 0.74 * s)]
            d.polygon(pts, fill=255)
        tones = WING
    else:
        # twelve square teeth around a ring
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            cx, cy = 0.5 * s + 0.43 * s * math.cos(a), 0.5 * s + 0.43 * s * math.sin(a)
            r = 0.075 * s
            d.polygon([(cx + r * math.cos(a + q * math.pi / 2 + math.pi / 4) * 1.2,
                        cy + r * math.sin(a + q * math.pi / 2 + math.pi / 4) * 1.2) for q in range(4)], fill=255)
        d.ellipse((0.1 * s, 0.1 * s, 0.9 * s, 0.9 * s), fill=255)
        tones = TOOTH
    return shade(m, tones, size)


def insignia(side, sector, rung, size):
    spec = LD.LADDERS[sector][side][rung][2]
    metal = METALS[sector]
    enamel, (em_l, em_d) = AFFS[spec]
    if side == 'dark':   # Dark plaques: the same metal, blackened
        metal = tuple(tuple(int(c * 0.78) for c in t) for t in metal)
    pts = frame(FRAMES[rung])
    s = size - 1
    # the frame sits inside the trim: a margin for the outline, more where the trim shows
    m = 0.15 if side == 'light' else 0.16
    fbox = (m * s, (m - (0.06 if side == 'light' else 0)) * s, (1 - m) * s,
            (1 - m - (0.06 if side == 'light' else 0)) * s)
    rim = 2 if size <= 32 else 3
    ibox = (fbox[0] + rim + 1, fbox[1] + rim + 1, fbox[2] - rim - 1, fbox[3] - rim - 1)
    outer = mask_of(pts, size, fbox)
    inner = mask_of(pts, size, ibox)

    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    im.alpha_composite(trim(side, size))
    im.alpha_composite(shade(outer, metal, size))
    im.alpha_composite(shade(inner, enamel, size))
    # the emblem with a drop shadow, clipped to the field
    cx, cy = (ibox[0] + ibox[2]) / 2, (ibox[1] + ibox[3]) / 2
    half = (ibox[2] - ibox[0]) * 0.3
    eb = (int(round(cx - half)), int(round(cy - half)), int(round(cx + half)), int(round(cy + half)))
    clear = (0, 0, 0, 0)
    sh = Image.new('RGBA', (size, size), clear)
    sd = ImageDraw.Draw(sh)
    sb = (eb[0] + 1, eb[1] + 1, eb[2] + 1, eb[3] + 1)
    emblem(sd, spec, sb, enamel[2] + (255,), enamel[2] + (255,), clear)
    im.alpha_composite(Image.composite(sh, Image.new('RGBA', sh.size, clear), inner))
    em = Image.new('RGBA', (size, size), clear)
    emblem(ImageDraw.Draw(em), spec, eb, em_l + (255,), em_d + (255,), clear)
    im.alpha_composite(Image.composite(em, Image.new('RGBA', em.size, clear), inner))
    # one pixel ink outline around everything
    a = im.split()[3].point(lambda v: 255 if v else 0)
    ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a)
    out = Image.new('RGBA', (size, size), clear)
    out.paste(Image.new('RGBA', (size, size), INK + (255,)), (0, 0), ring)
    out.alpha_composite(im)
    # a glint on the rim, top left
    px = out.load()
    for y in range(int(fbox[1]) + 2, size):
        hit = [x for x in range(size) if px[x, y][3] and px[x, y][:3] == metal[0]]
        if hit:
            px[hit[0] + 1, y] = (255, 255, 255, 255)
            if size > 32:
                px[hit[0] + 2, y] = (255, 255, 255, 255)
            break
    return out


# ---------------------------------------------------------------- packing
def rgb565(c):
    return ((c[0] >> 3) << 11) | ((c[1] >> 2) << 5) | (c[2] >> 3)


def index(im):
    """(palette as RGB565 list, 4-bit pixels as bytes). Fails if over 15 colours."""
    px = im.load()
    w, h = im.size
    pal, vals = [], []
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a:
                vals.append(TRANSPARENT)
                continue
            c = rgb565((r, g, b))
            if c not in pal:
                pal.append(c)
            vals.append(pal.index(c))
    if len(pal) > 15:
        raise SystemExit('an insignia has %d colours; 4-bit packing allows 15' % len(pal))
    packed = bytes((vals[i] << 4) | vals[i + 1] for i in range(0, len(vals), 2))
    return pal, packed


def all_insignia():
    for side in SIDES:
        for key, _nm, _ in SECTORS:
            for rung in range(8):
                yield side, key, rung, {sz: insignia(side, key, rung, sz) for sz in SIZES}


def render_h():
    o = ['// GENERATED by tools/gen_insignia.py - do not edit\n//\n',
         '// The insignia: original pixel art drawn in code, one per rung of every ladder\n',
         '// (8 per sector, 7 sectors), a set per side. Light ones are winged medals, Dark ones\n',
         '// toothed plaques; the frame is the rung, the metal the sector, the enamel and emblem\n',
         '// the rung\'s specialty affinity. 4 bits a pixel, two to a byte, high nibble first;\n',
         '// 15 is transparent. Read a pixel with insigniaPx().\n',
         '#pragma once\n#include <stdint.h>\n\n',
         '#define INSIGNIA_PX 32\n#define INSIGNIA_BIG_PX 48\n#define INSIGNIA_SIDES 2\n',
         '#define INSIGNIA_SECTORS %d\n#define INSIGNIA_RUNGS 8\n#define INSIGNIA_CLEAR 15\n\n' % len(SECTORS)]
    names = {}
    for side, key, rung, ims in all_insignia():
        base = 'INS_%s_%s_%d' % (side.upper(), key.upper(), rung)
        for sz in SIZES:
            pal, px = index(ims[sz])
            tag = '' if sz == 32 else '_BIG'
            o.append('static const uint16_t %s%s_PAL[%d] = { %s };\n'
                     % (base, tag, len(pal), ', '.join('0x%04X' % c for c in pal)))
            o.append('static const uint8_t %s%s_PX[%d] = {\n' % (base, tag, len(px)))
            row = sz // 2
            for i in range(0, len(px), row):
                o.append('  ' + ','.join('0x%02X' % b for b in px[i:i + row]) + ',\n')
            o.append('};\n')
        names[(side, key, rung)] = base
    o.append('\nstruct InsigniaArt { const uint16_t *pal; const uint8_t *px; '
             'const uint16_t *bigPal; const uint8_t *bigPx; };\n')
    o.append('static const InsigniaArt INSIGNIA_ART[INSIGNIA_SIDES][INSIGNIA_SECTORS][INSIGNIA_RUNGS] = {\n')
    for side in SIDES:
        o.append('  {\n')
        for key, _nm, _ in SECTORS:
            o.append('    {\n')
            for rung in range(8):
                b = names[(side, key, rung)]
                o.append('      { %s_PAL, %s_PX, %s_BIG_PAL, %s_BIG_PX },\n' % (b, b, b, b))
            o.append('    },\n')
        o.append('  },\n')
    o.append('};\n\n')
    o.append('// The palette index of pixel i (row * size + col); INSIGNIA_CLEAR is transparent.\n'
             'static inline uint8_t insigniaPx(const uint8_t *px, int i) {\n'
             '  return (i & 1) ? (px[i >> 1] & 0x0F) : (px[i >> 1] >> 4);\n}\n')
    return ''.join(o)


def sheet(path):
    cell = 110
    rows = len(SECTORS) * 2
    im = Image.new('RGB', (8 * cell + 200, rows * cell + 20), (242, 239, 225))
    d = ImageDraw.Draw(im)
    r = 0
    for side in SIDES:
        for key, nm, _ in SECTORS:
            y = 10 + r * cell
            d.text((10, y + 40), '%s %s' % (nm, side.upper()), fill=(20, 20, 30))
            for rung in range(8):
                ins = insignia(side, key, rung, 48).resize((96, 96), Image.NEAREST)
                x = 190 + rung * cell
                im.paste(ins, (x, y), ins)
            r += 1
    im.save(path)
    print('sheet ->', path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--sheet')
    a = ap.parse_args()
    if a.sheet:
        sheet(a.sheet)
        return
    text = render_h()
    if a.check:
        if open(OUT).read() != text:
            print('insignia.h is out of date: run python3 tools/gen_insignia.py')
            sys.exit(1)
        print('insignia.h matches gen_insignia.py')
        return
    open(OUT, 'w').write(text)
    print('saved', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
