#!/usr/bin/env python3
"""Player avatars, drawn here as 16x16 pixel grids -> avatars.h

    python3 tools/gen_avatars.py            # write avatars.h
    python3 tools/gen_avatars.py --check    # avatars.h is up to date
    python3 tools/gen_avatars.py --sheet out.png

Original art (StarGotchi): eight little figures, four from each side, in the
style of the saga's roles; nothing traced, nothing fetched. Each is 8bpp indexed
with its own small RGB565 palette; '.' is transparent (0xFF), 'k' the ink outline.
Keep 16x16 (the player card draws them at 4x) and keep the ORDER: NVS stores the
index under "avtr".
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = '#1b1b25'
SKIN = dict(s='#f0c8a0', S='#c89870')
SKIN_D = dict(s='#b07850', S='#86583a')

# (name, side +1 light / -1 dark, palette, rows)
AVATARS = [
    ('PILOT', +1, dict(SKIN, w='#f0f0f4', W='#b8bcc8', c='#e05030', a='#e8742c', A='#b0521c', b='#f0f0f0', m='#5a5e6a'), [
        "................",
        ".....kkkkkk.....",
        "....kwwwwwwk....",
        "...kwwccwwwWk...",
        "...kwwwwwwwWk...",
        "...kWkkkkkkWk...",
        "...kWsksskskk...",
        "....kssssssk....",
        "....kkSSSSkk....",
        "...kaabbbbaak...",
        "...kaambbmaak...",
        "...kAaaaaaaak...",
        "...ksAaaaaask...",
        "....kAaaaaak....",
        "....kAak.kaak...",
        "....kkkk.kkkk..."]),
    ('JEDI', +1, dict(SKIN_D, h='#2a1e1a', a='#7a5434', A='#58391f', t='#e0d0a8', n='#4a3020', L='#40a0ff', l='#e8f8ff', m='#a0a4b0'), [
        "..............L.",
        ".....kkkkkk..kLk",
        "....khhhhhhk.kLk",
        "...khhhhhhhhkkLk",
        "...khhssssshkkLk",
        "...khskssksskkLk",
        "....kssssssk.klk",
        ".....kSSSSk..kmk",
        "....kAttttak.kmk",
        "...kAAattaaakssk",
        "...kAannnnaaakk.",
        "...kAaattaaak...",
        "...kAaattaaak...",
        "...kAaattaaak...",
        "....kAak.kaak...",
        "....kkkk.kkkk..."]),
    ('SMUGGLER', +1, dict(SKIN, h='#5a3a24', H='#3a2618', w='#f0eadc', W='#c8c0b0', b='#2a2a34', B='#1a1a22', n='#5a3a20', m='#5a5e6a'), [
        "................",
        ".....kkkkk......",
        "....khhhhhk.....",
        "...khhhhhhhk....",
        "...khhssssshk...",
        "...khskssksk....",
        "....kssssssk....",
        ".....kSssSk.....",
        "....kbkwwkbk....",
        "...kbbwwwwbbk...",
        "...kbbwwwwbbk...",
        "...ksbnnnnbsk...",
        "....kBBBBmmk....",
        "....kBBkkBBk....",
        "....kBBk.kBBk...",
        "....kkkk.kkkk..."]),
    ('SCOUT', +1, dict(SKIN_D, a='#5a6a3a', A='#3e4a28', c='#7a8a4a', C='#5a6a34', b='#3a2a20', n='#4a3a2a', m='#5a5e6a'), [
        "................",
        ".....kkkkkk.....",
        "....kaaccaak....",
        "...kaacaacaak...",
        "...kAAAAAAAAk...",
        "...kksssssskk...",
        "....kskssksk....",
        "....kssssssk....",
        "...kcckSSkcck...",
        "..kcCccccccCck..",
        "..kcCcnnnnCcck..",
        "...kscccccccsk..",
        "....kcCccCcck...",
        "....kbbkkbbk....",
        "....kbbk.kbbk...",
        "....kkkk.kkkk..."]),
    ('SITH', -1, dict(s='#d8c8c0', S='#a8988c', E='#ffd040', a='#1e1a22', A='#100e14', c='#8a1a1a', L='#ff3040', l='#ffe8e8', m='#8a8c98'), [
        "..............L.",
        ".....kkkkkk..kLk",
        "....kaaaaaak.kLk",
        "...kaaaaaaaak.Lk",
        "...kaaAAAAAak.Lk",
        "...kaAsssssak.Lk",
        "...kaAEssEsak.lk",
        "...kaaAsssaak.mk",
        "...kaaakkaaakkmk",
        "..kAaaaccaaaaksk",
        "..kAaaaccaaaaak.",
        "..kAaaaccaaaak..",
        "..kAaaaaaaaaak..",
        "..kAAaaaaaaaak..",
        "...kAAak.kaaak..",
        "...kkkkk.kkkkk.."]),
    ('TROOPER', -1, dict(w='#c8d0dc', W='#8a94a8', v='#1a1c24', V='#ff5040', m='#5a5e6a', b='#2a2e38'), [
        "................",
        ".....kkkkkk.....",
        "....kwwwwwwk....",
        "...kwwwwwwwwk...",
        "...kWvvvvvvvk...",
        "...kWvVvvvVvk...",
        "...kWwwwwwwwk...",
        "....kWwmmwwk....",
        "....kkbbbbkk....",
        "...kwwwwwwwwk...",
        "...kwwbbbbwwk...",
        "...kWwwwwwmmmk..",
        "...kbkbbbbkmk...",
        "....kWwwwwwk....",
        "....kWwk.kwwk...",
        "....kkkk.kkkk..."]),
    ('OFFICER', -1, dict(SKIN, h='#3a2a20', c='#3a4458', C='#262e3e', y='#d8dce6', V='#e8c040', b='#16161a', n='#1a1a1e'), [
        "................",
        "....kkkkkkkk....",
        "...kcccccccck...",
        "...kCCCCyCCCk...",
        "...khkkkkkkkk...",
        "...khsssssssk...",
        "...khskssksk....",
        "....kssssssk....",
        ".....kSSSSk.....",
        "...kcCccccyVck..",
        "...kcCcccccccck.",
        "...kcCnnnnnncsk.",
        "...ksCcccccck...",
        "....kbbbkbbbk...",
        "....kbbk.kbbk...",
        "....kkkk.kkkk..."]),
    ('HUNTER', -1, dict(a='#8a6a4a', A='#5e4630', v='#1a1c24', V='#ff6040', c='#6a3a2a', C='#4a2618', b='#2a2420', n='#3a2a20', m='#5a5e6a', w='#c8c0b0'), [
        "................",
        ".....kkkkkk.....",
        "....kaaaaaak....",
        "...kaaaaaaaak...",
        "...kAvVvvVvak...",
        "...kAaaaaaaak...",
        "...kAawwwwaak...",
        "....kAwkkwak....",
        "...kckkkkkkck...",
        "..kCcnnnnnnccmk.",
        "..kCccnccncccmk.",
        "..kCcccnnccmmmk.",
        "..kCccccccccck..",
        "...kCbbkkbbck...",
        "....kbbk.kbbk...",
        "....kkkk.kkkk..."]),
]


def rgb565(h):
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return (r >> 3) << 11 | (g >> 2) << 5 | (b >> 3)


def palette_of(pal, rows):
    keys = ['k'] + sorted({ch for r in rows for ch in r if ch not in '.k'})
    full = dict(pal, k=INK)
    missing = [k for k in keys if k not in full]
    if missing:
        raise SystemExit('avatar palette has no colour for %s' % missing)
    return keys, full


def emit():
    o = ['// GENERATED by tools/gen_avatars.py - do not edit\n#pragma once\n#include <stdint.h>\n\n',
         '// Player avatars: 16x16, 8bpp indexed with an RGB565 palette (index 0 is the ink\n'
         '// outline). Index 0xFF is transparent. Original pixel art drawn in tools/gen_avatars.py:\n'
         '// four Light-side figures, then four Dark.\n\n']
    names = []
    for name, side, pal, rows in AVATARS:
        assert len(rows) == 16 and all(len(r) == 16 for r in rows), name
        keys, full = palette_of(pal, rows)
        ix = {k: i for i, k in enumerate(keys)}
        ident = 'AV_' + name
        o.append('static const uint16_t %s_PAL[%d] = { %s };\n'
                 % (ident, len(keys), ', '.join('0x%04X' % rgb565(full[k]) for k in keys)))
        o.append('static const uint8_t %s_IDX[256] = {\n' % ident)
        for r in rows:
            o.append('  ' + ', '.join('0xFF' if ch == '.' else '0x%02X' % ix[ch] for ch in r) + ',\n')
        o.append('};\n\n')
        names.append((ident, name, side))
    o.append('struct AvatarArt {\n  const uint8_t *idx;\n  const uint16_t *pal;\n  const char *name;\n'
             '  int8_t side;          // +1 Light, -1 Dark\n};\n')
    o.append('#define AVATAR_PX 16\n#define AVATAR_COUNT %d\n' % len(names))
    o.append('static const AvatarArt AVATARS[AVATAR_COUNT] = {\n')
    for ident, name, side in names:
        o.append('  { %s_IDX, %s_PAL, "%s", %d },\n' % (ident, ident, name, side))
    o.append('};\n')
    return ''.join(o)


def sheet(path, z=8):
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'sprites_sw', 'recruits'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'sprites_sw'))
    from png import Canvas, text
    from art import hex_rgb
    cell = 16 * z + 12
    img = Canvas(4 * cell + 12, 2 * (cell + 16) + 12)
    for i, (name, side, pal, rows) in enumerate(AVATARS):
        _, full = palette_of(pal, rows)
        ox, oy = 12 + (i % 4) * cell, 12 + (i // 4) * (cell + 16)
        img.rect(ox, oy, 16 * z, 16 * z, (214, 208, 190) if side > 0 else (60, 56, 70))
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.':
                    img.block(ox + x * z, oy + y * z, z, hex_rgb(full[c]))
        text(img, ox, oy + 16 * z + 4, '%s (%s)' % (name, 'LIGHT' if side > 0 else 'DARK'), z=2)
    img.save(path)
    print('sheet ->', path)


if __name__ == '__main__':
    a = sys.argv[1:]
    out = os.path.join(ROOT, 'avatars.h')
    if '--sheet' in a:
        sheet(a[a.index('--sheet') + 1])
    elif '--check' in a:
        if open(out).read() != emit():
            raise SystemExit('avatars.h is stale: run tools/gen_avatars.py')
        print('avatars.h up to date')
    else:
        open(out, 'w').write(emit())
        print('avatars.h: %d avatars' % len(AVATARS))
