"""The battle line (Mustafar): BATTLE MK I -> MK II -> DROIDEKA (shield generator)
or MAGNAGUARD (electrostaff).

The Mk I is a skinny infantry droid: a long forward-pointing head on a thin
neck, a backpack, stick limbs and a rifle. The Mk II is the armoured version,
broad-shouldered with a visor and a wrist cannon. The DROIDEKA is a bronze
tripod with twin arm guns that curls up into a wheel to move and throws up a
shield bubble; the MAGNAGUARD is a tall cloaked duellist with a staff glowing
at both ends.
"""
from _kit import (Rig, new, P, cyl, ball, dome, line, stamp, eye_set, fx_all, recipes, with_, D,
                  ATTACK, WALKR, SLEEP, POSE, HURT, IDLE, HOP, SIT)
from art import GROUND

PAL = {
    'mk1': {'w': '#f0e2bc', 'b': '#d0b888', 'B': '#9c845c', 'd': '#6c5a3e', 'g': '#3c3428', 'G': '#585040',
            'a': '#e07030', 'A': '#a04818', 'e': '#20180e', 'E': '#ff9040', 'c': '#ff5030', 't': '#4a4a52',
            'L': '#ff5040'},
    'mk2': {'w': '#a8b4cc', 'b': '#6c7890', 'B': '#4a5468', 'd': '#343a4a', 'g': '#20232c', 'G': '#3a3e4a',
            'a': '#e8a030', 'A': '#a86c18', 'e': '#ffb040', 'E': '#fff0c0', 'c': '#ffb040', 't': '#2a2c34',
            'L': '#ff5040'},
    'deka': {'w': '#f0c890', 'b': '#c08850', 'B': '#8c5c30', 'd': '#5c3c20', 'g': '#2c2018', 'G': '#4a3626',
             'a': '#7cd0ff', 'A': '#3c88c0', 'e': '#ff3020', 'E': '#ffc0a0', 'c': '#ff4030', 't': '#3a3a42',
             'L': '#ff5040', 'i': '#a8a0ff'},
    'magna': {'w': '#9aa0b0', 'b': '#626876', 'B': '#444854', 'd': '#2e3038', 'g': '#1c1d22', 'G': '#383a44',
              'a': '#b070ff', 'A': '#7040c0', 'e': '#ff3040', 'E': '#ffc0c0', 'c': '#ff3040',
              'q': '#5a3a2a', 'z': '#3c261c', 'L': '#d8a8ff', 'i': '#b070ff'},
}
RARE = {
    'mk1': {'w': '#f4f4f4', 'b': '#d8d8dc', 'B': '#a0a0a8', 'd': '#6c6c74', 'a': '#3070e0', 'A': '#1c48a0',
            'G': '#50505a'},
    'mk2': {'w': '#f0d890', 'b': '#c8a040', 'B': '#8c6c20', 'd': '#5c4410', 'a': '#e03040', 'A': '#a01c2c',
            'G': '#4a3c20'},
    'deka': {'w': '#d8e0f0', 'b': '#8c98b4', 'B': '#5c6680', 'd': '#3c4458', 'G': '#363c4c', 'a': '#ff9040',
             'A': '#c06020', 'i': '#ffb060'},
    'magna': {'w': '#f0f0f4', 'b': '#c4c8d4', 'B': '#8c90a0', 'd': '#5c606c', 'G': '#70747e', 'a': '#ff5040',
              'A': '#b02818', 'q': '#e8e0d0', 'z': '#a89c88', 'L': '#ffc0a8', 'i': '#ff6040'},
}
SIZE = {'mk1': 0.78, 'mk2': 0.9, 'deka': 1.0, 'magna': 1.0}


def limb(g, pts, keys, w):
    for (x0, y0), (x1, y1), k in zip(pts, pts[1:], keys):
        line(g, x0, y0, x1, y1, k, w)


def infantry(kind, s, parts):
    """the Mk I / Mk II / Magnaguard body plan: tall and upright"""
    cx = 27
    heavy = kind == 'mk2'
    magna = kind == 'magna'
    leg = round(17 * s)
    torso = round(13 * s)
    sw = round((7 if heavy else 5) * s)
    hipy = GROUND - leg
    ty0 = hipy - torso
    lw = 2 if kind != 'mk2' else 3
    # legs
    for name, x, z, k1, k2 in (('leg_a', cx + 1, 6, 'b', 'B'), ('leg_b', cx - 2, 1, 'B', 'd')):
        g = new()
        limb(g, [(x, hipy), (x + 1, hipy + leg // 2), (x - 1, GROUND - 2)], [k1, k2], lw)
        g.rect(x, hipy + leg // 2 - 1, x + 2 + (lw - 2), hipy + leg // 2 + 1, 'G')
        g.rect(x - 2, GROUND - 2, x + round(4 * s) + 1, GROUND, 'd' if k1 == 'b' else 'g')
        parts[name] = P(g, z)
    t = new()
    if heavy:
        t.poly([(cx - sw, ty0), (cx + sw + 1, ty0), (cx + sw - 2, ty0 + torso * 0.7), (cx - sw + 2, ty0 + torso * 0.7)], 'b')
        cyl(t, cx - sw, ty0, cx + sw + 1, ty0 + 3, 'wbbB')
        t.rect(cx - 1, ty0 + 3, cx + 3, ty0 + torso * 0.6, 'B')
        t.rect(cx, ty0 + 4, cx + 2, ty0 + 6, 'a')
        t.rect(cx - 3, ty0 + torso * 0.7, cx + 3, hipy + 1, 'd')
        t.rect(cx - 4, hipy - 1, cx + 4, hipy + 1, 'B')
    elif magna:
        t.poly([(cx - sw - 1, ty0), (cx + sw + 1, ty0), (cx + sw - 1, ty0 + torso * 0.6), (cx - sw + 1, ty0 + torso * 0.6)], 'b')
        cyl(t, cx - sw - 1, ty0, cx + sw + 1, ty0 + 2, 'wbB')
        t.rect(cx - 1, ty0 + torso * 0.6, cx + 2, hipy, 'd')
        t.rect(cx - 3, hipy - 2, cx + 4, hipy + 1, 'B')
        t.set(cx + 1, ty0 + 3, 'a')
    else:
        # thin chest plate, a spine and a backpack
        t.poly([(cx - sw, ty0), (cx + sw + 1, ty0), (cx + 2, ty0 + torso * 0.55), (cx - 2, ty0 + torso * 0.55)], 'b')
        cyl(t, cx - sw, ty0, cx + sw + 1, ty0 + 2, 'wbB')
        t.rect(cx - 1, ty0 + torso * 0.5, cx + 1, hipy, 'B')
        t.rect(cx - 3, hipy - 2, cx + 3, hipy + 1, 'b')
        t.rect(cx - sw - 3, ty0 + 1, cx - sw + 1, ty0 + torso * 0.55, 'B')      # backpack
        t.rect(cx - sw - 2, ty0 + 2, cx - sw, ty0 + torso * 0.5 - 1, 'd')
        t.rect(cx + 1, ty0 + 2, cx + 3, ty0 + 4, 'a')
    parts['body'] = P(t, 3)
    led = new(); led.set(cx - sw + (1 if heavy else 0), ty0 + 2, 'c')
    parts['body.led'] = P(led, 4)
    led = new(); led.set(cx - sw + (1 if heavy else 0), ty0 + 2, 'g')
    parts['body.led|off'] = P(led, 4)
    # far arm
    g = new()
    limb(g, [(cx - sw, ty0 + 1), (cx - sw - 1, ty0 + torso * 0.5), (cx - sw + 1, ty0 + torso * 0.85)], ['B', 'd'], lw)
    parts['body.armb'] = P(g, 2)
    # head
    h = new()
    if heavy:
        hy = ty0 - round(4 * s)
        ball(h, cx + 1, hy, 5 * s, 4.2 * s, 'wbbB')
        h.rect(cx - 1, hy + 2, cx + 3, ty0 + 1, 'd')
        h.rect(cx + 1, hy - 1, cx + round(5 * s) + 2, hy + 1, 'g')               # the visor slot
        ex, ey = cx + round(5 * s) - 1, hy - 1
        e = new(); stamp(e, ex - 2, ey, ['eeeE', 'eeee'])
    elif magna:
        hy = ty0 - round(5 * s)
        h.poly([(cx - 3, hy - 4), (cx + 4, hy - 4), (cx + 5, hy + 3), (cx - 2, hy + 4)], 'B')
        cyl(h, cx - 3, hy - 4, cx + 4, hy - 2, 'wbB')
        h.rect(cx - 1, hy + 3, cx + 2, ty0 + 1, 'd')
        e = new(); stamp(e, cx + 1, hy - 1, ['eE.', '...', 'ee.'])
    else:
        # the long, forward-sloping head on a thin neck
        hy = ty0 - round(7 * s)
        line(h, cx, ty0, cx + 1, hy + 2, 'B', 1)
        h.poly([(cx - 3, hy - 2), (cx + 2, hy - 3), (cx + round(9 * s), hy + 2), (cx + round(9 * s), hy + 4),
                (cx + 1, hy + 3), (cx - 3, hy + 1)], 'b')
        h.rect(cx - 3, hy - 2, cx + 2, hy, 'w')
        h.rect(cx + 2, hy + 2, cx + round(9 * s), hy + 4, 'B')
        e = new(); stamp(e, cx, hy - 1, ['eE'])
    parts['head'] = P(h, 5)
    eye_set(parts, P(e, 6))
    return cx, ty0, torso, sw, hy


def make(kind):
    s = SIZE[kind]
    parts = {}
    glow = 'Li'
    if kind == 'deka':
        return deka(s)
    cx, ty0, torso, sw, hy = infantry(kind, s, parts)
    hx, hyy = cx + sw + 1, int(ty0 + torso * 0.85)
    g = new()
    if kind == 'mk1':                                              # the rifle, held across
        limb(g, [(cx + sw, ty0 + 1), (cx + sw + 1, ty0 + torso * 0.5), (cx + sw + 4, ty0 + torso * 0.55)], ['b', 'B'], 2)
        g.rect(cx + sw - 2, int(ty0 + torso * 0.5), cx + sw + 11, int(ty0 + torso * 0.5) + 2, 't')
        g.rect(cx + sw - 3, int(ty0 + torso * 0.5) + 1, cx + sw, int(ty0 + torso * 0.5) + 4, 't')
        mx, my = cx + sw + 12, int(ty0 + torso * 0.5)
    elif kind == 'mk2':                                            # the wrist cannon
        limb(g, [(cx + sw, ty0 + 1), (cx + sw + 1, ty0 + torso * 0.5), (cx + sw + 5, ty0 + torso * 0.55)], ['b', 'B'], 3)
        g.rect(cx + sw + 3, int(ty0 + torso * 0.5) - 1, cx + sw + 9, int(ty0 + torso * 0.5) + 2, 't')
        g.rect(cx + sw + 9, int(ty0 + torso * 0.5), cx + sw + 11, int(ty0 + torso * 0.5) + 1, 'a')
        mx, my = cx + sw + 12, int(ty0 + torso * 0.5)
    else:                                                          # the electrostaff, held upright
        limb(g, [(cx + sw, ty0 + 1), (cx + sw + 2, ty0 + torso * 0.5), (cx + sw + 4, ty0 + torso * 0.4)], ['b', 'B'], 2)
        sx = cx + sw + 4
        line(g, sx, ty0 - 12, sx, GROUND - 6, 'G', 1)
        stamp(g, sx - 1, ty0 - 15, ['.L.', 'LiL', 'LiL', '.i.'])
        stamp(g, sx - 1, GROUND - 7, ['.i.', 'LiL', 'LiL', '.L.'])
        mx, my = sx + 3, ty0 - 8
    parts['arm'] = P(g, 7)
    if kind == 'magna':
        c = new()                                                  # the cape
        c.poly([(cx - sw - 2, ty0 - 1), (cx + 1, ty0 - 1), (cx - 1, GROUND - 5), (cx - sw - 7, GROUND - 2)], 'q')
        line(c, cx - sw - 2, ty0, cx - sw - 7, GROUND - 3, 'z', 1)
        line(c, cx - sw, ty0 + 4, cx - sw - 3, GROUND - 4, 'z', 1)
        parts['body.cape'] = P(c, 0)
        a1 = new(); stamp(a1, mx - 2, my - 4, ['..iLi', '.i...', 'i....', 'i....', '.i...'])
        a2 = new(); stamp(a2, mx - 3, my - 6, ['..iLLi.', '.i....i', 'L.....L', 'i.....i', '.i...i.', '..iLi..'])
    else:
        a1 = new(); stamp(a1, mx, my - 1, ['.LLL.', 'LLLLW', '.LLL.'])
        a2 = new(); stamp(a2, mx + 6, my, ['LLLLLW'])
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)
    fx_all(parts, top=(cx + 1, int(hy) - 6), port=(cx + 3, int(hy) - 3), hit=(cx - 1, int(ty0 + 4)))
    R = recipes(eat_head=(0, 1))
    R[SLEEP] = [with_(f, head=(1, 1), arm=(0, 1)) for f in R[SLEEP]]
    return Rig(PAL[kind], parts, R, rare=RARE[kind], glow=glow)


def deka(s):
    """the droideka: bronze tripod standing, a rolling wheel to walk"""
    cx = 27
    parts = {}
    # three legs: two in front (near, far) and one behind
    hipy = GROUND - 15
    for name, pts, z, k in (('leg_a', [(cx + 1, hipy), (cx + 7, hipy + 6), (cx + 9, GROUND - 1)], 6, 'b'),
                            ('leg_b', [(cx - 1, hipy), (cx + 3, hipy + 7), (cx + 4, GROUND - 1)], 1, 'B'),
                            ('leg_b.rear', [(cx - 2, hipy), (cx - 9, hipy + 6), (cx - 11, GROUND - 1)], 1, 'B')):
        g = new()
        limb(g, pts, [k, 'd'], 2)
        g.rect(pts[1][0] - 1, pts[1][1] - 1, pts[1][0] + 1, pts[1][1] + 1, 'G')
        g.rect(pts[2][0] - 2, GROUND - 1, pts[2][0] + 2, GROUND, 'g')
        parts[name] = P(g, z)
    # the hunched body: a curved back plate over a ribbed core
    t = new()
    t.poly([(cx - 8, hipy - 2), (cx - 6, hipy - 14), (cx + 1, hipy - 19), (cx + 6, hipy - 14), (cx + 4, hipy + 1),
            (cx - 3, hipy + 2)], 'b')
    t.poly([(cx - 8, hipy - 2), (cx - 6, hipy - 14), (cx - 2, hipy - 17), (cx - 4, hipy - 2)], 'B')
    t.poly([(cx - 6, hipy - 14), (cx + 1, hipy - 19), (cx + 2, hipy - 16), (cx - 4, hipy - 12)], 'w')
    for k in range(4):
        t.rect(cx - 1, hipy - 10 + k * 3, cx + 4, hipy - 9 + k * 3, 'd')
    t.rect(cx - 2, hipy - 1, cx + 3, hipy + 2, 'G')
    parts['body'] = P(t, 3)
    led = new(); led.set(cx - 5, hipy - 8, 'a'); parts['body.led'] = P(led, 4)
    led = new(); led.set(cx - 5, hipy - 8, 'A'); parts['body.led|off'] = P(led, 4)
    # the head: a flattened, forward-tilted cap with a red sensor
    h = new()
    hx, hy = cx + 6, hipy - 18
    h.poly([(hx - 5, hy - 1), (hx, hy - 4), (hx + 6, hy - 2), (hx + 7, hy + 2), (hx + 1, hy + 3), (hx - 4, hy + 2)], 'b')
    h.poly([(hx - 5, hy - 1), (hx, hy - 4), (hx + 3, hy - 3), (hx - 2, hy)], 'w')
    h.rect(hx + 1, hy + 1, hx + 7, hy + 3, 'B')
    parts['head'] = P(h, 5)
    e = new(); stamp(e, hx + 3, hy - 1, ['eE', 'ee'])
    eye_set(parts, P(e, 6))
    # the arms: twin guns each side
    for name, y, z, k in (('arm', hipy - 9, 7, 'b'), ('body.armb', hipy - 11, 2, 'B')):
        g = new()
        limb(g, [(cx + 2, y), (cx + 7, y + 2)], [k], 2)
        g.rect(cx + 7, y + 1, cx + 14, y + 2, 't'); g.rect(cx + 7, y + 3, cx + 14, y + 4, 't')
        g.rect(cx + 6, y, cx + 9, y + 5, 'd')
        parts[name] = P(g, z)
    mx, my = cx + 15, hipy - 8
    a1 = new(); stamp(a1, mx, my - 1, ['LLLW', '....', 'LLLW'])
    a2 = new(); stamp(a2, mx + 5, my - 1, ['LLLLW', '.....', 'LLLLW'])
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)
    # the shield bubble
    sh = new()
    import math
    for a in range(0, 360, 4):
        x = cx + 2 + 22 * math.cos(math.radians(a))
        y = GROUND - 18 + 20 * math.sin(math.radians(a))
        if y < GROUND:
            sh.set(int(round(x)), int(round(y)), 'i')
    parts['fx.shield'] = P(sh, 11)
    # the wheel: curled up, rolling (four rotations)
    for n in range(4):
        w = new()
        wc, wy, r = cx, GROUND - 11, 10.5
        ball(w, wc, wy, r, r, 'wbbbBd')
        ball(w, wc, wy, 4, 4, 'BBd')
        for k in range(3):
            ang = math.radians(n * 30 + k * 120)
            line(w, wc + 4 * math.cos(ang), wy + 4 * math.sin(ang), wc + 9 * math.cos(ang), wy + 9 * math.sin(ang), 'd', 2)
        ang = math.radians(n * 30 + 60)
        w.set(int(wc + 7 * math.cos(ang)), int(wy + 7 * math.sin(ang)), 'a')
        parts['fx.wheel%d' % n] = P(w, 4)
    fx_all(parts, top=(hx, hy - 6), port=(hx + 2, hy - 3), hit=(cx - 2, hipy - 10))
    R = recipes(eat_head=(0, 1), lunge=2)
    every = ['body', 'head', 'head.eye', 'arm', 'body.armb', 'leg_a', 'leg_b', 'leg_b.rear', 'body.led']
    R[WALKR] = [D(110, hide=every, show=['fx.wheel%d' % n], all=(0, 0 if n % 2 else -1)) for n in range(4)]
    R[POSE] = [D(260, show=['fx.shield'], head=(0, -1)), D(260, show=['fx.shield', 'fx.beep1'], head=(0, -1)),
               D(200, head=(0, -1))]
    R[HURT] = [with_(f, show=['fx.shield'] if i == 0 else []) for i, f in enumerate(R[HURT])]
    R[SLEEP] = [with_(f, head=(-1, 2), arm=(0, 1)) for f in R[SLEEP]]
    return Rig(PAL['deka'], parts, R, rare=RARE['deka'], glow='Li')
