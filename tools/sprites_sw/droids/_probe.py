"""The probe line (Hoth): PROBE MK I -> MK II -> VIPER PROBE (sensor array) or
SEEKER (blaster turret).

A floating armoured sphere with a lens cluster, an antenna mast and a skirt of
thin manipulator arms hanging below; it hovers over its own shadow and drifts
rather than walks, and powers down by sinking until its arm tips touch the
ground. The Mk I is a small scout with one lens and three arms; the Mk II has
four arms and a side gun; the VIPER PROBE wears a sensor dish and a full lens
cluster; the SEEKER slings a heavy turret under its belly.
"""
from _kit import (Rig, new, P, ball, line, stamp, eye_set, fx_all, recipes, with_, ground_shadow,
                  ATTACK, SLEEP, HOP, IDLE)
from art import GROUND

BASE = {'w': '#b8c4d8', 'b': '#7a869e', 'B': '#4e586e', 'd': '#353c4c', 'g': '#262a34',
        'm': '#9aa6bc', 'e': '#ff4038', 'E': '#ffd0c0'}
PAL = {
    'mk1':    dict(BASE, a='#40c0b0', A='#268070', L='#ff5040'),
    'mk2':    dict(BASE, a='#f0a030', A='#b06c18', L='#ff5040'),
    'viper':  dict(BASE, a='#9a80ff', A='#6048c0', L='#b8a0ff', e='#c070ff', E='#f0e0ff', i='#c8b4ff'),
    'seeker': dict(BASE, a='#e84838', A='#a02820', L='#ff5040', t='#5a6274', T='#3a4050'),
}
RARE = {
    'mk1':    {'w': '#ffffff', 'b': '#e0e4ec', 'B': '#a8b0c0', 'd': '#7c8496', 'm': '#f0f2f6', 'a': '#ff8030',
               'A': '#c05010'},
    'mk2':    {'w': '#f4e8c8', 'b': '#c8b480', 'B': '#8c7848', 'd': '#5c4c2c', 'm': '#e0d0a4', 'a': '#40a0ff',
               'A': '#2060c0'},
    'viper':  {'w': '#e0f0e8', 'b': '#90b8a0', 'B': '#587c68', 'd': '#3a5444', 'm': '#b8d8c4', 'a': '#ffd040',
               'A': '#c09010', 'L': '#ffe880', 'e': '#ffd040', 'i': '#fff0a0'},
    'seeker': {'w': '#f0d0d0', 'b': '#c07878', 'B': '#884848', 'd': '#5c2c30', 'm': '#e0a0a0', 'a': '#40e0ff',
               'A': '#1890b0', 't': '#303038', 'T': '#1c1c22', 'L': '#40e0ff'},
}
SIZE = {'mk1': 0.72, 'mk2': 0.86, 'viper': 1.0, 'seeker': 1.0}
ARMS = {'mk1': 3, 'mk2': 4, 'viper': 5, 'seeker': 4}


def make(kind):
    s = SIZE[kind]
    cx = 27
    r = 10 * s
    arm_len = round(13 * s)
    gap = 4                                   # hover height above the ground
    cy = GROUND - gap - arm_len - r * 0.55
    parts = {}
    ground_shadow(parts, cx, round(r * 1.6))

    # --- the sphere
    b = new()
    ball(b, cx, cy, r, r, 'wmbbbBBd')
    b.rect(cx - r + 1, cy + r * 0.15, cx + r, cy + r * 0.15 + 2, 'g')         # the equator belt
    for k in range(int(-r) + 3, int(r) - 1, 3):
        b.set(int(cx + k), int(cy + r * 0.15), 'a')
    b.rect(cx - 1, cy + r - 2, cx + 2, cy + r + 1, 'd')                       # the arm hub
    parts['body'] = P(b, 3)
    led = new(); led.set(int(cx - r * 0.5), int(cy + r * 0.15), 'a'); led.set(int(cx - r * 0.5) + 1, int(cy + r * 0.15), 'a')
    parts['body.led'] = P(led, 4)
    led = new(); led.set(int(cx - r * 0.5), int(cy + r * 0.15), 'A'); led.set(int(cx - r * 0.5) + 1, int(cy + r * 0.15), 'A')
    parts['body.led|off'] = P(led, 4)

    # --- head group: the antenna mast (and the dish) bob together
    h = new()
    top = int(cy - r - round(7 * s))
    line(h, cx - 2, cy - r + 1, cx - 2, top, 'B', 1)
    h.rect(cx - 3, top - 1, cx, top + 1, 'a')
    line(h, cx + 2, cy - r + 1, cx + 3, cy - r - round(4 * s), 'B', 1)
    h.set(cx + 3, int(cy - r - round(4 * s)) - 1, 'a')
    if kind == 'viper':                                                         # the sensor dish
        h.poly([(cx - 9, cy - r - 6), (cx - 2, cy - r - 3), (cx - 3, cy - r + 1), (cx - 10, cy - r - 2)], 'm')
        line(h, cx - 9, cy - r - 6, cx - 10, cy - r - 2, 'w', 1)
        h.set(cx - 6, int(cy - r - 3), 'a')
        line(h, cx - 6, cy - r - 3, cx - 4, cy - r - 7, 'B', 1)
        h.set(cx - 4, int(cy - r - 8), 'i')
    parts['head'] = P(h, 2)
    # the lenses, on the front-right of the sphere (they ride on the body as an 'eye')
    e = new()
    ex, ey = int(cx + r * 0.45), int(cy - r * 0.35)
    if kind == 'viper':
        stamp(e, ex - 1, ey - 2, ['.ee.e', 'eEe.E', '.ee..', 'e..ee', 'E..eE'])
    elif kind == 'mk1':
        stamp(e, ex, ey - 1, ['ee', 'eE'])
    else:
        stamp(e, ex - 1, ey - 1, ['.ee.', 'eeEe', '.ee.', '..e.'])
    eye_set(parts, P(e, 6))
    # (eye_set names it head.eye; re-home it on the body so it does not ride the mast)
    for k in [k for k in parts if k.startswith('head.eye')]:
        parts['body.' + k[5:]] = parts.pop(k)

    # --- the hanging arms: alternate ones in front and behind
    n = ARMS[kind]
    for i in range(n):
        t = (i + 0.5) / n
        x0 = cx - r * 0.55 + t * r * 1.1
        front = i % 2 == 1 or n == 3 and i == 2
        g = new()
        kx = x0 + (2 if front else -2) * (1 if t > 0.5 else -1)
        ky = cy + r * 0.7 + arm_len * 0.5
        line(g, x0, cy + r * 0.7, kx, ky, 'B' if front else 'd', 1)
        line(g, kx, ky, x0 + (1 if t > 0.5 else -1), GROUND - gap, 'b' if front else 'B', 1)
        g.set(int(round(x0 + (1 if t > 0.5 else -1))) - 1, GROUND - gap, 'd' if front else 'g')
        g.set(int(round(x0 + (1 if t > 0.5 else -1))) + 1, GROUND - gap, 'd' if front else 'g')
        parts[('leg_a' if front else 'leg_b') + ('' if i < 2 else '.%d' % i)] = P(g, 5 if front else 1)

    # --- the fitted part / the gun, and the attack
    mx, my = int(cx + r + 2), int(cy + 1)
    if kind in ('mk2', 'seeker'):
        g = new()
        if kind == 'seeker':                                                      # the turret
            gy = int(cy + r * 0.75)
            g.rect(cx - 5, gy - 2, cx + 5, gy + 3, 't')
            g.rect(cx - 5, gy + 2, cx + 5, gy + 3, 'T')
            g.rect(cx + 5, gy - 1, cx + 14, gy + 1, 'T')
            g.rect(cx + 5, gy - 1, cx + 13, gy, 't')
            g.rect(cx + 12, gy - 2, cx + 14, gy + 2, 'a')
            mx, my = cx + 15, gy
        else:
            g.rect(int(cx + r - 2), int(cy + 1), int(cx + r + 5), int(cy + 3), 'B')
            g.rect(int(cx + r + 4), int(cy), int(cx + r + 6), int(cy + 4), 'a')
            mx, my = int(cx + r + 7), int(cy + 2)
        parts['arm'] = P(g, 8)
    if kind == 'viper':
        a1 = new(); stamp(a1, mx, my - 3, ['i..', '.i.', '..i', '.i.', 'i..'])
        a2 = new(); stamp(a2, mx + 2, my - 4, ['i...i.', '.i...i', '..i..i', '.i...i', 'i...i.'])
    else:
        a1 = new(); stamp(a1, mx, my - 1, ['.LLLL.', 'LLLLLW', '.LLLL.'])
        a2 = new(); stamp(a2, mx + 6, my, ['LLLLLLW'])
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)

    fx_all(parts, top=(cx - 2, top - 1), port=(cx + 2, int(cy - r) + 1), hit=(cx - 2, int(cy - 2)))
    R = recipes(hover=gap, sink=gap, eat_head=(0, 0), lunge=3)
    R[IDLE] = [with_(f, all=(0, (0, -1, -1, 0, 0)[i])) for i, f in enumerate(R[IDLE])]
    return Rig(PAL[kind], parts, R, rare=RARE[kind], glow='Li')
