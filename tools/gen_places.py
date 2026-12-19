#!/usr/bin/env python3
"""The backdrops of the places, the minigames, the playdate and the quarters, drawn in code with
Pillow (no photographs, no imported or generated art): tools/assets/places/<name>.png, packed onto
the card by tools/pack_habitats.py.

    python3 tools/gen_places.py            # every picture
    python3 tools/gen_places.py medbay     # only the pictures whose name contains this
    python3 tools/gen_places.py --list

The firmware still draws the moving and tappable things on top -- the companion stands on
FP_GROUND (y 376), and the fishing pier, the shop shelves and counter, the bacta tank's counter,
the farm plot, the school board and the stage are where the code expects them -- so each picture
keeps those big shapes where the old layout had them. The firmware dims the outdoor ones itself at
night, so there is one picture per place. The places are the ones docs/THEME.md names.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "places")
G = 376   # the floor line of the places and the minigames


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def noise(i, seed):
    v = (i * 374761393 + seed * 668265263) & 0xffffffff
    v = ((v ^ (v >> 13)) * 1274126177) & 0xffffffff
    return (v >> 16) & 0xff


class P:
    """A picture and the few shapes every place is built from."""

    def __init__(self, w=466, h=466):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w, h))
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, c):
        if x1 > x0 and y1 > y0:
            self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=c)

    def grad(self, y0, y1, a, b, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        for y in range(y0, y1, 2):
            self.rect(x0, y, x1, min(y + 2, y1), mix(a, b, (y - y0) / max(1, y1 - y0)))

    def poly(self, pts, c):
        self.d.polygon([(int(x), int(y)) for x, y in pts], fill=c)

    def ell(self, cx, cy, rx, ry, c):
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=c, width=w)

    def sky(self, y1, top=(120, 186, 236), bot=(220, 238, 236)):
        self.grad(0, y1, top, bot)

    def sun(self, cx, cy, r):
        for i in range(4):
            rr = r + (4 - i) * 8
            self.ell(cx, cy, rr, rr, mix((200, 228, 240), (255, 236, 160), (i + 1) / 6))
        self.ell(cx, cy, r, r, (255, 220, 100))

    def panels(self, x0, y0, x1, y1, base, step=58, seam=None):
        """A wall of metal panels with seams and rivets."""
        seam = seam or mix(base, (0, 0, 0), 0.25)
        self.rect(x0, y0, x1, y1, base)
        for x in range(x0, x1, step):
            self.rect(x, y0, x + 2, y1, seam)
            for y in range(y0 + 8, y1 - 4, 40):
                self.rect(x + 6, y, x + 9, y + 3, seam)
        self.rect(x0, y0, x1, y0 + 3, mix(base, (255, 255, 255), 0.25))

    def floor(self, y0, a, b, plank=None, step=40):
        self.grad(y0, self.h, a, b)
        if plank:
            for y in range(y0 + 14, self.h, 22):
                self.rect(0, y, self.w, y + 1, plank)
            for x in range(0, self.w, step):
                self.rect(x, y0, x + 1, self.h, plank)

    def adobe(self, x0, y0, x1, y1, base):
        """A rough plastered wall: the base colour with blotches."""
        self.rect(x0, y0, x1, y1, base)
        for i in range(60):
            x, y = x0 + noise(i, 7) * (x1 - x0) // 256, y0 + noise(i, 8) * (y1 - y0) // 256
            self.ell(x, y, 6 + noise(i, 9) % 14, 3 + noise(i, 10) % 6, mix(base, (0, 0, 0), 0.06 if i % 2 else -0.0) if i % 2 else mix(base, (255, 255, 255), 0.07))

    def arch(self, cx, y0, w, y1, c):
        self.rect(cx - w // 2, y0 + w // 2, cx + w // 2, y1, c)
        self.d.pieslice([cx - w // 2, y0, cx + w // 2, y0 + w], 180, 360, fill=c)

    def vaporator(self, x, foot, h):
        m, mD, mL = (200, 196, 188), (132, 128, 124), (240, 236, 228)
        self.line([(x, foot - h // 4), (x - h // 5, foot)], mD, 2)
        self.line([(x, foot - h // 4), (x + h // 5, foot)], mD, 2)
        self.rect(x - 5, foot - h, x + 5, foot, m)
        self.rect(x + 1, foot - h, x + 5, foot, mL)
        for k in (1, 2, 3):
            self.rect(x - 8, foot - h + k * h // 4, x + 8, foot - h + k * h // 4 + 3, mD)
        self.rect(x - 9, foot - h - 5, x + 9, foot - h, mD)

    def holocron(self, x, y, s, c):
        """A small glowing cube."""
        self.rect(x - s - 2, y - s - 2, x + s + 2, y + s + 2, mix(c, (0, 0, 0), 0.6))
        self.rect(x - s, y - s, x + s, y + s, c)
        self.rect(x - s // 2, y - s // 2, x + s // 2, y + s // 2, mix(c, (255, 255, 255), 0.6))

    def dunes(self, y0, base, lit):
        for x in range(self.w):
            y = y0 - int(10 * math.sin(x / 70.0) + 5 * math.sin(x / 23.0 + 1))
            self.rect(x, y, x + 1, y0 + 20, base)
            self.rect(x, y, x + 1, y + 2, lit)


# ---------------------------------------------------------------- the places

def games(p):            # the training yard: a sandstone court in the open, remotes' posts
    p.sky(G - 60)
    p.sun(380, 90, 22)
    for x0, x1, h in ((0, 120, 60), (340, 466, 70)):
        p.rect(x0, G - 60 - h, x1, G - 40, (206, 184, 146))
        p.rect(x0, G - 60 - h, x1, G - 60 - h + 6, (226, 206, 170))
    p.rect(0, G - 60, 466, G, (190, 166, 128))
    for x in range(0, 466, 46):
        p.rect(x, G - 60, x + 2, G, (164, 140, 104))
    p.floor(G, (214, 190, 146), (190, 164, 122), (176, 152, 112), 58)
    for x in (70, 396):                                  # training posts
        p.rect(x - 6, G - 120, x + 6, G, (120, 96, 72))
        p.rect(x - 14, G - 90, x + 14, G - 82, (100, 78, 58))


def park(p):             # a landing platform high over the city, a shuttle parked on the right
    p.sky(G - 40, (126, 176, 222), (238, 212, 180))
    for i in range(24):
        x, w, h = noise(i, 3) * 466 // 256, 14 + noise(i, 4) % 20, 40 + noise(i, 5) % 120
        p.rect(x, G - 40 - h, x + w, G - 40, mix((140, 150, 176), (238, 212, 180), 0.5))
    for i in range(14):
        x, w, h = i * 36 - 10, 20 + noise(i, 14) % 16, 60 + noise(i, 15) % 150
        p.rect(x, G - 40 - h, x + w, G - 40, (96, 104, 128))
        p.rect(x, G - 40 - h, x + w // 3, G - 40, (76, 82, 104))
    p.rect(0, G - 46, 466, G - 40, (80, 84, 96))
    for x in range(4, 466, 32):
        p.rect(x, G - 70, x + 3, G - 40, (80, 84, 96))
    p.rect(0, G - 72, 466, G - 68, (80, 84, 96))
    p.floor(G - 40, (150, 156, 168), (118, 124, 138), (104, 110, 124), 66)
    p.rect(0, G - 40, 466, G - 36, (240, 192, 48))
    p.d.ellipse([150, G + 10, 330, G + 60], outline=(224, 176, 48), width=3)
    hull, hullL, hullD = (210, 212, 220), (240, 240, 246), (140, 144, 156)       # a small shuttle
    p.poly([(330, G - 30), (446, G - 30), (466, G - 60), (360, G - 74)], hull)
    p.poly([(360, G - 74), (466, G - 60), (466, G - 66), (380, G - 80)], hullL)
    p.rect(330, G - 30, 466, G - 24, hullD)
    p.rect(352, G - 66, 384, G - 56, (60, 110, 160))
    for x in (350, 430):
        p.rect(x, G - 24, x + 4, G - 6, hullD)


def shop(p):             # inside the sandcrawler: riveted rusty walls, salvage on the shelves, the counter
    p.panels(0, 0, 466, G, (150, 102, 66), 62, (108, 70, 44))
    for x, y in ((40, 40), (420, 60), (200, 30)):
        p.ell(x, y, 10, 10, (80, 54, 36))
        p.ell(x, y, 6, 6, (230, 200, 120))
    for y in (184, 246):                                  # the two shelves the goods stand on
        p.rect(80, y, 386, y + 6, (96, 62, 38))
        p.rect(80, y + 6, 386, y + 9, (70, 44, 28))
        for x in (84, 380):
            p.rect(x, y + 6, x + 4, y + 30, (70, 44, 28))
        for k in range(8):                                # salvage: droid heads, canisters, power cells
            x = 96 + k * 37
            kind = noise(k + y, 3) % 4
            if kind == 0:
                p.d.pieslice([x, y - 26, x + 24, y - 2], 180, 360, fill=(190, 196, 206))
                p.rect(x, y - 14, x + 24, y, (150, 156, 170))
                p.rect(x + 8, y - 22, x + 14, y - 17, (60, 110, 200))
            elif kind == 1:
                p.rect(x + 4, y - 30, x + 20, y, (176, 92, 60))
                p.rect(x + 4, y - 30, x + 20, y - 26, (210, 130, 86))
                p.rect(x + 4, y - 16, x + 20, y - 13, (120, 60, 40))
            elif kind == 2:
                for q in range(3):
                    p.rect(x + q * 8, y - 18, x + q * 8 + 6, y, (90, 96, 104))
                    p.rect(x + q * 8 + 1, y - 16, x + q * 8 + 5, y - 13, (120, 230, 140))
            else:
                p.ell(x + 12, y - 10, 11, 10, (130, 136, 120))
                p.ell(x + 12, y - 10, 5, 5, (230, 190, 70))
    p.floor(G - 60, (120, 90, 64), (90, 66, 46), (76, 54, 36), 70)
    p.rect(60, 290, 406, 316, (130, 80, 48))               # the counter
    p.rect(60, 290, 406, 296, (164, 108, 66))
    p.rect(60, 316, 406, 380, (104, 64, 38))
    for x in range(80, 400, 40):
        p.rect(x, 322, x + 20, 326, (80, 50, 30))


def center(p):           # the Medbay: white panels, a glowing bacta tank, the reception counter
    p.panels(0, 0, 466, G, (226, 234, 238), 66, (190, 204, 212))
    p.rect(0, 60, 466, 66, (60, 168, 176))
    cx = 233                                               # the bacta tank, where the code put its sign
    p.rect(cx - 40, 92, cx + 40, 104, (150, 160, 168))
    p.rect(cx - 34, 104, cx + 34, 250, (110, 206, 196))
    p.rect(cx - 26, 104, cx - 18, 250, (170, 236, 226))
    for i in range(10):
        p.ell(cx - 20 + noise(i, 3) % 40, 120 + noise(i, 4) % 120, 3, 3, (220, 252, 246))
    p.rect(cx - 40, 250, cx + 40, 266, (150, 160, 168))
    for x in (60, 360):                                    # monitors
        p.rect(x, 120, x + 50, 160, (50, 64, 76))
        p.line([(x + 4, 140), (x + 16, 140), (x + 22, 128), (x + 30, 152), (x + 36, 140), (x + 46, 140)], (90, 230, 140), 2)
    p.floor(G - 60, (210, 220, 228), (184, 196, 206), (170, 182, 194), 58)
    p.rect(60, 290, 406, 316, (60, 168, 176))              # the counter
    p.rect(60, 290, 406, 296, (120, 210, 214))
    p.rect(60, 316, 406, 380, (232, 238, 242))


def garden(p):           # the moisture farm: desert, vaporators, a tilled plot in the middle
    p.sky(G - 20, (156, 198, 232), (246, 230, 198))
    p.sun(330, 80, 18)
    p.sun(390, 100, 12)
    p.dunes(G - 40, (226, 196, 146), (246, 222, 172))
    for x, w in ((280, 46), (330, 30)):                    # the homestead domes
        p.d.pieslice([x - w, G - 40 - w, x + w, G - 40 + w], 180, 360, fill=(230, 212, 182))
    p.rect(270, G - 58, 282, G - 40, (90, 64, 48))
    p.floor(G - 30, (226, 192, 138), (206, 170, 116))
    p.rect(170, G - 18, 296, G + 12, (128, 92, 60))         # the plot
    for y in range(G - 14, G + 10, 6):
        p.rect(174, y, 292, y + 2, (104, 72, 46))
    p.vaporator(60, G - 10, 110)
    p.vaporator(410, G - 10, 90)


def school(p):           # the Jedi Temple archives: stone, tall windows of light, a holo board
    p.rect(0, 0, 466, G, (204, 190, 162))
    for x in range(30, 466, 110):                          # columns
        p.rect(x, 0, x + 30, G, (222, 210, 184))
        p.rect(x + 22, 0, x + 30, G, (184, 170, 142))
    for x in (60, 390):
        p.arch(x, 40, 40, 150, (250, 236, 180))
    p.rect(113, 98, 353, 190, (40, 70, 90))                 # the board the lesson is written on
    p.rect(117, 102, 349, 186, (52, 104, 132))
    p.rect(113, 94, 353, 98, (150, 136, 108))
    for x in (100, 366):
        p.holocron(x, 230, 8, (90, 170, 255))
    p.floor(G - 60, (176, 160, 130), (150, 134, 106), (136, 120, 94), 76)


def academy(p):          # the Imperial Academy: grey steel, red banners, the same board
    p.panels(0, 0, 466, G, (112, 118, 128), 76, (80, 86, 96))
    for x in (40, 380):
        p.rect(x, 30, x + 46, 210, (170, 30, 36))
        p.rect(x + 8, 60, x + 38, 90, (40, 40, 46))
        p.ell(x + 23, 75, 10, 10, (200, 200, 206))
        p.ell(x + 23, 75, 5, 5, (40, 40, 46))
    p.rect(0, 220, 466, 226, (60, 64, 72))
    p.rect(113, 98, 353, 190, (24, 28, 34))
    p.rect(117, 102, 349, 186, (40, 70, 96))
    p.rect(113, 94, 353, 98, (150, 156, 166))
    p.floor(G - 60, (70, 74, 82), (46, 50, 58), (36, 40, 48), 60)
    for x in range(0, 466, 60):
        p.rect(x + 20, G - 56, x + 40, G - 54, (220, 60, 60))


def teeth(p):            # the refresher: tiled walls, a round mirror above the basin
    p.rect(0, 0, 466, G, (214, 232, 240))
    for x in range(0, 466, 24):
        p.rect(x, 0, x + 1, G, (184, 206, 220))
    for y in range(0, G, 24):
        p.rect(0, y, 466, y + 1, (184, 206, 220))
    p.rect(0, 210, 466, 216, (90, 160, 190))
    p.ell(233, 134, 62, 40, (150, 170, 184))
    p.ell(233, 134, 56, 34, (200, 226, 242))
    p.rect(206, 116, 222, 120, (255, 255, 255))
    p.floor(G - 60, (196, 206, 216), (170, 182, 194), (154, 166, 180), 48)


def lake(p):             # a lake on Naboo: the far shore and its palace, a pier from the left
    p.sky(200)
    p.sun(380, 70, 18)
    p.ell(233, 200, 300, 24, (110, 170, 130))
    p.rect(60, 150, 130, 190, (236, 220, 180))
    p.d.pieslice([70, 126, 120, 176], 180, 360, fill=(90, 168, 148))
    p.rect(0, 200, 466, 220, (92, 160, 92))
    p.grad(220, 466, (80, 150, 200), (40, 100, 160))
    for i in range(30):
        x, y = noise(i, 3) * 466 // 256, 226 + noise(i, 4) * 230 // 256
        p.rect(x, y, x + 12 + i % 3 * 6, y + 2, (150, 200, 236))
    p.rect(0, 300, 170, 318, (150, 104, 62))                # the pier
    for x in range(10, 170, 20):
        p.rect(x, 300, x + 1, 318, (110, 74, 42))
    for x in (30, 90, 150):
        p.rect(x, 318, x + 6, 360, (110, 74, 42))


def kitchen(p):          # the cantina kitchen: adobe, shelves of jars and pots, a stove
    p.adobe(0, 0, 466, G, (214, 186, 146))
    p.arch(233, 90, 110, 200, (150, 110, 76))
    p.arch(233, 98, 92, 200, (60, 46, 40))
    for y in (110, 170):
        p.rect(20, y, 160, y + 6, (124, 84, 52))
        p.rect(306, y, 446, y + 6, (124, 84, 52))
        for k in range(4):
            col = ((180, 100, 60), (90, 140, 170), (200, 180, 90), (150, 90, 130))[k]
            p.rect(30 + k * 32, y - 22, 50 + k * 32, y, col)
            p.rect(316 + k * 32, y - 18, 336 + k * 32, y, col)
    p.rect(0, 250, 466, G, (174, 136, 98))                   # the work counter band
    p.rect(0, 250, 466, 258, (200, 166, 126))
    p.rect(190, 220, 276, 250, (70, 64, 64))                 # the stove
    p.rect(200, 210, 230, 220, (110, 104, 104))
    p.rect(240, 212, 266, 220, (110, 104, 104))
    p.floor(G, (180, 150, 116), (150, 120, 90), (130, 102, 76), 46)


def beach(p):            # Scarif: turquoise sea, palms, a tall tower on the horizon
    p.sky(200, (110, 186, 236), (220, 240, 240))
    p.sun(380, 70, 18)
    p.rect(300, 120, 318, 200, (180, 186, 196))
    p.rect(296, 110, 322, 124, (150, 156, 168))
    p.grad(200, 280, (64, 190, 200), (100, 210, 210))
    for i in range(20):
        x, y = noise(i, 3) * 466 // 256, 206 + noise(i, 4) * 70 // 256
        p.rect(x, y, x + 14, y + 2, (190, 240, 240))
    p.rect(0, 276, 466, 284, (240, 250, 250))
    p.floor(280, (240, 222, 172), (226, 204, 150))
    for x, lean in ((40, 18), (430, -16)):                   # palms
        for k in range(10):
            p.rect(x + lean * k // 10 - 4, 280 - k * 14, x + lean * k // 10 + 4, 294 - k * 14, (140, 100, 64))
        tx, ty = x + lean, 150
        for a in range(0, 360, 45):
            r = math.radians(a)
            p.line([(tx, ty), (tx + 40 * math.cos(r), ty + 18 * math.sin(r) + 10)], (60, 150, 80), 6)


def library(p):          # the holocron library: tall shelves of glowing holocrons
    p.rect(0, 0, 466, G, (206, 192, 166))
    for x in range(0, 466, 66):
        p.rect(x, 0, x + 4, G, (180, 164, 138))
    p.rect(60, 100, 406, 300, (110, 84, 60))
    for y in range(120, 300, 44):
        p.rect(60, y + 30, 406, y + 36, (80, 58, 40))
        for x in range(78, 400, 30):
            col = ((90, 170, 255), (110, 230, 160), (250, 200, 90), (220, 90, 90))[noise(x + y, 5) % 4]
            p.holocron(x, y + 18, 7, col)
    for x in (20, 446):
        p.rect(x - 10, 60, x + 10, G, (164, 148, 122))
    p.floor(G - 60, (120, 86, 60), (92, 64, 44), (80, 56, 38), 52)


def music(p):            # the cantina band stage: adobe arches in the dark, coloured lights
    p.adobe(0, 0, 466, G, (92, 70, 66))
    for x in (90, 233, 376):
        p.arch(x, 70, 90, 280, (54, 40, 40))
    for x, c in ((80, (255, 120, 80)), (233, (120, 200, 255)), (386, (255, 220, 120))):
        p.poly([(x - 6, 0), (x + 6, 0), (x + 60, 300), (x - 60, 300)], mix((92, 70, 66), c, 0.12))
        p.ell(x, 10, 12, 8, c)
    p.floor(G - 70, (92, 64, 44), (70, 48, 32), (60, 40, 28), 50)
    p.rect(60, 300, 406, 320, (150, 104, 62))               # the stage
    p.rect(60, 300, 406, 305, (184, 136, 88))


def contest(p):          # the Senate gala: a grand hall, long banners, a stage in the light
    p.rect(0, 0, 466, G, (206, 196, 210))
    for x in range(20, 466, 74):
        p.rect(x, 0, x + 34, G, (226, 220, 232))
        p.rect(x + 26, 0, x + 34, G, (186, 176, 196))
    for x in (60, 186, 280, 404):
        p.rect(x - 12, 30, x + 12, 230, (130, 60, 120))
        p.poly([(x - 12, 230), (x + 12, 230), (x, 246)], (130, 60, 120))
        p.ell(x, 70, 7, 7, (240, 210, 120))
    p.d.pieslice([133, -60, 333, 140], 0, 180, fill=(240, 236, 220))
    p.floor(G - 60, (150, 60, 80), (120, 40, 60))
    p.rect(60, 300, 406, 314, (200, 170, 110))              # the stage
    p.rect(60, 300, 406, 304, (236, 210, 150))


def jobs(p):             # cargo runs and bounties: crates, and a big board of postings
    p.panels(0, 0, 466, G, (184, 190, 182), 64, (150, 156, 148))
    p.rect(73, 104, 393, 334, (40, 52, 60))                  # the board the jobs are listed on
    p.rect(79, 110, 387, 328, (60, 86, 100))
    p.rect(73, 98, 393, 104, (180, 150, 60))
    for x, y, w, h in ((14, 280, 50, 60), (20, 240, 40, 40), (410, 290, 46, 50)):
        p.rect(x, y, x + w, y + h, (156, 120, 70))
        p.rect(x, y, x + w, y + 4, (190, 150, 90))
        p.line([(x, y), (x + w, y + h)], (120, 90, 50), 2)
    p.floor(G - 40, (110, 112, 104), (84, 86, 80), (70, 72, 66), 56)


def nursery(p):          # the creature pens: a rail fence across the middle, a barn, the yard
    p.sky(230)
    p.sun(390, 80, 18)
    p.ell(233, 230, 300, 30, (110, 170, 120))
    p.rect(300, 140, 420, 230, (150, 96, 62))                # the barn
    p.poly([(290, 140), (430, 140), (360, 96)], (110, 70, 46))
    p.rect(344, 180, 376, 230, (80, 52, 34))
    p.floor(230, (150, 204, 124), (120, 180, 100))
    p.rect(30, 196, 436, 204, (200, 170, 120))               # the fence
    p.rect(30, 220, 436, 228, (200, 170, 120))
    for x in range(30, 440, 40):
        p.rect(x, 190, x + 8, 246, (176, 140, 90))


def mine(p):             # the Kessel mine: dark rock, support beams, glowing crystal seams
    p.rect(0, 0, 466, G, (54, 46, 64))
    for i in range(40):
        x, y = noise(i, 3) * 466 // 256, noise(i, 4) * G // 256
        p.ell(x, y, 14 + noise(i, 5) % 20, 8 + noise(i, 6) % 10, (64, 56, 76) if i % 2 else (44, 38, 54))
    for x in range(0, 466, 18):                              # stalactites
        p.poly([(x, 0), (x + 14, 0), (x + 7, 20 + noise(x, 7) % 30)], (40, 34, 48))
    for i in range(14):
        x, y = 140 + noise(i, 8) * 300 // 256, 60 + noise(i, 9) * 220 // 256
        c = (120, 220, 255) if i % 3 else (190, 120, 255)
        p.poly([(x, y - 10), (x + 5, y), (x, y + 8), (x - 5, y)], c)
        p.rect(x - 1, y - 4, x + 1, y + 2, (240, 250, 255))
    for x in (40, 410):
        p.rect(x, 40, x + 14, G, (120, 86, 52))
    p.rect(30, 40, 436, 54, (120, 86, 52))
    p.ell(70, 230, 54, 54, (100, 84, 70))                    # the lantern's glow
    p.ell(70, 230, 30, 30, (190, 150, 90))
    p.ell(70, 230, 12, 12, (255, 220, 120))
    p.floor(G, (78, 64, 56), (60, 50, 44))


def playdate(p):         # two screens of Naboo plains: hills, a far palace, a lake
    p.sky(300)
    p.sun(780, 90, 22)
    p.ell(300, 240, 380, 40, (120, 180, 140))
    p.ell(760, 250, 300, 50, (120, 180, 140))
    p.rect(600, 190, 660, 230, (236, 220, 180))
    p.d.pieslice([610, 170, 650, 210], 180, 360, fill=(90, 168, 148))
    p.ell(460, 300, 160, 14, (80, 150, 200))
    p.floor(300, (110, 190, 100), (86, 160, 80))
    for i in range(140):
        x, y = noise(i, 3) * 932 // 256, 306 + noise(i, 4) * 150 // 256
        p.line([(x, y), (x + (i % 3) - 1, y - 7)], (70, 150, 70) if i % 3 else (150, 210, 100))
        if i % 11 == 0:
            p.rect(x, y - 8, x + 3, y - 5, ((255, 255, 255), (240, 208, 64), (176, 128, 232))[i % 3])


def room(wall):
    """The quarters, empty (the furniture is drawn over them): panelled wall, a trim, a deck floor."""
    def draw(p):
        p.panels(0, 0, 466, 228, wall, 78, mix(wall, (0, 0, 0), 0.12))
        p.rect(0, 30, 466, 34, mix(wall, (0, 0, 0), 0.2))
        p.rect(0, 216, 466, 228, (120, 124, 134))
        p.floor(228, (150, 152, 160), (120, 122, 132), (106, 108, 118), 58)
    return draw


# name -> (file number on the card, size, what it is, painter). The number of a place is its PLACE_*
# number in StarGotchi.ino; the others are PLC_* there.
PICTURES = {
    "games":    (0, (466, 466), "training yard (minigames)", games),
    "park":     (1, (466, 466), "landing platform", park),
    "shop":     (2, (466, 466), "Jawa sandcrawler shop", shop),
    "center":   (3, (466, 466), "Medbay", center),
    "garden":   (4, (466, 466), "moisture farm", garden),
    "school":   (5, (466, 466), "Jedi Temple archives (Light)", school),
    "teeth":    (6, (466, 466), "refresher", teeth),
    "lake":     (7, (466, 466), "Naboo lake fishing", lake),
    "kitchen":  (9, (466, 466), "cantina kitchen", kitchen),
    "beach":    (10, (466, 466), "Scarif beach", beach),
    "library":  (11, (466, 466), "holocron library", library),
    "music":    (12, (466, 466), "cantina band", music),
    "contest":  (13, (466, 466), "Senate gala", contest),
    "jobs":     (15, (466, 466), "cargo runs and bounties", jobs),
    "nursery":  (16, (466, 466), "creature pens", nursery),
    "mine":     (20, (466, 466), "Kessel mine", mine),
    "playdate": (21, (932, 466), "holo-call: Naboo plains, two screens wide", playdate),
    "room_cream": (23, (466, 312), "quarters, sand panels", room((226, 214, 190))),
    "room_blue":  (24, (466, 312), "quarters, blue panels", room((180, 200, 222))),
    "room_pink":  (25, (466, 312), "quarters, rose panels", room((222, 190, 196))),
    "room_mint":  (26, (466, 312), "quarters, mint panels", room((188, 220, 204))),
    "academy":  (27, (466, 466), "Imperial Academy (the school, Dark side)", academy),
}


def make(name):
    _, size, _, painter = PICTURES[name]
    p = P(*size)
    painter(p)
    os.makedirs(OUT, exist_ok=True)
    p.im.save(os.path.join(OUT, name + ".png"))


def main():
    args = sys.argv[1:]
    if args[:1] == ["--list"]:
        for n, (num, size, what, _) in PICTURES.items():
            print("%-11s plc%02d %dx%d  %s" % (n, num, size[0], size[1], what))
        return
    names = [n for n in PICTURES if not args or any(a in n for a in args)]
    for n in names:
        make(n)
    print("%d pictures -> %s" % (len(names), os.path.relpath(OUT, HERE)))


if __name__ == "__main__":
    main()
