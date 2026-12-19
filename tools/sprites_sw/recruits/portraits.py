#!/usr/bin/env python3
"""Boss portraits: 32 x 32 head-and-shoulders pictures of every named boss in
docs/THEME.md, drawn in code -> portraits.h

    python3 tools/sprites_sw/recruits/portraits.py            # write portraits.h
    python3 tools/sprites_sw/recruits/portraits.py --sheet out.png
    python3 tools/sprites_sw/recruits/portraits.py --check    # portraits.h is up to date

The bosses are StarGotchi's own characters (names, faces, gear, colours), one for
every named rung in THEME.md; none is a likeness of a film, game or comic
character. Each portrait is built from a few shared pieces (face, hair, gear,
clothes) and a palette of at most 16 colours, front-facing.

Keys: s skin, S skin shade, z mouth, e eye, E eye light, h hair, H hair shade,
w white of the eye / highlight, c clothes, C clothes shade, t inner / collar,
T its shade, a armour / helmet, A its shade, W shine, v visor, x marking,
y gold / rank, m metal.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

N = 32
OUT = os.path.join(ROOT, 'portraits.h')
INK = '#1b1b25'


class P:
    def __init__(self):
        self.g = [['.'] * N for _ in range(N)]

    def set(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < N and 0 <= y < N:
            self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < N and 0 <= y < N else '.'

    def rect(self, x0, y0, x1, y1, c):          # inclusive
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def ell(self, cx, cy, rx, ry, c, where=None):
        for y in range(N):
            for x in range(N):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    if where is None or where(x, y):
                        self.set(x, y, c)

    def sym(self, pts, c):
        """set (x, y) and its mirror about the centre line (x = 15.5)"""
        for x, y in pts:
            self.set(x, y, c)
            self.set(31 - x, y, c)

    def blit(self, rows, x0=0, y0=0):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch not in '. ':
                    self.set(x0 + i, y0 + j, ch)

    def outline(self):
        out = [r[:] for r in self.g]
        for y in range(N):
            for x in range(N):
                if self.g[y][x] != '.':
                    continue
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < N and 0 <= ny < N and self.g[ny][nx] not in ('.', 'k'):
                        out[y][x] = 'k'
                        break
        self.g = out


# ------------------------------------------------------------------ pieces

def shoulders(p, kind, wide=13):
    """the bust from row 23 down: kind = robe | armor | uniform | flight | suit | cloak"""
    for y in range(23, N):
        w = min(wide, 7 + (y - 23) * 2)
        p.rect(15 - w + 1, y, 16 + w - 1, y, 'c')
        p.set(15 - w + 1, y, 'C')
    if kind == 'robe':                       # the crossed front of a robe over a tunic
        for i in range(8):
            p.set(15 - i // 2, 23 + i, 't')
            p.set(16 + i // 2, 23 + i, 't')
            p.set(14 - i // 2, 23 + i, 'T')
        p.rect(13, 24, 18, 31, 't')
        for i in range(8):
            p.set(16 + i // 2 + 1, 23 + i, 'C')
    elif kind == 'cloak':
        p.rect(13, 23, 18, 31, 'C')
        p.rect(14, 26, 17, 31, 't')
    elif kind == 'armor':
        p.rect(10, 25, 21, 31, 'a')
        for x in range(10, 22):
            p.set(x, 25, 'W' if x > 15 else 'a')
        p.rect(10, 25, 10, 31, 'A')
        p.rect(4, 26, 8, 28, 'a'); p.rect(23, 26, 27, 28, 'a')   # pauldrons
        p.rect(4, 28, 8, 28, 'A'); p.rect(23, 28, 27, 28, 'A')
        p.rect(23, 26, 27, 26, 'W')
        p.rect(12, 29, 19, 29, 'A')
    elif kind == 'uniform':
        p.rect(12, 23, 19, 25, 'c')
        p.rect(12, 23, 19, 23, 'C')
        for y in range(25, N):
            p.set(16, y, 'C')
        p.rect(19, 27, 22, 28, 'y')
    elif kind == 'flight':
        p.rect(12, 23, 19, 24, 't')
        p.rect(9, 26, 11, 31, 't'); p.rect(20, 26, 22, 31, 't')   # vest straps
        p.rect(13, 27, 14, 28, 'm')
    elif kind == 'suit':
        p.rect(13, 23, 18, 24, 'C')
        p.set(15, 25, 'C'); p.set(16, 25, 'C')


def neck(p):
    p.rect(13, 20, 18, 24, 'S')
    p.rect(14, 20, 18, 23, 's')


def face(p, jaw='oval', wide=7.0):
    """the face: rows ~7..22, cols ~9..22"""
    if jaw == 'square':
        p.ell(15.5, 13.5, wide, 7.5, 's')
        p.rect(10, 15, 21, 19, 's')
        p.rect(11, 20, 20, 20, 's'); p.rect(12, 21, 19, 21, 's')
    elif jaw == 'thin':
        p.ell(15.5, 14, wide - 0.6, 8.5, 's')
    else:
        p.ell(15.5, 14, wide, 8.5, 's')
    # shading down the left side and under the chin
    for y in range(N):
        row = [x for x in range(N) if p.get(x, y) == 's']
        if row and 7 <= y <= 22:
            p.set(row[0], y, 'S')
    p.sym([(8, 13), (8, 14), (8, 15)], 's')       # ears
    p.set(8, 15, 'S')
    p.set(15, 16, 'S'); p.set(15, 17, 'S'); p.set(16, 17, 'S')   # nose


def eyes(p, kind='plain', y=13, col='e'):
    if kind == 'plain':
        p.sym([(12, y), (13, y)], 'w')
        p.sym([(13, y)], col)
        p.sym([(11, y - 2), (12, y - 2), (13, y - 2)], 'H')        # brows
    elif kind == 'glow':
        p.sym([(12, y), (13, y)], 'E')
        p.sym([(11, y - 2), (12, y - 2), (13, y - 2)], 'S')
    elif kind == 'narrow':
        p.sym([(12, y), (13, y)], col)
        p.sym([(11, y - 1), (12, y - 1), (13, y - 1), (14, y - 1)], 'S')
    elif kind == 'old':
        p.sym([(12, y), (13, y)], col)
        p.sym([(11, y - 2), (12, y - 2), (13, y - 2)], 'h')
        p.sym([(12, y + 1), (13, y + 1)], 'S')


def mouth(p, kind='plain', y=19):
    if kind == 'plain':
        p.rect(14, y, 17, y, 'z')
    elif kind == 'smile':
        p.rect(14, y, 17, y, 'z'); p.set(13, y - 1, 'z'); p.set(18, y - 1, 'z')
    elif kind == 'frown':
        p.rect(14, y, 17, y, 'z'); p.set(13, y + 1, 'z'); p.set(18, y + 1, 'z')
    elif kind == 'smirk':
        p.rect(14, y, 17, y, 'z'); p.set(18, y - 1, 'z')


def hair(p, style):
    """front-view hair, drawn over the face"""
    top = lambda x, y: y <= 9
    if style == 'short':
        p.ell(15.5, 12, 7.8, 7.0, 'h', top)
        p.sym([(8, 10), (8, 11), (8, 12), (9, 10), (9, 11)], 'h')
        p.sym([(12, 9), (13, 9), (10, 8)], 'H')
    elif style == 'swept':
        p.ell(15.5, 12, 7.8, 7.0, 'h', lambda x, y: y <= 9 or (y <= 10 and x < 15))
        p.sym([(8, 10), (8, 11), (8, 12)], 'h')
        for x in range(10, 21, 3):
            p.set(x, 7, 'H')
    elif style == 'shaggy':
        p.ell(15.5, 12, 8.4, 7.4, 'h', lambda x, y: y <= 10)
        p.sym([(7, 11), (7, 12), (7, 13), (8, 11), (8, 12), (8, 13), (8, 14), (8, 15)], 'h')
        for x in (11, 13, 17, 20):
            p.set(x, 10, 'h'); p.set(x, 11, 'h')
        for x in range(9, 22, 4):
            p.set(x, 7, 'H')
    elif style == 'long':
        p.ell(15.5, 12, 8.4, 7.4, 'h', lambda x, y: y <= 9)
        p.rect(6, 10, 8, 25, 'h'); p.rect(23, 10, 25, 25, 'h')
        p.rect(6, 10, 6, 25, 'H')
        p.sym([(9, 10), (9, 11), (9, 12)], 'h')
        p.set(15, 7, 'H'); p.set(15, 8, 'H')                       # parting
    elif style == 'bob':
        p.ell(15.5, 12, 8.4, 7.4, 'h', lambda x, y: y <= 9)
        p.rect(7, 10, 8, 19, 'h'); p.rect(23, 10, 24, 19, 'h')
        p.rect(7, 10, 7, 19, 'H')
        for x in range(10, 16):
            p.set(x, 10, 'h')
    elif style == 'crown':                   # braids wound round the head
        p.ell(15.5, 12, 7.8, 7.0, 'h', top)
        p.sym([(8, 10), (8, 11), (8, 12)], 'h')
        for x in range(7, 25):
            p.set(x, 6, 'h' if x % 2 else 'H')
            p.set(x, 5, 'H' if x % 2 else 'h')
        p.set(7, 7, 'h'); p.set(24, 7, 'h')
    elif style == 'sidebuns':                # two tails hanging at the sides
        p.ell(15.5, 12, 7.8, 7.0, 'h', top)
        p.sym([(8, 10), (8, 11)], 'h')
        p.ell(6.5, 13, 2.2, 3.2, 'h'); p.ell(25.5, 13, 2.2, 3.2, 'h')
        p.rect(6, 16, 7, 22, 'h'); p.rect(24, 16, 25, 22, 'h')
        p.set(6, 13, 'H'); p.set(25, 13, 'H')
        p.sym([(15, 8)], 'H')
    elif style == 'ponytail':
        p.ell(15.5, 12, 7.8, 7.0, 'h', top)
        p.sym([(8, 10), (8, 11), (8, 12), (8, 13)], 'h')
        p.ell(25.5, 9, 2.0, 2.2, 'h')
        p.rect(25, 10, 26, 18, 'h'); p.set(26, 18, 'H')
    elif style == 'grey':                    # short, combed, receding
        p.ell(15.5, 12, 7.6, 6.6, 'h', lambda x, y: y <= 8)
        p.sym([(8, 9), (8, 10), (8, 11), (8, 12), (9, 9)], 'h')
    elif style == 'wild':                    # an old man's white tufts
        p.sym([(7, 9), (8, 8), (7, 10), (6, 11), (7, 11), (8, 10), (8, 12), (7, 12)], 'h')
        p.sym([(9, 8), (10, 7)], 'h')
    elif style == 'none':
        pass
    else:
        raise ValueError(style)


def beard(p, style):
    if style == 'full':
        for y in range(16, 23):
            for x in range(9, 23):
                if p.get(x, y) in ('s', 'S') and (y >= 18 or x <= 10 or x >= 21):
                    p.set(x, y, 'h')
        p.rect(14, 19, 17, 19, 'z')
        p.rect(12, 23, 19, 23, 'h'); p.rect(13, 24, 18, 24, 'h')
        p.set(13, 18, 'h'); p.set(18, 18, 'h')
    elif style == 'short':
        for y in range(17, 22):
            for x in range(9, 23):
                if p.get(x, y) in ('s', 'S') and (y >= 19 or x <= 10 or x >= 21):
                    p.set(x, y, 'H' if (x + y) % 3 == 0 else 'h')
        p.rect(14, 19, 17, 19, 'z')
    elif style == 'goatee':
        p.rect(13, 18, 18, 18, 'h'); p.rect(14, 20, 17, 21, 'h')
        p.set(13, 19, 'h'); p.set(18, 19, 'h')
    elif style == 'stache':
        p.rect(13, 18, 18, 18, 'h'); p.set(12, 19, 'h'); p.set(19, 19, 'h')
    elif style == 'stubble':
        for y in range(18, 22):
            for x in range(10, 22):
                if p.get(x, y) == 's' and (x + y) % 2 == 0:
                    p.set(x, y, 'S')


def hood(p, deep=False):
    """a hood framing the face: draw AFTER the face and hair"""
    def ring(x, y):
        inside = ((x + 0.5 - 15.5) / 6.6) ** 2 + ((y + 0.5 - (15 if deep else 14)) / 8.2) ** 2 <= 1.0
        return not inside or y < (10 if deep else 8)
    p.ell(15.5, 14, 10.5, 11.5, 'c', ring)
    for y in range(4, 26):
        row = [x for x in range(N) if p.get(x, y) == 'c']
        if row:
            p.set(row[0], y, 'C')
    if deep:
        for x in range(9, 23):
            if p.get(x, 10) == 's':
                p.set(x, 10, 'S')
            if p.get(x, 11) == 's':
                p.set(x, 11, 'S')


def finish(p):
    p.outline()
    return p


# ------------------------------------------------------------------ the bosses
# 28 ORIGINAL characters, one for every named rung in docs/THEME.md (the
# lieutenant and the sector boss of each side's ladder in each sector). Their
# names, faces, gear and colours are StarGotchi's own, in the spirit of the
# Expanded Universe; none is a likeness of a film, game or comic character.

def base(skin_jaw='oval', hair_style='short', eye='plain', mouth_kind='plain', clothes='robe', b=None, wide=7.0):
    p = P()
    shoulders(p, clothes)
    neck(p)
    face(p, skin_jaw, wide)
    eyes(p, eye)
    mouth(p, mouth_kind)
    if b:
        beard(p, b)
    hair(p, hair_style)
    return p


def goggles_up(p, y=8):
    """goggles pushed up on the brow: a strap and two round lenses"""
    p.rect(7, y, 24, y, 'n')
    for cx in (12, 19):
        p.rect(cx - 2, y - 1, cx + 1, y + 1, 'm')
        p.rect(cx - 1, y - 1, cx, y, 'v')
        p.set(cx, y - 1, 'W')


def scarf(p, rows=(21, 24)):
    p.rect(9, rows[0], 22, rows[1], 'n')
    for x in range(9, 23, 3):
        p.set(x, rows[0], 'T')
    p.rect(19, rows[1], 21, rows[1] + 4, 'n')


def gresk(p_):
    p = base('square', 'none', 'narrow', 'frown', 'suit', b='stubble')
    p.ell(15.5, 11, 8.4, 6.0, 't', lambda x, y: y <= 10)       # a sand-coloured head cloth
    p.rect(6, 10, 8, 20, 't'); p.rect(23, 10, 25, 20, 't')
    p.rect(6, 10, 6, 20, 'T')
    goggles_up(p, 9)
    scarf(p)
    p.rect(19, 16, 21, 16, 'x')                                # a scar
    return p


def voss_karrade(p_):
    # a rounded copper helm with a crest, a downward chevron visor, cheek guards
    p = P()
    shoulders(p, 'armor')
    p.rect(13, 21, 18, 24, 'C')
    p.ell(15.5, 13, 8.2, 9.0, 'a', lambda x, y: y <= 21)
    p.rect(8, 8, 8, 20, 'A')
    p.rect(14, 2, 17, 6, 'x')                                  # the crest
    p.rect(14, 2, 14, 6, 'C')
    for i in range(6):                                         # the chevron: two slits meeting low
        p.set(10 + i, 11 + i // 2, 'v'); p.set(11 + i, 11 + i // 2, 'v')
        p.set(21 - i, 11 + i // 2, 'v'); p.set(20 - i, 11 + i // 2, 'v')
    p.rect(9, 17, 12, 20, 'x'); p.rect(19, 17, 22, 20, 'x')    # teal cheek guards
    p.rect(14, 18, 17, 20, 'A')
    for x in (14, 16):
        p.set(x, 19, 'v')
    p.rect(19, 6, 21, 6, 'W'); p.set(22, 7, 'W')
    p.rect(23, 26, 27, 28, 'x')
    return p


def tessa_vaun(p_):
    p = base('thin', 'short', 'plain', 'smile', 'flight')
    for x, y in ((8, 8), (10, 7), (13, 6), (17, 6), (20, 7), (23, 9)):     # curls
        p.set(x, y, 'H')
    p.rect(7, 13, 8, 16, 'm'); p.rect(8, 17, 12, 17, 'm')     # a headset mic
    return p


def darin_kole(p_):
    p = base('square', 'swept', 'plain', 'smirk', 'suit', b='full')
    p.rect(9, 26, 12, 31, 'n'); p.rect(19, 26, 22, 31, 'n')   # leather jacket lapels
    return p


def syla_nox(p_):
    p = base('thin', 'none', 'glow', 'plain', 'armor', wide=6.4)
    p.rect(14, 3, 17, 6, 'h'); p.rect(15, 1, 16, 2, 'h')      # a silver top-knot
    for x, y in ((11, 16), (12, 17), (20, 16), (19, 17), (11, 18), (20, 18)):  # dotted cheek marks
        p.set(x, y, 'x')
    return p


def darth_vexis(p_):
    p = base('thin', 'long', 'glow', 'frown', 'cloak')
    # a bronze half-mask over the left side of the face
    for y in range(9, 21):
        for x in range(8, 16):
            if p.get(x, y) in ('s', 'S', 'E', 'w', 'z', 'H'):
                p.set(x, y, 'm' if x > 9 else 'M')
    p.rect(11, 13, 13, 13, 'E')
    p.rect(10, 16, 14, 16, 'M')
    return p


def kael_ardent(p_):
    return base('oval', 'shaggy', 'plain', 'smile', 'robe')


def nera_ardent(p_):
    p = base('thin', 'ponytail', 'plain', 'smirk', 'flight')
    goggles_up(p, 8)
    return p


def general_hollec(p_):
    p = base('square', 'none', 'narrow', 'frown', 'uniform', b='stache')
    # a fur-trimmed winter cap with ear flaps
    p.ell(15.5, 8, 9.0, 4.6, 'c', lambda x, y: y <= 8)
    p.rect(6, 8, 25, 10, 'n')
    for x in range(6, 26, 2):
        p.set(x, 9, 'T')
    p.rect(6, 10, 8, 16, 'n'); p.rect(23, 10, 25, 16, 'n')
    p.rect(14, 5, 17, 6, 'y')
    return p


def lord_karthos(p_):
    # an angular steel helm: flat brow, tall fin, one red slit, a jutting jaw guard
    p = P()
    shoulders(p, 'armor')
    p.rect(9, 6, 22, 21, 'a')
    for i in range(3):
        p.set(9 + i, 6 + i, '.'); p.set(22 - i, 6 + i, '.')
    p.rect(9, 6, 9, 21, 'A'); p.rect(10, 8, 10, 21, 'A')
    p.rect(15, 0, 16, 7, 'W'); p.rect(15, 0, 15, 7, 'A')     # the fin
    p.rect(10, 12, 21, 13, 'v')
    p.rect(11, 12, 20, 12, 'E')
    p.rect(12, 17, 19, 21, 'A')
    for y in (18, 20):
        p.rect(13, y, 18, y, 'v')
    p.rect(7, 14, 8, 20, 'A'); p.rect(23, 14, 24, 20, 'A')
    p.rect(19, 7, 21, 7, 'W')
    return p


def joran_hale(p_):
    p = base('square', 'grey', 'plain', 'plain', 'suit', b='goatee')
    p.sym([(8, 9), (8, 10), (8, 11), (8, 12)], 'S')          # shaved sides
    return p


def ace_tobin(p_):
    p = base('oval', 'shaggy', 'plain', 'smile', 'flight')
    p.rect(17, 21, 19, 21, 'x')                                # a chin scar
    return p


def cmdr_orlan(p_):
    p = base('square', 'grey', 'old', 'plain', 'uniform', b='short')
    p.rect(8, 25, 11, 26, 'y'); p.rect(20, 25, 23, 26, 'y')   # epaulettes
    return p


def zyra_kesh(p_):
    p = base('thin', 'none', 'glow', 'plain', 'uniform', wide=6.6)
    p.rect(8, 8, 23, 8, 'y')                                   # a silver circlet
    p.set(15, 7, 'y'); p.set(16, 7, 'y'); p.set(15, 6, 'E'); p.set(16, 6, 'E')
    return p


def kyr_dashe(p_):
    p = base('thin', 'long', 'narrow', 'smirk', 'cloak')
    p.rect(19, 10, 19, 15, 'x')                                # a scar through the brow
    return p


def master_elan(p_):
    p = base('thin', 'long', 'plain', 'smile', 'robe')
    scarf(p, (22, 24))
    return p


def vargo(p_):
    p = base('square', 'none', 'plain', 'frown', 'cloak')
    p.rect(8, 11, 23, 14, 't')                                 # a cloth wrapped over the eyes
    for x in range(8, 24, 3):
        p.set(x, 12, 'T')
    p.rect(5, 12, 7, 18, 't')                                  # its loose end
    for x, y in ((12, 7), (15, 6), (19, 7)):                   # ritual dots
        p.set(x, y, 'x')
    return p


def darth_sorrow(p_):
    p = base('square', 'none', 'glow', 'frown', 'cloak')
    # obsidian skin split by cracks that glow like the lava under it
    for (x, y) in [(10, 8), (11, 9), (11, 10), (12, 11), (20, 8), (21, 9), (20, 10), (19, 16), (20, 17),
                   (21, 18), (11, 16), (12, 17), (15, 6), (16, 7), (17, 8), (13, 20), (14, 21), (18, 20)]:
        p.set(x, y, 'x')
    return p


def old_moss(p_):
    p = base('oval', 'none', 'old', 'smile', 'robe', b='full')
    # a wide woven hat
    p.ell(15.5, 9, 13.0, 3.0, 'n', lambda x, y: y <= 10)
    p.ell(15.5, 7, 6.5, 4.0, 'n', lambda x, y: y <= 9)
    for x in range(4, 28, 3):
        p.set(x, 9, 'T')
    return p


def sera_lumen(p_):
    p = base('thin', 'grey', 'plain', 'plain', 'robe')
    for y in range(15, 20):                                    # blue lines down the cheeks
        p.set(11, y, 'x'); p.set(20, y, 'x')
    return p


def iska_vel(p_):
    p = base('thin', 'bob', 'narrow', 'plain', 'uniform')
    p.rect(19, 6, 20, 19, 'W')                                 # a white streak
    p.rect(12, 23, 19, 24, 'x')                                # red collar
    return p


def emperor_khal(p_):
    p = base('thin', 'none', 'glow', 'frown', 'robe', b='full', wide=6.6)
    # a tall gold crown-collar standing up behind the head
    for x in range(4, 28):
        h = 10 - abs(x - 15.5) // 2
        for y in range(int(max(1, h)), 13):
            if p.get(x, y) == '.':
                p.set(x, y, 'y' if (x + y) % 4 else 'T')
    return p


def ria_solari(p_):
    p = base('thin', 'grey', 'plain', 'smirk', 'suit')
    p.rect(23, 13, 23, 16, 'm')                                # an earpiece
    return p


def ava_orin(p_):
    p = base('oval', 'long', 'plain', 'smile', 'robe')
    p.rect(8, 8, 23, 8, 'y')                                   # a gold circlet
    p.set(15, 9, 'x'); p.set(16, 9, 'x')
    return p


def master_zar(p_):
    p = base('square', 'none', 'narrow', 'frown', 'robe', b='goatee')
    p.rect(13, 8, 18, 8, 'x')                                  # a red line across the brow
    return p


def darth_morhal(p_):
    p = base('square', 'none', 'narrow', 'frown', 'armor')
    p.rect(17, 10, 22, 15, 'm')                                # a steel plate round one eye
    p.rect(18, 12, 20, 13, 'E')
    p.set(22, 16, 'm'); p.set(21, 17, 'M')
    p.rect(10, 15, 10, 19, 'x')                                # scars
    p.rect(3, 24, 5, 26, 'W'); p.rect(26, 24, 28, 26, 'W')    # shoulder spikes
    return p


def elder_saya(p_):
    p = base('thin', 'none', 'old', 'plain', 'cloak', wide=6.6)
    for (x, y) in [(11, 17), (20, 17), (12, 19), (19, 19), (11, 15), (20, 15)]:
        p.set(x, y, 'S')
    hood(p, deep=False)
    p.rect(7, 16, 8, 26, 'h')                                  # a long grey braid out of the hood
    return p


def vanthe(p_):
    p = P()
    shoulders(p, 'cloak')
    neck(p)
    face(p, 'oval')
    # a plain white mask with one diagonal slit
    p.ell(15.5, 14, 7.0, 8.5, 'a')
    p.rect(9, 14, 9, 20, 'A')
    for i in range(10):
        p.set(11 + i, 15 - i // 3, 'v')
    p.rect(14, 19, 17, 19, 'A')
    hood(p, deep=False)
    return p


SK_PALE = dict(s='#f0cca8', S='#c89a78', z='#9a5a48')
SK_TAN = dict(s='#d8a070', S='#a87048', z='#7a3e30')
SK_DARK = dict(s='#9a6a48', S='#6e4a30', z='#4a2a1c')
BASE = dict(e='#1b1b25', E='#ffd040', w='#f4f4f4', y='#e8c040', m='#a0a4b0', W='#f0f2f8', v='#14161e', x='#c03030',
            n='#5a4230')

# (panel name <= 12, name as docs/THEME.md writes it, palette overrides, builder)
BOSSES = [
    # Tatooine
    ('GRESK', 'Gresk', dict(SK_TAN, t='#d8c49a', T='#a8946c', c='#6a5a48', C='#4e4234', n='#8a3a2a', m='#c8a050', W='#fff0c0'), gresk),
    ('VOSS KARRADE', 'Voss Karrade', dict(a='#b86a3a', A='#8a4a24', W='#f0b080', x='#3aa098', C='#2a2a30', c='#4a4a52', v='#14161e'), voss_karrade),
    ('TESSA VAUN', 'Tessa Vaun', dict(SK_DARK, h='#1e1814', H='#3a2a20', c='#6a7a4a', C='#4a5834', t='#3a3a30', m='#5a5e6a'), tessa_vaun),
    ('DARIN KOLE', 'Darin Kole', dict(SK_PALE, h='#9a4a24', H='#6a3018', c='#e8e0d0', C='#b8b0a0', n='#6a3a20'), darin_kole),
    # Naboo
    ('SYLA NOX', 'Syla Nox', dict(s='#b8a0d8', S='#8a74ac', z='#4a3a6a', h='#e8e8f0', E='#ff60a0', x='#3a2a5a', a='#3a3448', A='#24202e', W='#7a7090', c='#2a2434', C='#18141e'), syla_nox),
    ('DARTH VEXIS', 'Darth Vexis', dict(s='#a8a8b0', S='#7a7a84', z='#3a2a2a', h='#f0f0f4', H='#c0c0c8', E='#ff3030', m='#b88a40', M='#7a5a24', c='#2a1418', C='#16080c', t='#5a1a1a'), darth_vexis),
    ('KAEL ARDENT', 'Kael Ardent', dict(SK_PALE, h='#e0c070', H='#b0903c', e='#3a6ac8', c='#8a6a4a', C='#6a5036', t='#e0d4b0', T='#b8a884'), kael_ardent),
    ('NERA ARDENT', 'Nera Ardent', dict(SK_PALE, h='#2a2026', H='#16101a', c='#2a8a8a', C='#1c6262', t='#e8e0d0', m='#a0a4b0', n='#3a3a40'), nera_ardent),
    # Hoth
    ('GEN. HOLLEC', 'General Hollec', dict(SK_PALE, h='#6a5a4a', H='#4a3e34', c='#5a5e66', C='#40444a', n='#7a6a5a', T='#a89a88', y='#c8c8d0'), general_hollec),
    ('LORD KARTHOS', 'Lord Karthos', dict(a='#9aa0ac', A='#646a78', W='#e8ecf4', v='#14161e', E='#ff3030', c='#3a3e48', C='#24262e'), lord_karthos),
    ('JORAN HALE', 'Joran Hale', dict(SK_DARK, h='#2a2420', H='#14100c', c='#3a6a44', C='#284a30'), joran_hale),
    ('ACE TOBIN', 'Ace Tobin', dict(SK_PALE, h='#c85a2a', H='#94401c', c='#2a8aa0', C='#1c6274', t='#e8e0d0', m='#a0a4b0', x='#c08870'), ace_tobin),
    # Endor
    ('CMDR ORLAN', 'Commander Orlan', dict(SK_PALE, h='#c8c8cc', H='#9a9aa2', e='#3a3a48', c='#2a3a6a', C='#1c2848', y='#e8c040'), cmdr_orlan),
    ('ZYRA KESH', 'Admiral Zyra Kesh', dict(s='#c8b0d8', S='#9a82ac', z='#5a3a6a', E='#ffc030', c='#3a5a44', C='#284030', y='#d8dce6'), zyra_kesh),
    ('KYR DASHE', 'Kyr Dashe', dict(SK_TAN, h='#1e1814', H='#0e0a08', e='#2a6a5a', c='#3a3434', C='#242020', t='#5a504a'), kyr_dashe),
    ('MASTER ELAN', 'Master Elan', dict(SK_PALE, h='#a8502a', H='#7a3a1c', e='#3a8a5a', c='#e0d4b4', C='#b8a884', t='#8a6a4a', T='#6a5036', n='#4a8a5a'), master_elan),
    # Mustafar
    ('VARGO', 'Vargo', dict(SK_TAN, s='#c89870', t='#5a4a44', T='#3a2e2a', c='#1e1e24', C='#0e0e12', x='#c03030'), vargo),
    ('DARTH SORROW', 'Darth Sorrow', dict(s='#4a464e', S='#2e2a32', z='#14101a', x='#ff8a20', E='#ffb030', c='#3a1810', C='#24100a'), darth_sorrow),
    ('OLD MOSS', 'Old Moss', dict(s='#a8a060', S='#7a7440', z='#4a4424', h='#eceee4', H='#bcbeb0', n='#c8a868', T='#9a7c44', c='#6a5a3a', C='#4e4228', t='#c8b890'), old_moss),
    ('SERA LUMEN', 'Sera Lumen', dict(SK_TAN, h='#d8dce6', H='#a8acb8', e='#3a6ac8', x='#3a7ad0', c='#e8e0c8', C='#c0b494', t='#8aa0c0', T='#6a80a0'), sera_lumen),
    # Coruscant
    ('ISKA VEL', 'Director Iska Vel', dict(SK_PALE, h='#1a1a20', H='#0e0e12', c='#1e1e24', C='#0e0e12', x='#c02a2a', W='#f0f0f4'), iska_vel),
    ('EMPEROR KHAL', 'Emperor Khal', dict(s='#e8dcd0', S='#b4a698', z='#6a4a48', h='#f0f0f4', H='#c8c8d0', E='#c890ff', c='#4a2a6a', C='#30184a', t='#e8c040', T='#a88420', y='#e8c040'), emperor_khal),
    ('RIA SOLARI', 'Ria Solari', dict(SK_PALE, h='#e8e4d8', H='#b8b4a8', e='#3a8a5a', c='#1e1e24', C='#0e0e12'), ria_solari),
    ('AVA ORIN', 'Senator Ava Orin', dict(SK_DARK, h='#1e1410', H='#0e0806', c='#f0f0f4', C='#c8ccd8', t='#3a6ac8', T='#2a4a90', x='#3a6ac8'), ava_orin),
    # Korriban
    ('MASTER ZAR', 'Master Zar', dict(SK_DARK, h='#8a8a8a', H='#5a5a5a', c='#1e1a22', C='#100e14', t='#7a1a22', T='#4a1014', x='#c02a2a'), master_zar),
    ('DARTH MORHAL', 'Darth Morhal', dict(s='#d8c0b0', S='#a8907c', z='#5a3a30', E='#ff3030', m='#9aa0ac', M='#5a5e6a', W='#c8ccd8', a='#2a2a32', A='#1a1a20', c='#3a1418', C='#240c10', x='#8a4a3a'), darth_morhal),
    ('ELDER SAYA', 'Elder Saya', dict(s='#d8b890', S='#a88a68', z='#6a4a3a', e='#5a5a6a', h='#c8c8cc', c='#a88a4a', C='#7a6434', t='#5a4a30'), elder_saya),
    ('VANTHE', 'Vanthe', dict(a='#ecece4', A='#b0b0a8', v='#14161e', c='#5a4a3a', C='#3a3024', t='#2a7a7a', s='#d8b090', S='#a88060'), vanthe),
]


def render(entry):
    name, theme, pal, fn = entry
    p = finish(fn(None))
    palette = dict(BASE)
    palette.update(dict(s='#e0b088', S='#b88060', z='#8a4a40', h='#5a3a24', H='#3a2618', c='#6a5a48', C='#4e4234',
                        t='#d8c8a0', T='#b0a078', a='#8a8c98', A='#5c5e6a', M='#5a5e6a', k=INK))
    palette.update(pal)
    return p.g, palette


def slug(s):
    return ''.join(c if c.isalnum() else '_' for c in s.upper()).strip('_')


def rgb565(h):
    h = h.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (r >> 3) << 11 | (g >> 2) << 5 | (b >> 3)


def emit():
    out = ['// GENERATED by tools/sprites_sw/recruits/portraits.py - do not edit',
           '#pragma once', '#include <stdint.h>', '#include <string.h>', '',
           '// Boss portraits: 32x32 head-and-shoulders, 8bpp indexed with an RGB565 palette',
           '// (at most 16 colours), 0xFF transparent. Original pixel art drawn in code, one',
           '// for every named boss in docs/THEME.md. Draw one exactly as drawAvatar() draws',
           '// an avatar: idx[r * PORTRAIT_PX + c] -> pal[]. portraitFind("VANTHE") looks one up',
           '// by its panel name (the name a ladder shows, 12 characters at most).', '']
    rows = []
    for e in BOSSES:
        g, pal = render(e)
        keys = sorted({c for r in g for c in r if c != '.'})
        if len(keys) > 16:
            raise SystemExit('%s: %d colours, more than 16' % (e[0], len(keys)))
        ix = {k: i for i, k in enumerate(keys)}
        sid = slug(e[0])
        out.append('static const uint16_t PT_%s_PAL[%d] = { %s };' % (sid, len(keys), ', '.join('0x%04X' % rgb565(pal[k]) for k in keys)))
        out.append('static const uint8_t PT_%s_IDX[%d] = {' % (sid, N * N))
        for r in g:
            out.append('  ' + ', '.join('0x%02X' % (0xFF if c == '.' else ix[c]) for c in r) + ',')
        out.append('};')
        out.append('')
        rows.append((sid, e[0], e[1], len(keys)))
    out += ['struct PortraitArt {', '  const uint8_t *idx;', '  const uint16_t *pal;', '  uint8_t palCount;',
            '  const char *name;     // the panel name, <= 12 characters', '  const char *full;     // as docs/THEME.md writes it', '};',
            '#define PORTRAIT_PX %d' % N, '#define PORTRAIT_COUNT %d' % len(rows), '', 'enum PortraitId {']
    for sid, *_ in rows:
        out.append('  PORTRAIT_%s,' % sid)
    out += ['};', '', 'static const PortraitArt PORTRAITS[PORTRAIT_COUNT] = {']
    for sid, name, full, n in rows:
        out.append('  { PT_%s_IDX, PT_%s_PAL, %d, "%s", "%s" },' % (sid, sid, n, name, full))
    out += ['};', '',
            '// The portrait for a boss by its panel name or its full name, or -1.',
            'static inline int portraitFind(const char *name) {',
            '  for (int i = 0; i < PORTRAIT_COUNT; i++)',
            '    if (!strcmp(PORTRAITS[i].name, name) || !strcmp(PORTRAITS[i].full, name)) return i;',
            '  return -1;', '}', '']
    return '\n'.join(out)


def sheet(path, z=6):
    from png import Canvas, text
    from art import hex_rgb
    cols = 7
    cell = N * z + 10
    img = Canvas(cols * cell + 10, ((len(BOSSES) + cols - 1) // cols) * (cell + 14) + 10)
    for i, e in enumerate(BOSSES):
        g, pal = render(e)
        ox, oy = 10 + (i % cols) * cell, 10 + (i // cols) * (cell + 14)
        img.rect(ox, oy, N * z, N * z, (214, 208, 190))
        for y, r in enumerate(g):
            for x, c in enumerate(r):
                if c != '.':
                    img.block(ox + x * z, oy + y * z, z, hex_rgb(pal[c]))
        text(img, ox, oy + N * z + 4, e[0], z=2)
    img.save(path)
    print('sheet ->', path)


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--sheet' in a:
        sheet(a[a.index('--sheet') + 1])
    elif '--check' in a:
        if open(OUT).read() != emit():
            raise SystemExit('portraits.h is stale: run tools/sprites_sw/recruits/portraits.py')
        print('portraits.h up to date')
    else:
        open(OUT, 'w').write(emit())
        print('portraits.h: %d portraits' % len(BOSSES))
