#!/usr/bin/env python3
"""Every droid is real art doing everything the firmware asks, and the parts
crate has every unpacking stage. Run by tools/emu/tests/run.sh.

  python3 tools/sprites_sw/droids/test_droids.py

What it pins, per droid in sw_data.DEX:
  * its art comes from droids/, not the placeholder, and draws differently from it
  * all 12 actions, none with an empty frame, each actually animated
  * it stands on the ground and nothing is clipped by the canvas at rest
  * powered down (sleep) looks different from awake, and refuelling shows the can
  * walk left is walk right mirrored
  * the rare paint really is a different paint
  * within a line, a later Mk is never smaller than an earlier one
and for the crate: 4 stages, each animated, and the hatch ends open (lid gone).
Every pixel in every frame must have a palette colour, or write_tpk2 fails.
"""
import os
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build                       # noqa: E402
import actions                     # noqa: E402
import placeholder                 # noqa: E402
from art import CANVAS, GROUND     # noqa: E402
import crate                       # noqa: E402

bad = 0


def ck(ok, what):
    global bad
    print('%s  %s' % ('PASS' if ok else 'FAIL', what))
    if not ok:
        bad += 1


def opaque(g):
    return [(x, y) for y, row in enumerate(g) for x, c in enumerate(row) if c != '.']


def bbox(g):
    px = opaque(g)
    xs, ys = [p[0] for p in px], [p[1] for p in px]
    return min(xs), min(ys), max(xs), max(ys)


droids = [i + 1 for i, d in enumerate(build.DEX) if d['cls'] == 'droid']
ck(len(droids) == 25, 'the roster has the 25 droids THEME.md lists (%d)' % len(droids))

problems = {k: [] for k in ('src', 'same', 'acts', 'empty', 'still', 'ground', 'clip', 'sleep', 'eat',
                            'mirror', 'rare', 'tpk2')}
heights = {}
tmp = tempfile.mkdtemp()
for n in droids:
    d = build.DEX[n - 1]
    name = d['name']
    a, ov, src = build.load_art(n)
    if src != 'droids':
        problems['src'].append(name)
        continue
    acts = build.render_all(a, ov)
    ph = placeholder.make(d, build.line_len(d))
    if actions.frames_for(ph, 0)[0][0] == acts[0][0][0]:
        problems['same'].append(name)
    if sorted(acts) != list(range(len(actions.ACTION_NAMES))):
        problems['acts'].append(name)
    for aid, frames in acts.items():
        if not frames or any(not opaque(g) for g, _ in frames):
            problems['empty'].append('%s/%s' % (name, actions.ACTION_NAMES[aid]))
        if len({tuple(map(tuple, g)) for g, _ in frames}) < 2:
            problems['still'].append('%s/%s' % (name, actions.ACTION_NAMES[aid]))
        if aid != actions.ATTACK:            # the attack may fling a bolt off the edge
            for g, _ in frames:
                x0, y0, x1, y1 = bbox(g)
                if x0 == 0 or y0 == 0 or x1 == CANVAS - 1:
                    problems['clip'].append('%s/%s' % (name, actions.ACTION_NAMES[aid]))
                    break
    idle = acts[actions.IDLE][0][0]
    x0, y0, x1, y1 = bbox(idle)
    if y1 not in (GROUND - 1, GROUND):
        problems['ground'].append('%s (feet on row %d)' % (name, y1))
    heights[n] = y1 - y0 + 1
    if any(g == idle for g, _ in acts[actions.SLEEP]):
        problems['sleep'].append(name)
    if not any(any(c in 'Oo' for row in g for c in row) for g, _ in acts[actions.EAT]):
        problems['eat'].append(name)
    wl = [g for g, _ in acts[actions.WALKL]]
    wr = [[row[::-1] for row in g] for g, _ in acts[actions.WALKR]]
    if wl != wr:
        problems['mirror'].append(name)
    rp = build.rare_palette(a)
    changed = sum(1 for k in a.palette if rp[k] != a.palette[k])
    if changed < 4:
        problems['rare'].append(name)
    try:
        path = os.path.join(tmp, 'p%03d.bin' % n)
        build.write_tpk2(path, acts, a.palette)
        build.write_tpk2(os.path.join(tmp, 'ps%03d.bin' % n), acts, rp)
        buf = open(path, 'rb').read()
        if buf[:4] != b'TPK2' or buf[4] != 12:
            problems['tpk2'].append(name)
    except Exception as e:                                  # a key with no colour, say
        problems['tpk2'].append('%s: %s' % (name, e))

ck(not problems['src'], 'every droid is drawn from droids/, none is a placeholder %s' % problems['src'])
ck(not problems['same'], 'and none draws the same as its placeholder %s' % problems['same'])
ck(not problems['acts'], 'every droid has all 12 actions %s' % problems['acts'])
ck(not problems['empty'], 'no action has an empty frame %s' % problems['empty'][:5])
ck(not problems['still'], 'every action is animated (its frames differ) %s' % problems['still'][:5])
ck(not problems['ground'], 'every droid stands on the ground %s' % problems['ground'])
ck(not problems['clip'], 'nothing is clipped by the canvas edge outside the attack %s' % problems['clip'][:5])
ck(not problems['sleep'], 'powered down never looks the same as awake %s' % problems['sleep'])
ck(not problems['eat'], 'refuelling shows the oil can %s' % problems['eat'])
ck(not problems['mirror'], 'walk left is walk right mirrored %s' % problems['mirror'])
ck(not problems['rare'], 'the rare paint really is a different paint %s' % problems['rare'])
ck(not problems['tpk2'], 'both paints write as TPK2 with 12 actions %s' % problems['tpk2'])

# ~48 px art: the biggest droid is big, the smallest still readable
ck(max(heights.values()) >= 42, 'the biggest droid is about 48 px tall (%d)' % max(heights.values()))
ck(min(heights.values()) >= 24, 'and the smallest is still at least 24 px (%d)' % min(heights.values()))
shrink = []
for n in heights:
    d = build.DEX[n - 1]
    for m in heights:
        e = build.DEX[m - 1]
        if e['line'] == d['line'] and e['stage'] > d['stage'] and heights[m] < heights[n] - 1:
            shrink.append('%s < %s' % (e['name'], d['name']))
ck(not shrink, 'an upgrade is never smaller than what it came from %s' % shrink)

# the crate
a = crate.art()
stages = [crate.frames(a, s) for s in range(len(crate.STAGES))]
ck(len(stages) == 4, 'the parts crate has 4 unpacking stages')
ck(all(len({tuple(map(tuple, g)) for g, _ in f}) >= 2 for f in stages), 'each stage is animated')
sealed, opened = stages[0][0][0], stages[3][-1][0]
lid_px = sum(1 for row in sealed for c in row if c in 'tT')
ck(lid_px > 0 and not any(c in 'tT' for row in opened for c in row), 'the hatch ends with the lid off')
ck(any(g != sealed for g, _ in stages[1]) and any(g != sealed for g, _ in stages[2]),
   'a cracked crate looks different from a sealed one')
path = os.path.join(tmp, 'crate.bin')
crate.write(path)
buf = open(path, 'rb').read()
nacts = buf[4]
(pc,) = struct.unpack_from('<H', buf, 5)
p, ids = 7 + pc * 2, []
for _ in range(nacts):
    aid, w, h, nf = buf[p:p + 4]
    ids.append(aid)
    p += 4 + nf * 2 + w * h * nf
ck(buf[:4] == b'TPK2' and ids == [0, 1, 2, 3] and p == len(buf), 'crate.bin is a well-formed TPK2 with stages 0-3')

print()
print('droid art: %d problem(s)' % bad)
sys.exit(1 if bad else 0)
