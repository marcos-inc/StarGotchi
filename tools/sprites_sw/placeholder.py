"""PLACEHOLDER art: one simple, distinct silhouette per class and body shape,
coloured from the companion's affinity and name, sized by its growth stage.

This is what ships until the art threads replace a species with a
hand-authored module in species/. It exists so every screen runs with real,
distinct sprites in every action: nothing here is meant to be final art.
"""
import colorsys
import zlib

from art import Art, Grid, CANVAS, GROUND, hex_rgb

AFF_HEX = {}   # filled by build.py from sw_data.AFFINITIES


def _hex(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(v))) for v in rgb)


def _tint(h, hue_shift=0.0, light=0.0, sat=1.0):
    r, g, b = [v / 255 for v in hex_rgb(h)]
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    hh = (hh + hue_shift) % 1.0
    ll = max(0.08, min(0.92, ll + light))
    ss = max(0.0, min(1.0, ss * sat))
    return _hex([v * 255 for v in colorsys.hls_to_rgb(hh, ll, ss)])


def palette_for(d):
    """Body/shade/belly/accent from the affinities, nudged by the name so two
    companions of one affinity still look different."""
    h = zlib.crc32(d['name'].encode())
    shift = ((h % 21) - 10) / 100.0          # +-0.10 hue
    a1 = AFF_HEX[d['a1']]
    a2 = AFF_HEX[d['a2']] if d['a2'] else _tint(a1, 0.08, 0.15)
    if d['cls'] == 'droid':
        base = _tint('#9aa4b4', shift * 0.3, ((h >> 5) % 7 - 3) / 40.0)
        return {'b': base, 'B': _tint(base, 0, -0.18), 'w': _tint(base, 0, 0.18),
                'a': a1, 'A': _tint(a1, 0, -0.15), 'c': a2, 'e': '#1b1b25', 'E': '#ff4040' if d['a2'] == 'dark' else '#40c8ff',
                'g': '#2e3440'}
    if d['cls'] == 'recruit':
        robe = _tint(a1, shift, -0.05, 0.8)
        return {'b': robe, 'B': _tint(robe, 0, -0.15), 'w': _tint(robe, 0, 0.2), 's': _tint('#d8a878', shift * 0.5, ((h >> 4) % 5 - 2) / 30.0),
                'a': a2, 'A': _tint(a2, 0, -0.15), 'c': '#e8e8f0', 'e': '#1b1b25', 'E': '#ffffff',
                'g': '#3a3028', 'L': '#7cc8f8' if d['a1'] == 'light' or d.get('branchTag') == 'light' else '#f03040'}
    body = _tint(a1, shift, ((h >> 7) % 5 - 2) / 30.0)
    return {'b': body, 'B': _tint(body, 0, -0.16), 'w': _tint(body, 0.02, 0.22, 0.7), 'a': a2,
            'A': _tint(a2, 0, -0.15), 'e': '#1b1b25', 'E': '#ffffff', 'c': '#f0e0c0', 'g': '#3a3028'}


def stage_scale(d, nstages):
    if nstages <= 1:
        return 0.88
    t = d['stage'] / (nstages - 1)
    return 0.6 + 0.4 * t


def _P(g, z):
    return g.part(z)


def creature(d, s, h):
    shape = d['shape']
    parts = {}
    cx = CANVAS / 2
    G = GROUND
    W = lambda: Grid(CANVAS, CANVAS)
    if shape in ('quad', 'lizard', 'cat', 'rodent'):
        bl = 15 * s * (1.25 if shape == 'lizard' else 1.0)
        bh = 8 * s * (1.2 if shape == 'quad' else 1.0)
        by = G - 6 * s - bh
        leg = 6 * s
        body = W(); body.ellipse(cx, by, bl, bh, 'b'); body.ellipse(cx + 1, by + bh * 0.45, bl * 0.75, bh * 0.45, 'w')
        parts['body'] = _P(body, 2)
        la, lb = W(), W()
        for gx, gg in ((cx + bl * 0.55, la), (cx + bl * 0.25, lb), (cx - bl * 0.35, la), (cx - bl * 0.65, lb)):
            gg.rect(gx - 2 * s, by + bh * 0.4, gx + 2 * s, G, 'B')
        parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
        hr = (7 if shape != 'rodent' else 6) * s
        hx, hy = cx + bl * 0.9, by - bh * 0.6
        head = W(); head.ellipse(hx, hy, hr * (1.25 if shape == 'lizard' else 1.0), hr, 'b')
        if shape == 'lizard':
            head.ellipse(hx + hr, hy + hr * 0.3, hr * 0.8, hr * 0.5, 'b')
        if shape in ('cat', 'rodent'):
            ear = 'a' if shape == 'cat' else 'w'
            head.poly([(hx - hr * 0.8, hy - hr * 0.4), (hx - hr * 0.5, hy - hr * 1.9), (hx - hr * 0.1, hy - hr * 0.7)], ear)
            head.poly([(hx + hr * 0.1, hy - hr * 0.7), (hx + hr * 0.5, hy - hr * 1.9), (hx + hr * 0.8, hy - hr * 0.4)], ear)
        if shape == 'quad':
            head.poly([(hx - hr * 0.2, hy - hr * 0.6), (hx + hr * 0.2, hy - hr * 1.8), (hx + hr * 0.5, hy - hr * 0.5)], 'c')
        parts['head'] = _P(head, 3)
        tail = W()
        tl = (16 if shape == 'lizard' else 10 if shape == 'rodent' else 8) * s
        tail.poly([(cx - bl * 0.8, by - 2 * s), (cx - bl - tl, by - (5 if shape == 'cat' else 1) * s), (cx - bl * 0.8, by + 3 * s)], 'a' if shape == 'cat' else 'b')
        parts['tail'] = _P(tail, 0)
        eye = (hx + hr * 0.35, hy - hr * 0.15)
    elif shape in ('serpent', 'fish'):
        L = 20 * s
        bh = (6 if shape == 'serpent' else 9) * s
        by = G - bh - (1 if shape == 'serpent' else 8 * s)
        body = W()
        if shape == 'serpent':
            for i in range(-int(L), int(L) + 1):
                import math
                yy = by + math.sin(i / (5.0 * s + 0.1)) * 2 * s
                body.ellipse(cx + i * 0.95, yy, bh * 0.75, bh * (0.6 + 0.4 * (i + L) / (2 * L)), 'b')
            body.ellipse(cx + 2, by + bh * 0.4, L * 0.8, bh * 0.25, 'w')
        else:
            body.ellipse(cx, by, L * 0.8, bh, 'b'); body.ellipse(cx + 2, by + bh * 0.45, L * 0.6, bh * 0.4, 'w')
        parts['body'] = _P(body, 2)
        hr = (6 if shape == 'serpent' else 5) * s
        hx, hy = cx + L * (0.95 if shape == 'serpent' else 0.7), by - (bh * 0.6 if shape == 'serpent' else 0)
        head = W(); head.ellipse(hx, hy, hr * 1.3, hr, 'b')
        if shape == 'serpent':
            for k in range(3):
                head.poly([(hx - hr * (0.9 - k * 0.5), hy - hr * 0.7), (hx - hr * (0.7 - k * 0.5), hy - hr * 1.6), (hx - hr * (0.4 - k * 0.5), hy - hr * 0.8)], 'a')
        parts['head'] = _P(head, 3)
        tail = W()
        tx = cx - L * (0.95 if shape == 'serpent' else 0.75)
        tail.poly([(tx + 3 * s, by), (tx - 8 * s, by - 7 * s), (tx - 6 * s, by), (tx - 8 * s, by + 7 * s)], 'a')
        parts['tail'] = _P(tail, 1)
        fin = W(); fin.poly([(cx - 2 * s, by - bh * 0.8), (cx + 4 * s, by - bh * 1.7), (cx + 6 * s, by - bh * 0.7)], 'a')
        parts['arm'] = _P(fin, 4)
        if shape == 'serpent':
            la, lb = W(), W()
            la.rect(cx + 8 * s, by + bh * 0.4, cx + 11 * s, G, 'B'); lb.rect(cx - 10 * s, by + bh * 0.4, cx - 7 * s, G, 'B')
            parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
        eye = (hx + hr * 0.5, hy - hr * 0.2)
    elif shape in ('bird', 'bat'):
        r = (9 if shape == 'bird' else 7) * s
        by = G - 6 * s - r
        body = W(); body.ellipse(cx, by, r, r * 1.05, 'b'); body.ellipse(cx + 2 * s, by + r * 0.3, r * 0.6, r * 0.6, 'w')
        parts['body'] = _P(body, 2)
        head = W(); hr = 6 * s; hx, hy = cx + r * 0.6, by - r * 0.95
        head.ellipse(hx, hy, hr, hr, 'b')
        if shape == 'bird':
            head.poly([(hx + hr * 0.8, hy - 1), (hx + hr * 2.0, hy + hr * 0.3), (hx + hr * 0.8, hy + hr * 0.6)], 'c')
            head.poly([(hx - hr * 0.4, hy - hr * 0.8), (hx - hr * 0.1, hy - hr * 1.8), (hx + hr * 0.3, hy - hr * 0.8)], 'a')
        else:
            head.poly([(hx - hr * 0.8, hy - hr * 0.4), (hx - hr * 0.7, hy - hr * 2.0), (hx - hr * 0.1, hy - hr * 0.8)], 'b')
            head.poly([(hx + hr * 0.1, hy - hr * 0.8), (hx + hr * 0.7, hy - hr * 2.0), (hx + hr * 0.8, hy - hr * 0.4)], 'b')
        parts['head'] = _P(head, 3)
        wing = W()
        if shape == 'bird':
            wing.ellipse(cx - r * 0.3, by, r * 0.75, r * 0.5, 'a')
        else:
            wing.poly([(cx - r * 0.2, by - r * 0.6), (cx - r * 2.6, by - r * 1.4), (cx - r * 2.2, by + r * 0.2),
                       (cx - r * 1.4, by - r * 0.1), (cx - r * 0.9, by + r * 0.5)], 'a')
        parts['arm'] = _P(wing, 4)
        la, lb = W(), W()
        la.rect(cx + 2 * s, by + r * 0.8, cx + 3.5 * s, G, 'c'); lb.rect(cx - 3 * s, by + r * 0.8, cx - 1.5 * s, G, 'c')
        parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
        tail = W(); tail.poly([(cx - r * 0.8, by + r * 0.2), (cx - r * 1.7, by + r * 0.9), (cx - r * 0.6, by + r * 0.8)], 'B')
        parts['tail'] = _P(tail, 0)
        eye = (hx + hr * 0.35, hy - hr * 0.1)
    else:   # biped / ape: upright
        big = shape == 'ape'
        bw, bh = (10 if big else 7) * s, (12 if big else 10) * s
        leg = (7 if big else 9) * s
        by = G - leg - bh * 0.7
        body = W(); body.ellipse(cx, by, bw, bh, 'b'); body.ellipse(cx + 1, by + bh * 0.2, bw * 0.6, bh * 0.6, 'w')
        parts['body'] = _P(body, 2)
        hr = (6 if big else 5) * s
        hx, hy = (cx + 2 * s, by - bh - hr * 0.5) if big else (cx + bw * 0.9, by - bh - hr * 0.2)
        head = W(); head.ellipse(hx, hy, hr * (1.0 if big else 1.4), hr, 'b')
        if big:
            head.poly([(hx - hr * 0.9, hy - hr * 0.2), (hx - hr * 1.6, hy - hr * 1.2), (hx - hr * 0.6, hy - hr * 0.7)], 'c')
            head.poly([(hx + hr * 0.9, hy - hr * 0.2), (hx + hr * 1.6, hy - hr * 1.2), (hx + hr * 0.6, hy - hr * 0.7)], 'c')
        else:
            head.poly([(hx - hr * 0.6, hy - hr * 0.6), (hx - hr * 1.6, hy - hr * 1.6), (hx - hr * 0.1, hy - hr * 0.9)], 'a')
            neck = W(); neck.rect(hx - hr * 0.8, hy, hx + hr * 0.2, by - bh * 0.5, 'b'); parts['extra'] = _P(neck, 2)
        parts['head'] = _P(head, 3)
        arm = W(); arm.rect(cx + bw * 0.5, by - bh * 0.3, cx + bw * 0.5 + (4 if big else 3) * s, by + bh * (0.7 if big else 0.3), 'B')
        parts['arm'] = _P(arm, 4)
        la, lb = W(), W()
        la.rect(cx + 1 * s, by + bh * 0.6, cx + 5 * s, G, 'B'); lb.rect(cx - 5 * s, by + bh * 0.6, cx - 1 * s, G, 'B')
        parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
        if not big:
            tail = W(); tail.poly([(cx - bw * 0.7, by + bh * 0.2), (cx - bw * 2.0, by + bh * 0.8), (cx - bw * 0.6, by + bh * 0.7)], 'b')
            parts['tail'] = _P(tail, 0)
        eye = (hx + hr * 0.4, hy - hr * 0.2)
    return parts, eye


def droid(d, s, h):
    shape = d['shape']
    parts = {}
    cx = CANVAS / 2
    G = GROUND
    W = lambda: Grid(CANVAS, CANVAS)
    if shape == 'dome':
        bw, bh = 9 * s, 13 * s
        by = G - 3 * s - bh
        body = W(); body.rect(cx - bw, by, cx + bw, by + bh, 'b'); body.rect(cx - bw * 0.6, by + bh * 0.25, cx + bw * 0.6, by + bh * 0.45, 'a')
        body.rect(cx - bw * 0.6, by + bh * 0.6, cx, by + bh * 0.8, 'A')
        parts['body'] = _P(body, 2)
        head = W(); head.ellipse(cx, by, bw, bw * 0.85, 'w'); head.rect(cx - bw, by, cx + bw, by + 2, 'g')
        head.rect(cx - bw * 0.3, by - bw * 0.6, cx + bw * 0.3, by - bw * 0.2, 'a')
        parts['head'] = _P(head, 3)
        la, lb = W(), W()
        la.rect(cx + bw - 1, by + 2 * s, cx + bw + 4 * s, G, 'B'); la.rect(cx + bw - 2 * s, G - 3 * s, cx + bw + 6 * s, G, 'g')
        lb.rect(cx - bw - 4 * s, by + 2 * s, cx - bw + 1, G, 'B'); lb.rect(cx - bw - 6 * s, G - 3 * s, cx - bw + 2 * s, G, 'g')
        parts['leg_a'] = _P(la, 4); parts['leg_b'] = _P(lb, 1)
        eye = (cx + bw * 0.4, by - bw * 0.35)
    elif shape == 'probe':
        r = 9 * s
        by = G - 14 * s - r
        body = W(); body.ellipse(cx, by, r, r, 'b'); body.rect(cx - r, by - 1, cx + r, by + 1, 'g')
        parts['body'] = _P(body, 2)
        head = W(); head.ellipse(cx, by - r * 0.9, r * 0.55, r * 0.35, 'w'); head.rect(cx - 1, by - r * 2.0, cx + 1, by - r * 0.9, 'g')
        parts['head'] = _P(head, 3)
        la, lb, arm = W(), W(), W()
        for k, gg in ((-0.6, la), (0.0, lb), (0.6, la)):
            gg.rect(cx + k * r - 1, by + r * 0.6, cx + k * r + 1, G - 2, 'B')
            gg.rect(cx + k * r - 2, G - 3, cx + k * r + 2, G, 'g')
        arm.rect(cx + r * 0.8, by - 1, cx + r * 1.6, by + 2, 'a')
        parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1); parts['arm'] = _P(arm, 4)
        eye = (cx + r * 0.45, by - r * 0.1)
    elif shape == 'box':
        bw, bh = 11 * s, 14 * s
        by = G - 4 * s - bh
        body = W(); body.rect(cx - bw, by, cx + bw, by + bh, 'b'); body.rect(cx - bw, by, cx + bw, by + 3 * s, 'w')
        body.rect(cx - bw * 0.7, by + bh * 0.4, cx + bw * 0.7, by + bh * 0.55, 'a')
        parts['body'] = _P(body, 2)
        la, lb = W(), W()
        la.rect(cx + 2 * s, by + bh, cx + 7 * s, G, 'g'); lb.rect(cx - 7 * s, by + bh, cx - 2 * s, G, 'g')
        parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
        eye = (cx + bw * 0.5, by + bh * 0.25)
    else:   # humanoid
        bw, bh = 6 * s, 10 * s
        leg = 11 * s
        by = G - leg - bh
        body = W(); body.rect(cx - bw, by, cx + bw, by + bh, 'b'); body.rect(cx - bw * 0.5, by + bh * 0.2, cx + bw * 0.5, by + bh * 0.5, 'a')
        parts['body'] = _P(body, 2)
        head = W(); hr = 5 * s
        if d['a2'] in ('blaster', 'blade') and 'BATTLE' in d['name'] or 'DROIDEKA' in d['name']:
            head.ellipse(cx + hr * 0.6, by - hr * 0.8, hr * 1.4, hr * 0.6, 'w')
        else:
            head.ellipse(cx, by - hr * 0.9, hr, hr, 'w')
        parts['head'] = _P(head, 3)
        arm = W(); arm.rect(cx + bw * 0.6, by + 1, cx + bw * 0.6 + 2.5 * s, by + bh + 2 * s, 'B')
        if d['a2'] == 'blade':
            arm.rect(cx + bw * 0.6, by - 6 * s, cx + bw * 0.6 + 1.5, by + 2, 'E')
        parts['arm'] = _P(arm, 4)
        la, lb = W(), W()
        la.rect(cx + 1, by + bh, cx + 3 * s, G, 'B'); lb.rect(cx - 3 * s, by + bh, cx - 1, G, 'B')
        parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
        eye = (cx + hr * 0.4, by - hr * 0.9)
    return parts, eye


def recruit(d, s, h):
    parts = {}
    cx = CANVAS / 2
    G = GROUND
    W = lambda: Grid(CANVAS, CANVAS)
    leg = 9 * s
    bw, bh = 7 * s, 13 * s
    by = G - leg - bh * 0.85
    body = W()
    if d['shape'] == 'robe':
        body.poly([(cx - bw * 0.6, by), (cx + bw * 0.6, by), (cx + bw * 1.2, G - 1), (cx - bw * 1.2, G - 1)], 'b')
        body.rect(cx - bw * 0.65, by + bh * 0.35, cx + bw * 0.65, by + bh * 0.45, 'g')
        body.poly([(cx - 1, by), (cx + 2, by), (cx + 1, by + bh * 0.35)], 'w')
    else:
        body.rect(cx - bw * 0.8, by, cx + bw * 0.8, by + bh * 0.8, 'b')
        body.rect(cx - bw * 0.8, by + bh * 0.25, cx + bw * 0.8, by + bh * 0.4, 'c')
        body.rect(cx - bw * 0.8, by + bh * 0.55, cx + bw * 0.8, by + bh * 0.62, 'g')
    parts['body'] = _P(body, 2)
    hr = 5 * s
    hx, hy = cx + 1, by - hr * 0.9
    head = W()
    if d['shape'] == 'robe':
        head.ellipse(hx, hy, hr * 1.15, hr * 1.1, 'B')          # hood
        head.ellipse(hx + hr * 0.35, hy + hr * 0.15, hr * 0.75, hr * 0.8, 's')   # face
    else:
        head.ellipse(hx, hy, hr * 1.1, hr * 1.1, 'c')           # helmet
        head.rect(hx - hr * 0.2, hy - hr * 0.25, hx + hr * 1.1, hy + hr * 0.2, 'g')   # visor
        head.rect(hx - hr * 1.1, hy - hr * 0.1, hx - hr * 0.6, hy + hr * 0.9, 'a')
    parts['head'] = _P(head, 3)
    arm = W()
    arm.rect(cx + bw * 0.5, by + 1, cx + bw * 0.5 + 2.5 * s, by + bh * 0.55, 'B')
    if d['shape'] == 'robe':
        # the blade: grows with rank; its colour follows the alignment
        L = 4 + 10 * s if d['stage'] >= 1 else 3
        arm.rect(cx + bw * 0.5 + 0.5 * s, by + bh * 0.55 - L, cx + bw * 0.5 + 0.5 * s + 1.5, by + bh * 0.55, 'L')
        arm.rect(cx + bw * 0.5, by + bh * 0.5, cx + bw * 0.5 + 2.5 * s, by + bh * 0.62, 'g')
    else:
        arm.rect(cx + bw * 0.5, by + bh * 0.4, cx + bw * 0.5 + 8 * s, by + bh * 0.52, 'g')    # blaster
    parts['arm'] = _P(arm, 4)
    la, lb = W(), W()
    la.rect(cx + 1, by + bh * 0.75, cx + 3.5 * s, G, 'g' if d['shape'] == 'robe' else 'c')
    lb.rect(cx - 3.5 * s, by + bh * 0.75, cx - 1, G, 'g' if d['shape'] == 'robe' else 'c')
    parts['leg_a'] = _P(la, 1); parts['leg_b'] = _P(lb, 1)
    eye = (hx + hr * 0.55, hy - hr * 0.1)
    return parts, eye


def make(d, nstages):
    """The placeholder Art for dex entry d (a dict from sw_data.DEX)."""
    s = stage_scale(d, nstages)
    h = zlib.crc32(d['name'].encode())
    pal = palette_for(d)
    if d['cls'] == 'droid':
        parts, eye = droid(d, s, h)
    elif d['cls'] == 'recruit':
        parts, eye = recruit(d, s, h)
    else:
        parts, eye = creature(d, s, h)
    ex, ey = int(eye[0]), int(eye[1])
    if d['cls'] == 'droid':
        e = Grid(CANVAS, CANVAS); e.rect(ex - 1, ey - 1, ex + 2, ey + 2, 'e'); e.set(ex, ey, 'E')
        c = Grid(CANVAS, CANVAS); c.rect(ex - 1, ey, ex + 2, ey + 1, 'e')
    elif d['cls'] == 'recruit' and d['shape'] == 'helmet':
        e = Grid(CANVAS, CANVAS); e.rect(ex - 1, ey, ex + 2, ey + 1, 'E')
        c = Grid(CANVAS, CANVAS); c.rect(ex - 1, ey, ex + 2, ey + 1, 'g')
    else:
        e = Grid(CANVAS, CANVAS); e.rect(ex - 1, ey - 1, ex + 1, ey + 2, 'e'); e.set(ex, ey - 1, 'E')
        c = Grid(CANVAS, CANVAS); c.rect(ex - 1, ey + 1, ex + 2, ey + 2, 'e')
    parts['eyes'] = e.part(6)
    parts['eyes_closed'] = c.part(6)
    return Art(pal, parts, name=d['name'])
