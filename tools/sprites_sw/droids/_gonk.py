"""GONK DROID (Endor): a walking power box, the only droid with no upgrades.

A rounded box on two stubby legs, power couplings on top, a vent grille and a
status light in front. It waddles, side to side, and when it powers down it
settles onto its legs. Its attack is an ion arc between the couplings.
"""
from _kit import (Rig, new, P, cyl, line, stamp, eye_set, fx_all, recipes, with_, D,
                  ATTACK, WALKR, SLEEP, SIT, IDLE, POSE)
from art import GROUND

PAL = {'w': '#e4dccc', 'b': '#c4b8a0', 'B': '#8c8070', 'd': '#605648', 'g': '#33302c', 'G': '#4c4740',
       'a': '#8878f0', 'A': '#5848b0', 'c': '#7cf0a0', 'e': '#ffd060', 'E': '#fff8d0', 'i': '#c8b8ff'}
RARE = {'w': '#d8e8f0', 'b': '#a8c4d4', 'B': '#6c8a9c', 'd': '#465c6a', 'a': '#ff9030', 'A': '#c06010',
        'i': '#ffd090', 'c': '#ff6070'}


def make(kind='gonk'):
    cx = 28
    leg = 7
    bw, bh = 12, 22
    y1 = GROUND - leg
    y0 = y1 - bh
    parts = {}

    b = new()
    cyl(b, cx - bw, y0 + 1, cx + bw, y1, 'wbbbbbbBB')
    cyl(b, cx - bw + 1, y0, cx + bw - 1, y0 + 1, 'wbbbbB')
    cyl(b, cx - bw + 1, y1, cx + bw - 1, y1 + 1, 'BBd')
    b.rect(cx - bw, y0 + 4, cx + bw, y0 + 6, 'a')                          # the stripe band
    b.rect(cx - bw, y0 + 5, cx + bw, y0 + 6, 'A')
    # front face (right of centre): a vent grille, a gauge and the status light
    for k in range(4):
        b.rect(cx + 2, y0 + 9 + k * 2, cx + bw - 2, y0 + 10 + k * 2, 'd')
    b.rect(cx - bw + 3, y0 + 9, cx - 1, y0 + 16, 'B')
    b.rect(cx - bw + 4, y0 + 10, cx - 2, y0 + 15, 'g')
    b.rect(cx - bw + 5, y0 + 13, cx - 5, y0 + 14, 'a')                     # the charge gauge
    b.rect(cx - bw + 2, y1 - 3, cx + bw - 2, y1 - 2, 'B')
    for x in (cx - bw + 2, cx + bw - 3):                                   # corner bolts
        b.set(x, y0 + 2, 'B'); b.set(x, y1 - 1, 'd')
    parts['body'] = P(b, 3)
    led = new(); led.rect(cx + bw - 4, y0 + 1, cx + bw - 2, y0 + 3, 'c')
    parts['body.led'] = P(led, 4)
    led = new(); led.rect(cx + bw - 4, y0 + 1, cx + bw - 2, y0 + 3, 'g')
    parts['body.led|off'] = P(led, 4)

    # the "head": the coupling posts on top, which bob
    h = new()
    for x, k in ((cx - 6, 'G'), (cx + 3, 'G')):
        h.rect(x, y0 - 4, x + 3, y0, k)
        h.rect(x - 1, y0 - 5, x + 4, y0 - 4, 'B')
        h.set(x + 1, y0 - 5, 'a')
    parts['head'] = P(h, 2)
    # the "eye": its front sensor, a little lit window
    e = new(); stamp(e, cx + 5, y0 + 7, ['eeE'])
    eye_set(parts, P(e, 5))
    for k in [k for k in parts if k.startswith('head.eye')]:      # it is in the box, not on the posts
        parts['body.' + k[5:]] = parts.pop(k)

    def leg_part(x, z, k1, k2):
        g = new()
        g.rect(x, y1, x + 5, GROUND - 2, k1)
        g.rect(x - 1, GROUND - 2, x + 7, GROUND, k2)
        g.rect(x + 1, y1 + 1, x + 4, y1 + 2, 'g')
        return P(g, z)
    parts['leg_a'] = leg_part(cx + 2, 4, 'B', 'G')
    parts['leg_b'] = leg_part(cx - 8, 1, 'd', 'g')

    a1 = new(); stamp(a1, cx - 4, y0 - 10, ['..i..i..', '.i.ii.i.', 'i......i'])
    a2 = new(); stamp(a2, cx - 6, y0 - 12, ['.i..i...i.', 'i.ii.iii.i', '.i......i.', '..i....i..'])
    parts['fx.atk1'] = P(a1, 10)
    parts['fx.atk2'] = P(a2, 10)

    fx_all(parts, top=(cx - 1, y0 - 6), port=(cx + 2, y0 - 4), hit=(cx - 3, y0 + 8))
    R = recipes(eat_head=(0, 0), lunge=3, walk_arm=False)
    # the waddle: the whole box rocks onto the lifted foot's side
    R[WALKR] = [D(150, all=(1, -1), leg_a=(0, -1), head=(0, -1)), D(150, all=(1, 0)),
                D(150, all=(0, -1), leg_b=(0, -1), head=(0, -1)), D(150)]
    R[SLEEP] = [with_(f, all=(0, 3), leg_a=(0, -3), leg_b=(0, -3)) for f in R[SLEEP]]
    R[SIT] = [D(420, all=(0, 3), leg_a=(0, -3), leg_b=(0, -3)),
              D(420, all=(0, 3), leg_a=(0, -3), leg_b=(0, -3), use={'body.led': 'off'})]
    R[ATTACK] = [D(120, head=(0, 1)), D(100, head=(0, -1), show=['fx.atk1']),
                 D(110, head=(0, -1), all=(1, 0), show=['fx.atk2']), D(150, show=['fx.atk1'])]
    return Rig(PAL, parts, R, rare=RARE, glow='i')
