#!/usr/bin/env python3
"""Completeness check for the recruit art, the boss portraits, the holo-transmission
and the player avatars. tools/emu/tests/run.sh runs it; it exits non-zero on any
failure and says what is missing.

  - every RECRUIT in sw_data.py has its own art module (never the placeholder),
  - all 12 actions render, every frame has a figure in it, the ones that are meant
    to move really move, the feet stand on the ground and nothing is cut off at
    the canvas edge,
  - the rare paint really is different from the normal one,
  - every boss named in docs/THEME.md has a portrait (panel name <= 12, <= 16 colours),
  - eight avatars, four per side,
  - the holo-transmission has every stage, and its frames flicker,
  - portraits.h, holo.h and avatars.h match their generators.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SW = os.path.dirname(HERE)
TOOLS = os.path.dirname(SW)
ROOT = os.path.dirname(TOOLS)
for p in (HERE, SW, TOOLS):
    sys.path.insert(0, p)

import build                     # noqa: E402
import actions                   # noqa: E402
from art import CANVAS, GROUND   # noqa: E402
from sw_data import DEX          # noqa: E402
import portraits                 # noqa: E402
import holo                      # noqa: E402

fails = []


def fail(msg):
    fails.append(msg)


def bbox(g):
    ys = [y for y, r in enumerate(g) if any(c != '.' for c in r)]
    xs = [x for x in range(CANVAS) if any(r[x] != '.' for r in g)]
    return (min(xs), min(ys), max(xs), max(ys)) if ys else None


# frames that must differ from one another: an action that is one still image is a bug
MOVING = [actions.IDLE, actions.WALKL, actions.WALKR, actions.EAT, actions.HURT, actions.ATTACK,
          actions.HOP, actions.NOD, actions.BREATH]

recruits = [(i + 1, d) for i, d in enumerate(DEX) if d['cls'] == 'recruit']
if len(recruits) < 30:
    fail('only %d recruits in sw_data.py; THEME.md has about 30' % len(recruits))
for n, d in recruits:
    who = '%d %s' % (n, d['name'])
    path = build.art_path(d['name'])
    if not path or os.path.dirname(path) != HERE:
        fail('%s: no recruits/%s.py (it would draw as the placeholder)' % (who, build.slug(d['name'])))
        continue
    a, ov, src = build.load_art(n)
    if src != 'species':
        fail('%s: drawn by the placeholder' % who)
    acts = build.render_all(a, ov)
    if sorted(acts) != list(range(len(actions.ACTION_NAMES))):
        fail('%s: actions %s, expected all %d' % (who, sorted(acts), len(actions.ACTION_NAMES)))
    for aid, frames in acts.items():
        an = actions.ACTION_NAMES[aid]
        for fi, (g, ms) in enumerate(frames):
            b = bbox(g)
            if not b:
                fail('%s %s frame %d: empty' % (who, an, fi))
                continue
            if b[0] == 0 or b[2] == CANVAS - 1 or b[1] == 0:
                fail('%s %s frame %d: touches the canvas edge %s (cut off?)' % (who, an, fi, b))
            if ms <= 0:
                fail('%s %s frame %d: no duration' % (who, an, fi))
        if aid in MOVING and len({tuple(map(tuple, g)) for g, _ in frames}) < 2:
            fail('%s %s: every frame is the same picture' % (who, an))
    idle = acts[actions.IDLE][0][0]
    b = bbox(idle)
    if b and b[3] != GROUND:          # the feet on row GROUND-1, their outline on GROUND
        fail('%s: feet at row %d, not on the ground (%d)' % (who, b[3] - 1, GROUND - 1))
    if b and b[3] - b[1] < 22:
        fail('%s: only %d px tall' % (who, b[3] - b[1]))
    used = {c for r in idle for c in r if c != '.'}
    rp = build.rare_palette(a)
    if all(rp[k].lower() == a.palette[k].lower() for k in used):
        fail('%s: the rare paint looks exactly like the normal one' % who)

# ---- bosses: THEME.md's table is the list
theme = open(os.path.join(ROOT, 'docs', 'THEME.md')).read()
sec = theme[theme.index('## Bosses'):]
sec = sec[:sec.index('\n## ', 5)]
named = set()
for line in sec.splitlines():
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) == 5 and cells[0] not in ('Sector', '---') and not cells[0].startswith('-'):
        named.update(cells[1:])
if len(named) < 28:
    fail('read only %d boss names from THEME.md' % len(named))
have = {full: name for name, full, _, _ in portraits.BOSSES}
for who in sorted(named):
    if who not in have:
        fail('boss %s has no portrait' % who)
for name, full, _, _ in portraits.BOSSES:
    if len(name) > 12 or not name.isascii():
        fail('portrait panel name %r is longer than 12 or not ASCII' % name)
    if full not in named:
        fail('portrait for %s, who is not a boss in THEME.md' % full)
for e in portraits.BOSSES:
    g, pal = portraits.render(e)
    keys = {c for r in g for c in r if c != '.'}
    if len(keys) > 16:
        fail('portrait %s: %d colours' % (e[0], len(keys)))
    if sum(c != '.' for r in g for c in r) < 400:
        fail('portrait %s: mostly empty' % e[0])
seen = {}
for e in portraits.BOSSES:
    key = tuple(map(tuple, portraits.render(e)[0]))
    if key in seen:
        fail('portraits %s and %s are the same picture' % (seen[key], e[0]))
    seen[key] = e[0]

# ---- avatars
import gen_avatars   # noqa: E402
if len(gen_avatars.AVATARS) != 8:
    fail('%d avatars, expected 8' % len(gen_avatars.AVATARS))
sides = [s for _, s, _, _ in gen_avatars.AVATARS]
if sides.count(1) != 4 or sides.count(-1) != 4:
    fail('avatars: %d Light and %d Dark, expected 4 and 4' % (sides.count(1), sides.count(-1)))

# ---- holo-transmission
for s in range(holo.STAGES):
    fr = [holo.frame(s, f) for f in range(holo.FRAMES)]
    if len({tuple(map(tuple, g)) for g in fr}) < 2:
        fail('holo stage %d: does not flicker' % s)
    lit = [sum(c in 'Hh' for r in g for c in r) for g in fr]
    if min(lit) < 20:
        fail('holo stage %d: the figure is missing' % s)
lit = [sum(c in 'Hh' for r in holo.frame(s, 0) for c in r) for s in range(holo.STAGES)]
if lit != sorted(lit):
    fail('holo: the signal should firm up stage by stage, got %s lit pixels' % lit)

# ---- generated headers are current
for name, path, emit in (('portraits.h', portraits.OUT, portraits.emit), ('holo.h', holo.OUT, holo.emit),
                         ('avatars.h', os.path.join(ROOT, 'avatars.h'), gen_avatars.emit)):
    if not os.path.exists(path) or open(path).read() != emit():
        fail('%s is stale: re-run its generator' % name)

if fails:
    print('recruit art check: %d problem(s)' % len(fails))
    for f in fails:
        print('  ' + f)
    sys.exit(1)
print('recruit art: %d recruits x %d actions, %d portraits, %d avatars, holo %dx%d -- all present'
      % (len(recruits), len(actions.ACTION_NAMES), len(portraits.BOSSES), len(gen_avatars.AVATARS),
         holo.STAGES, holo.FRAMES))
