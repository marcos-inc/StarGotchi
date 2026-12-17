#!/usr/bin/env python3
"""One-off restyle of the 16x16 item icons in species.h toward the badges' look.

    python3 tools/restyle_icons.py --preview out.png   # before / after sheet, changes nothing
    python3 tools/restyle_icons.py --write             # rewrites the icon maps in species.h

For every colour region of an icon: the region is re-shaded in its own ramp (g/G/d, b/B/N/M,
r/R, ...) by distance from a light at its top left, like the badges' enamel; every transparent
pixel touching colour becomes ink, so every icon has the same one pixel outline; the biggest
region gets one white glint. Icons whose detail IS the shading (wallpaper stripes, cookie chips,
sponge pores, steam) are left as drawn: KEEP lists them. Only 16x16 maps are touched, so the
32x32 creatures, the egg, the poop and the heart are unchanged.
"""
import math
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SPECIES = os.path.join(ROOT, 'species.h')
RAMPS = [['g', 'G', 'd'], ['b', 'B', 'N', 'M'], ['r', 'R'], ['o', 'O'], ['p', 'P'], ['c', 'C'],
         ['l', 'L'], ['s', 'S'], ['t', 'T'], ['y', 'f', 'Y']]
RAMP_OF = {c: r for r in RAMPS for c in r}
KEEP = {'FURN_PAPER_BLUE', 'FURN_PAPER_PINK', 'FURN_PAPER_MINT', 'FOOD_COOKIE', 'CARE_SPONGE',
        'ICON_COIN', 'FOOD_STEW', 'PLACE_POT', 'PLACE_FISH', 'FOOD_SOUP', 'FURN_RUG', 'HAT_WREATH'}
MAP_RE = re.compile(r'(static const char\* const SPR_([A-Z0-9_]+)\[16\] = \{[^\n]*\n)(.*?)(\n\};)', re.S)


def restyle(rows):
    h, w = len(rows), max(len(r) for r in rows)
    g = [list(r.ljust(w, '.')) for r in rows]
    seen = [[0] * w for _ in range(h)]
    out = [r[:] for r in g]
    regions = []
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if c not in RAMP_OF or seen[y][x]:
                continue
            rp, st, pix = RAMP_OF[c], [(x, y)], []
            seen[y][x] = 1
            while st:
                a, b = st.pop()
                pix.append((a, b))
                for na, nb in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= na < w and 0 <= nb < h and not seen[nb][na] and RAMP_OF.get(g[nb][na]) is rp:
                        seen[nb][na] = 1
                        st.append((na, nb))
            regions.append((rp, pix))
    for rp, pix in regions:
        if len(pix) < 4:
            continue
        xs, ys = [p[0] for p in pix], [p[1] for p in pix]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        sz, n = max(x1 - x0, y1 - y0, 1), len(rp)
        for a, b in pix:
            t = math.hypot(a - (x0 + 0.25 * (x1 - x0)), b - (y0 + 0.2 * (y1 - y0))) / sz
            if n == 2:
                tone = 0 if t < 0.62 else 1
            elif n == 3:
                tone = 0 if t < 0.32 else 1 if t < 0.68 else 2
            else:
                tone = 0 if t < 0.25 else 1 if t < 0.5 else 2 if t < 0.78 else 3
            if n > 2 and rp.index(g[b][a]) == n - 1 and tone < n - 1:
                tone = max(tone, n - 2)      # keep the artist's darkest detail dark
            out[b][a] = rp[tone]
    o2 = [r[:] for r in out]
    for y in range(h):
        for x in range(w):
            if out[y][x] == '.':
                for na, nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= na < w and 0 <= nb < h and out[nb][na] not in '.k':
                        o2[y][x] = 'k'
                        break
    if regions:
        rp, pix = max(regions, key=lambda r: len(r[1]))
        if len(pix) >= 12:
            for a, b in sorted(pix, key=lambda p: p[0] + p[1])[1:]:
                if o2[b][a] != 'k':
                    o2[b][a] = 'w'
                    break
    return [''.join(r) for r in o2]


def icons(src):
    for m in MAP_RE.finditer(src):
        rows = re.findall(r'"([^"]*)"', m.group(3))
        if len(rows) == 16:
            yield m, m.group(2), rows


def main():
    src = open(SPECIES).read()
    if '--write' in sys.argv:
        def sub(m):
            name = m.group(2)
            rows = re.findall(r'"([^"]*)"', m.group(3))
            if len(rows) != 16 or name in KEEP:
                return m.group(0)
            new = restyle(rows)
            body = m.group(3)
            for old, nw in zip(rows, new):
                body = body.replace('"%s"' % old, '"%s"' % nw, 1)
            return m.group(1) + body + m.group(4)
        out = MAP_RE.sub(sub, src)
        open(SPECIES, 'w').write(out)
        print('restyled %d icons, kept %d as drawn' % (sum(1 for _, n, _ in icons(src) if n not in KEEP),
                                                       sum(1 for _, n, _ in icons(src) if n in KEEP)))
    elif '--preview' in sys.argv:
        from PIL import Image, ImageDraw
        col = {}
        for ch, v in re.findall(r"case '(.)': return 0x([0-9A-F]{4});", src):
            v = int(v, 16)
            col[ch] = ((v >> 11) << 3, ((v >> 5) & 63) << 2, (v & 31) << 3)
        items = [(n, r) for _, n, r in icons(src)]
        sc, cols = 5, 8
        cw, chh = 16 * sc * 2 + 14, 16 * sc + 18
        S = Image.new('RGB', (cols * cw + 10, ((len(items) + cols - 1) // cols) * chh + 10), (255, 255, 255))
        D = ImageDraw.Draw(S)
        for k, (n, r) in enumerate(items):
            x, y = 10 + (k % cols) * cw, 10 + (k // cols) * chh
            for j, rr in enumerate((r, r if n in KEEP else restyle(r))):
                for yy, row in enumerate(rr):
                    for xx, c in enumerate(row):
                        X, Y = x + j * (16 * sc + 2) + xx * sc, y + yy * sc
                        D.rectangle((X, Y, X + sc - 1, Y + sc - 1), fill=col.get(c, (242, 239, 225)))
            D.text((x, y + 16 * sc + 3), n + (' (kept)' if n in KEEP else ''), fill=(0, 0, 0))
        S.save(sys.argv[sys.argv.index('--preview') + 1])
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
