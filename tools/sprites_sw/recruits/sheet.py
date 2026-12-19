#!/usr/bin/env python3
"""Contact sheets for the recruit art (no Pillow needed).

  python3 tools/sprites_sw/recruits/sheet.py roster out.png        # every recruit, normal + rare paint, by line
  python3 tools/sprites_sw/recruits/sheet.py actions out.png 79 96 # every frame of every action for these dex numbers
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import build                       # noqa: E402
import actions                     # noqa: E402
from art import CANVAS, hex_rgb    # noqa: E402
from png import Canvas, text       # noqa: E402
from sw_data import DEX            # noqa: E402

BG = (242, 239, 225)
NIGHT = (20, 24, 40)


def draw(img, grid, pal, ox, oy, z):
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c != '.':
                img.block(ox + x * z, oy + y * z, z, hex_rgb(pal[c]))


def recruit_lines():
    """[(line index, [dex numbers in dex order])] for every recruit line"""
    out = {}
    for i, d in enumerate(DEX):
        if d['cls'] == 'recruit':
            out.setdefault(d['line'], []).append(i + 1)
    return sorted(out.items())


def roster(path, z=3):
    lines = recruit_lines()
    cell = CANVAS * z
    cols = max(len(v) for _, v in lines)
    lab = 14
    W = cols * (cell * 2 + 8) + 8
    H = len(lines) * (cell + lab + 6) + 8
    img = Canvas(W, H, BG)
    for r, (_, nums) in enumerate(lines):
        for c, n in enumerate(nums):
            a, ov, _ = build.load_art(n)
            g = actions.frames_for(a, actions.IDLE, ov)[0][0]
            ox = 8 + c * (cell * 2 + 8)
            oy = 8 + r * (cell + lab + 6)
            draw(img, g, a.palette, ox, oy, z)
            img.rect(ox + cell, oy, cell, cell, NIGHT)
            draw(img, g, build.rare_palette(a), ox + cell, oy, z)
            text(img, ox, oy + cell + 3, '%d %s' % (n, DEX[n - 1]['name']), z=2)
    img.save(path)
    print('sheet ->', path)


def action_strips(path, nums, z=3):
    cell = CANVAS * z
    lab = 12
    rows = []
    for n in nums:
        a, ov, _ = build.load_art(n)
        acts = build.render_all(a, ov)
        rows.append((n, a, acts))
    maxf = max(len(f) for _, _, acts in rows for f in acts.values())
    W = 90 + maxf * (cell + 2)
    H = sum(len(acts) * (cell + 2) + lab + 6 for _, _, acts in rows) + 8
    img = Canvas(W, H, BG)
    y = 4
    for n, a, acts in rows:
        text(img, 4, y, '%d %s' % (n, DEX[n - 1]['name']), z=2)
        y += lab
        for aid in sorted(acts):
            text(img, 4, y + cell // 2, actions.ACTION_NAMES[aid], z=2)
            for i, (g, ms) in enumerate(acts[aid]):
                ox = 90 + i * (cell + 2)
                img.rect(ox, y, cell, cell, (226, 222, 205))
                draw(img, g, a.palette, ox, y, z)
            y += cell + 2
        y += 6
    img.save(path)
    print('sheet ->', path)


if __name__ == '__main__':
    what, out = sys.argv[1], sys.argv[2]
    if what == 'roster':
        roster(out)
    else:
        action_strips(out, [int(x) for x in sys.argv[3:]])
