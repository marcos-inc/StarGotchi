"""The hunter line (Korriban): HUNTER MK I -> MK II -> ASSASSIN (stealth field)
or BOUNTY DROID (tracking fob).

Lanky, stooped and long-limbed, with a tall cylinder head ringed by a sensor
band. The Mk I is a rusty scavenged frame with a pistol; the Mk II stands
taller in patched armour with a long rifle. The ASSASSIN is needle-thin, matte
black, with glowing violet forearm blades and a single eye; the BOUNTY DROID is
bulked out with a bandolier, a heavy blaster and a blinking tracking fob on
its head.
"""
from _kit import (Rig, new, P, cyl, ball, line, stamp, eye_set, fx_all, recipes, with_, D,
                  ATTACK, SLEEP, POSE, IDLE, BREATH)
from art import GROUND

PAL = {
    'mk1': {'w': '#c0c4cc', 'b': '#868a94', 'B': '#5c606a', 'd': '#3e4149', 'g': '#24252a', 'G': '#56402e',
            'a': '#c8663a', 'A': '#86401e', 'e': '#ffe040', 'E': '#ffffc0', 'c': '#ffe040', 't': '#45474f',
            'L': '#ff5040'},
    'mk2': {'w': '#b0c0d0', 'b': '#728294', 'B': '#4e5a6a', 'd': '#343c48', 'g': '#1e2228', 'G': '#56402e',
            'a': '#c8663a', 'A': '#86401e', 'e': '#ffe040', 'E': '#ffffc0', 'c': '#ffe040', 't': '#3c3e46',
            'L': '#ff5040'},
    'assassin': {'w': '#9a9eb4', 'b': '#686c80', 'B': '#4a4d5e', 'd': '#34364a', 'g': '#18181e', 'G': '#40425a',
                 'a': '#b060ff', 'A': '#7030c0', 'e': '#d080ff', 'E': '#ffffff', 'c': '#b060ff', 't': '#2c2d34',
                 'L': '#d8a0ff', 'i': '#a060f0'},
    'bounty': {'w': '#c8b0a0', 'b': '#8c7464', 'B': '#5e4c42', 'd': '#3e322c', 'g': '#201a18', 'G': '#3a302a',
               'a': '#e08a30', 'A': '#a05c18', 'e': '#60ff70', 'E': '#e0ffe0', 'c': '#ff4040', 't': '#383a42',
               'T': '#24262c', 'L': '#ff5040', 'y': '#e8c060'},
}
RARE = {
    'mk1': {'w': '#b8d8c8', 'b': '#6c9c88', 'B': '#466c5c', 'd': '#2c4a3c', 'G': '#2c4038', 'a': '#ffb050',
            'A': '#c07820'},
    'mk2': {'w': '#f0e0b0', 'b': '#c0a060', 'B': '#86703c', 'd': '#5a4a26', 'G': '#383c4a', 'a': '#3c4c8c',
            'A': '#24305c'},
    'assassin': {'w': '#f0f0f4', 'b': '#c8cad4', 'B': '#9094a4', 'd': '#60646e', 'g': '#40424a',
                 'G': '#74788a', 'a': '#ff4050', 'A': '#b0202c', 'e': '#ff4050', 'L': '#ffb0b8', 'i': '#ff4050'},
    'bounty': {'w': '#a0b0c8', 'b': '#5c6c88', 'B': '#3c4860', 'd': '#283044', 'G': '#2a3040', 'a': '#40c0a0',
               'A': '#208070', 'y': '#c0e0ff'},
}
SIZE = {'mk1': 0.8, 'mk2': 0.92, 'assassin': 1.0, 'bounty': 1.0}


def limb(g, pts, keys, w):
    for (x0, y0), (x1, y1), k in zip(pts, pts[1:], keys):
        line(g, x0, y0, x1, y1, k, w)


def make(kind):
    s = SIZE[kind]
    cx = 26
    bulky = kind == 'bounty'
    thin = kind == 'assassin'
    leg = round(18 * s)
    torso = round(12 * s)
    sw = round((7 if bulky else 4 if thin else 5) * s)
    lw = 1 if thin else 2
    hipy = GROUND - leg
    ty0 = hipy - torso
    parts = {}
    # long legs with a backward knee
    for name, x, z, k1, k2 in (('leg_a', cx + 1, 6, 'b', 'B'), ('leg_b', cx - 2, 1, 'B', 'd')):
        g = new()
        kx, ky = x + 3, hipy + leg * 0.45
        limb(g, [(x, hipy), (kx, ky), (x - 1, GROUND - 2)], [k1, k2], lw + (1 if bulky else 0))
        g.rect(kx - 1, ky - 1, kx + 1, ky + 1, 'G')
        g.rect(x - 3, GROUND - 2, x + round(4 * s), GROUND, 'd' if k1 == 'b' else 'g')
        parts[name] = P(g, z)
    # a stooped torso: the chest leans forward of the hips
    t = new()
    lean = 3
    t.poly([(cx - sw + lean, ty0), (cx + sw + lean + 1, ty0), (cx + sw - 1, ty0 + torso * 0.6),
            (cx - sw + 1, ty0 + torso * 0.6)], 'b')
    cyl(t, cx - sw + lean, ty0, cx + sw + lean + 1, ty0 + 2, 'wbB')
    line(t, cx + 1, ty0 + torso * 0.6, cx, hipy, 'B', 2 if not thin else 1)
    for k in range(2):
        t.rect(cx - 1, int(ty0 + torso * 0.65) + k * 2, cx + 3, int(ty0 + torso * 0.65) + k * 2 + 1, 'G')
    t.rect(cx - 3, hipy - 1, cx + 3, hipy + 1, 'B')
    if bulky:
        line(t, cx - sw + lean, ty0 + 1, cx + sw + lean - 1, ty0 + torso * 0.55, 'a', 2)       # the bandolier
        for k in range(3):
            t.set(int(cx - sw + lean + 2 + k * 3), int(ty0 + 2 + k * 2.2), 'y')
    if kind == 'mk1':                                                                           # patches
        t.rect(cx + 1, ty0 + 3, cx + 4, ty0 + 5, 'a'); t.set(cx + 2, ty0 + 4, 'A')
        t.set(cx - 1, ty0 + 2, 'd'); t.set(cx + 5, ty0 + 4, 'd')
    parts['body'] = P(t, 3)
    led = new(); led.set(cx - sw + lean + 1, ty0 + 3, 'c'); parts['body.led'] = P(led, 4)
    led = new(); led.set(cx - sw + lean + 1, ty0 + 3, 'g'); parts['body.led|off'] = P(led, 4)
    if kind in ('mk2', 'bounty'):                                                               # a pauldron
        p = new()
        ball(p, cx + lean + sw - 1, ty0 + 1, 3.5 * s, 2.5 * s, 'aaA')
        parts['arm.pauldron'] = P(p, 8)
    # far arm
    g = new()
    limb(g, [(cx - sw + lean, ty0 + 1), (cx - sw + lean - 1, ty0 + torso * 0.6), (cx - sw + lean + 1, ty0 + torso * 1.1)],
         ['B', 'd'], lw)
    parts['body.armb'] = P(g, 2)
    # the head: a tall cylinder with a sensor band, sitting forward on the shoulders
    h = new()
    hw = round((5 if bulky else 4) * s) + 1
    hh = round(10 * s)
    hx = cx + lean + 1
    hy0 = ty0 - hh - 1
    cyl(h, hx - hw // 2, hy0, hx + hw - hw // 2 + 1, ty0, 'wbbB')
    h.rect(hx - hw // 2, hy0, hx + hw - hw // 2 + 1, hy0 + 1, 'B')
    h.rect(hx - hw // 2, hy0 + round(hh * 0.35), hx + hw - hw // 2 + 1, hy0 + round(hh * 0.35) + 2, 'g')
    h.rect(hx - 1, ty0 - 1, hx + 2, ty0 + 1, 'G')
    if kind == 'bounty':                                                                       # the tracking fob
        line(h, hx - 2, hy0 + 2, hx - 5, hy0 - 1, 'B', 1)          # mounted on the side of the head
        h.rect(hx - 8, hy0 - 3, hx - 4, hy0 - 1, 'a')
        fob = new(); fob.set(hx - 7, hy0 - 4, 'c'); fob.set(hx - 6, hy0 - 4, 'c')
        parts['fx.fob'] = P(fob, 9)
    parts['head'] = P(h, 5)
    e = new()
    ey = hy0 + round(hh * 0.35)
    if kind == 'assassin':
        stamp(e, hx + hw - hw // 2 - 2, ey, ['eE', 'ee'])
    else:
        stamp(e, hx - hw // 2 + 1, ey, ['.e.' + 'e' * max(0, hw - 3) + 'E', 'e' * (hw) + 'e'])
    eye_set(parts, P(e, 6))
    # the near arm and weapon
    ax, ay = cx + sw + lean, ty0 + 1
    g = new()
    ey2 = int(ty0 + torso * 0.6)
    if kind == 'assassin':
        limb(g, [(ax, ay), (ax + 2, ey2), (ax + 6, ey2 + 2)], ['b', 'B'], 1)
        line(g, ax + 4, ey2 + 1, ax + 12, ey2 - 3, 'L', 1)
        g.set(ax + 13, ey2 - 4, 'W')
        mx, my = ax + 13, ey2 - 4
        b2 = new(); line(b2, cx - sw + lean + 1, ty0 + torso * 1.1, cx - sw + lean + 6, ty0 + torso * 1.1 - 6, 'i', 1)
        parts['body.bladeb'] = P(b2, 2)
        a1 = new(); stamp(a1, mx - 2, my - 3, ['....L', '...L.', '..L..', '.L...', 'L....'])
        a2 = new(); stamp(a2, mx - 4, my - 6, ['......LW', '.....LW.', '....LW..', '...LW...', '..LW....', '.L......'])
    else:
        long = kind in ('mk2', 'bounty')
        limb(g, [(ax, ay), (ax + 1, ey2), (ax + 4, ey2 + 1)], ['b', 'B'], lw + (1 if bulky else 0))
        gl = 13 if long else 6
        g.rect(ax + 1, ey2, ax + 3 + gl, ey2 + 2, 't')
        g.rect(ax + 1, ey2 + 1, ax + 4, ey2 + 4, 't')
        if long:
            g.rect(ax + 5, ey2 - 1, ax + 9, ey2, 'T' if bulky else 'G')                        # the scope
        if bulky:
            g.rect(ax + 1, ey2 - 1, ax + 3 + gl, ey2 + 3, 'T'); g.rect(ax + 2, ey2, ax + 2 + gl, ey2 + 2, 't')
            g.rect(ax + 2 + gl, ey2, ax + 4 + gl, ey2 + 2, 'a')
        mx, my = ax + 4 + gl, ey2
        a1 = new(); stamp(a1, mx, my - 1, ['.LLL.', 'LLLLW', '.LLL.'])
        a2 = new(); stamp(a2, mx + 6, my, ['LLLLLW'])
    parts['arm'] = P(g, 7)
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)
    fx_all(parts, top=(hx - 11, hy0 + 6) if kind == 'bounty' else (hx, hy0 - 1), port=(hx + 2, hy0 + 1), hit=(cx, ty0 + 4))
    R = recipes(eat_head=(0, 1))
    R[SLEEP] = [with_(f, head=(1, 2), arm=(0, 2)) for f in R[SLEEP]]
    if kind == 'bounty':
        for a in (IDLE, BREATH, POSE):
            R[a] = [with_(f, show=['fx.fob'] if i % 2 == 0 else []) for i, f in enumerate(R[a])]
    return Rig(PAL[kind], parts, R, rare=RARE[kind], glow='Li')
