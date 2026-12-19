#!/usr/bin/env python3
"""Big idle frames of a few recruits, for close inspection:
  python3 tools/sprites_sw/recruits/zoom.py out.png 11 30 69 ..."""
import sys
import sheet
from png import Canvas, text
from art import CANVAS
import build, actions
from sw_data import DEX
out, nums = sys.argv[1], [int(x) for x in sys.argv[2:]]
z = 6
img = Canvas(len(nums) * (CANVAS * z + 4), CANVAS * z + 16)
for i, n in enumerate(nums):
    a, ov, _ = build.load_art(n)
    g = actions.frames_for(a, actions.IDLE, ov)[0][0]
    sheet.draw(img, g, a.palette, i * (CANVAS * z + 4), 0, z)
    text(img, i * (CANVAS * z + 4) + 4, CANVAS * z + 4, DEX[n - 1]['name'], z=2)
img.save(out)
