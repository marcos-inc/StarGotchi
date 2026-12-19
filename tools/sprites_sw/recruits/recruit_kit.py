"""The recruit figure kit: one call builds a whole posed recruit as an art.Art.

Every recruit module in this folder is a short description handed to figure():

    figure(size='L', head='HUMAN_LONG', outfit='robe', weapon='saber',
           colors=dict(s='#c08860', r='#6a4a30', ...), rare=dict(r='#f0f0f0', ...))

  size     'S' (stage 1: child), 'M' (teen), 'L' (adult), 'XL' (master/lord).
           The head stays the same size and the body grows under it, so a line
           reads as one person growing up, chibi to tall.
  head     a key into heads.HEADS (species, hair, hood or helmet).
  outfit   tunic | robe | cloak | armor | uniform | parka | fur | wrap
  weapon   none | saber | dsaber (double) | pistol | rifle | bowcaster | pike |
           knife | pad (a datapad) | sling
  gear     extras: 'cape', 'jetpack', 'tabard', 'bandolier', 'pauldron',
           'sash', 'rank', 'pouch', 'collar', 'gloves', 'kneepads', 'boots_tall'
  colors   the palette (see DEFAULTS for every key)
  rare     the "rare paint": colours that change. Everything not named stays as
           it is, so skin and eyes never get hue-shifted into something odd.

Parts follow art.py's roles so actions.py animates them: body, head (+eyes and
eyes_closed), arm (the weapon arm, swings on the attack), leg_a / leg_b, tail
(a cape: sways on idle), 'head#back' (lekku, braids and hood falls: ride with
the head but draw behind the body) and 'extra#...' (back arm, jetpack: ride
with the body).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from art import Art, Part, Grid, CANVAS, GROUND   # noqa: E402
from recruit_heads import HEADS                   # noqa: E402
from actions import F, SLEEP, ATTACK, POSE, SIT   # noqa: E402

# A recruit holds a weapon, so a few of the generic recipes read better redone:
# it lowers the weapon to sleep and sit, and the attack is a raise-and-strike
# rather than a lunge. Every recruit module exports this as its ACTIONS.
ACTIONS = {
    SLEEP: [F(700, all=(0, 3), arm=(-1, 4), head=(0, 1), shut=True, fold=True),
            F(700, all=(0, 3), arm=(-1, 4), body=(0, 1), head=(0, 2), shut=True, fold=True)],
    SIT: [F(400, all=(0, 2), arm=(0, 2), fold=True), F(400, all=(0, 2), arm=(0, 2), head=(0, 1), fold=True)],
    ATTACK: [F(120, all=(-1, 0), arm=(-1, -2)), F(90, all=(3, 0), arm=(3, 2), head=(1, 0)),
             F(110, all=(3, 0), arm=(2, 3), head=(1, 1)), F(140)],
    POSE: [F(300, all=(0, -1), head=(0, -1), arm=(1, -3)), F(300, head=(0, -1), arm=(1, -3))],
}

CX = 26              # the body's centre column: a little left, so the weapon has room in front

SIZES = {
    #     leg  torso-h  torso-w  upper arm
    'S': dict(leg=6, th=10, tw=10, ua=4, blade=7),
    'M': dict(leg=8, th=12, tw=11, ua=5, blade=10),
    'L': dict(leg=10, th=14, tw=12, ua=6, blade=13),
    'XL': dict(leg=11, th=15, tw=14, ua=6, blade=14),
}

DEFAULTS = dict(
    s='#e0b088', S='#b88060', z='#8a4a40',            # skin, its shade, mouth
    h='#5a3a24', H='#3a2618',                         # hair
    e='#1b1b25', E='#ffffff',                         # eyes
    t='#d8c8a0', T='#b0a078',                         # tunic / under-suit
    r='#7a5434', R='#58391f',                         # robe / outer layer
    p='#6a5a48', P='#4e4234',                         # trousers
    b='#3a2a22', B='#5a4436',                         # boots and gloves
    n='#4a3426', y='#e8c040',                         # belt, gold / rank
    a='#b8bcc8', A='#848a9c', W='#eef0f6',            # armour
    v='#1e2230', V='#8ad0ff',                         # visor
    c='#a83a2c', C='#7a2a22',                         # accent (cape, sash, trim)
    m='#c8ccd4', M='#5c6070',                         # metal
    L='#40a0ff', l='#e8f8ff',                         # blade glow and core
    f='#8a5a34', F='#5e3c22',                         # fur
    x='#2a1a20',                                      # markings
    o='#efe6cc', O='#b8ac8c',                         # horns
)


def _put(g, x, y, c):
    if 0 <= x < CANVAS and 0 <= y < CANVAS:
        g[y][x] = c


class Layer:
    """A CANVAS-sized scratch grid that becomes a Part."""

    def __init__(self):
        self.g = Grid(CANVAS, CANVAS)

    def set(self, x, y, c):
        self.g.set(int(x), int(y), c)

    def rect(self, x0, y0, x1, y1, c):
        """inclusive of x0..x1-1, y0..y1-1"""
        self.g.rect(x0, y0, x1, y1, c)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1):
            self.set(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1):
            self.set(x, y, c)

    def blit(self, rows, x0, y0, keep_dots=True):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch not in '. ':
                    self.set(x0 + i, y0 + j, ch)

    def get(self, x, y):
        if 0 <= x < CANVAS and 0 <= y < CANVAS:
            return self.g.px[y][x]
        return '.'

    def part(self, z):
        return self.g.part(z)


def _geom(size):
    d = dict(SIZES[size])
    d['legTop'] = GROUND - d['leg']
    d['tBot'] = d['legTop'] + 2                 # the torso overlaps the hips
    d['tTop'] = d['tBot'] - d['th']
    d['x0'] = CX - d['tw'] // 2
    d['x1'] = d['x0'] + d['tw']                 # exclusive
    d['hx'] = CX - 6                            # head grid's left column
    d['hy'] = d['tTop'] - 12                    # head grid's top row
    d['belt'] = d['tTop'] + int(d['th'] * 0.62)
    return d


# ---------------------------------------------------------------- legs

def legs(G, outfit, gear):
    la, lb = Layer(), Layer()
    top, bot = G['legTop'], GROUND
    boot = 2 if G['leg'] <= 6 else 3
    if 'boots_tall' in gear:
        boot = G['leg'] - 2
    w = 3 if G['leg'] <= 6 else 4
    trousers = {'fur': ('f', 'F'), 'armor': ('t', 'T'), 'parka': ('p', 'P')}.get(outfit, ('p', 'P'))
    # front leg (leg_a): a touch right of centre; back leg (leg_b) left and in shade
    fx = CX
    bx = CX - w
    for x in range(fx, fx + w):
        la.vline(x, top, bot - boot, trousers[0])
    la.set(fx + w - 1, top + 1, trousers[1]) if outfit != 'fur' else None
    for x in range(bx, bx + w):
        lb.vline(x, top, bot - boot, trousers[1])
    bootc = 'f' if outfit == 'fur' else 'b'
    bootS = 'F' if outfit == 'fur' else 'B'
    la.rect(fx, bot - boot, fx + w + 1, bot, bootc)      # the front foot points forward
    la.hline(fx, fx + w, bot - boot, bootS)
    lb.rect(bx, bot - boot, bx + w + 1, bot, bootc)
    if 'kneepads' in gear or outfit == 'armor':
        la.rect(fx, top + 1, fx + w, top + 3, 'a')
        la.set(fx + w - 1, top + 1, 'W')
        lb.rect(bx, top + 1, bx + w, top + 3, 'A')
    if outfit == 'fur':
        for x in range(fx, fx + w + 1, 2):
            la.set(x, bot - 1, 'F')
    return la.part(1), lb.part(1)   # under the body, so robes cover them


# ---------------------------------------------------------------- torso

def torso(G, outfit, gear):
    body = Layer()
    x0, x1, t0, t1 = G['x0'], G['x1'], G['tTop'], G['tBot']
    th, tw, belt = G['th'], G['tw'], G['belt']
    hem = GROUND - (2 if G['leg'] <= 8 else 3)

    def block(c, shade, xa=x0, xb=x1, ya=t0, yb=t1):
        body.rect(xa, ya, xb, yb, c)
        body.vline(xa, ya, yb, shade)
        body.set(xa, ya, '.')               # rounded shoulders
        body.set(xb - 1, ya, '.')

    if outfit in ('tunic', 'wrap'):
        block('t', 'T')
        # crossed front: the two lapels meet in a V
        for i in range(min(4, th // 3)):
            body.set(CX + 1 + i, t0 + i, 'T')
            body.set(CX + 3 - i if i < 2 else CX + 1, t0 + i, 'T') if outfit == 'tunic' else None
        if outfit == 'wrap':                    # a rough sash across the chest
            for i in range(tw):
                body.set(x0 + i, t0 + 1 + i * (belt - t0 - 1) // tw, 'c')
        body.hline(x0, x1, belt, 'n')
        body.hline(x0, x1, belt + 1, 'n') if th >= 12 else None
        body.set(CX + 2, belt, 'y')
        # a short skirt to the knee
        body.rect(x0, belt + 1 + (th >= 12), x1 + 1, t1 + 1, 't')
        body.vline(x0, belt + 1, t1 + 1, 'T')
    elif outfit in ('robe', 'cloak'):
        # under-tunic visible down the front
        block('t', 'T')
        body.hline(x0, x1, belt, 'n')
        body.set(CX + 2, belt, 'y')
        # the robe: falls from the shoulders, open at the front, to the ankle
        flare = 2 if outfit == 'robe' else 3
        for y in range(t0, hem):
            k = max(0, (y - belt)) * flare // max(1, hem - belt)
            back_w = (tw // 2 - 1 if outfit == 'robe' else tw - 3) + k
            for x in range(x0 - k, x0 - k + back_w):
                body.set(x, y, 'R' if x == x0 - k else 'r')
            if y >= belt or outfit == 'cloak':
                # front panel, open in a narrow slit
                for x in range(x1 - 2, x1 + k // 2 + 1):
                    body.set(x, y, 'r')
                for x in range(x0 - k + back_w, x1 - 2):
                    body.set(x, y, 't' if y < belt + 3 and outfit == 'robe' else ('T' if outfit == 'robe' else 'R'))
        if outfit == 'robe':
            body.hline(x0 + tw // 2 - 1, x1 - 2, belt, 'n')
            # a lapel line
            for i in range(3):
                body.set(x1 - 3 - i, t0 + 1 + i, 'r')
        body.set(x0, t0, '.')
        body.set(x1 - 1, t0, '.')
    elif outfit == 'armor':
        block('t', 'T')
        # chest plate, shoulders to the waist
        body.rect(x0 + 1, t0 + 1, x1 - 1, belt - 1, 'a')
        body.vline(x0 + 1, t0 + 1, belt - 1, 'A')
        body.hline(x0 + 2, x1 - 1, t0 + 1, 'W')
        body.set(x1 - 2, t0 + 2, 'W')
        body.hline(x0 + 2, x1 - 2, (t0 + belt) // 2 + 1, 'A')      # the plate's seam
        body.hline(x0, x1, belt, 'n')
        body.set(x0 + 2, belt, 'm')
        body.set(x1 - 3, belt, 'm')
        # cod and thigh plates
        body.rect(x0 + 1, belt + 1, x1 - 1, t1, 't')
        body.rect(CX - 1, belt + 1, CX + 2, belt + 3, 'A')
    elif outfit == 'uniform':
        block('t', 'T')
        body.hline(x0 + 2, x1 - 2, t0, 'T')                       # high collar
        body.set(CX + 1, t0 + 1, 'T')
        body.vline(CX + 1, t0 + 1, belt, 'T')                     # the tunic's front seam
        body.hline(x0, x1, belt, 'n')
        body.set(CX + 2, belt, 'm')
        body.rect(x0, belt + 1, x1, t1, 'p')
        body.vline(x0, belt + 1, t1, 'P')
    elif outfit == 'parka':
        body.rect(x0 - 1, t0, x1 + 1, t1, 't')
        body.vline(x0 - 1, t0, t1, 'T')
        for y in range(t0 + 3, t1, 3):                            # quilting
            body.hline(x0, x1, y, 'T')
        body.vline(CX + 2, t0 + 1, t1, 'T')                       # zip
        body.hline(x0 - 1, x1 + 1, belt, 'n')
        body.set(x0 + 1, belt + 1, 'n'); body.set(x0 + 2, belt + 1, 'n')
        body.set(x0 - 1, t0, '.'); body.set(x1, t0, '.')
    elif outfit == 'fur':
        body.rect(x0, t0, x1, t1, 'f')
        body.vline(x0, t0, t1, 'F')
        for y in range(t0, t1):                                   # shag
            for x in range(x0 + 1, x1):
                if (x * 3 + y * 5) % 7 == 0:
                    body.set(x, y, 'F')
        body.set(x0, t0, '.'); body.set(x1 - 1, t0, '.')
    else:
        raise ValueError('unknown outfit ' + outfit)

    # ---- gear on the body
    if 'tabard' in gear:                     # Jedi tabards: two strips down the front
        body.vline(x1 - 4, t0 + 1, belt, 'T')
        body.vline(x1 - 5, t0 + 1, belt, 'T')
    if 'sash' in gear:
        body.hline(x0, x1, belt, 'c')
        body.hline(x0, x1, belt - 1, 'C')
        body.vline(x0 + 1, belt, belt + 4, 'c')
    if 'bandolier' in gear:
        for i in range(belt - t0):
            x = x1 - 2 - i * (tw - 2) // max(1, belt - t0)
            body.set(x, t0 + i, 'n')
            body.set(x + 1, t0 + i, 'n')
            if i % 3 == 1:
                body.set(x, t0 + i, 'm')
    if 'rank' in gear:
        body.rect(x1 - 5, t0 + 2, x1 - 2, t0 + 3, 'y')
        body.set(x1 - 5, t0 + 3, 'c'); body.set(x1 - 3, t0 + 3, 'V')
    if 'collar' in gear:
        body.hline(x0 - 1, x1 + 1, t0, 'c')
        body.hline(x0, x1, t0 + 1, 'C')
    if 'pouch' in gear:
        body.rect(x0 + 1, belt + 1, x0 + 3, belt + 3, 'n')
    return body.part(2)


# ---------------------------------------------------------------- arms

def sleeve_keys(outfit):
    return {'robe': ('r', 'R'), 'cloak': ('r', 'R'), 'fur': ('f', 'F'), 'armor': ('t', 'T'),
            'parka': ('t', 'T')}.get(outfit, ('t', 'T'))


def arms(G, outfit, gear, weapon):
    """(front arm Layer, back arm Layer, hand position)"""
    fa, ba = Layer(), Layer()
    x0, x1, t0 = G['x0'], G['x1'], G['tTop']
    ua = G['ua']
    sl, sh = sleeve_keys(outfit)
    hand = 'f' if outfit == 'fur' else ('b' if 'gloves' in gear or outfit == 'armor' else 's')
    wide = outfit in ('robe', 'cloak')
    # front: shoulder, upper arm down, forearm forward, hand
    ax = x1 - 3
    fa.rect(ax, t0 + 1, ax + 3, t0 + 1 + ua, sl)
    fa.vline(ax, t0 + 2, t0 + 1 + ua, sh)
    fy = t0 + ua - 1                       # forearm rows fy, fy+1
    fa.rect(ax + 1, fy, x1 + 2, fy + 2 + (1 if wide else 0), sl)
    if wide:                               # the robe's bell sleeve
        fa.hline(ax + 1, x1 + 2, fy + 2, sh)
    hx, hy = x1 + 2, fy
    fa.rect(hx, hy, hx + 2, hy + 2, hand)
    if 'pauldron' in gear or outfit == 'armor':
        fa.rect(ax - 1, t0, ax + 4, t0 + 2, 'a')
        fa.hline(ax, ax + 4, t0, 'W')
    # back arm: hangs at the far side, a shade darker
    bx = x0 - 2
    ba.rect(bx, t0 + 1, bx + 3, t0 + ua + 3, sh)
    ba.rect(bx, t0 + ua + 3, bx + 2, t0 + ua + 5, 'F' if outfit == 'fur' else ('B' if hand == 'b' else 'S'))
    return fa, ba, (hx, hy)


def draw_weapon(fa, G, weapon, hx, hy):
    blade = G['blade']
    if weapon in ('saber', 'saber_s'):
        # hilt in the fist, blade raised forward at a steep angle
        fa.vline(hx + 1, hy - 1, hy + 4, 'm')
        fa.set(hx + 1, hy + 3, 'M')
        fa.set(hx + 1, hy - 1, 'M')
        # a straight blade: a white core with the colour either side, rounded tip
        x, y = hx + 1, hy - 2
        for i in range(blade):
            fa.set(x, y - i, 'l')
            fa.set(x - 1, y - i, 'L')
            fa.set(x + 1, y - i, 'L')
        fa.set(x, y - blade, 'L')
    elif weapon == 'dsaber':
        # a double-bladed hilt held upright: one blade up, one down
        fa.vline(hx + 1, hy - 2, hy + 4, 'm')
        fa.set(hx + 1, hy - 2, 'M'); fa.set(hx + 1, hy + 3, 'M')
        fa.set(hx, hy + 1, 'M'); fa.set(hx + 2, hy + 1, 'M')
        up = blade - 1
        for i in range(up):
            fa.set(hx + 1, hy - 3 - i, 'l')
            fa.set(hx + 2, hy - 3 - i, 'L')
            fa.set(hx, hy - 3 - i, 'L') if i < up - 1 else None
        down = min(blade - 3, GROUND - 1 - (hy + 4))
        for i in range(down):
            fa.set(hx + 1, hy + 4 + i, 'l')
            fa.set(hx + 2, hy + 4 + i, 'L')
            fa.set(hx, hy + 4 + i, 'L') if i < down - 1 else None
    elif weapon == 'pistol':
        fa.rect(hx + 1, hy - 1, hx + 6, hy + 1, 'M')
        fa.hline(hx + 2, hx + 6, hy - 1, 'm')
        fa.set(hx + 6, hy - 1, 'M')
        fa.set(hx + 1, hy + 1, 'M')
    elif weapon in ('rifle', 'bowcaster'):
        fa.rect(hx - 2, hy, hx + 9, hy + 2, 'M')
        fa.hline(hx - 1, hx + 9, hy, 'm')
        fa.rect(hx - 4, hy + 1, hx - 1, hy + 3, 'n')       # stock
        fa.set(hx + 9, hy, 'M')
        fa.set(hx + 3, hy - 1, 'M'); fa.set(hx + 4, hy - 1, 'M')   # sight
        fa.set(hx + 3, hy + 2, 'M')
        if weapon == 'bowcaster':
            fa.vline(hx + 8, hy - 3, hy + 5, 'n')
            fa.set(hx + 7, hy - 3, 'n'); fa.set(hx + 7, hy + 4, 'n')
            fa.set(hx + 9, hy - 1, 'y'); fa.set(hx + 9, hy + 2, 'y')
    elif weapon == 'pike':
        top = G['hy'] - 4
        fa.vline(hx + 2, top + 3, GROUND, 'n')
        fa.vline(hx + 2, top, top + 3, 'W')
        fa.set(hx + 1, top + 2, 'm'); fa.set(hx + 3, top + 2, 'm')
        fa.set(hx + 2, top - 1, 'W')
        fa.set(hx + 2, hy + 4, 'y')
    elif weapon == 'knife':
        fa.set(hx + 2, hy + 1, 'M')
        for i in range(4):
            fa.set(hx + 2 + i, hy - i, 'W' if i else 'm')
    elif weapon == 'pad':
        fa.rect(hx + 1, hy - 3, hx + 5, hy + 1, 'v')
        fa.rect(hx + 2, hy - 2, hx + 4, hy, 'V')
    elif weapon == 'sling':
        fa.vline(hx + 2, hy - 3, hy + 1, 'n')
        fa.set(hx + 1, hy - 3, 'n'); fa.set(hx + 3, hy - 3, 'n')
        fa.set(hx + 1, hy - 4, 'n'); fa.set(hx + 3, hy - 4, 'n')
    elif weapon == 'none':
        pass
    else:
        raise ValueError('unknown weapon ' + weapon)


# ---------------------------------------------------------------- head

def head_parts(G, hname):
    h = HEADS[hname]
    rows = h['rows']
    for r in rows:
        if len(r) > 14:
            raise ValueError('%s: row wider than 14: %r' % (hname, r))
    hx, hy = G['hx'], G['hy'] - h.get('dy', 0)
    head = Layer()
    head.blit(rows, hx, hy)
    parts = {'head': head.part(4)}
    if 'back' in h:
        b = h['back']
        back = Layer()
        back.blit(b['rows'], hx + b['dx'], hy + b['dy'])
        parts['head#back'] = back.part(b.get('z', 0))
    eyes, shut = Layer(), Layer()
    for (ex, ey, kind) in h['eyes']:
        x, y = hx + ex, hy + ey
        if kind == 'dot':
            eyes.vline(x, y, y + 2, 'e')
            shut.hline(x - 1, x + 1, y + 1, 'e')
        elif kind == 'glow':
            eyes.vline(x, y, y + 2, 'E')
            eyes.set(x, y + 1, 'e')
            shut.hline(x - 1, x + 1, y + 1, 'e')
        elif kind == 'big':
            eyes.rect(x, y, x + 2, y + 3, 'e')
            eyes.set(x + 1, y, 'E')
            shut.hline(x, x + 2, y + 1, 'e')
            shut.hline(x, x + 2, y + 2, 'e')
        elif kind == 'visor':
            eyes.set(x, y, 'V')
            eyes.set(x + 1, y, 'V')
            shut.set(x, y, 'v')
    parts['eyes'] = eyes.part(6)
    parts['eyes_closed'] = shut.part(6)
    return parts


# ---------------------------------------------------------------- extras behind

def cape(G, outfit):
    c = Layer()
    x0, t0 = G['x0'], G['tTop']
    hem = GROUND - 2
    for y in range(t0, hem):
        k = (y - t0) * 4 // max(1, hem - t0)
        c.hline(x0 - 2 - k, x0 + 3, y, 'c')
        c.set(x0 - 2 - k, y, 'C')
    for x in range(x0 - 5, x0 + 3, 2):
        c.set(x, hem - 1, 'C')
    return c.part(0)


def jetpack(G):
    j = Layer()
    x0, t0 = G['x0'], G['tTop']
    j.rect(x0 - 4, t0, x0 + 1, t0 + 9, 'a')
    j.vline(x0 - 4, t0, t0 + 9, 'A')
    j.hline(x0 - 3, x0 + 1, t0, 'W')
    j.set(x0 - 2, t0 - 1, 'm'); j.set(x0 - 2, t0 - 2, 'c')   # a little rocket cone
    j.rect(x0 - 4, t0 + 9, x0 - 1, t0 + 11, 'M')
    return j.part(0)


# ---------------------------------------------------------------- the figure

def figure(size, head, outfit, weapon='none', gear=(), colors=None, rare=None, name=''):
    G = _geom(size)
    gear = set(gear)
    parts = {}
    parts['body'] = torso(G, outfit, gear)
    parts['leg_a'], parts['leg_b'] = legs(G, outfit, gear)
    fa, ba, (hx, hy) = arms(G, outfit, gear, weapon)
    draw_weapon(fa, G, weapon, hx, hy)
    parts['arm'] = fa.part(5)
    parts['extra#backarm'] = ba.part(1)
    parts.update(head_parts(G, head))
    if 'cape' in gear:
        parts['tail'] = cape(G, outfit)
    if 'jetpack' in gear:
        parts['extra#jet'] = jetpack(G)
    pal = dict(DEFAULTS)
    pal.update(colors or {})
    # the rare paint: only what the recruit names changes
    rp = dict(pal)
    rp.update(rare or {})
    a = Art(pal, parts, rare=rp, name=name)
    return a
