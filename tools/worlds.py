#!/usr/bin/env python3
"""The seven sector worlds, drawn in code with Pillow: no photographs, no imported or generated art.

One painter per sector draws the world at any size, so the same code makes the battle backdrops
(tools/gen_backs.py, 240 x 112) and the landscapes of the scenery pack (tools/gen_scenery.py,
233 x 156). Everything is flat pixel art: rectangles, polygons and ellipses with no smoothing,
lit from the upper right like the firmware's own scenes (sectors.h), in three moods:
'd' day, 't' dawn/dusk (golden hour) and 'n' night.

    python3 tools/worlds.py out.png tatooine t 466 312   # a preview at any size
"""
import math
import random
import sys

from PIL import Image, ImageDraw

SECTOR_KEYS = ['tatooine', 'naboo', 'hoth', 'endor', 'mustafar', 'coruscant', 'korriban']
MOODS = 'dtn'

NIGHT = (16, 22, 44)
DUSK = (224, 112, 80)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def noise(i, seed):
    """Deterministic 0..255, the same as volNoise() in the firmware."""
    v = (i * 374761393 + seed * 668265263) & 0xffffffff
    v = ((v ^ (v >> 13)) * 1274126177) & 0xffffffff
    return (v >> 16) & 0xff


# sky colours (top, horizon) for each sector and mood
SKIES = {
    'tatooine':  {'d': ((150, 196, 232), (246, 230, 198)), 't': ((196, 96, 90), (250, 190, 110)), 'n': ((10, 14, 34), (40, 38, 70))},
    'naboo':     {'d': ((120, 190, 236), (214, 236, 232)), 't': ((200, 96, 120), (246, 180, 120)), 'n': ((12, 18, 36), (30, 40, 74))},
    'hoth':      {'d': ((156, 186, 216), (236, 242, 250)), 't': ((196, 140, 170), (246, 204, 196)), 'n': ((10, 22, 46), (40, 58, 100))},
    'endor':     {'d': ((120, 184, 168), (204, 232, 212)), 't': ((190, 110, 96), (236, 190, 130)), 'n': ((8, 18, 24), (20, 46, 44))},
    'mustafar':  {'d': ((110, 52, 50), (240, 128, 64)), 't': ((120, 40, 44), (250, 120, 50)), 'n': ((34, 12, 20), (110, 36, 28))},
    'coruscant': {'d': ((130, 176, 220), (240, 210, 176)), 't': ((176, 90, 110), (248, 176, 120)), 'n': ((12, 14, 40), (100, 66, 120))},
    'korriban':  {'d': ((150, 70, 56), (236, 164, 110)), 't': ((120, 40, 50), (240, 130, 80)), 'n': ((28, 8, 24), (90, 26, 38))},
}


class Canvas:
    """A picture of one world: w x h, horizon at hy, with helpers in picture pixels."""

    def __init__(self, sector, mood, w, h, horizon):
        self.sector, self.mood, self.w, self.h = sector, mood, w, h
        self.hy = int(round(h * horizon))
        self.k = self.hy / 116.0                    # landmark scale: 1.0 is the scenery pack's horizon
        self.im = Image.new('RGB', (w, h))
        self.d = ImageDraw.Draw(self.im)
        self.rnd = random.Random(SECTOR_KEYS.index(sector) * 7 + MOODS.index(mood))

    # the light of the mood over a daylight colour
    def c(self, rgb):
        if self.mood == 'n':
            return mix(rgb, NIGHT, 0.62)
        if self.mood == 't':
            return mix(rgb, DUSK, 0.2)
        return rgb

    def X(self, f):
        return int(round(f * self.w))

    def S(self, v):                                 # a vertical size in landmark units
        return max(1, int(round(v * self.k)))

    def rect(self, x0, y0, x1, y1, col):
        if x1 > x0 and y1 > y0:
            self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=col)

    def poly(self, pts, col):
        self.d.polygon([(int(x), int(y)) for x, y in pts], fill=col)

    def ell(self, cx, cy, rx, ry, col):
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)

    def dome(self, cx, base, rx, ry, body, lit):
        self.d.pieslice([cx - rx, base - ry, cx + rx, base + ry], 180, 360, fill=body)
        self.d.pieslice([cx - rx * 0.8 + rx * 0.4, base - ry * 0.9, cx + rx * 0.9, base + ry * 0.9], 270, 360, fill=lit)

    # ---- sky, sun, moon, stars ----
    def sky(self):
        top, bot = SKIES[self.sector][self.mood]
        for y in range(0, self.hy, 2):
            self.rect(0, y, self.w, y + 2, mix(top, bot, y / max(1, self.hy)))
        self.top, self.bot = top, bot

    def sky_at(self, y):
        return mix(self.top, self.bot, min(1.0, max(0.0, y / max(1, self.hy))))

    def sun(self, cx, cy, r, core):
        for i in range(4):
            rr = r + (4 - i) * max(2, r // 2)
            self.ell(cx, cy, rr, rr, mix(self.sky_at(cy), core, (i + 1) / 7.0))
        self.ell(cx, cy, r, r, core)
        self.ell(cx - r // 3, cy - r // 3, max(1, r // 3), max(1, r // 3), mix(core, (255, 255, 255), 0.6))

    def moon(self, cx, cy, r):
        for i in range(3):
            rr = r + (3 - i) * max(2, r // 2)
            self.ell(cx, cy, rr, rr, mix(self.sky_at(cy), (184, 196, 224), (i + 1) / 10.0))
        self.ell(cx, cy, r, r, (242, 240, 220))
        self.ell(cx + r // 2, cy - r // 5, int(r * 0.85), int(r * 0.85), self.sky_at(cy))

    def stars(self, n=60):
        for i in range(n):
            x, y = noise(i, 3) * self.w // 256, noise(i, 4) * (self.hy - 8) // 256
            b = 120 + noise(i, 5) % 130
            col = mix(self.sky_at(y), (255, 255, 240), b / 255.0)
            self.rect(x, y, x + 1 + (noise(i, 6) % 5 == 0), y + 1 + (noise(i, 6) % 5 == 0), col)

    def lights(self):
        """Sun, suns or moon for the mood; Tatooine has two suns."""
        w, hy = self.w, self.hy
        if self.mood == 'n':
            self.stars()
            self.moon(self.X(0.78), int(hy * 0.42), self.S(12))
        elif self.mood == 'd':
            if self.sector == 'tatooine':
                self.sun(self.X(0.64), int(hy * 0.42), self.S(7), (255, 240, 200))
            self.sun(self.X(0.78), int(hy * 0.3), self.S(11), (255, 220, 96))
        else:
            self.sun(self.X(0.52), hy - self.S(4), self.S(15), (255, 214, 140))
            if self.sector == 'tatooine':
                self.sun(self.X(0.63), hy - self.S(12), self.S(8), (255, 176, 112))

    def ground(self, col, col2=None):
        col2 = col2 or col
        for y in range(self.hy, self.h, 2):
            self.rect(0, y, self.w, y + 2, mix(col, col2, (y - self.hy) / max(1, self.h - self.hy)))


# ---------------------------------------------------------------- the sectors

def tatooine(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky(); cv.lights()
    haze = cv.sky_at(hy - S(10))
    rock, rockD = mix(c((200, 132, 84)), haze, 0.4), mix(c((154, 92, 60)), haze, 0.4)
    for x0, x1, th in ((0.04, 0.30, 34), (0.13, 0.20, 52), (0.70, 0.98, 44), (0.58, 0.66, 20)):
        a, b, t = X(x0), X(x1), hy - S(th)
        cv.poly([(a - S(6), hy), (a, t), (b, t), (b + S(6), hy)], rock)
        cv.poly([(a - S(6), hy), (a, t), (a + (b - a) // 4, t), (a + (b - a) // 4, hy)], rockD)
        for y in range(t + S(5), hy, max(3, S(6))):
            cv.rect(a + (b - a) // 4, y, b, y + 1, mix(rock, rockD, 0.5))
    sand, lit, sh = c((226, 190, 134)), c((246, 220, 168)), c((198, 156, 104))
    cv.ground(sand, c((214, 172, 116)))
    for x in range(0, cv.w):
        y = hy - S(3) - int(S(6) * math.sin(x / (cv.w / 9.0) + 1) + S(3) * math.sin(x / (cv.w / 22.0)))
        cv.rect(x, y, x + 1, hy + S(6), c((232, 200, 146)))
        cv.rect(x, y, x + 1, y + 1, lit if math.cos(x / (cv.w / 9.0) + 1) < 0 else sh)
    # the homestead and its smaller dome
    adobe, adobeL, dark = c((228, 210, 180)), c((250, 238, 216)), c((90, 64, 48))
    cv.dome(X(0.79), hy + S(4), S(9), S(8), adobe, adobeL)
    cv.dome(X(0.71), hy + S(5), S(15), S(14), adobe, adobeL)
    cv.rect(X(0.69), hy - S(6), X(0.69) + S(6), hy + S(5), dark if cv.mood != 'n' else (255, 184, 88))
    # vaporators
    for fx, hh in ((0.22, 40), (0.93, 22)):
        x, top = X(fx), hy + S(4) - S(hh)
        m, mD, mL = c((200, 196, 188)), c((132, 128, 124)), c((240, 236, 228))
        ww = max(2, S(3))
        cv.d.line([(x, hy - S(hh) // 3), (x - S(hh) // 5, hy + S(4))], fill=mD)
        cv.d.line([(x, hy - S(hh) // 3), (x + S(hh) // 5, hy + S(4))], fill=mD)
        cv.rect(x - ww // 2, top, x + ww // 2 + 1, hy + S(4), m)
        cv.rect(x, top, x + ww // 2 + 1, hy + S(4), mL)
        for kk in (1, 2, 3):
            yy = top + kk * S(hh) // 4
            cv.rect(x - ww // 2 - 1, yy, x + ww // 2 + 2, yy + 1, mD)
        cv.rect(x - ww // 2 - 2, top - 2, x + ww // 2 + 3, top, mD)
        if cv.mood == 'n':
            cv.rect(x, top - 4, x + 2, top - 2, (255, 70, 60))
    for i in range(14):                                    # ripples
        x, y = X(0.4) + noise(i, 31) * cv.w // 470, hy + S(10) + noise(i, 32) * (cv.h - hy - S(14)) // 256
        for kk in range(3):
            cv.rect(x + kk * S(4), y + (kk & 1), x + kk * S(4) + S(4), y + (kk & 1) + 1, mix(sand, sh, 0.5))


def naboo(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky(); cv.lights()
    haze = cv.sky_at(hy - S(12))
    cv.ell(X(0.62), hy, X(0.42), S(10), mix(c((108, 170, 140)), haze, 0.35))
    cv.ell(X(0.97), hy, X(0.2), S(14), mix(c((108, 170, 140)), haze, 0.35))
    cv.ground(c((112, 186, 110)), c((80, 150, 80)))
    water = mix(cv.sky_at(hy // 3), c((58, 124, 184)), 0.65)
    cv.ell(X(0.8), hy + S(3), X(0.26), S(6), water)
    cv.rect(X(0.55), hy + 1, cv.w, hy + S(5), water)
    for i in range(10):
        x, y = X(0.58) + noise(i, 51) * X(0.4) // 256, hy + 1 + noise(i, 52) % max(1, S(6))
        cv.rect(x, y, x + S(4), y + 1, mix(water, (255, 255, 255), 0.45 if cv.mood != 'n' else 0.2))
    # cliff, palace, waterfall
    cliff, cliffD, moss = c((124, 132, 122)), c((88, 96, 88)), c((88, 156, 88))
    a, b = X(0.25), X(0.43)
    cv.rect(a, hy - S(22), b, hy + 1, cliff); cv.rect(a, hy - S(22), a + (b - a) // 4, hy + 1, cliffD)
    cv.rect(a - 2, hy - S(24), b + 2, hy - S(21), moss)
    stone, stoneD, pat, patL = c((236, 220, 180)), c((196, 174, 134)), c((90, 168, 148)), c((150, 214, 192))
    cv.rect(a + S(4), hy - S(36), b - S(2), hy - S(23), stone)
    for x in range(a + S(6), b - S(3), max(3, S(4))):
        cv.rect(x, hy - S(34), x + max(1, S(2)), hy - S(25), stoneD)
    mid = (a + b) // 2
    cv.dome(mid, hy - S(36), S(11), S(11), pat, patL)
    cv.dome(a + S(8), hy - S(36), S(5), S(5), pat, patL)
    cv.dome(b - S(7), hy - S(36), S(5), S(5), pat, patL)
    cv.rect(mid, hy - S(52), mid + 1, hy - S(46), stoneD)
    if cv.mood == 'n':
        for x in range(a + S(7), b - S(4), max(3, S(4))):
            cv.rect(x, hy - S(31), x + 1, hy - S(27), (255, 208, 120))
    cv.rect(b, hy - S(22), b + S(6), hy + S(2), c((150, 196, 232)))
    for i in range(4):
        y = hy - S(20) + i * S(5)
        cv.rect(b + 1 + (i % 2) * S(2), y, b + 2 + (i % 2) * S(2), y + S(3), c((220, 238, 255)))
    cv.ell(b + S(3), hy + S(2), S(8), S(2), c((220, 238, 255)))
    # grass tufts and flowers
    for i in range(80):
        x, y = noise(i, 45) * cv.w // 256, hy + S(6) + noise(i, 46) * (cv.h - hy - S(6)) // 256
        if x < X(0.36) and y > cv.h * 0.8:
            continue
        g = c((70, 150, 70)) if i % 3 else c((140, 200, 90))
        cv.d.line([(x, y), (x + (i % 3) - 1, y - S(4))], fill=g)
        if i % 9 == 0:
            cv.rect(x, y - S(5), x + 2, y - S(5) + 2, c(((255, 255, 255), (240, 208, 64), (176, 128, 232))[i % 3]))
    if cv.mood == 'n':
        for i in range(12):
            x, y = noise(i, 71) * cv.w // 256, hy + noise(i, 72) % max(1, (cv.h - hy) // 2)
            cv.rect(x, y, x + 2, y + 2, (240, 255, 150))


def hoth(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky()
    haze = cv.sky_at(hy - S(16))
    if cv.mood == 'n':                                   # aurora curtains, behind the moon
        for x in range(0, cv.w, 2):
            base = int(hy * 0.45 + S(8) * math.sin(x / (cv.w / 6.0)))
            ln = S(14) + int(S(8) * math.sin(x / (cv.w / 13.0) + 1))
            for j in range(0, ln, 2):
                cv.rect(x, base - j, x + 2, base - j + 2, mix(cv.sky_at(base), (64, 255, 152) if j < ln / 2 else (64, 216, 255), 0.5 * (1 - j / ln)))
    cv.lights()
    pL, pS = mix(c((242, 248, 255)), haze, 0.3), mix(c((168, 192, 220)), haze, 0.3)
    for fx, fw, fh in ((0.18, 0.30, 32), (0.34, 0.22, 22), (0.52, 0.28, 16)):
        cx, ww, hh = X(fx), X(fw) // 2, S(fh)
        cv.poly([(cx - ww, hy), (cx, hy - hh), (cx, hy)], pS)
        cv.poly([(cx, hy - hh), (cx + ww, hy), (cx, hy)], pL)
    sL, sS = c((250, 253, 255)), c((184, 204, 228))
    cv.poly([(X(0.72), hy), (X(0.84), hy - S(30)), (cv.w, hy - S(34)), (cv.w, hy)], sL)
    cv.poly([(X(0.72), hy), (X(0.84), hy - S(30)), (X(0.84), hy)], sS)
    door, doorD = c((92, 102, 120)), c((48, 56, 72))
    cv.rect(X(0.86), hy - S(18), X(0.97), hy + 1, doorD)
    cv.rect(X(0.86), hy - S(18), X(0.97), hy - S(13), door)
    lamp = (255, 228, 144) if cv.mood == 'n' else c((208, 216, 160))
    for kk in range(4):
        x = X(0.87) + kk * (X(0.1) // 4)
        cv.rect(x, hy - S(5), x + max(1, S(2)), hy - S(4), lamp)
    mast = mix(c((112, 120, 136)), haze, 0.3)                # shield generator
    x = X(0.08)
    cv.rect(x, hy - S(18), x + 2, hy, mast)
    cv.poly([(x - S(6), hy - S(24)), (x + S(9), hy - S(20)), (x, hy - S(15))], mast)
    cv.ground(c((232, 240, 248)), c((210, 222, 238)))
    for i in range(6):
        x, y = noise(i, 23) * cv.w // 256, hy + S(6) + noise(i, 24) * (cv.h - hy - S(8)) // 256
        cv.ell(x, y, S(20), max(1, S(2)), c((196, 212, 234)))
        cv.ell(x + 2, y - 1, S(18), max(1, S(1)), c((255, 255, 255)))
    for i in range(70):                                    # falling snow
        x, y = noise(i, 25) * cv.w // 256, noise(i, 26) * cv.h // 256
        cv.rect(x, y, x + 1 + (i % 4 == 0), y + 1 + (i % 4 == 0), (255, 255, 255) if cv.mood != 'n' else (220, 228, 255))


def endor(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky(); cv.lights()
    farT = mix(c((106, 72, 56)), cv.sky_at(hy * 0.6), 0.6)
    for fx, fw in ((0.33, 0.02), (0.45, 0.03), (0.56, 0.02), (0.62, 0.025), (0.9, 0.02)):
        cv.rect(X(fx), 0, X(fx) + max(2, X(fw)), hy, farT)
    under = mix(c((44, 90, 52)), cv.sky_at(hy), 0.3)
    for x in range(0, cv.w, max(4, S(6))):
        cv.ell(x, hy + 1, S(6), S(4) + noise(x, 81) % max(1, S(5)), under)
    cv.ground(c((74, 106, 58)), c((56, 84, 44)))
    bark, barkD, barkL = c((138, 76, 52)), c((92, 48, 34)), c((174, 108, 74))
    for x0, fw in ((0.22, 0.08), (0.88, 0.1)):
        a, ww = X(x0), X(fw)
        cv.rect(a, 0, a + ww, hy + S(3), bark)
        cv.rect(a, 0, a + ww // 4, hy + S(3), barkD)
        cv.rect(a + ww * 3 // 4, 0, a + ww * 3 // 4 + max(1, ww // 6), hy + S(3), barkL)
        for g in range(ww // 4):
            gx = a + 2 + g * 4
            for y in range((g * 13) % 20, hy, S(18)):
                cv.rect(gx, y, gx + 1, y + S(11), barkD)
        cv.poly([(a - ww // 3, hy + S(4)), (a, hy - ww // 2), (a, hy + S(4))], barkD)
        cv.poly([(a + ww + ww // 3, hy + S(4)), (a + ww, hy - ww // 2), (a + ww, hy + S(4))], bark)
    plank, plankD = c((168, 122, 76)), c((108, 74, 44))
    wall, thatch, thatchD = c((154, 108, 64)), c((184, 150, 88)), c((136, 106, 58))
    for dx0, dx1, dy, hx in ((0.18, 0.40, 0.55, 0.34), (0.80, 1.0, 0.7, 0.93)):
        y = int(hy * dy)
        cv.rect(X(dx0), y, X(dx1), y + max(2, S(3)), plank)
        cv.rect(X(dx0), y + max(2, S(3)), X(dx1), y + max(3, S(4)), plankD)
        cx, r = X(hx), S(7)
        cv.rect(cx - r, y - r, cx + r, y, wall)
        cv.poly([(cx - r - 2, y - r + 1), (cx + r + 2, y - r + 1), (cx, y - 2 * r - 3)], thatch)
        cv.poly([(cx - r - 2, y - r + 1), (cx, y - 2 * r - 3), (cx - r // 3, y - r + 1)], thatchD)
        cv.rect(cx - 1, y - r + 2, cx + 2, y, (255, 176, 72) if cv.mood == 'n' else c((58, 38, 22)))
    y0 = int(hy * 0.55)
    for x in range(X(0.40), X(0.56)):                         # rope bridge
        t = (x - X(0.40)) / max(1, X(0.16))
        y = y0 + int(S(6) * math.sin(t * math.pi))
        cv.rect(x, y, x + 1, y + 2, plank if x % 3 else plankD)
        cv.rect(x, y - S(4), x + 1, y - S(4) + 1, c((122, 90, 54)))
    for i in range(16):                                       # ferns
        x, y = noise(i, 61) * cv.w // 256, hy + S(2) + noise(i, 62) % max(1, S(10))
        for a in (-1, 0, 1):
            cv.d.line([(x, y), (x + a * S(5), y - S(5))], fill=c((70, 140, 70)) if a else c((110, 176, 80)))
    cv.rect(X(0.6), hy + S(8), X(0.76), hy + S(13), c((106, 70, 44)))
    cv.rect(X(0.62), hy + S(7), X(0.69), hy + S(8), c((92, 154, 70)))
    if cv.mood == 'n':
        for i in range(12):
            x, y = noise(i, 71) * cv.w // 256, int(hy * 0.6) + noise(i, 72) % max(1, (cv.h - hy) // 2 + hy // 3)
            cv.rect(x, y, x + 2, y + 2, (240, 255, 150))


def mustafar(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky(); cv.lights()
    lava, lavaH, lavaD = (255, 112, 24), (255, 216, 80), (192, 48, 16)
    far = mix(c((58, 38, 40)), cv.sky_at(hy - S(10)), 0.3)
    step = max(6, S(10))
    for x in range(-step, cv.w + step, step):
        h = S(8) + noise(x // step + 30, 11) % max(1, S(14))
        if noise(x // step + 30, 12) % 6 == 0:
            h += S(20)
        cv.poly([(x - step // 2, hy), (x + step // 2, hy - h), (x + step + step // 2, hy)], far)
    cv.rect(0, hy - 2, cv.w, hy, mix(far, lava, 0.3))
    cv.ground(c((58, 42, 42)), c((40, 30, 32)))
    basalt, basaltL = c((46, 34, 38)), c((74, 54, 56))
    a, b = X(0.02), X(0.26)
    cv.poly([(a, hy + 1), (a, hy - S(42)), (a + (b - a) // 3, hy - S(50)), (b, hy - S(40)), (b + S(10), hy + 1)], basalt)
    cv.rect(a + (b - a) // 2, hy - S(40), b, hy + 1, basaltL)
    cv.rect(b, hy - S(36), b + max(3, S(6)), hy + 1, lavaD)
    for i in range(5):
        y = hy - S(36) + i * S(7)
        cv.rect(b + 1, y, b + max(2, S(4)), y + S(4), lavaH if i % 2 else lava)
    cv.ell(b + S(3), hy + 1, S(12), S(3), lava)
    metal, metalD, metalL = c((90, 88, 96)), c((52, 50, 58)), c((132, 128, 136))
    fa, fb = X(0.70), X(0.96)
    for x in range(fa + S(4), fb, max(4, S(10))):
        cv.rect(x, hy - S(22), x + max(1, S(2)), hy + 1, metalD)
    cv.rect(fa, hy - S(34), fb, hy - S(21), metal)
    cv.rect(fa, hy - S(34), fb, hy - S(32), metalL)
    cv.rect(fa + S(10), hy - S(44), fa + S(36), hy - S(33), metal)
    for kk in range(6):
        x = fa + S(4) + kk * (fb - fa - S(8)) // 6
        cv.rect(x, hy - S(28), x + max(2, S(3)), hy - S(26), lavaH if cv.mood == 'n' else lava)
    cv.d.line([(fa, hy - S(30)), (X(0.58), hy - S(12))], fill=metalD, width=max(1, S(2)))
    for x in range(X(0.36), cv.w):                              # the lava river
        t = (x - X(0.36)) / max(1, cv.w - X(0.36))
        y = hy + S(3) + int(t * S(12) + S(3) * math.sin(x / max(1.0, S(18))))
        ww = S(4) + int(t * S(7))
        cv.rect(x, y, x + 1, y + ww, lavaD)
        cv.rect(x, y + 1, x + 1, y + ww - 1, lava)
        cv.rect(x, y + ww // 2, x + 1, y + ww // 2 + 1, lavaH)
    for i in range(30):
        x, y = noise(i, 15) * cv.w // 256, noise(i, 16) * cv.h // 256
        cv.rect(x, y, x + 1, y + 1, lavaH if i % 3 == 0 else c((110, 100, 104)))


def coruscant(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky(); cv.lights()
    haze = cv.sky_at(hy - S(16))
    night = cv.mood == 'n'

    def towers(seed, hmin, hmax, wmin, wmax, col, colD, win, gap, skip=(0, 0), cap=None):
        x = -(noise(seed, 3) % 10)
        i = 0
        while x < cv.w:
            ww = S(wmin) + noise(i, seed) % max(1, S(wmax - wmin))
            hh = S(hmin) + noise(i, seed + 1) % max(1, S(hmax - hmin))
            if cap and x + ww > X(cap[0]) and x < X(cap[1]):
                hh = min(hh, S(cap[2]))
            if x + ww > X(skip[0]) and x < X(skip[1]):
                x += ww + S(gap); i += 1; continue
            y = hy - hh
            cv.rect(x, y, x + ww, hy, col)
            cv.rect(x, y, x + ww // 3, hy, colD)
            if noise(i, seed + 2) % 3 == 0 and hh > S(30):
                cv.rect(x + ww // 2, y - S(8), x + ww // 2 + 1, y, colD)
                if night:
                    cv.rect(x + ww // 2, y - S(9), x + ww // 2 + 2, y - S(8), (255, 64, 64))
            if win:
                for wy in range(y + 3, hy - 2, max(3, S(4))):
                    for wx in range(x + 2, x + ww - 1, 3):
                        if noise(wx * 7 + wy, seed + 4) % (3 if night else 7) == 0:
                            cv.rect(wx, wy, wx + 1, wy + 1, win)
            x += ww + S(gap); i += 1

    cap = (0.62, 0.92, 40) if cv.w > 200 else None
    towers(21, 20, 66, 8, 18, mix(c((140, 150, 176)), haze, 0.55), mix(c((116, 124, 152)), haze, 0.55),
           mix((255, 216, 144), haze, 0.4) if night else None, 2, cap=cap)
    lane(cv, int(hy - S(36)), 1, 9, S(3), haze, 0.5)
    dome, domeL, domeD = c((184, 188, 200)), c((224, 228, 236)), c((128, 132, 148))
    cx = X(0.28)
    cv.rect(cx - S(20), hy - S(12), cx + S(20), hy, domeD)
    cv.dome(cx, hy - S(12), S(26), S(11), dome, domeL)
    towers(37, 30, 100, 12, 22, c((92, 100, 124)), c((68, 74, 94)), (255, 224, 152) if night else c((156, 196, 228)), 14,
           skip=(0.18, 0.40), cap=cap)
    lane(cv, int(hy - S(20)), -1, 7, S(5), haze, 0.15)
    lane(cv, int(hy - S(8)), 1, 6, S(7), haze, 0.0)
    cv.ground(c((138, 146, 158)), c((112, 120, 134)))
    cv.rect(0, hy, cv.w, hy + max(1, S(2)), c((240, 192, 48)))
    for x in range(2, cv.w, max(8, S(20))):
        cv.rect(x, hy - S(6), x + max(1, S(2)), hy, c((80, 84, 96)))
    cv.rect(0, hy - S(6), cv.w, hy - S(5), c((80, 84, 96)))
    seam = mix(c((138, 146, 158)), (48, 52, 64), 0.33)
    for y in range(hy + S(12), cv.h, max(6, S(14))):
        cv.rect(0, y, cv.w, y + 1, seam)
    cv.d.ellipse([X(0.6), hy + S(18), X(0.9), hy + S(32)], outline=c((224, 176, 48)))


def lane(cv, y, d, n, ln, haze, hz):
    cars = [(232, 80, 64), (240, 208, 80), (232, 232, 240), (80, 144, 224), (96, 192, 128)]
    for i in range(n):
        x = (i * cv.w // n + noise(i, y) % 20) % (cv.w + 20) - 10
        yy = y + noise(i, y + 1) % 3 - 1
        cv.rect(x, yy, x + ln, yy + max(2, ln // 3), mix(cv.c(cars[(i + y) % 5]), haze, hz))
        if cv.mood == 'n':
            hx = x + ln if d > 0 else x - 1
            cv.rect(hx, yy, hx + 1, yy + 1, (255, 255, 208))


def korriban(cv):
    c, hy, S, X = cv.c, cv.hy, cv.S, cv.X
    cv.sky(); cv.lights()
    haze = cv.sky_at(hy - S(10))
    wall, wallD = mix(c((160, 74, 52)), haze, 0.25), mix(c((112, 48, 36)), haze, 0.25)
    farW = mix(wall, haze, 0.5)
    for x in range(0, cv.w, 2):
        h = S(8) + noise(x // 2, 41) % max(1, S(5))
        cv.rect(x, hy - h, x + 2, hy, farW)
    for x in range(0, X(0.42), 2):
        h = S(58) - (x * S(40)) // max(1, X(0.42)) + noise(x // 2, 42) % max(1, S(4))
        cv.rect(x, hy - h, x + 2, hy, wallD if x < X(0.08) else wall)
    for x in range(X(0.84), cv.w, 2):
        h = S(36) + (x - X(0.84)) * S(30) // max(1, cv.w - X(0.84))
        cv.rect(x, hy - h, x + 2, hy, wallD if x < X(0.87) else wall)
    carve, carveD = c((196, 140, 108)), c((124, 72, 56))
    a = X(0.12)
    cv.rect(a, hy - S(40), a + S(34), hy + 1, carveD)
    cv.rect(a + S(3), hy - S(37), a + S(31), hy + 1, carve)
    cv.rect(a + S(7), hy - S(32), a + S(27), hy + 1, carveD)
    cv.poly([(a, hy - S(40)), (a + S(34), hy - S(40)), (a + S(17), hy - S(48))], carve)
    glow = (200, 32, 48) if cv.mood == 'n' else c((90, 20, 28))
    cv.rect(a + S(10), hy - S(28), a + S(24), hy + 1, glow)
    cv.rect(X(0.9), hy - S(26), X(0.9) + S(14), hy + 1, carveD)
    cv.rect(X(0.9) + S(3), hy - S(21), X(0.9) + S(11), hy + 1, glow)
    st, stD, stL = c((140, 108, 100)), c((84, 60, 58)), c((176, 144, 128))
    for fx, hh in ((0.44, 34), (0.70, 32)):
        cx, h = X(fx), S(hh)
        w = h * 2 // 5
        cv.rect(cx - w // 2 - 2, hy - S(5), cx + w // 2 + 3, hy + 1, stD)
        cv.poly([(cx - w // 2, hy - S(5)), (cx + w // 2, hy - S(5)), (cx, hy - h + h // 5)], st)
        cv.poly([(cx, hy - h + h // 5), (cx + w // 2, hy - S(5)), (cx + w // 5, hy - S(5))], stL)
        cv.ell(cx, hy - h + h // 8, max(2, w // 4), max(2, h // 8), st)
        cv.rect(cx - max(1, w // 10), hy - h + h // 10, cx + max(1, w // 10) + 1, hy - h + h // 10 + max(1, h // 8), stD)
    for fx in (0.38, 0.78):                                   # braziers
        x = X(fx)
        cv.rect(x - 1, hy - S(8), x + 2, hy + S(2), c((106, 74, 68)))
        cv.rect(x - S(3), hy - S(10), x + S(4), hy - S(8), c((106, 74, 68)))
        cv.poly([(x - S(3), hy - S(10)), (x + S(4), hy - S(10)), (x, hy - S(18))], (255, 106, 32))
        cv.poly([(x - S(1), hy - S(10)), (x + S(2), hy - S(10)), (x, hy - S(15))], (255, 224, 112))
    cv.ground(c((168, 92, 64)), c((140, 72, 50)))
    for i in range(10):
        x, y = noise(i, 47) * cv.w // 256, hy + S(6) + noise(i, 48) * (cv.h - hy - S(8)) // 256
        cv.ell(x, y, S(4), S(2), c((110, 64, 50)))


PAINTERS = {'tatooine': tatooine, 'naboo': naboo, 'hoth': hoth, 'endor': endor,
            'mustafar': mustafar, 'coruscant': coruscant, 'korriban': korriban}


def paint(sector, mood, w, h, horizon=0.74):
    """The world of `sector` ('tatooine' .. 'korriban') in `mood` ('d', 't', 'n') as a w x h RGB image."""
    cv = Canvas(sector, mood, w, h, horizon)
    PAINTERS[sector](cv)
    return cv.im


if __name__ == '__main__':
    out, sector, mood = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (233, 156)
    paint(sector, mood, w, h).save(out)
