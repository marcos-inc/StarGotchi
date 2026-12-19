#!/usr/bin/env python3
"""Draws the 16x16 icons the mechanics thread added (care by class, recruit items, the
Patrol scanner, kyber, spare parts) and writes mechicons.h.

Original pixel art, drawn in code: each icon is a few shapes filled with palette letters
(spriteColor() in species.h), then outlined in ink ('k') wherever a filled pixel meets
an empty one. Run: python3 tools/gen_mech_icons.py
"""
import math
import os

N = 16
PALETTE = set("kwyYoOrRftTgGdpPbBNMcClLsS")


class Icon:
    def __init__(self):
        self.px = [["."] * N for _ in range(N)]

    def put(self, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            self.px[y][x] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def disc(self, cx, cy, r, c):
        for y in range(N):
            for x in range(N):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * 0.6:
                    self.put(x, y, c)

    def ring(self, cx, cy, r, c, w=1.0):
        for y in range(N):
            for x in range(N):
                d = math.hypot(x - cx, y - cy)
                if r - w < d <= r + 0.3:
                    self.put(x, y, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            for dx in range(w):
                for dy in range(w):
                    self.put(int(round(x)) + dx, int(round(y)) + dy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(N - 1, max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % len(pts)]
                if ya == yb:
                    continue
                if min(ya, yb) <= y + 0.5 < max(ya, yb):
                    xs.append(xa + (y + 0.5 - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(math.ceil(xs[k] - 0.5)), int(math.floor(xs[k + 1] - 0.5)) + 1):
                    self.put(x, y, c)

    def outline(self):
        out = [row[:] for row in self.px]
        for y in range(N):
            for x in range(N):
                if self.px[y][x] != ".":
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < N and 0 <= yy < N and self.px[yy][xx] not in ".k":
                        out[y][x] = "k"
                        break
        self.px = out
        return self

    def rows(self):
        return ["".join(r) for r in self.px]


def charge():
    i = Icon()
    i.rect(6, 1, 9, 2, "S")
    i.rect(4, 3, 11, 14, "s")
    i.rect(11, 3, 11, 14, "S")
    i.poly([(9, 4), (5, 9), (8, 9), (6, 13), (10, 7), (7, 7), (9, 4)], "f")
    return i.outline()


def oilcan():
    i = Icon()
    i.rect(2, 7, 9, 13, "s")
    i.rect(9, 7, 9, 13, "S")
    i.rect(3, 5, 8, 6, "S")
    i.line(9, 8, 13, 3, "S", 2)
    i.rect(3, 9, 4, 11, "w")
    i.disc(14, 9, 1, "Y")
    return i.outline()


def wrench():
    i = Icon()
    i.line(3, 12, 9, 6, "s", 2)
    i.disc(11, 4, 3, "s")
    i.rect(11, 1, 12, 4, ".")
    i.put(10, 2, ".")
    i.disc(3, 12, 1, "S")
    return i.outline()


def ration():
    i = Icon()
    i.rect(2, 4, 13, 13, "c")
    i.rect(2, 12, 13, 13, "C")
    i.rect(2, 4, 13, 5, "C")
    i.rect(5, 7, 10, 10, "y")
    i.rect(6, 8, 9, 9, "Y")
    return i.outline()


def shower():
    i = Icon()
    i.rect(7, 0, 8, 2, "S")
    i.poly([(3, 6), (6, 2), (10, 2), (13, 6)], "s")
    i.outline()
    for x in (4, 7, 10, 13):                 # water: drawn after the outline, so no ink round it
        for y in (8, 9, 12, 13):
            i.put(x - (y // 4) % 2, y, "b" if y % 4 else "B")
    return i


def meditate():
    i = Icon()
    i.disc(8, 4, 2, "y")
    i.poly([(5, 7), (11, 7), (12, 12), (4, 12)], "B")
    i.rect(2, 12, 13, 13, "N")
    i.outline()
    for x, y in ((1, 3), (14, 3), (2, 1), (13, 1), (0, 7), (15, 7)):   # the calm glow
        i.put(x, y, "l")
    return i


def jerky():
    i = Icon()
    i.line(3, 12, 12, 3, "C", 3)
    i.line(4, 12, 12, 4, "c", 1)
    return i.outline()


def steak():
    i = Icon()
    i.disc(7, 9, 5, "r")
    i.disc(9, 11, 2, "R")
    i.line(11, 5, 14, 2, "w", 2)
    i.disc(6, 8, 1, "p")
    return i.outline()


def pearl():
    i = Icon()
    i.disc(8, 8, 6, "l")
    i.disc(7, 7, 4, "w")
    i.disc(10, 10, 2, "L")
    i.put(5, 5, "w")
    return i.outline()


def bolt(body, ring, core):
    i = Icon()
    i.disc(8, 8, 6, body)
    i.ring(8, 8, 4, ring, 1.2)
    i.disc(8, 8, 1, core)
    i.rect(7, 0, 9, 2, "S")
    return i.outline()


def chit():
    i = Icon()
    i.rect(2, 4, 13, 11, "f")
    i.rect(2, 10, 13, 11, "Y")
    i.rect(4, 6, 6, 8, "Y")
    i.rect(9, 6, 11, 6, "Y")
    return i.outline()


def invite():
    i = Icon()
    i.rect(2, 3, 13, 12, "b")
    i.rect(2, 11, 13, 12, "B")
    for y in (5, 7, 9):
        i.rect(4, y, 11 if y != 9 else 8, y, "w")
    return i.outline()


def holocron():
    i = Icon()
    i.poly([(8, 1), (14, 4), (8, 7), (2, 4)], "b")
    i.poly([(2, 4), (8, 7), (8, 15), (2, 12)], "B")
    i.poly([(8, 7), (14, 4), (14, 12), (8, 15)], "N")
    i.disc(8, 4, 1, "w")
    return i.outline()


def scanner():
    i = Icon()
    i.disc(8, 8, 7, "d")
    i.ring(8, 8, 7, "g", 1)
    i.ring(8, 8, 4, "G", 1)
    i.line(8, 8, 13, 4, "g", 1)
    i.put(11, 10, "w")
    i.put(5, 6, "f")
    return i.outline()


def kyber():
    i = Icon()
    i.poly([(8, 1), (12, 6), (8, 15), (4, 6)], "b")
    i.poly([(8, 1), (12, 6), (8, 15)], "B")
    i.line(7, 4, 6, 7, "w")
    return i.outline()


def part():
    i = Icon()
    for k in range(8):
        a = k * math.pi / 4
        i.disc(8 + 5.5 * math.cos(a), 8 + 5.5 * math.sin(a), 1, "s")
    i.disc(8, 8, 5, "s")
    i.disc(8, 8, 2, ".")
    return i.outline()


ICONS = [
    ("SPR_ICON_CHARGE", charge, "droid FOOD: a power cell"),
    ("SPR_ICON_OILCAN", oilcan, "droid BATH: the oil can"),
    ("SPR_ICON_WRENCH", wrench, "droid SLEEP: the repair cycle"),
    ("SPR_ICON_RATION", ration, "recruit FOOD: a ration pack"),
    ("SPR_ICON_SHOWER", shower, "recruit BATH: the shower"),
    ("SPR_ICON_MEDITATE", meditate, "recruit SLEEP: meditation"),
    ("SPR_RI_JERKY", jerky, "creature tier 1: Womp Jerky"),
    ("SPR_RI_STEAK", steak, "creature tier 2: Nerf Steak"),
    ("SPR_RI_PEARL", pearl, "creature tier 3: Krayt Pearl"),
    ("SPR_RI_SCRAP", lambda: bolt("C", "c", "k"), "droid tier 1: Scrap Bolt"),
    ("SPR_RI_BOLT", lambda: bolt("s", "S", "r"), "droid tier 2: Restraining Bolt"),
    ("SPR_RI_MASTER", lambda: bolt("f", "Y", "r"), "droid tier 3: Master Bolt"),
    ("SPR_RI_CHIT", chit, "recruit tier 1: Credit Chit"),
    ("SPR_RI_INVITE", invite, "recruit tier 2: Holo-Invite"),
    ("SPR_RI_HOLOCRON", holocron, "recruit tier 3: Holocron Invite"),
    ("SPR_PLACE_SCANNER", scanner, "the Patrol tile: the ship's scanner"),
    ("SPR_ICON_KYBER", kyber, "a kyber crystal"),
    ("SPR_ICON_PART", part, "a spare part"),
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "mechicons.h")
    lines = [
        "#pragma once",
        "// GENERATED by tools/gen_mech_icons.py -- do not edit by hand.",
        "// 16x16 icons in spriteColor() letters (species.h): care by class, recruit items,",
        "// the Patrol scanner, kyber and spare parts. Original pixel art, drawn in code.",
        "",
    ]
    for name, fn, what in ICONS:
        rows = fn().rows()
        assert len(rows) == N and all(len(r) == N for r in rows), name
        assert all(c in PALETTE or c == "." for r in rows for c in r), name
        lines.append(f"static const char* const {name}[16] = {{  // 16x16 -- {what}")
        lines += [f'  "{r}",' for r in rows]
        lines.append("};")
        lines.append("")
    lines += [
        "// The recruit items, [class][tier]: treats, restraining bolts, credits and invites.",
        "static const char *const *const SPR_RECRUIT_ITEM[3][3] = {",
        "  { SPR_RI_JERKY, SPR_RI_STEAK, SPR_RI_PEARL },",
        "  { SPR_RI_SCRAP, SPR_RI_BOLT, SPR_RI_MASTER },",
        "  { SPR_RI_CHIT, SPR_RI_INVITE, SPR_RI_HOLOCRON },",
        "};",
        "",
    ]
    with open(out, "w") as f:
        f.write("\n".join(lines))
    print("wrote", os.path.normpath(out))


if __name__ == "__main__":
    main()
