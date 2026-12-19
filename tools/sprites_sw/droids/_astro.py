"""The astromech line (Tatooine): ASTRO MK I -> MK II -> ASTRO JET (thruster) or
ASTRO WELDER (arc welder).

A squat barrel with a domed head and a single photoreceptor, standing between
two shoulder legs with a stubby third foot. It waddles. Each stage is bigger
and busier: the Mk I is a plain little unit, the Mk II gains a periscope and
a tool bay, and the Mk III carries the part that was fitted, rocket pods or a
welding arm.
"""
from _kit import (Rig, new, P, cyl, dome, ball, line, stamp, eye_set, fx_all, recipes, D, with_,
                  ATTACK, HOP, WALKR, POSE, IDLE)
from art import GROUND

PAL = {
    'mk1':    {'w': '#f4f6fa', 'b': '#d4dae4', 'B': '#9aa4b6', 'm': '#e8ecf2', 'M': '#b8c0cc',
               'a': '#3cb0a0', 'A': '#24786c', 'c': '#ffd060', 'g': '#4a5262', 'e': '#14161e', 'E': '#ff5050'},
    'mk2':    {'w': '#f4f6fa', 'b': '#d0d6e2', 'B': '#949eb4', 'm': '#e4e8f0', 'M': '#aab2c2',
               'a': '#6c7cf0', 'A': '#4048b0', 'c': '#7cf0ff', 'g': '#434a5c', 'e': '#14161e', 'E': '#ff5050'},
    'jet':    {'w': '#f6f4f2', 'b': '#dcd6d0', 'B': '#a49c96', 'm': '#ece8e4', 'M': '#bcb4ae',
               'a': '#e04a30', 'A': '#982c1c', 'c': '#ffc040', 'g': '#4c4a50', 'e': '#14161e', 'E': '#50d0ff',
               'f': '#ffb030', 'F': '#ff6a20', 'p': '#7c7a84', 'P': '#55535c'},
    'welder': {'w': '#e8eaee', 'b': '#bcc2cc', 'B': '#848c9c', 'm': '#d8dce4', 'M': '#9ea6b4',
               'a': '#f08a24', 'A': '#a85414', 'c': '#ffe060', 'g': '#40444e', 'e': '#14161e', 'E': '#7cf0ff',
               'p': '#6c707c', 'P': '#4a4e58', 'f': '#bfe8ff'},
}
RARE = {
    'mk1':    {'w': '#3a3e4c', 'b': '#2c303c', 'B': '#1e2028', 'm': '#4a4e5c', 'M': '#363a46',
               'a': '#f0c040', 'A': '#b08420', 'c': '#ff6050', 'g': '#9098a8'},
    'mk2':    {'w': '#fff4f4', 'b': '#f0d8dc', 'B': '#c0a0a8', 'm': '#fbe8ec', 'M': '#d8b8c0',
               'a': '#e03050', 'A': '#981c34', 'c': '#ffe080'},
    'jet':    {'w': '#f0f4ff', 'b': '#c8d4ec', 'B': '#8494b8', 'm': '#e0e8f8', 'M': '#a4b2d0',
               'a': '#2a3c88', 'A': '#18245c', 'c': '#ffd040', 'f': '#80e0ff', 'F': '#4080ff'},
    'welder': {'w': '#f4ecd0', 'b': '#e0cc94', 'B': '#a88c50', 'm': '#f0e2b0', 'M': '#c8ac70',
               'a': '#2c2c34', 'A': '#18181e', 'c': '#ff7040', 'p': '#5c4a30', 'P': '#3c3020'},
}

def side_sign(sx, cx):
    return 1 if sx > cx else -1


SIZE = {'mk1': 0.74, 'mk2': 0.88, 'jet': 1.0, 'welder': 1.0}


def make(kind):
    s = SIZE[kind]
    cx = 28
    bw = round(9 * s)                  # half-width of the barrel
    bh = round(18 * s)                 # barrel height
    foot = round(4 * s)
    y1 = GROUND - foot                 # barrel bottom
    y0 = y1 - bh                       # barrel top = dome base
    rx, ry = bw + 0.5, round(8 * s)
    parts = {}

    # --- barrel
    b = new()
    cyl(b, cx - bw, y0, cx + bw, y1, 'wbbbbbB')
    b.rect(cx - bw, y0, cx + bw, y0 + 2, 'g')                     # collar under the dome
    b.rect(cx - bw + 1, y0 + 2, cx + bw - 1, y0 + 3, 'M')
    # front panels (the droid faces right, so they sit right of centre)
    px0 = cx + max(1, bw // 4)
    b.rect(px0, y0 + 4, cx + bw - 2, y0 + 4 + max(3, bh // 4), 'a')
    b.rect(px0 + 1, y0 + 5, cx + bw - 3, y0 + 4 + max(3, bh // 4) - 1, 'A')
    vy = y0 + 5 + max(3, bh // 4)
    for k in range(max(2, bh // 6)):                               # vent slats
        b.rect(px0, vy + k * 2, cx + bw - 2, vy + k * 2 + 1, 'B')
    b.rect(cx - bw + 2, y0 + 5, cx - bw + 4, y1 - 3, 'a')         # the side stripe
    if kind != 'mk1':
        b.rect(cx - 2, y1 - 5, cx + 1, y1 - 2, 'g')               # tool bay hatch
        b.set(cx - 1, y1 - 4, 'c')
    # bottom skirt and the stubby centre foot
    b.rect(cx - bw + 1, y1, cx + bw - 1, y1 + 1, 'B')
    b.rect(cx - 2, y1 + 1, cx + 3, GROUND - 1, 'g')
    b.rect(cx - 3, GROUND - 1, cx + 4, GROUND, 'g')
    parts['body'] = P(b, 3)

    led = new(); led.rect(px0 + 1, y1 - 3, px0 + 3, y1 - 2, 'c')
    parts['body.led'] = P(led, 4)
    led = new(); led.rect(px0 + 1, y1 - 3, px0 + 3, y1 - 2, 'A')
    parts['body.led|off'] = P(led, 4)

    # --- dome
    h = new()
    dome(h, cx, y0, rx, ry, 'mmmMMB')
    h.rect(cx - bw + 1, y0 - 2, cx + bw, y0 - 1, 'a')            # the panel band
    for k in range(-bw + 2, bw - 1, 4):
        h.rect(cx + k, y0 - 2, cx + k + 1, y0 - 1, 'A')
    h.rect(cx - 2, y0 - ry + 2, cx + 1, y0 - ry + 4, 'a')         # top panel
    if kind != 'mk1':                                              # periscope
        h.rect(cx - 3, y0 - ry - 2, cx - 1, y0 - ry + 1, 'g')
        h.rect(cx - 4, y0 - ry - 3, cx - 1, y0 - ry - 2, 'M')
    h.set(cx - bw + 3, y0 - 4, 'c')                                # holo projector
    parts['head'] = P(h, 4)
    e = new()
    ex, ey = cx + bw - 4, y0 - ry // 2 - 1
    stamp(e, ex, ey, ['eee', 'eEe', 'eee'] if s > 0.8 else ['ee', 'eE'])
    eye_set(parts, P(e, 5))

    # --- legs: the near one (right, in front) and the far one (left, behind)
    def leg(sx, z, key, side):
        g = new()
        hy = y0 + 4
        g.rect(sx - 2, hy - 2, sx + 3, hy + 3, key)                 # shoulder hub
        g.set(sx, hy, 'g')
        out = side * round(3 * s)
        line(g, sx, hy + 2, sx + out, GROUND - 4, key, 3)
        g.rect(sx + out - 3, GROUND - 4, sx + out + 4, GROUND - 1, 'B')
        g.rect(sx + out - 4, GROUND - 1, sx + out + 5, GROUND, 'g')
        return P(g, z)
    parts['leg_a'] = leg(cx + bw + 1, 6, 'b', 1)
    parts['leg_b'] = leg(cx - bw - 1, 1, 'B', -1)

    # --- the fitted part
    mx, my = cx + bw + 6, y0 + 6           # where the attack comes out
    if kind == 'jet':
        for sx, z, sh in ((cx + bw + 5, 7, 'p'), (cx - bw - 5, 0, 'P')):
            g = new()
            cyl(g, sx - 2, y0 - 4, sx + 3, y0 + 9, 'pPP' if sh == 'p' else 'PPg')   # rocket pod
            g.poly([(sx - 2, y0 - 4), (sx, y0 - 8), (sx + 3, y0 - 4)], 'a')          # nose cone
            g.rect(sx - 2, y0 + 1, sx + 3, y0 + 3, 'a')
            g.rect(sx - 1, y0 + 9, sx + 2, y0 + 11, 'g')                              # nozzle
            line(g, sx, y0 + 2, sx - side_sign(sx, cx) * 4, y0 + 2, 'g', 1)           # strut to the body
            parts['body.pod%d' % z] = P(g, z)
            f = new()
            stamp(f, sx - 1, y0 + 11, ['fff', 'FfF', '.F.'])
            parts['fx.flame%d' % z] = P(f, z)
            f = new()
            stamp(f, sx - 1, y0 + 11, ['fff', 'fff', 'FfF', 'F.F', '.F.'])
            parts['fx.blast%d' % z] = P(f, z)
        a1 = new(); stamp(a1, mx - 2, my - 2, ['..ff', 'ffFF', '..ff'])
        a2 = new(); stamp(a2, mx + 2, my - 2, ['.ff..', 'fFFff', '.ff..'])
    elif kind == 'welder':
        g = new()                                                    # the welding arm
        ax0, ay0 = cx + bw - 1, y0 + bh // 2
        g.rect(ax0 - 1, ay0 - 2, ax0 + 3, ay0 + 2, 'P')
        line(g, ax0 + 2, ay0, ax0 + 7, ay0 - 3, 'p', 2)
        g.rect(ax0 + 6, ay0 - 5, ax0 + 9, ay0 - 2, 'a')
        g.set(ax0 + 9, ay0 - 4, 'c')
        parts['arm'] = P(g, 8)
        g = new()                                                    # visor on the dome
        g.rect(cx + 1, y0 - ry + 2, cx + bw - 1, y0 - ry + 4, 'A')
        parts['head.visor'] = P(g, 6)
        mx, my = ax0 + 10, ay0 - 4
        a1 = new(); stamp(a1, mx - 1, my - 2, ['.f.', 'fYf', '.f.'])
        a2 = new(); stamp(a2, mx - 1, my - 3, ['f...f', '.fYf.', 'fYWYf', '.fYf.', 'f...f'])
    else:
        a1 = new(); stamp(a1, mx, my - 1, ['n.n', '.n.', 'n.n'])           # a zap
        a2 = new(); stamp(a2, mx + 1, my - 2, ['.n..', 'n.nn', '.n..', '..n.'])
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)

    fx_all(parts, top=(cx, y0 - ry - 3), port=(cx + 2, y0 - ry + 1), hit=(cx - 2, y0 + 4))
    glow = 'fF' if kind != 'welder' else 'f'
    R = recipes(sink=1, eat_head=(0, 1))
    if kind == 'jet':
        flames = ['fx.flame7', 'fx.flame0']
        blasts = ['fx.blast7', 'fx.blast0']
        R[HOP] = [with_(f, show=blasts if i in (1, 2, 3) else []) for i, f in enumerate(R[HOP])]
        R[WALKR] = [with_(f, show=flames if i % 2 == 0 else []) for i, f in enumerate(R[WALKR])]
        R[ATTACK] = [with_(f, show=blasts if i in (1, 2) else []) for i, f in enumerate(R[ATTACK])]
        R[POSE] = [with_(f, all=(0, -3), show=flames) for f in R[POSE]]
    if kind == 'welder':
        R[IDLE] = [with_(f, show=['fx.atk1'] if i == 2 else []) for i, f in enumerate(R[IDLE])]
    return Rig(PAL[kind], parts, R, rare=RARE[kind], glow=glow)
