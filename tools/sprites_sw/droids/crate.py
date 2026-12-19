"""The PARTS CRATE: how a droid arrives (the droid class's egg).

Written to tools/sdcard/mons/crate.bin by build.py, in the same TPK2 format
as the companions (so PmdMon/sdmon.cpp loads it unchanged), and packed into
every sector pack (it has no dex number, so pack_bundle.py treats it as shared).
The ACTION ids are the unpacking STAGES, matching Pet::eggCracks():

  0 SEALED     cracks == 0: the crate sits there, its status light blinking green
  1 STRAP      cracks == 1: one strap has snapped, the light is amber, it shudders
  2 AJAR       cracks == 2: the lid has popped up, steam and sparks, light red
  3 OPEN       the hatch itself, played once: the lid flies off, packing bits burst
               out and the crate stands open (then the droid takes its place)

Hooking it up is the firmware's job (the per-class care / integration
threads): on the egg screen, when the egg's species is a droid, load
`/mons/crate.bin` with PmdMon and play action eggCracks() in place of SPR_EGG,
and action 3 on the hatch. The art is 56 x 56 with the ground on row 52, like
every companion, so it can be drawn with the same zoom and anchor as the pet.
"""
import os
import sys

from _kit import Rig, new, P, cyl, line, stamp, D
from art import GROUND

STAGES = ['SEALED', 'STRAP', 'AJAR', 'OPEN']

PAL = {'w': '#c4ccd8', 'b': '#8c98aa', 'B': '#5e6a7c', 'd': '#3e4656', 'g': '#262b34',
       't': '#a8b2c0', 'T': '#768296',
       'a': '#f0a030', 'A': '#b06c14', 'm': '#4a5060', 'M': '#33383f',
       'l': '#5ef07a', 'L': '#ffc040', 'r': '#ff4838', 'f': '#f0e6c8', 'F': '#c8b890', 'p': '#e8eef4'}


def art():
    x0, x1 = 10, 40           # the front face
    y1 = GROUND               # the bottom
    y0 = y1 - 20              # the top edge of the front face
    dx, dy = 6, 5             # the depth (top and side faces recede up-right)
    parts = {}
    b = new()
    # side face (right), front face, then details
    b.poly([(x1, y0), (x1 + dx, y0 - dy), (x1 + dx, y1 - dy), (x1, y1)], 'B')
    cyl(b, x0, y0, x1, y1, 'wbbbbbbbbbbbB')
    b.rect(x0, y1 - 2, x1, y1, 'd')                                         # the skid
    b.poly([(x1, y1 - 2), (x1 + dx, y1 - dy - 2), (x1 + dx, y1 - dy), (x1, y1)], 'g')
    # corner reinforcements
    for cx in (x0, x1 - 3):
        b.rect(cx, y0, cx + 3, y1 - 2, 'm')
        b.set(cx + 1, y0 + 2, 'b'); b.set(cx + 1, y1 - 5, 'b')
    # the stencil: chevrons and a part number block
    stamp(b, x0 + 6, y0 + 4, ['a..a..a.', '.a..a..a', 'a..a..a.'])
    b.rect(x0 + 6, y0 + 9, x0 + 17, y0 + 13, 'g')
    stamp(b, x0 + 7, y0 + 10, ['w.ww.w.w', 'w.w..ww.'])
    b.rect(x0 + 20, y0 + 9, x0 + 25, y0 + 12, 'd')                            # the latch plate
    b.rect(x0 + 21, y0 + 10, x0 + 24, y0 + 11, 'A')
    # side vents
    for k in range(3):
        line(b, x1 + 1, y0 + 3 + k * 4, x1 + dx - 1, y0 + 3 + k * 4 - dy + 1, 'd', 1)
    parts['body'] = P(b, 2)
    # the light (status), three states
    for k, c in (('g', 'l'), ('a', 'L'), ('r', 'r')):
        g = new(); g.rect(x0 + 27, y0 + 9, x0 + 29, y0 + 11, c)
        parts['led|' + k] = P(g, 5)
    g = new(); g.rect(x0 + 27, y0 + 9, x0 + 29, y0 + 11, 'g')
    parts['led'] = P(g, 5)
    # the lid: top face + front lip
    lid = new()
    lid.poly([(x0, y0), (x0 + dx, y0 - dy), (x1 + dx, y0 - dy), (x1, y0)], 't')
    lid.poly([(x0 + 2, y0 - 1), (x0 + dx, y0 - dy + 1), (x1 + dx - 4, y0 - dy + 1), (x1 - 2, y0 - 1)], 'T')
    lid.rect(x0 + 12, y0 - 3, x0 + 22, y0 - 2, 'w')                           # a handle
    lid.rect(x0 - 1, y0, x1 + 1, y0 + 2, 'b')
    lid.rect(x0 - 1, y0 + 1, x1 + 1, y0 + 2, 'B')
    parts['lid'] = P(lid, 4)
    # straps: vertical bands round the front (and over the lid)
    for n, sx in enumerate((x0 + 4, x1 - 7)):
        s = new()
        s.rect(sx, y0 - 1, sx + 2, y1 - 2, 'M')
        s.rect(sx + dx - 1, y0 - dy, sx + dx + 1, y0 - dy + 1, 'M')
        line(s, sx, y0 - 1, sx + dx - 1, y0 - dy, 'M', 2)
        s.set(sx, y0 + 6, 'w'); s.set(sx + 1, y0 + 6, 'w')                  # the buckle
        parts['strap%d' % n] = P(s, 6)
    # the snapped strap: hanging loose from the bottom, its end curled out
    s = new()
    sx = x1 - 7
    s.rect(sx, y0 + 6, sx + 2, y1 - 2, 'M')
    line(s, sx + 1, y0 + 6, sx + 5, y0 + 2, 'M', 2)
    parts['strap1|snapped'] = P(s, 6)
    # inside the crate, seen when the lid is off: packing foam
    g = new()
    g.poly([(x0 + 2, y0 + 1), (x0 + dx + 1, y0 - dy + 2), (x1 + dx - 2, y0 - dy + 2), (x1 - 1, y0 + 1)], 'F')
    stamp(g, x0 + 8, y0 - 3, ['f.ff.f..ff.f.f', '.f..ff.f..f.f.'])
    parts['inside'] = P(g, 3)
    # effects
    for n, pts in enumerate(([(x0 + 4, y0 - 4), (x1 + 2, y0 - 6)], [(x0 + 2, y0 - 7), (x1 + 4, y0 - 9), (x0 + 16, y0 - 8)])):
        g = new()
        for px, py in pts:
            stamp(g, px, py, ['.pp.', 'pppp', '.pp.'])
        parts['fx.steam%d' % n] = P(g, 8)
    g = new(); stamp(g, x0 + 22, y0 - 4, ['..Y..', '.YWY.', '..Y..']); parts['fx.spark'] = P(g, 9)
    for n, spread in enumerate((5, 10, 15)):
        g = new()
        cx, cy = (x0 + x1) // 2 + 3, y0 - 4 - spread // 2
        for i, (ux, uy) in enumerate(((-1, -1), (1, -1), (0, -1.4), (-1.4, -0.3), (1.4, -0.4), (0.6, -1.2), (-0.6, -1.3))):
            px, py = int(cx + ux * spread), int(cy + uy * spread * 0.8)
            g.set(px, py, 'f' if i % 2 else 'p'); g.set(px + 1, py, 'F' if i % 2 else 'f')
        parts['fx.bits%d' % n] = P(g, 9)
    a = Rig(PAL, parts, {}, rare={}, name='PARTS CRATE', glow='lLrpYW')
    return a


def stage_frames():
    R = {
        0: [D(600, use={'led': 'g'}), D(600), D(500, use={'led': 'g'}), D(140, all=(1, 0)), D(140, all=(-1, 0)),
            D(500, use={'led': 'g'})],
        1: [D(300, use={'led': 'a', 'strap1': 'snapped'}), D(300, use={'strap1': 'snapped'}),
            D(110, all=(1, 0), use={'led': 'a', 'strap1': 'snapped'}, lid=(0, -1)),
            D(110, all=(-1, 0), use={'strap1': 'snapped'}),
            D(110, all=(1, 0), use={'led': 'a', 'strap1': 'snapped'}, lid=(0, -1)),
            D(400, use={'strap1': 'snapped'})],
        2: [D(220, use={'led': 'r', 'strap1': 'snapped'}, lid=(0, -3), hide=['strap0'], show=['fx.steam0']),
            D(220, use={'strap1': 'snapped'}, lid=(1, -4), hide=['strap0'], show=['fx.steam1', 'fx.spark']),
            D(220, use={'led': 'r', 'strap1': 'snapped'}, lid=(0, -3), hide=['strap0'], show=['fx.steam1']),
            D(220, all=(1, 0), use={'strap1': 'snapped'}, lid=(0, -2), hide=['strap0'])],
        3: [D(120, use={'led': 'r', 'strap1': 'snapped'}, lid=(0, -6), hide=['strap0'], show=['fx.spark', 'fx.bits0']),
            D(120, use={'led': 'g', 'strap1': 'snapped'}, lid=(4, -14), hide=['strap0'], show=['fx.bits1']),
            D(140, use={'led': 'g', 'strap1': 'snapped'}, lid=(10, -24), hide=['strap0'], show=['fx.bits2', 'fx.steam1']),
            D(160, use={'led': 'g', 'strap1': 'snapped'}, hide=['strap0', 'lid'], show=['fx.steam0']),
            D(600, use={'led': 'g', 'strap1': 'snapped'}, hide=['strap0', 'lid'])],
    }
    return R


def frames(a, stage):
    return [(a.compose(fr), fr['ms']) for fr in stage_frames()[stage]]


def write(path):
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import build
    a = art()
    acts = {s: frames(a, s) for s in range(len(STAGES))}
    build.write_tpk2(path, acts, a.palette)
