"""The medical line (Coruscant): MED MK I -> MK II -> SURGEON (scalpel arm) or
BACTA UNIT (bacta pump).

The Mk I is a little hovering medic orb with one injector arm. From the Mk II
on it is a surgical droid: a domed head with a visor band, a glass midsection
full of bubbling fluid, thin tool arms, all riding on a single hydraulic stalk
over a three-toed base. The SURGEON fans out extra arms with scalpel glints;
the BACTA UNIT carries a big bacta tank on its back with a hose to its hand.
"""
import math

from _kit import (Rig, new, P, cyl, ball, dome, line, stamp, eye_set, fx_all, recipes, with_, D,
                  ground_shadow, ATTACK, WALKR, SLEEP, IDLE, BREATH, POSE)
from art import GROUND

BASE = {'w': '#ffffff', 'b': '#dfe6ee', 'B': '#a4b0c0', 'd': '#6c7888', 'g': '#2c323e', 'G': '#48505e',
        'a': '#40d0c0', 'A': '#208c80', 'e': '#60f0ff', 'E': '#e0ffff', 'c': '#40e0a0',
        'f': '#9ce8ff', 'F': '#5cb8e0', 'u': '#f0fcff'}
PAL = {
    'mk1': dict(BASE),
    'mk2': dict(BASE, a='#7cc8f8', A='#4890c8'),
    'surgeon': dict(BASE, a='#c0c8d8', A='#8a94a8', e='#ff6070', E='#ffe0e0', L='#ffffff'),
    'bacta': dict(BASE, a='#a8e0f4', A='#68a8c8', f='#7cf0d0', F='#3cb8a0', e='#80ffe0'),
}
RARE = {
    'mk1': {'w': '#fff4e0', 'b': '#f0d8b0', 'B': '#c0a070', 'd': '#8c6c44', 'a': '#ff7090', 'A': '#c04060'},
    'mk2': {'w': '#f8f0ff', 'b': '#dcd0f0', 'B': '#a898c8', 'd': '#706090', 'a': '#ffc040', 'A': '#c08810'},
    'surgeon': {'w': '#40444e', 'b': '#30333c', 'B': '#22242a', 'd': '#16171c', 'G': '#5c606c',
                'a': '#ff5060', 'A': '#b02838'},
    'bacta': {'w': '#fff8f0', 'b': '#f0e0d0', 'B': '#c4a890', 'd': '#8c7058', 'a': '#ffb0c0', 'A': '#d07088',
              'f': '#ff90b0', 'F': '#d05880', 'e': '#ffa0c0'},
}
SIZE = {'mk1': 0.75, 'mk2': 0.84, 'surgeon': 1.0, 'bacta': 1.04}


def orb(s):
    """MED MK I: a hovering medic orb"""
    cx, r, gap = 27, 9.5 * s + 1, 7
    cy = GROUND - gap - r
    parts = {}
    ground_shadow(parts, cx, round(r * 1.4))
    b = new()
    ball(b, cx, cy, r, r, 'wbbbBd')
    b.rect(cx - r + 1, cy + 1, cx + r, cy + 3, 'a')                       # the band
    b.rect(cx - r + 1, cy + 2, cx + r, cy + 3, 'A')
    stamp(b, int(cx - 4), int(cy - 6), ['.a.', 'aaa', '.a.'])              # a medic mark
    b.rect(cx - 2, cy + r - 1, cx + 3, cy + r + 2, 'B')                    # the thruster underneath
    parts['body'] = P(b, 3)
    th = new(); stamp(th, cx - 1, int(cy + r + 2), ['fFf', '.f.'])
    parts['fx.thrust'] = P(th, 2)
    led = new(); led.set(int(cx - r + 2), int(cy + 1), 'c'); parts['body.led'] = P(led, 4)
    led = new(); led.set(int(cx - r + 2), int(cy + 1), 'A'); parts['body.led|off'] = P(led, 4)
    h = new()                                                              # the sensor fin on top
    line(h, cx, cy - r + 1, cx + 1, cy - r - 4, 'B', 1); h.set(cx + 1, int(cy - r - 5), 'c')
    parts['head'] = P(h, 2)
    e = new(); stamp(e, int(cx + r * 0.35), int(cy - 3), ['eee', 'eEe'])
    eye_set(parts, P(e, 5))
    for k in [k for k in parts if k.startswith('head.eye')]:
        parts['body.' + k[5:]] = parts.pop(k)
    g = new()                                                              # the injector arm
    line(g, cx + r - 2, cy + 3, cx + r + 3, cy + 6, 'B', 1)
    g.rect(int(cx + r + 2), int(cy + 5), int(cx + r + 6), int(cy + 7), 'b')
    line(g, cx + r + 6, cy + 6, cx + r + 8, cy + 6, 'd', 1)
    parts['arm'] = P(g, 6)
    mx, my = int(cx + r + 9), int(cy + 6)
    a1 = new(); stamp(a1, mx, my - 1, ['.f', 'fu', '.f'])
    a2 = new(); stamp(a2, mx + 1, my - 2, ['..f.', '.fuf', 'fuuu', '.fuf', '..f.'])
    parts['fx.atk1'] = P(a1, 10); parts['fx.atk2'] = P(a2, 10)
    fx_all(parts, top=(cx, int(cy - r) - 3), port=(cx + 2, int(cy - r) + 1), hit=(cx - 2, int(cy)))
    R = recipes(hover=gap, sink=gap, eat_head=(0, 0), lunge=3, walk_show=['fx.thrust'], hop_show=['fx.thrust'])
    R[IDLE] = [with_(f, show=['fx.thrust'] if i % 2 == 0 else []) for i, f in enumerate(R[IDLE])]
    return parts, R


def surgical(kind, s):
    cx = 27
    parts = {}
    base_h = round(3 * s)
    stalk = round(12 * s)
    body_h = round(13 * s)
    bw = round(6 * s)
    by1 = GROUND - base_h - stalk
    by0 = by1 - body_h
    # the base: three toes (two seen in front, one behind) -> walk shuffles them
    for name, x, z, k in (('leg_a', cx + 2, 6, 'B'), ('leg_b', cx - 6, 1, 'd')):
        g = new()
        g.rect(x, GROUND - base_h, x + round(6 * s), GROUND, k)
        g.rect(x + 1, GROUND - base_h - 1, x + round(6 * s) - 1, GROUND - base_h, k)
        parts[name] = P(g, z)
    t = new()
    cyl(t, cx - 1, by1, cx + 2, GROUND - base_h, 'bBd')                    # the hydraulic stalk
    t.rect(cx - 2, by1 + stalk // 2, cx + 3, by1 + stalk // 2 + 2, 'G')
    t.rect(cx - 3, GROUND - base_h - 1, cx + 4, GROUND - base_h + 1, 'G')
    # the body: shoulders, a glass midsection, the hip cap
    cyl(t, cx - bw, by0, cx + bw + 1, by0 + 4, 'wbbbB')
    cyl(t, cx - bw + 1, by0 + 4, cx + bw, by1 - 3, 'uffffF')
    for k in range(3):
        t.set(cx - 1 + k * 2, by0 + 6 + (k * 3) % (body_h - 9 if body_h > 10 else 2), 'u')
    cyl(t, cx - bw, by1 - 3, cx + bw + 1, by1, 'bbBd')
    t.rect(cx + 1, by0 + 1, cx + 4, by0 + 3, 'a')
    parts['body'] = P(t, 3)
    bub = new()                                                            # bubbles rising in the glass
    for k, (dx, dy) in enumerate(((-2, 0), (1, -3), (3, -6))):
        bub.set(cx + dx, by1 - 5 + dy, 'u')
    parts['body.bubbles'] = P(bub, 4)
    led = new(); led.set(cx - bw + 1, by0 + 1, 'c'); parts['body.led'] = P(led, 4)
    led = new(); led.set(cx - bw + 1, by0 + 1, 'd'); parts['body.led|off'] = P(led, 4)
    # the head: a dome with a dark visor band
    h = new()
    hr = 5.5 * s + 0.5
    hy = by0 - 1
    dome(h, cx + 1, hy, hr, hr * 1.1, 'wwbbB')
    h.rect(cx - 1, hy - 1, cx + 3, by0, 'G')
    h.rect(cx + 1 - round(hr) + 1, hy - round(hr * 0.55) - 1, cx + 1 + round(hr), hy - round(hr * 0.55) + 1, 'g')
    if kind == 'surgeon':                                                  # the surgical lamp
        line(h, cx - 3, hy - hr + 2, cx - 6, hy - hr - 2, 'G', 1)
        line(h, cx - 6, hy - hr - 2, cx + 2, hy - hr - 4, 'G', 1)
        h.rect(cx + 2, int(hy - hr) - 6, cx + 7, int(hy - hr) - 3, 'b')
        h.rect(cx + 3, int(hy - hr) - 3, cx + 6, int(hy - hr) - 2, 'u')
    parts['head'] = P(h, 5)
    e = new()
    ey = hy - round(hr * 0.55) - 1
    stamp(e, cx + round(hr) - 3, ey, ['eeE', 'eee'] if s > 0.9 else ['eE', 'ee'])
    eye_set(parts, P(e, 6))
    # arms
    def arm(name, x, y, pts, tip, z, k='B'):
        g = new()
        line(g, x, y, pts[0], pts[1], k, 1)
        line(g, pts[0], pts[1], pts[2], pts[3], k, 1)
        stamp(g, int(pts[2]), int(pts[3]), tip)
        parts[name] = P(g, z)
    ay = by0 + 2
    arm('body.armb', cx - bw, ay, (cx - bw - 3, ay + 4, cx - bw - 2, ay + 8), ['d'], 2, 'd')
    if kind == 'surgeon':
        arm('arm', cx + bw, ay, (cx + bw + 4, ay + 3, cx + bw + 7, ay - 1), ['L', 'L', 'a'], 7, 'b')
        arm('arm.b', cx + bw, ay + 3, (cx + bw + 3, ay + 7, cx + bw + 7, ay + 7), ['LL', 'a.'], 7, 'B')
        arm('body.armc', cx - bw + 2, ay - 1, (cx - bw - 1, ay - 6, cx - bw + 2, ay - 9), ['L', 'a'], 2, 'd')
        mx, my = cx + bw + 9, ay - 2
        a1 = new(); stamp(a1, mx - 1, my - 3, ['..W', '.L.', 'L..'])
        a2 = new(); stamp(a2, mx, my - 5, ['....W', '...L.', '..L..', '.L...', 'W....', '.....', 'L.L.L'])
    elif kind == 'bacta':
        g = new()                                                          # the tank on its back
        tx0, tx1 = cx - bw - 6, cx - bw + 1
        cyl(g, tx0, by0 - 2, tx1, by1 + 1, 'BbbB')
        cyl(g, tx0 + 1, by0, tx1 - 1, by1 - 1, 'uffF')
        g.rect(tx0, by0 - 3, tx1, by0 - 2, 'G'); g.rect(tx0, by1 + 1, tx1, by1 + 2, 'G')
        parts['body.tank'] = P(g, 1)
        for n, pos in enumerate(((1, 2), (3, 5), (2, 8))):
            bb = new(); bb.set(tx0 + pos[0], by1 - pos[1] - 1, 'u'); bb.set(tx0 + 4 - pos[0], by1 - pos[1] - 4, 'u')
            parts['fx.bub%d' % n] = P(bb, 2)
        arm('arm', cx + bw, ay, (cx + bw + 3, ay + 4, cx + bw + 6, ay + 4), ['bF', 'bF'], 7, 'b')
        hose = new(); line(hose, tx1 - 1, by0, cx - 1, by0 - 2, 'F', 1)
        parts['body.hose'] = P(hose, 4)
        mx, my = cx + bw + 9, ay + 4
        a1 = new(); stamp(a1, mx, my - 2, ['.f..', 'ffuf', '.f..'])
        a2 = new(); stamp(a2, mx + 1, my - 3, ['..f.f', '.fuf.', 'fuuuf', '.fuf.', '..f.f'])
    else:
        arm('arm', cx + bw, ay, (cx + bw + 3, ay + 4, cx + bw + 6, ay + 5), ['bd'], 7, 'b')
        mx, my = cx + bw + 8, ay + 5
        a1 = new(); stamp(a1, mx, my - 1, ['.Y.', 'YWY', '.Y.'])
        a2 = new(); stamp(a2, mx + 1, my - 2, ['Y...Y', '..W..', 'Y...Y'])
    parts['fx.atk1'] = P(a1, 10); parts['fx.atk2'] = P(a2, 10)
    fx_all(parts, top=(cx - 8, int(hy - hr) + 1) if kind == 'surgeon' else (cx + 1, int(hy - hr) - 1), port=(cx + 3, int(hy - hr) + 1), hit=(cx, by0 + 6))
    R = recipes(eat_head=(0, 1), walk_arm=True)
    # a shuffle on the base rather than steps: the toes slide, the stalk stays upright
    R[WALKR] = [D(150, leg_a=(1, 0), body=(0, -1), head=(0, -1)), D(150, leg_a=(1, 0), leg_b=(1, 0)),
                D(150, leg_b=(1, 0), body=(0, -1), head=(0, -1)), D(150)]
    if kind == 'bacta':
        R[IDLE] = [with_(f, show=['fx.bub%d' % (i % 3)]) for i, f in enumerate(R[IDLE])]
        R[BREATH] = [with_(f, show=['fx.bub%d' % (i % 3)]) for i, f in enumerate(R[BREATH])]
    R[SLEEP] = [with_(f, head=(0, 1), arm=(0, 2)) for f in R[SLEEP]]
    return parts, R


def make(kind):
    s = SIZE[kind]
    parts, R = orb(s) if kind == 'mk1' else surgical(kind, s)
    return Rig(PAL[kind], parts, R, rare=RARE[kind], glow='uLf' if kind != 'mk1' else 'uf')
