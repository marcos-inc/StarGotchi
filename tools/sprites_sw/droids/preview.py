#!/usr/bin/env python3
"""Previews of the droid art, with no Pillow needed (plain zlib PNG and a tiny GIF writer).

  python3 tools/sprites_sw/droids/preview.py OUTDIR

writes into OUTDIR:
  droids-sheet.png        every droid's idle pose, normal paint and rare paint, by line
  droids-actions-<line>.png  each droid of a line doing all 12 actions (every frame)
  droids-anim.gif         every droid cycling through its actions, animated
  crate.png               the parts crate's unpacking stages
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build                       # noqa: E402  (puts droids/ on the path)
import actions                     # noqa: E402
from art import CANVAS, hex_rgb    # noqa: E402
import crate                       # noqa: E402

BG = (34, 38, 52)          # a dusk sky, so dark outlines still read
CELL_BG = (46, 52, 70)


def png(path, w, h, px):
    raw = b''.join(b'\x00' + bytes(v for p in px[y * w:(y + 1) * w] for v in p) for y in range(h))

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


class Canvas:
    def __init__(self, w, h, bg=BG):
        self.w, self.h = w, h
        self.px = [bg] * (w * h)

    def rect(self, x0, y0, w, h, c):
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[y * self.w + x] = c

    def blit(self, grid, pal, ox, oy, z):
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if c != '.':
                    self.rect(ox + x * z, oy + y * z, z, z, hex_rgb(pal[c]))


def droid_nums():
    return [i + 1 for i, d in enumerate(build.DEX) if d['cls'] == 'droid']


def lines():
    out = {}
    for n in droid_nums():
        out.setdefault(build.DEX[n - 1]['line'], []).append(n)
    return list(out.values())


def sheet(path, z=3):
    L = lines()
    cols = max(len(l) for l in L) * 2
    cw = CANVAS * z + 6
    c = Canvas(cols * cw + 6, len(L) * cw + 6)
    for r, nums in enumerate(L):
        for i, n in enumerate(nums):
            a, ov, _ = build.load_art(n)
            g = actions.frames_for(a, actions.IDLE, ov)[0][0]
            for k, pal in enumerate((a.palette, build.rare_palette(a))):
                x = 6 + (i * 2 + k) * cw
                c.rect(x, 6 + r * cw, CANVAS * z, CANVAS * z, CELL_BG)
                c.blit(g, pal, x, 6 + r * cw, z)
    png(path, c.w, c.h, c.px)


def action_strips(outdir, z=2):
    for nums in lines():
        rows = []
        for n in nums:
            a, ov, _ = build.load_art(n)
            for aid in range(12):
                rows.append((a, [g for g, _ in actions.frames_for(a, aid, ov)]))
        cols = max(len(f) for _, f in rows)
        cw = CANVAS * z + 2
        c = Canvas(cols * cw + 2, len(rows) * cw + 2)
        for r, (a, frames) in enumerate(rows):
            for i, g in enumerate(frames):
                c.rect(2 + i * cw, 2 + r * cw, CANVAS * z, CANVAS * z, CELL_BG)
                c.blit(g, a.palette, 2 + i * cw, 2 + r * cw, z)
        name = build.slug(build.DEX[nums[0] - 1]['name']).split('_mk')[0]
        png(os.path.join(outdir, 'droids-actions-%s.png' % name), c.w, c.h, c.px)


# --- GIF (LZW, global palette) ------------------------------------------------

def _lzw(data, min_code):
    clear, eoi = 1 << min_code, (1 << min_code) + 1
    size = min_code + 1
    table = {bytes([i]): i for i in range(clear)}
    nxt = eoi + 1
    out, bits, nbits = bytearray(), 0, 0

    def emit(code):
        nonlocal bits, nbits
        bits |= code << nbits
        nbits += size
        while nbits >= 8:
            out.append(bits & 255)
            bits >>= 8
            nbits -= 8
    emit(clear)
    w = b''
    for b in data:
        wc = w + bytes([b])
        if wc in table:
            w = wc
            continue
        emit(table[w])
        if nxt < 4096:
            table[wc] = nxt
            nxt += 1
            if nxt > (1 << size) and size < 12:
                size += 1
        else:
            emit(clear)
            table = {bytes([i]): i for i in range(clear)}
            nxt, size = eoi + 1, min_code + 1
        w = bytes([b])
    if w:
        emit(table[w])
    emit(eoi)
    if nbits:
        out.append(bits & 255)
    return bytes(out)


def gif(path, w, h, frames, delays):
    """frames: lists of RGB tuples (w*h); at most 256 colours overall"""
    cols = {}
    for f in frames:
        for p in f:
            if p not in cols:
                cols[p] = len(cols)
    if len(cols) > 256:
        raise ValueError('too many colours for a GIF: %d' % len(cols))
    bits = max(1, (len(cols) - 1).bit_length())
    pal = list(cols) + [(0, 0, 0)] * ((1 << bits) - len(cols))
    o = bytearray(b'GIF89a' + struct.pack('<HHBBB', w, h, 0x80 | (bits - 1), 0, 0))
    for p in pal:
        o += bytes(p)
    o += b'!\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00'
    mc = max(2, bits)
    for f, d in zip(frames, delays):
        o += b'!\xf9\x04\x00' + struct.pack('<H', max(2, d // 10)) + b'\x00\x00'
        o += b',' + struct.pack('<HHHHB', 0, 0, w, h, 0)
        data = _lzw(bytes(cols[p] for p in f), mc)
        o += bytes([mc])
        for i in range(0, len(data), 255):
            o += bytes([len(data[i:i + 255])]) + data[i:i + 255]
        o += b'\x00'
    o += b';'
    open(path, 'wb').write(o)


def anim(path, nums=None, z=2, acts=(0, 2, 4, 3, 6, 5, 7, 8, 11), per=1400):
    """every droid in a grid, all cycling the same action sequence"""
    nums = nums or droid_nums()
    cols = 5
    rows = (len(nums) + cols - 1) // cols
    cw = CANVAS * z + 4
    seqs = []
    for n in nums:
        a, ov, _ = build.load_art(n)
        tl = []
        for aid in acts:
            fr = actions.frames_for(a, aid, ov)
            t = 0
            while t < per:
                for g, ms in fr:
                    tl.append((t, g))
                    t += ms
        seqs.append((a, tl))
    step = 100
    total = per * len(acts)
    frames = []
    for t in range(0, total, step):
        c = Canvas(cols * cw + 4, rows * cw + 4)
        for i, (a, tl) in enumerate(seqs):
            # the frame showing at time t within this action's slot
            g = tl[0][1]
            slot = (t // per) * per
            base = [e for e in tl if e[0] <= t]
            g = base[-1][1] if base else g
            x, y = 4 + (i % cols) * cw, 4 + (i // cols) * cw
            c.rect(x, y, CANVAS * z, CANVAS * z, CELL_BG)
            c.blit(g, a.palette, x, y, z)
        frames.append(c.px)
    gif(path, c.w, c.h, frames, [step] * len(frames))


def lineup(nums, path, z=4):
    """a row per droid: idle, walk, sleep, eat, hurt, attack, pose, then the rare paint"""
    picks = [(0, 0), (2, 0), (3, 3), (4, 2), (5, 0), (6, 1), (7, 1), (11, 0)]
    cw = CANVAS * z + 2
    c = Canvas((len(picks) + 1) * cw + 2, len(nums) * cw + 2)
    for r, n in enumerate(nums):
        a, ov, _ = build.load_art(n)
        for i, (aid, fi) in enumerate(picks + [(0, 0)]):
            fr = actions.frames_for(a, aid, ov)
            g = fr[min(fi, len(fr) - 1)][0]
            pal = build.rare_palette(a) if i == len(picks) else a.palette
            c.rect(2 + i * cw, 2 + r * cw, CANVAS * z, CANVAS * z, CELL_BG)
            c.blit(g, pal, 2 + i * cw, 2 + r * cw, z)
    png(path, c.w, c.h, c.px)


def one(n, path, z=3):
    """one droid: a row per action, every frame"""
    a, ov, _ = build.load_art(n)
    rows = [[g for g, _ in actions.frames_for(a, aid, ov)] for aid in range(12)]
    cw = CANVAS * z + 2
    c = Canvas(6 * cw + 2, 12 * cw + 2)
    for r, frames in enumerate(rows):
        for i, g in enumerate(frames):
            c.rect(2 + i * cw, 2 + r * cw, CANVAS * z, CANVAS * z, CELL_BG)
            c.blit(g, a.palette, 2 + i * cw, 2 + r * cw, z)
    png(path, c.w, c.h, c.px)


def crate_sheet(path, z=3):
    a = crate.art()
    stages = [crate.frames(a, s) for s in range(len(crate.STAGES))]
    cols = max(len(s) for s in stages)
    cw = CANVAS * z + 4
    c = Canvas(cols * cw + 4, len(stages) * cw + 4)
    for r, fr in enumerate(stages):
        for i, (g, _) in enumerate(fr):
            c.rect(4 + i * cw, 4 + r * cw, CANVAS * z, CANVAS * z, CELL_BG)
            c.blit(g, a.palette, 4 + i * cw, 4 + r * cw, z)
    png(path, c.w, c.h, c.px)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    if '--lineup' in sys.argv:
        lineup([int(x) for x in sys.argv[sys.argv.index('--lineup') + 1].split(',')], out)
        sys.exit(0)
    if '--one' in sys.argv:
        n = int(sys.argv[sys.argv.index('--one') + 1])
        one(n, out)
        sys.exit(0)
    os.makedirs(out, exist_ok=True)
    sheet(os.path.join(out, 'droids-sheet.png'))
    action_strips(out)
    crate_sheet(os.path.join(out, 'crate.png'))
    if '--gif' in sys.argv:
        anim(os.path.join(out, 'droids-anim.gif'))
    print('previews ->', out)
