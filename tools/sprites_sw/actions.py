"""Every animation the firmware plays, made from one posed Art.

The action ids are the firmware's (sdmon.h, PMD_*): the TPK2 file stores them
by id, so the order here is fixed.

  0 IDLE  1 WALK L  2 WALK R  3 SLEEP  4 EAT  5 HURT  6 ATTACK
  7 POSE  8 HOP  9 NOD  10 BREATH  11 SIT

A recipe is a list of frames; each frame says how far each ROLE moves (dx, dy),
whether the eyes are closed, whether the legs fold (sit/sleep) and a whole-
sprite offset. WALK L is WALK R mirrored. A species module may replace any
recipe by defining ACTIONS = {id: [frame, ...]} with the same keys.
"""
from art import CANVAS

IDLE, WALKL, WALKR, SLEEP, EAT, HURT, ATTACK, POSE, HOP, NOD, BREATH, SIT = range(12)
ACTION_NAMES = ['Idle', 'WalkL', 'WalkR', 'Sleep', 'Eat', 'Hurt', 'Attack', 'Pose', 'Hop', 'Nod',
                'Breath', 'Sit']


def F(ms, all=(0, 0), body=(0, 0), head=(0, 0), leg_a=(0, 0), leg_b=(0, 0), arm=(0, 0),
      tail=(0, 0), shut=False, fold=False):
    return dict(ms=ms, all=all, body=body, head=head, leg_a=leg_a, leg_b=leg_b, arm=arm,
                tail=tail, shut=shut, fold=fold)


RECIPES = {
    IDLE: [F(260), F(260, body=(0, 1), head=(0, 1), tail=(1, 0)), F(260, body=(0, 1), head=(0, 1)),
           F(160, shut=True), F(260, tail=(1, 0))],
    WALKR: [F(140, leg_a=(1, -1), body=(0, -1), head=(0, -1)), F(140),
            F(140, leg_b=(1, -1), body=(0, -1), head=(0, -1)), F(140)],
    SLEEP: [F(700, all=(0, 2), shut=True, fold=True),
            F(700, all=(0, 2), body=(0, 1), head=(0, 1), shut=True, fold=True)],
    EAT: [F(150, head=(1, 2)), F(150, head=(1, 3), shut=True), F(150, head=(1, 2)), F(150)],
    HURT: [F(120, all=(-3, 0), shut=True), F(120, all=(-2, 0), shut=True), F(160)],
    ATTACK: [F(110, all=(-1, 0)), F(90, all=(4, 0), arm=(3, -2), head=(1, 0)),
             F(110, all=(3, 0), arm=(2, -1)), F(140)],
    POSE: [F(300, all=(0, -1), head=(0, -1), arm=(1, -2)), F(300, head=(0, -1), arm=(1, -2))],
    HOP: [F(90, all=(0, 1)), F(90, all=(0, -4)), F(110, all=(0, -6)), F(90, all=(0, -4)), F(90)],
    NOD: [F(140), F(140, head=(0, 1)), F(140, head=(0, 2)), F(140, head=(0, 1))],
    BREATH: [F(300), F(300, body=(0, -1), head=(0, -1)), F(500, body=(0, -1), head=(0, -2)),
             F(300, body=(0, -1), head=(0, -1))],
    SIT: [F(400, all=(0, 2), fold=True), F(400, all=(0, 2), fold=True, tail=(1, 0))],
}

ROLE_OF = {'body': 'body', 'head': 'head', 'eyes': 'head', 'eyes_closed': 'head',
           'leg_a': 'leg_a', 'leg_b': 'leg_b', 'arm': 'arm', 'tail': 'tail', 'extra': 'body'}


def compose(art, fr, mirror=False):
    """One frame: a CANVAS x CANVAS grid of palette keys ('.' transparent)."""
    g = [['.'] * CANVAS for _ in range(CANVAS)]
    ax, ay = fr['all']
    parts = sorted(art.parts.items(), key=lambda kv: kv[1].z)
    for name, p in parts:
        base = name.split('#')[0]          # 'extra#2' -> 'extra'
        if base == 'eyes' and fr['shut'] and 'eyes_closed' in art.parts:
            continue
        if base == 'eyes_closed' and not fr['shut']:
            continue
        role = ROLE_OF.get(base, 'body')
        dx, dy = fr.get(role, (0, 0))
        fold = fr['fold'] and base in ('leg_a', 'leg_b')
        for x, y, c in p.pixels():
            yy = y + dy + ay
            if fold:
                # folded legs: squash into the bottom half so it sits or lies
                if y < p.y + p.h // 2:
                    continue
            xx = x + dx + ax
            if 0 <= xx < CANVAS and 0 <= yy < CANVAS:
                g[yy][xx] = c
    if art.outline:
        out = [row[:] for row in g]
        for y in range(CANVAS):
            for x in range(CANVAS):
                if g[y][x] != '.':
                    continue
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < CANVAS and 0 <= ny < CANVAS and g[ny][nx] not in ('.', 'k'):
                        out[y][x] = 'k'
                        break
        g = out
    if mirror:
        g = [row[::-1] for row in g]
    return g


def frames_for(art, action, recipes=None):
    if hasattr(art, 'frames_for'):        # a rig with its own animation engine (droids/_kit.py)
        return art.frames_for(action, recipes)
    rec = dict(RECIPES)
    if recipes:
        rec.update(recipes)
    if action == WALKL:
        return [(compose(art, fr, mirror=True), fr['ms']) for fr in rec[WALKR]]
    return [(compose(art, fr), fr['ms']) for fr in rec[action]]
