"""The protocol line (Naboo): PROTO MK I -> MK II -> AMBASSADOR (vocabulator) or
INFILTRATOR (cloak module).

A slim, upright humanoid: round head with two round eyes, a plated chest over a
waist of bare rods, stiff arms and legs. The Mk I is an unfinished frame with a
mismatched arm; the Mk II is fully plated and polished. The AMBASSADOR is gold
with a big vocabulator grille and a sash; the INFILTRATOR is matte black with a
hood and cloak, red eyes and a blade.
"""
from _kit import (Rig, new, P, cyl, ball, line, stamp, eye_set, fx_all, recipes, with_,
                  ATTACK, POSE, IDLE, SLEEP, SIT, D)
from art import GROUND

PAL = {
    'mk1':  {'w': '#d8dce4', 'b': '#a8b0bc', 'B': '#727a88', 'g': '#3e4450', 'G': '#5c6270',
             'a': '#c8a050', 'A': '#8c6c30', 'r': '#b0603c', 'R2': '', 'e': '#ffe070', 'E': '#fffbe0',
             'c': '#e04040'},
    'mk2':  {'w': '#eef6fc', 'b': '#b8d0e4', 'B': '#7c98b4', 'g': '#3a4658', 'G': '#56647a',
             'a': '#7cc8f8', 'A': '#4890c8', 'r': '#b8d0e4', 'e': '#ffc040', 'E': '#fff4d0', 'c': '#40e0a0'},
    'amb':  {'w': '#fff4c0', 'b': '#e8c050', 'B': '#a87c24', 'g': '#4a3a1c', 'G': '#7a5e2a',
             'a': '#3c78e0', 'A': '#2448a0', 'r': '#e8c050', 'e': '#ffe880', 'E': '#ffffff', 'c': '#ff5050',
             'd': '#c0c8d8'},
    'inf':  {'w': '#8a90a4', 'b': '#5a6074', 'B': '#3c4052', 'g': '#24262e', 'G': '#34363f',
             'a': '#8a50c8', 'A': '#5a3088', 'r': '#5a6074', 'e': '#ff3040', 'E': '#ffc0c0', 'c': '#ff3040',
             'd': '#4a3a64', 'D': '#30263f', 'L': '#ff4050'},
}
for p in PAL.values():
    p.pop('R2', None)
RARE = {
    'mk1': {'w': '#f0d8c0', 'b': '#c89870', 'B': '#8c6040', 'a': '#60a8a0', 'A': '#3c706a', 'r': '#6070b0',
            'G': '#7a5440'},
    'mk2': {'w': '#ffffff', 'b': '#e4e6ec', 'B': '#a8acb8', 'a': '#e05070', 'A': '#a03050', 'r': '#e4e6ec',
            'e': '#60e0ff'},
    'amb': {'w': '#f0f4ff', 'b': '#c0c8dc', 'B': '#7c849c', 'g': '#2c3040', 'G': '#4c5266', 'a': '#d03040',
            'A': '#902030', 'r': '#c0c8dc', 'd': '#ffd860'},
    'inf': {'w': '#f0f0f4', 'b': '#c8c8d0', 'B': '#8c8c98', 'g': '#40404a', 'G': '#60606c', 'a': '#40c0e0',
            'A': '#2080a0', 'r': '#c8c8d0', 'd': '#e8e8f0', 'D': '#a8a8b8', 'e': '#40e0ff', 'L': '#40e0ff'},
}
SIZE = {'mk1': 0.72, 'mk2': 0.86, 'amb': 1.0, 'inf': 1.0}


def make(kind):
    s = SIZE[kind]
    cx = 27
    leg = round(16 * s)
    torso = round(14 * s)
    sw = round(6.5 * s)               # half shoulder width
    hr = 5.2 * s + 0.6
    hipy = GROUND - leg
    ty0 = hipy - torso                 # top of the shoulders
    hy = ty0 - hr - 1                  # head centre
    parts = {}

    # --- legs (thigh, knee, shin, foot)
    def leg_part(x, z, light, dark, back):
        g = new()
        kx, ky = x + (1 if not back else 0), hipy + leg // 2
        line(g, x, hipy, kx, ky, light, max(2, round(3 * s)))
        line(g, kx, ky, x, GROUND - 2, dark, max(2, round(3 * s)))
        g.rect(kx - 1, ky - 1, kx + 2, ky + 1, 'g')
        g.rect(x - 1, GROUND - 2, x + round(4 * s) + 1, GROUND, dark)
        return P(g, z)
    parts['leg_a'] = leg_part(cx + 2, 6, 'b', 'B', False)
    parts['leg_b'] = leg_part(cx - 2, 1, 'B', 'G', True)

    # --- torso
    t = new()
    t.poly([(cx - sw, ty0), (cx + sw + 1, ty0), (cx + sw - 1, ty0 + torso * 0.55),
            (cx - sw + 2, ty0 + torso * 0.55)], 'b')
    cyl(t, cx - sw, ty0, cx + sw + 1, ty0 + 2, 'wbbB')
    t.rect(cx - sw + 1, ty0 + torso * 0.55, cx + sw - 1, ty0 + torso * 0.78, 'g')       # bare waist
    for k in range(-sw + 2, sw - 1, 2):
        t.rect(cx + k, ty0 + torso * 0.55, cx + k + 1, ty0 + torso * 0.78, 'G')
    t.rect(cx - sw + 1, ty0 + torso * 0.78, cx + sw, hipy + 1, 'B')                      # pelvis plate
    t.rect(cx - sw + 2, ty0 + torso * 0.78, cx + sw - 1, ty0 + torso * 0.78 + 1, 'b')
    # chest detail
    if kind == 'amb':
        ball(t, cx + 2, ty0 + torso * 0.3, 3.2 * s, 3.2 * s, 'GGg')                    # the vocabulator
        for dy in (-1, 1):
            for dx in (-1, 1):
                t.set(int(cx + 2 + dx), int(ty0 + torso * 0.3 + dy), 'd')
        line(t, cx - sw + 1, ty0 + 1, cx + sw - 1, ty0 + torso * 0.55, 'a', 2)          # the sash
    elif kind == 'inf':
        t.rect(cx + 1, ty0 + 3, cx + 4, ty0 + 5, 'a')
    else:
        t.rect(cx, ty0 + 3, cx + 3, ty0 + 3 + max(2, torso // 5), 'a')
        t.set(cx + 1, ty0 + 4, 'A')
        if kind == 'mk1':                                                                  # an open panel
            t.rect(cx - sw + 2, ty0 + 3, cx - 1, ty0 + 6, 'g')
            t.set(cx - sw + 3, ty0 + 4, 'c'); t.set(cx - 2, ty0 + 5, 'a')
    parts['body'] = P(t, 3)
    led = new(); led.set(cx + sw - 2, ty0 + torso // 2 - 1, 'c')
    parts['body.led'] = P(led, 4)
    led = new(); led.set(cx + sw - 2, ty0 + torso // 2 - 1, 'g')
    parts['body.led|off'] = P(led, 4)

    # --- arms: the far one rides on the body, the near one swings
    def arm_part(x, z, light, dark):
        g = new()
        ey = ty0 + torso * 0.45
        g.rect(x - 1, ty0, x + 2, ty0 + 3, light)                     # shoulder cap
        line(g, x, ty0 + 2, x, ey, light, 2)
        line(g, x, ey, x + 1, ty0 + torso * 0.9, dark, 2)
        g.rect(x, ty0 + torso * 0.9, x + 2, ty0 + torso * 0.9 + 2, 'G')    # hand
        return P(g, z)
    parts['body.armb'] = arm_part(cx - sw - 1, 2, 'B', 'G')
    parts['arm'] = arm_part(cx + sw, 7, 'r' if kind == 'mk1' else 'w', 'b' if kind != 'mk1' else 'r')

    # --- head
    h = new()
    ball(h, cx + 1, hy, hr, hr * 1.05, 'wbbbB')
    h.rect(cx - 1, ty0 - 2, cx + 3, ty0, 'g')                                       # neck
    h.rect(cx + 1, hy + hr * 0.45, cx + 1 + round(3 * s), hy + hr * 0.45 + 1, 'g')  # mouth slot
    if kind == 'mk1':
        h.set(int(cx - hr + 2), int(hy - 1), 'G'); h.set(int(cx - hr + 3), int(hy + 1), 'G')   # bolts
    if kind == 'amb':
        h.rect(cx - 1, hy - hr - 1, cx + 3, hy - hr + 1, 'w')                        # a crest
    if kind == 'inf':
        # the hood: a cowl over the back and top of the head
        h.poly([(cx - hr - 1, hy + hr + 1), (cx - hr - 1, hy - hr * 0.4), (cx - hr * 0.3, hy - hr - 1.5),
                (cx + hr * 0.9, hy - hr - 1), (cx + hr * 0.6, hy - hr * 0.5), (cx - hr * 0.2, hy - hr * 0.2),
                (cx - hr * 0.1, hy + hr + 1)], 'd')
        h.poly([(cx - hr * 0.6, hy - hr - 1), (cx + hr * 0.8, hy - hr - 1), (cx + hr * 0.5, hy - hr * 0.6),
                (cx - hr * 0.5, hy - hr * 0.5)], 'D')
    parts['head'] = P(h, 5)
    e = new()
    ex, ey = int(cx + 1 + hr * 0.45), int(hy - 1)
    if s > 0.8:
        stamp(e, ex, ey - 1, ['eE', 'ee'])
        stamp(e, ex - 4, ey - 1, ['e.', 'e.'])
    else:
        stamp(e, ex, ey, ['eE'])
        e.set(ex - 3, ey, 'e')
    eye_set(parts, P(e, 6))

    # --- the fitted part and the attack
    hx, hyy = cx + sw + 2, int(ty0 + torso * 0.9)                    # the near hand
    if kind == 'inf':
        g = new()                                                     # the cloak behind
        g.poly([(cx - sw - 1, ty0 - 1), (cx + 1, ty0 - 1), (cx - 1, GROUND - 4),
                (cx - sw - 5, GROUND - 2)], 'd')
        line(g, cx - sw - 1, ty0, cx - sw - 5, GROUND - 3, 'D', 1)
        parts['body.cloak'] = P(g, 0)
        g = new(); line(g, hx, hyy + 1, hx, hyy + 6, 'L', 1); g.set(hx, hyy + 7, 'W')
        parts['arm.blade'] = P(g, 8)
        a1 = new(); stamp(a1, hx + 3, hyy - 7, ['...L', '..L.', '.L..', 'L...'])
        a2 = new(); stamp(a2, hx + 3, hyy - 9, ['....LL', '...LW.', '..LW..', '.LW...', 'L.....'])
    elif kind == 'amb':
        a1 = new(); stamp(a1, cx + 7, int(ty0 + torso * 0.3) - 2, ['n.', '.n', '.n', 'n.'])
        a2 = new(); stamp(a2, cx + 8, int(ty0 + torso * 0.3) - 3, ['n..n.', '.n..n', '.n..n', '.n..n', 'n..n.'])
    else:
        a1 = new(); stamp(a1, hx + 2, hyy - 2, ['.Y.', 'YWY', '.Y.'])          # a flat-hand bonk
        a2 = new(); stamp(a2, hx + 2, hyy - 3, ['Y...Y', '..W..', 'Y...Y'])
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)

    fx_all(parts, top=(cx + 1, int(hy - hr) - 1), port=(cx + 3, int(hy - hr) + 1), hit=(cx - 2, int(ty0 + 4)))
    R = recipes(sink=0, eat_head=(0, 1))
    # powered down, the head and the near arm droop
    R[SLEEP] = [with_(f, arm=(0, 1), head=(0, 1)) for f in R[SLEEP]]
    if kind == 'amb':
        R[POSE] = [D(300, arm=(1, -3), show=['fx.beep1']), D(300, arm=(1, -3), show=['fx.beep2', 'fx.atk1'])]
    return Rig(PAL[kind], parts, R, rare=RARE[kind], glow='L')
