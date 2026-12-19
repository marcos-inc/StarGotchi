"""The droid rig: shared drawing helpers and the animation engine every droid uses.

A droid is a `Rig` (an art.Art the pipeline already understands) whose parts are
named by GROUP: 'head', 'head.eye', 'body', 'body.led', 'arm', 'leg_a', 'fx.bat1'.
A frame moves groups, and a part moves with every group its name starts with,
so 'head.eye' rides on 'head'. On top of that a frame can

  use  = {'head.eye': 'off'}    draw the VARIANT 'head.eye|off' instead of 'head.eye'
  show = ['fx.bat2', ...]       draw these effect parts (anything under 'fx' is hidden
                                unless a frame shows it)
  hide = ['arm', ...]           leave these out

Parts in the 'ground' group (a hover droid's shadow) stay on the ground when
the whole droid bobs. Keys in GLOW (sparks, the charge battery, beeps) are not
outlined, so they read as light rather than as objects.

Reserved palette keys (a line module must not reuse them):
  k outline   x a powered-down eye   s ground shadow
  Q V  the charge battery (frame, bars)       O o  the oil can (body, band)
  J    oil                                    Y W R  sparks (core, white, hot)
  n    beeps and sound waves                  h  a hurt eye flash
"""
import math

from art import Art, Grid, Part, CANVAS, GROUND
import actions

IDLE, WALKL, WALKR, SLEEP, EAT, HURT, ATTACK, POSE, HOP, NOD, BREATH, SIT = range(12)

KIT_PALETTE = {
    'x': '#3a4150', 's': '#23232c',
    'Q': '#d4dae6', 'V': '#5ef07a',
    'O': '#c94a36', 'o': '#f2d24a', 'J': '#f0b040',
    'Y': '#fff27a', 'W': '#ffffff', 'R': '#ff7a3c',
    'n': '#9fe8ff', 'h': '#ffd0c8',
}
GLOW = set('sQVJYWRn')


# ---------------------------------------------------------------------------
# frames

def D(ms, all=(0, 0), use=None, show=(), hide=(), off=None, **groups):
    """One frame. Group offsets come as keywords (head=(0, 1)) or, for dotted
    names, in off={'head.eye': (1, 0)}."""
    o = dict(off or {})
    o.update(groups)
    return {'ms': ms, 'all': all, 'use': dict(use or {}), 'show': set(show), 'hide': set(hide),
            'off': o}


def with_(fr, **kw):
    """A copy of frame fr with extra uses/shows/offsets merged in."""
    out = {'ms': fr['ms'], 'all': fr['all'], 'use': dict(fr['use']), 'show': set(fr['show']),
           'hide': set(fr['hide']), 'off': dict(fr['off'])}
    out['use'].update(kw.pop('use', {}))
    out['show'] |= set(kw.pop('show', ()))
    out['hide'] |= set(kw.pop('hide', ()))
    if 'all' in kw:
        out['all'] = kw.pop('all')
    if 'ms' in kw:
        out['ms'] = kw.pop('ms')
    for g, v in kw.items():
        a = out['off'].get(g, (0, 0))
        out['off'][g] = (a[0] + v[0], a[1] + v[1])
    return out


# ---------------------------------------------------------------------------
# the rig

class Rig(Art):
    """recipes: {action id: [frame, ...]} for all 12 actions (WALKL may be left
    out: it is WALKR mirrored). glow: extra palette keys to leave un-outlined."""

    def __init__(self, palette, parts, recipes, rare=None, name='', glow=''):
        pal = dict(KIT_PALETTE)
        pal.update(palette)
        rare = dict(rare or {})
        for k in KIT_PALETTE:            # effects keep their colours in the rare paint
            rare.setdefault(k, KIT_PALETTE[k])
        super().__init__(pal, parts, rare=rare, name=name)
        self.recipes = recipes
        self.glow = GLOW | set(glow)
        names = set(parts)
        self.bases = {n.split('|')[0] for n in names}
        self.variants = {n for n in names if '|' in n}

    def visible(self, name, fr):
        base, _, var = name.partition('|')
        if base in fr['hide']:
            return False
        want = fr['use'].get(base)
        if var:
            return want == var
        if want and (base + '|' + want) in self.variants:
            return False
        if base.split('.')[0] == 'fx':
            return base in fr['show']
        return True

    def offset(self, name, fr):
        base = name.split('|')[0]
        segs = base.split('.')
        ax, ay = fr['all']
        if segs[0] == 'ground':
            ay = 0
        dx, dy = ax, ay
        for i in range(1, len(segs) + 1):
            g = '.'.join(segs[:i])
            ox, oy = fr['off'].get(g, (0, 0))
            dx += ox
            dy += oy
        return dx, dy

    def compose(self, fr, mirror=False):
        g = [['.'] * CANVAS for _ in range(CANVAS)]
        for name, p in sorted(self.parts.items(), key=lambda kv: kv[1].z):
            if not self.visible(name, fr):
                continue
            dx, dy = self.offset(name, fr)
            for x, y, c in p.pixels():
                xx, yy = x + dx, y + dy
                if 0 <= xx < CANVAS and 0 <= yy < CANVAS:
                    g[yy][xx] = c
        if self.outline:
            out = [row[:] for row in g]
            for y in range(CANVAS):
                for x in range(CANVAS):
                    if g[y][x] != '.':
                        continue
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < CANVAS and 0 <= ny < CANVAS:
                            c = g[ny][nx]
                            if c != '.' and c != 'k' and c not in self.glow:
                                out[y][x] = 'k'
                                break
            g = out
        if mirror:
            g = [row[::-1] for row in g]
        return g

    def frames_for(self, action, recipes=None):
        rec = dict(self.recipes)
        if recipes:
            rec.update(recipes)
        if action == WALKL:
            return [(self.compose(fr, mirror=True), fr['ms']) for fr in rec[WALKR]]
        return [(self.compose(fr), fr['ms']) for fr in rec[action]]


# ---------------------------------------------------------------------------
# drawing helpers (on art.Grid, float coordinates welcome)

def new():
    return Grid(CANVAS, CANVAS)


def P(g, z):
    return g.part(z)


def ramp_key(ramp, t):
    """t in 0..1 across a ramp of keys (light -> dark)"""
    i = int(t * len(ramp))
    return ramp[max(0, min(len(ramp) - 1, i))]


def cyl(g, x0, y0, x1, y1, ramp):
    """an upright cylinder/box lit from the left: columns step through the ramp"""
    x0, x1, y0, y1 = int(round(x0)), int(round(x1)), int(round(y0)), int(round(y1))
    w = max(1, x1 - x0)
    for x in range(x0, x1):
        k = ramp_key(ramp, (x - x0 + 0.5) / w)
        for y in range(y0, y1):
            g.set(x, y, k)


def ball(g, cx, cy, rx, ry, ramp, light=(-0.45, -0.5)):
    """a shaded ellipse lit from the top left; ramp light -> dark"""
    lx, ly = cx + light[0] * rx, cy + light[1] * ry
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            px, py = x + 0.5, y + 0.5
            if ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0:
                d = math.hypot((px - lx) / rx, (py - ly) / ry) / 1.6
                g.set(x, y, ramp_key(ramp, d))


def dome(g, cx, base_y, rx, ry, ramp):
    """the top half of a shaded ellipse sitting on row base_y"""
    lx, ly = cx - 0.4 * rx, base_y - 0.7 * ry
    for y in range(int(base_y - ry) - 1, int(base_y)):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            px, py = x + 0.5, y + 0.5
            if ((px - cx) / rx) ** 2 + ((py - base_y) / ry) ** 2 <= 1.0:
                d = math.hypot((px - lx) / rx, (py - ly) / ry) / 1.5
                g.set(x, y, ramp_key(ramp, d))


def line(g, x0, y0, x1, y1, c, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / max(1, n)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for a in range(w):
            for b in range(w):
                g.set(int(round(x)) + a - w // 2, int(round(y)) + b - w // 2, c)


def stamp(g, x, y, rows):
    """hand-typed pixel rows; '.' or ' ' is transparent"""
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c not in '. ':
                g.set(x + i, y + j, c)


def recolour(part, mapping, z=None):
    """a copy of a Part with keys remapped ('*' maps every key not listed)"""
    rows = [''.join(c if c == '.' else mapping.get(c, mapping.get('*', c)) for c in r) for r in part.rows]
    return Part(rows, part.x, part.y, part.z if z is None else z)


def shifted(part, dx, dy):
    return Part(part.rows, part.x + dx, part.y + dy, part.z)


def eye_set(parts, eye, off_keys='x', hurt_key='h'):
    """the eye part plus the variants every recipe uses: off (powered down),
    hurt (a white-hot flash) and look (glancing back for a beat)."""
    parts['head.eye'] = eye
    parts['head.eye|off'] = recolour(eye, {'*': off_keys})
    parts['head.eye|hurt'] = recolour(eye, {'*': hurt_key})
    parts['head.eye|look'] = shifted(eye, -1, 0)


# ---------------------------------------------------------------------------
# shared effects: charge battery (sleep), oil can (eat), sparks (hurt), beeps (pose)

def fx_battery(parts, x, y):
    """a little charge icon above the head, 8 x 5, filling bar by bar"""
    for n in range(4):
        g = new()
        stamp(g, x, y, ['QQQQQQQ.', 'Q.....QQ', 'Q.....QQ', 'QQQQQQQ.'])
        for b in range(n):
            g.rect(x + 1 + b * 2, y + 1, x + 2 + b * 2, y + 3, 'V')
        parts['fx.bat%d' % n] = P(g, 9)


def fx_oil(parts, px, py):
    """an oil can that comes in above the port (px, py), tips and pours"""
    # on a tall droid there is no room above the head: the can comes in lower and
    # beside it, so it never leaves the canvas (or a hop's headroom)
    low = max(0, 3 - (py - 13))
    px += 3 if low else 0
    g = new()
    stamp(g, px + 4, py - 13 + low, ['..oo..', '.OOOO.', 'OOOOOOk', 'OooooO.', 'OOOOOO.', 'OOOOOO.'])
    stamp(g, px + 2, py - 12 + low, ['k', '.k'])
    parts['fx.can_up'] = P(g, 9)
    g = new()     # tipped towards the droid, spout down-left over the port
    stamp(g, px + 1, py - 11 + low, ['.....OO..', '...OOOOO.', '.OOooOOOO', 'kOOooOOOO', '.k.OOOOO.', '....OO...'])
    parts['fx.can_tilt'] = P(g, 9)
    for n, drops in enumerate(([(0, -6), (0, -4)], [(0, -5), (0, -2)], [(0, -6), (0, -3), (0, -1)])):
        g = new()
        for dx, dy in drops:
            if dy - 1 >= -6 + low:
                g.set(px + 1 + dx, py + dy, 'J')
        if not any(c != '.' for row in g.px for c in row):
            g.set(px + 1, py - 1, 'J')
        parts['fx.drip%d' % (n + 1)] = P(g, 9)


def fx_sparks(parts, x, y):
    g = new()
    stamp(g, x - 2, y - 2, ['..Y..', '.YWY.', 'YWWWY', '.YWY.', '..Y..'])
    g.set(x + 3, y - 3, 'R'); g.set(x - 3, y + 2, 'R')
    parts['fx.spark1'] = P(g, 10)
    g = new()
    stamp(g, x - 3, y - 3, ['R.....R', '.Y...Y.', '...W...', '.Y...Y.', 'R.....R'])
    parts['fx.spark2'] = P(g, 10)


def fx_beeps(parts, x, y):
    """sound waves coming off the head: one arc, then two"""
    g = new()
    stamp(g, x, y, ['n.', '.n', '.n', 'n.'])
    parts['fx.beep1'] = P(g, 9)
    g = new()
    stamp(g, x, y - 1, ['n..n.', '.n..n', '.n..n', '.n..n', 'n..n.'])
    parts['fx.beep2'] = P(g, 9)


def fx_all(parts, top, port, hit):
    fx_battery(parts, top[0] - 4, top[1] - 6)
    fx_oil(parts, *port)
    fx_sparks(parts, *hit)
    fx_beeps(parts, top[0] + 6, top[1] - 2)


# ---------------------------------------------------------------------------
# the standard recipes

def recipes(hover=0, sink=0, atk=('fx.atk1', 'fx.atk2'), lunge=4, walk_arm=True,
            eat_head=(1, 1), hop_show=(), walk_show=()):
    """All 12 actions for a droid. hover: how far it floats (it bobs instead of
    stepping, and lands to sleep); sink: how far it settles when powered down."""
    R = {}
    bob = (lambda d: (0, d)) if hover else (lambda d: (0, 0))
    R[IDLE] = [D(320), D(320, all=bob(-1), use={'head.eye': 'look'}),
               D(260, all=bob(-1), use={'head.eye': 'look', 'body.led': 'off'}),
               D(140, use={'head.eye': 'off'}), D(320, use={'body.led': 'off'})]
    if hover:
        R[WALKR] = [D(150, all=(0, -1), leg_a=(-1, 0), leg_b=(-1, 0), show=walk_show),
                    D(150, all=(0, -2), leg_a=(-1, 0)),
                    D(150, all=(0, -1), leg_b=(1, 0), show=walk_show), D(150, leg_a=(1, 0), leg_b=(1, 0))]
    else:
        arm = (lambda d: {'arm': (d, 0)}) if walk_arm else (lambda d: {})
        R[WALKR] = [D(140, leg_a=(1, -1), body=(0, -1), head=(0, -1), arm=(-1, -1) if walk_arm else (0, -1), show=walk_show),
                    D(140),
                    D(140, leg_b=(1, -1), body=(0, -1), head=(0, -1), arm=(1, -1) if walk_arm else (0, -1), show=walk_show),
                    D(140)]
    off = {'head.eye': 'off', 'body.led': 'off'}
    sl = (0, sink)
    R[SLEEP] = [D(650, all=sl, head=(0, 1), use=off, show=['fx.bat0']),
                D(650, all=sl, head=(0, 1), use=off, show=['fx.bat1']),
                D(650, all=sl, head=(0, 1), use=off, show=['fx.bat2']),
                D(650, all=sl, head=(0, 1), use=off, show=['fx.bat3']),
                D(450, all=sl, head=(0, 1), use=off)]
    eh = eat_head
    R[EAT] = [D(220, show=['fx.can_up']),
              D(180, head=eh, show=['fx.can_tilt', 'fx.drip1']),
              D(180, head=eh, show=['fx.can_tilt', 'fx.drip2'], use={'head.eye': 'look'}),
              D(180, head=eh, show=['fx.can_tilt', 'fx.drip3']),
              D(180, head=(0, 0), show=['fx.can_tilt']),
              D(260, all=bob(-1), show=['fx.beep1'])]
    R[HURT] = [D(110, all=(-3, 0), use={'head.eye': 'hurt'}, show=['fx.spark1']),
               D(110, all=(-2, -1 if hover else 0), use={'head.eye': 'hurt'}, show=['fx.spark2']),
               D(140, all=(-1, 0), use={'head.eye': 'off'}), D(120)]
    R[ATTACK] = [D(120, all=(-2, 0), arm=(-1, 0)),
                 D(90, all=(lunge, 0), arm=(2, -1), head=(1, 0), show=[atk[0]]),
                 D(110, all=(lunge - 1, 0), arm=(1, 0), show=[atk[1]]),
                 D(150, all=(1, 0))]
    R[POSE] = [D(300, all=(0, -1), arm=(1, -2), show=['fx.beep1']),
               D(300, all=(0, -1), arm=(1, -2), show=['fx.beep2'], use={'body.led': 'off'})]
    lift = -2 - hover // 2
    R[HOP] = [D(90, all=(0, 1)), D(90, all=(0, lift - 2), leg_a=(0, 1), leg_b=(0, 1), show=hop_show),
              D(110, all=(0, lift - 4), leg_a=(0, 1), leg_b=(0, 1), show=hop_show),
              D(90, all=(0, lift - 2), show=hop_show), D(90)]
    R[NOD] = [D(140), D(140, head=(0, 1)), D(140, head=(0, 2), use={'head.eye': 'look'}), D(140, head=(0, 1))]
    R[BREATH] = [D(320), D(320, body=(0, -1), head=(0, -1)),
                 D(480, body=(0, -1), head=(0, -1), use={'body.led': 'off'}), D(320, head=(0, -1))]
    if hover:
        R[SIT] = [D(420, all=(0, sink), use={'body.led': 'off'}), D(420, all=(0, sink))]
    else:
        R[SIT] = [D(420, all=(0, 2), leg_a=(0, -2), leg_b=(0, -2)),
                  D(420, all=(0, 2), leg_a=(0, -2), leg_b=(0, -2), use={'body.led': 'off'})]
    return R


def ground_shadow(parts, cx, w):
    g = new()
    g.rect(cx - w // 2, GROUND - 1, cx + w // 2, GROUND, 's')
    g.rect(cx - w // 2 + 2, GROUND, cx + w // 2 - 2, GROUND + 1, 's')
    parts['ground.shadow'] = P(g, 0)
