"""The art model: a companion is a palette plus PARTS, each a pixel grid.

Hand-authored species (tools/sprites_sw/species/<slug>.py) and the generated
placeholders (placeholder.py) both produce an `Art`. actions.py then moves the
parts around to make every animation the firmware plays, so an artist draws a
pose once and gets idle, walk, sleep, eat, attack, hurt and the rest for free.

A part grid is a list of equal-length strings; '.' (or ' ') is transparent and
any other character is a key into the palette. Keys are single characters, so
up to ~60 colours per species; the outline key 'k' is added automatically
around the composed silhouette unless the art sets `outline=None`.

Parts and their ROLES (what the actions do to them):
  body      the trunk: bobs when it breathes and walks
  head      rides on the body; dips to eat and nod; can be absent (droids)
  eyes      drawn over the head; swapped for `eyes_closed` to blink and sleep
  eyes_closed
  leg_a / leg_b   alternate on the walk (front pair / back pair, or left / right)
  arm       swings forward on the attack
  tail      wags on idle
  extra     anything else; rides on the body
Every part is placed at (x, y) in a CANVAS x CANVAS canvas, the art facing RIGHT,
feet on row `ground`.
"""

CANVAS = 56          # every frame is this square; ~48 px of art plus room to hop and lunge
GROUND = 52          # the row the feet stand on (room below for nothing; above for a hop)


def hex_rgb(h):
    h = h.lstrip('#')
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


class Part:
    def __init__(self, rows, x=0, y=0, z=0):
        self.rows = [r.replace(' ', '.') for r in rows]
        self.w = max((len(r) for r in self.rows), default=0)
        self.rows = [r.ljust(self.w, '.') for r in self.rows]
        self.h = len(self.rows)
        self.x, self.y, self.z = x, y, z

    def pixels(self):
        for j, row in enumerate(self.rows):
            for i, c in enumerate(row):
                if c != '.':
                    yield self.x + i, self.y + j, c


class Art:
    """palette: {key: '#rrggbb'}; parts: {name: Part}; rare: {key: '#rrggbb'} overrides
    for the "rare paint" variant (absent keys are hue-shifted automatically)."""

    def __init__(self, palette, parts, rare=None, outline='#1b1b25', name=''):
        self.palette = dict(palette)
        self.parts = dict(parts)
        self.rare = dict(rare or {})
        self.outline = outline
        self.name = name
        if outline:
            self.palette.setdefault('k', outline)

    def part(self, name):
        return self.parts.get(name)


# ---------------------------------------------------------------------------
# A tiny raster kit for building parts procedurally (placeholders, and handy for
# artists who prefer shapes to typing grids).

class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [['.'] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if rx > 0 and ry > 0 and ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)):
                self.set(x, y, c)

    def poly(self, pts, c):
        """filled polygon (even-odd scanline)"""
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            yc = y + 0.5
            xs = []
            for i in range(len(pts)):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    self.set(x, y, c)

    def part(self, z=0):
        """crop to the drawn area and return a Part placed where it was drawn"""
        ys = [y for y in range(self.h) if any(c != '.' for c in self.px[y])]
        xs = [x for x in range(self.w) if any(self.px[y][x] != '.' for y in range(self.h))]
        if not ys:
            return Part([], 0, 0, z)
        x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
        rows = [''.join(self.px[y][x0:x1]) for y in range(y0, y1)]
        return Part(rows, x0, y0, z)
