#!/usr/bin/env python3
"""StarGotchi's sprite pipeline: code-drawn art -> the firmware's TPK2 sprites.

  python3 tools/sprites_sw/build.py                 # every companion -> tools/sdcard/mons/
  python3 tools/sprites_sw/build.py 7 33            # just these dex numbers
  python3 tools/sprites_sw/build.py --pack          # ...then thumbs.bin and web/sprites-<sector>.pak
  python3 tools/sprites_sw/build.py --sheet out.png # a contact sheet of every companion (needs Pillow)

For each companion it takes the hand-authored art in species/<slug>.py if there
is one, else the generated placeholder (placeholder.py), renders every action
(actions.py) and writes:

  pNNN.bin   the normal paint
  psNNN.bin  the "rare paint" (the old shiny): the art's `rare` colours, or a hue swap

in the existing TPK2 format that sdmon.cpp reads (see write_tpk2), so the
firmware loader is unchanged. Then make_thumbs.py builds thumbs.bin from the
idle frames and the packer writes one web/sprites-<sector>.pak per sector.

A species module (species/<slug>.py, slug = the name lower-cased with
non-alphanumerics as _) defines:
  ART      an art.Art (or a function make(d) returning one)
  ACTIONS  optional {action id: [actions.F(...), ...]} to override a recipe
"""
import colorsys
import importlib.util
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)

from sw_data import DEX, AFFINITIES, LINES, SECTORS, regions   # noqa: E402
import art as artmod                                          # noqa: E402
import actions                                                 # noqa: E402
import placeholder                                             # noqa: E402

OUT = os.path.join(TOOLS, 'sdcard', 'mons')
WEB = os.path.join(TOOLS, '..', 'web')
SPECIES_DIR = os.path.join(HERE, 'species')
# Class art folders, searched after species/: (folder, source label). A folder's
# own helpers (files starting with _) are importable from its species modules.
ART_DIRS = [(os.path.join(HERE, 'droids'), 'droids')]
for _dir, _src in ART_DIRS:
    sys.path.insert(0, _dir)
placeholder.AFF_HEX.update({a[0]: a[1] for a in AFFINITIES})


def slug(name):
    return ''.join(c.lower() if c.isalnum() else '_' for c in name)


def line_len(d):
    L = LINES[d['line']]
    return len(L['stages']) + (1 if 'branch' in L else 0) + len(next(iter(L.get('cont', {}).values()), []))


def load_art(num):
    """(Art, recipe overrides, source) for dex number num."""
    d = DEX[num - 1]
    path = os.path.join(SPECIES_DIR, slug(d['name']) + '.py')
    src = 'species'
    for _dir, _src in ART_DIRS:
        if not os.path.exists(path) and os.path.exists(os.path.join(_dir, slug(d['name']) + '.py')):
            path, src = os.path.join(_dir, slug(d['name']) + '.py'), _src
    if os.path.exists(path):
        spec = importlib.util.spec_from_file_location('species_' + slug(d['name']), path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        a = mod.ART if hasattr(mod, 'ART') else mod.make(d)
        return a, getattr(mod, 'ACTIONS', None), src
    return placeholder.make(d, line_len(d)), None, 'placeholder'


def rgb565(r, g, b):
    return (r >> 3) << 11 | (g >> 2) << 5 | (b >> 3)


def rare_palette(a):
    """The rare paint: the art's own `rare` overrides, otherwise every colour
    but the outline and the eyes turned ~150 degrees round the hue wheel."""
    out = {}
    for k, h in a.palette.items():
        if k in a.rare:
            out[k] = a.rare[k]
        elif k in ('k', 'e', 'E', 'g'):
            out[k] = h
        else:
            r, g, b = [v / 255 for v in artmod.hex_rgb(h)]
            hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
            hh = (hh + 0.42) % 1.0
            ss = min(1.0, ss * 1.15 + 0.05)
            out[k] = '#%02x%02x%02x' % tuple(int(v * 255) for v in colorsys.hls_to_rgb(hh, ll, ss))
    return out


def render_all(a, overrides):
    """{action id: [(grid, ms), ...]} for every firmware action."""
    return {aid: actions.frames_for(a, aid, overrides) for aid in range(len(actions.ACTION_NAMES))}


def write_tpk2(path, acts, palette):
    """TPK2 (sdmon.cpp): "TPK2", u8 nActs, u16 palCount, u16 pal[], then per
    action u8 id, u8 w, u8 h, u8 nFrames, u16 ms[n], u8 idx[w*h*n] (0xFF clear)."""
    keys = sorted({c for frames in acts.values() for g, _ in frames for row in g for c in row if c != '.'})
    missing = [k for k in keys if k not in palette]
    if missing:
        raise ValueError('palette has no colour for %s' % missing)
    idx = {k: i for i, k in enumerate(keys)}
    with open(path, 'wb') as f:
        f.write(b'TPK2')
        f.write(struct.pack('<BH', len(acts), len(keys)))
        for k in keys:
            f.write(struct.pack('<H', rgb565(*artmod.hex_rgb(palette[k]))))
        for aid in sorted(acts):
            frames = acts[aid]
            w = h = artmod.CANVAS
            f.write(struct.pack('<4B', aid, w, h, len(frames)))
            f.write(struct.pack('<%dH' % len(frames), *[ms for _, ms in frames]))
            for g, _ in frames:
                f.write(bytes(0xFF if c == '.' else idx[c] for row in g for c in row))


def build(nums):
    os.makedirs(OUT, exist_ok=True)
    srcs = {'species': 0, 'placeholder': 0}
    for n in nums:
        a, ov, src = load_art(n)
        srcs[src] = srcs.get(src, 0) + 1
        acts = render_all(a, ov)
        write_tpk2(os.path.join(OUT, 'p%03d.bin' % n), acts, a.palette)
        write_tpk2(os.path.join(OUT, 'ps%03d.bin' % n), acts, rare_palette(a))
    print('sprites: %d companions (%d hand-drawn, %d placeholder) -> %s'
          % (len(nums), len(nums) - srcs['placeholder'], srcs['placeholder'], os.path.normpath(OUT)))
    # the parts crate a droid arrives in (droids/crate.py): shared, rides in every pack
    import crate
    crate.write(os.path.join(OUT, 'crate.bin'))


def pack():
    """thumbs.bin, then one .pak per sector (the TPAK format web/index.html reads)."""
    import subprocess
    subprocess.check_call([sys.executable, os.path.join(TOOLS, 'make_thumbs.py')])
    subprocess.check_call([sys.executable, os.path.join(TOOLS, 'pack_bundle.py')])


def sheet(path):
    from PIL import Image
    cols, cell, z = 10, artmod.CANVAS, 2
    rows = (len(DEX) + cols - 1) // cols
    im = Image.new('RGB', (cols * cell * z, rows * cell * z), (242, 239, 225))
    for n in range(1, len(DEX) + 1):
        a, ov, _ = load_art(n)
        g, _ms = actions.frames_for(a, actions.IDLE, ov)[0]
        ox, oy = ((n - 1) % cols) * cell * z, ((n - 1) // cols) * cell * z
        for y, row in enumerate(g):
            for x, c in enumerate(row):
                if c != '.':
                    col = artmod.hex_rgb(a.palette[c])
                    for dy in range(z):
                        for dx in range(z):
                            im.putpixel((ox + x * z + dx, oy + y * z + dy), col)
    im.save(path)
    print('sheet ->', path)


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--sheet' in args:
        sheet(args[args.index('--sheet') + 1])
        sys.exit(0)
    nums = [int(x) for x in args if x.isdigit()] or list(range(1, len(DEX) + 1))
    build(nums)
    if '--pack' in args:
        pack()
