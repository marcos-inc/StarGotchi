#!/usr/bin/env python3
"""Gym badges: SteGriff/pokemon-badges regional SVGs -> badges.h

    brew install librsvg
    python3 tools/gen_badges.py            # fetches all three regions
    python3 tools/gen_badges.py Kanto.svg  # or renders one local file

Renders the sheet with rsvg-convert, isolates the eight badges (the larger copy
of each, as connected blobs so a neighbour's pieces never leak in), downscales each to 32x32 with alpha and packs them 8bpp with a
per-badge palette; index 0xFF is transparent.

Badge order matches the gym order in trainers.h: Boulder, Cascade, Thunder,
Rainbow, Soul, Marsh, Volcano, Earth -- Brock through Giovanni.

Source art: Stephen Griffiths 2011, CC BY 3.0, traced from Bulbapedia.
The attribution in CREDITS.md must ship with anything built from this.
"""
import os
import struct
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'badges.h')
SIZE = 32          # emitted size: the player card draws it 1:1
BIG = 48           # the win screen's copy, drawn at 2x
ORIG = os.path.join(HERE, 'assets', 'badges')   # our own badges (gen_orig_badges.py), preferred
RENDER_W = 2400    # render wide so the downscale has detail to average

# One row per gym region, in the same order as TRAINER_SETS in trainers.h.
# Upstream also ships Sinnoh and Unova, so a fourth region is one line here.
SVG_BASE = 'https://raw.githubusercontent.com/SteGriff/pokemon-badges/master/svg/%s.svg'
# Derived, not restated. Badges exist for the regions that have a gym ladder,
# which is GYM_REGIONS in trainers.h -- read from there so this cannot drift the
# way pack_bundle.py, pack_pmd.py and index.html all silently did when Sinnoh
# landed. The upstream sheets are named for the region, so the names match.
def _gym_regions():
    import os as _os, re as _re
    th = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                            '..', 'trainers.h')).read()
    names = _re.findall(r'\{\s*TRAINERS_\w+,\s*"(\w+)"\s*\}', th)
    return [n.capitalize() for n in names]

REGIONS = _gym_regions()

NAMES = ['BOULDER', 'CASCADE', 'THUNDER', 'RAINBOW',
         'SOUL', 'MARSH', 'VOLCANO', 'EARTH']


def decode_png(path):
    d = open(path, 'rb').read()
    pos, idat, w, h, bd, ct = 8, b'', 0, 0, 0, 0
    while pos < len(d):
        ln = struct.unpack('>I', d[pos:pos + 4])[0]
        typ = d[pos + 4:pos + 8]
        data = d[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', data[:10])
        elif typ == b'IDAT':
            idat += data
        pos += 12 + ln
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat)
    rows, prev, i = [], bytearray(w * ch), 0
    for _ in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i + w * ch]); i += w * ch
        for x in range(len(line)):
            a = line[x - ch] if x >= ch else 0
            b = prev[x]
            c = prev[x - ch] if x >= ch else 0
            if f == 1:   line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(bytes(line)); prev = line
    return w, h, ch, rows


def alpha_at(rows, ch, x, y):
    return rows[y][x * ch + 3] if ch == 4 else 255


def downscale(rows, ch, x0, x1, y0, y1, size, owner=None):
    """Box filter to size x size, keeping the badge square and centred so the
    proportions survive -- these are not all the same shape."""
    bw, bh = x1 - x0, y1 - y0
    side = max(bw, bh)
    ox = x0 - (side - bw) // 2
    oy = y0 - (side - bh) // 2
    out = []
    for j in range(size):
        row = []
        for i in range(size):
            sx0 = ox + side * i // size
            sx1 = max(sx0 + 1, ox + side * (i + 1) // size)
            sy0 = oy + side * j // size
            sy1 = max(sy0 + 1, oy + side * (j + 1) // size)
            r = g = b = a = n = 0
            for sy in range(sy0, sy1):
                if sy < 0 or sy >= len(rows):
                    continue
                line = rows[sy]
                for sx in range(sx0, sx1):
                    if sx < 0 or sx * ch + ch > len(line):
                        continue
                    al = line[sx * ch + 3] if ch == 4 else 255
                    if owner is not None and not owner(sx, sy):
                        al = 0            # another badge's pixel inside this box
                    # premultiply, or the transparent margins wash the edges pale
                    r += line[sx * ch] * al // 255
                    g += line[sx * ch + 1] * al // 255
                    b += line[sx * ch + 2] * al // 255
                    a += al
                    n += 1
            if not n:
                row.append(None); continue
            a //= n
            if a < 110:
                row.append(None)          # transparent
            else:
                row.append((r * 255 // (n * a) if a else 0,
                            g * 255 // (n * a) if a else 0,
                            b * 255 // (n * a) if a else 0))
        out.append(row)
    return out


def quantise(px, maxc=15):
    """Down to maxc colours in RGB565, most frequent kept, the rest snapped to
    the nearest survivor. Badge art is flat enough that this is invisible."""
    freq = {}
    for row in px:
        for p in row:
            if p is None:
                continue
            c = ((p[0] >> 3) << 11) | ((p[1] >> 2) << 5) | (p[2] >> 3)
            freq[c] = freq.get(c, 0) + 1
    keep = [c for c, _ in sorted(freq.items(), key=lambda kv: -kv[1])[:maxc]]

    def near(c):
        r, g, b = (c >> 11) & 31, (c >> 5) & 63, c & 31
        best, bd = keep[0], 1 << 30
        for k in keep:
            kr, kg, kb = (k >> 11) & 31, (k >> 5) & 63, k & 31
            d = (r - kr) ** 2 + ((g - kg) // 2) ** 2 + (b - kb) ** 2
            if d < bd:
                bd, best = d, k
        return best

    lut = {c: keep.index(near(c)) for c in freq}
    idx = []
    for row in px:
        for p in row:
            if p is None:
                idx.append(0xFF)
            else:
                c = ((p[0] >> 3) << 11) | ((p[1] >> 2) << 5) | (p[2] >> 3)
                idx.append(lut[c])
    return keep, idx


def label_blobs(w, h, ch, rows, thr, cell=4):
    """Connected components on a coarse grid: a cell is on when any pixel in it
    passes the alpha threshold. The coarse grid doubles as a small dilation, so
    a badge's outline and its interior pieces stay one blob, while neighbours
    a few pixels apart stay separate. Returns (labels, cw, ch_, blobs) where
    labels[cy * cw + cx] is a blob id (0 = empty) and blobs maps id ->
    (cells, x0, x1, y0, y1) in full-resolution pixels."""
    from collections import deque
    cw, chh = (w + cell - 1) // cell, (h + cell - 1) // cell
    on = bytearray(cw * chh)
    for y in range(h):
        line, cy = rows[y], y // cell
        if ch == 4:
            for x in range(w):
                if line[x * 4 + 3] > thr:
                    on[cy * cw + x // cell] = 1
        else:
            for x in range(w):
                on[cy * cw + x // cell] = 1
    labels = [0] * (cw * chh)
    blobs, nxt = {}, 0
    for start in range(cw * chh):
        if not on[start] or labels[start]:
            continue
        nxt += 1
        labels[start] = nxt
        q = deque([start])
        n, x0, x1, y0, y1 = 0, cw, -1, chh, -1
        while q:
            i = q.popleft()
            n += 1
            cx, cy = i % cw, i // cw
            x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < cw and 0 <= ny < chh:
                    j = ny * cw + nx
                    if on[j] and not labels[j]:
                        labels[j] = nxt
                        q.append(j)
        blobs[nxt] = (n, x0 * cell, min(w, (x1 + 1) * cell), y0 * cell, min(h, (y1 + 1) * cell))
    return labels, cw, cell, blobs


def isolate(w, h, ch, rows, thr, row_major):
    """The eight badges as (box, owner) pairs, where owner(x, y) says whether a
    pixel belongs to that badge. The box alone is not enough: on every sheet
    but Kanto's the boxes of neighbouring badges overlap (the small copy of one
    tucked under the large copy of the next), and cropping by box pulled pieces
    of the neighbour into the picture.

    The eight LARGEST blobs are the badges: each sheet shows every badge twice,
    small and large, and stray marks are smaller still. Ordered left to right
    (SteGriff's sheets) or row-major (the Kalos grid), which is the gym order."""
    labels, cw, cell, blobs = label_blobs(w, h, ch, rows, thr)
    # by the longer side of the box, not the pixel count: a thin badge (Kanto's
    # Earth leaf) covers fewer pixels than the SMALL copy of a solid one
    ranked = sorted(blobs.items(), key=lambda kv: -max(kv[1][2] - kv[1][1], kv[1][4] - kv[1][3]))
    top = ranked[:8]
    if len(top) < 8:
        raise SystemExit('only %d badge blobs found, expected 8' % len(top))
    if row_major:
        top.sort(key=lambda kv: (0 if (kv[1][3] + kv[1][4]) // 2 < h // 2 else 1, kv[1][1]))
    else:
        top.sort(key=lambda kv: kv[1][1] + kv[1][2])
    out = []
    for bid, (_, x0, x1, y0, y1) in top:
        def owner(x, y, bid=bid):
            return labels[(y // cell) * cw + x // cell] == bid
        out.append(((x0, x1, y0, y1), owner))
    return out


def render(svg_path, png):
    if svg_path.lower().endswith('.png'):
        # already a raster sheet: no rsvg step, and its badges are a grid rather
        # than columns, so they are isolated by connected component instead
        w, h, ch, rows = decode_png(svg_path)
        return w, h, ch, rows, isolate(w, h, ch, rows, 64, True)
    subprocess.run(['rsvg-convert', '-w', str(RENDER_W), svg_path, '-o', png],
                   check=True)
    w, h, ch, rows = decode_png(png)
    return w, h, ch, rows, isolate(w, h, ch, rows, 24, False)


def source_for(region):
    """A local sheet if one is present, else the upstream SVG.

    KALOS is a PNG, not an SVG: SteGriff's set stops at Unova, and the Kalos art
    is MarillTachiquin's raster sheet (see CREDITS.md -- the artist asks to be
    credited, and that credit has to ship with anything built from this).
    """
    local_png = os.path.join(HERE, '%s_badges.png' % region.lower())
    if os.path.exists(local_png):
        return local_png
    local = os.path.join(HERE, '%s.svg' % region)
    if os.path.exists(local):
        return local
    dst = os.path.join(HERE, '_%s.svg' % region.lower())
    r = subprocess.run(['curl', '-fsSL', SVG_BASE % region], capture_output=True)
    if r.returncode != 0:
        return None           # no sheet upstream (Alola has no gyms, see trainers.h)
    open(dst, 'wb').write(r.stdout)
    return dst


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    regions = REGIONS if not only else [os.path.basename(only).split('.')[0]]

    out = ['// GENERATED by tools/gen_badges.py - do not edit',
           '//',
           '// Gym badges for every region. Regions marked "our own" are original',
           '// pixel art drawn by tools/gen_orig_badges.py; any other region comes',
           '// from SteGriff/pokemon-badges (CC BY 3.0) or the Kalos sheet, and then',
           '// the attribution in CREDITS.md has to ship with anything built from it.',
           '#pragma once', '#include <stdint.h>', '',
           '#define BADGE_PX %d' % SIZE,
           '#define BADGE_BIG_PX %d' % BIG,
           '#define BADGE_REGIONS @@REGIONS@@', '']
    tmp = []
    painted = 0
    for ri, region in enumerate(regions):
        R = region.upper()
        drawn = lambda i, size: os.path.join(ORIG, '%s_%d_%d.png' % (R, i, size))
        own = not only and all(os.path.exists(drawn(i, sz)) for i in range(8) for sz in (SIZE, BIG))
        boxes = [None] * 8
        if own:
            print('%s: our own badges (%s)' % (region, os.path.relpath(ORIG, HERE)))
        else:
            svg = only if only else source_for(region)
            if svg is None:
                if ri == 0:
                    raise SystemExit('cannot fetch %s' % (SVG_BASE % region))
                print('%s: no badge art, stopping here (badgeArtFor() draws none past BADGE_REGIONS)' % region)
                break
            png = os.path.join(HERE, '_badge_render.png')
            w, h, ch, rows, boxes = render(svg, png)
            print('%s: sheet %dx%d, %d badges found' % (region, w, h, len(boxes)))
            if len(boxes) < 8:
                raise SystemExit('%s: only %d badges isolated, expected 8' % (region, len(boxes)))
            if os.path.exists(png):
                os.remove(png)
        for i in range(8):
            sym = '%s_%d' % (R, i)
            out.append('// %s %d%s' % (region, i + 1, ' (our own)' if own else ''))
            for suffix, size, maxc in (('', SIZE, 15), ('_BIG', BIG, 32)):
                if own:                             # pixel art at this exact size: taken as drawn
                    mw, mh, mch, mrows = decode_png(drawn(i, size))
                    px = downscale(mrows, mch, 0, mw, 0, mh, size)
                    painted += 1
                else:
                    (x0, x1, y0, y1), owner = boxes[i]
                    px = downscale(rows, ch, x0, x1, y0, y1, size, owner)
                pal, idx = quantise(px, maxc)
                out.append('static const uint16_t BADGE_%s%s_PAL[%d] = { %s };'
                           % (sym, suffix, len(pal), ', '.join('0x%04X' % c for c in pal)))
                out.append('static const uint8_t BADGE_%s%s_IDX[%d] = {' % (sym, suffix, len(idx)))
                for r in range(0, len(idx), 32):
                    out.append('  ' + ','.join(str(v) for v in idx[r:r + 32]) + ',')
                out.append('};')
        tmp.append(region)
    out[out.index('#define BADGE_REGIONS @@REGIONS@@')] = '#define BADGE_REGIONS %d' % len(tmp)
    out.append('')
    out.append('// pal/idx: BADGE_PX square (player card); bigPal/bigIdx: BADGE_BIG_PX (win screen)')
    out.append('struct BadgeArt { const uint16_t *pal; const uint8_t *idx; const uint16_t *bigPal; const uint8_t *bigIdx; };')
    out.append('static const BadgeArt BADGES_ART[BADGE_REGIONS][8] = {')
    for region in tmp:
        R = region.upper()
        out.append('  {')
        for i in range(8):
            out.append('    { BADGE_%s_%d_PAL, BADGE_%s_%d_IDX, BADGE_%s_%d_BIG_PAL, BADGE_%s_%d_BIG_IDX },'
                       % (R, i, R, i, R, i, R, i))
        out.append('  },')
    out.append('};')
    open(OUT, 'w').write('\n'.join(out) + '\n')
    print('wrote %s (%d regions x 8 at %d and %d px, %d images of our own)'
          % (os.path.normpath(OUT), len(tmp), SIZE, BIG, painted))


if __name__ == '__main__':
    main()
