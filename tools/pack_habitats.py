#!/usr/bin/env python3
"""The painted pictures (habitats, spooky sceneries, and the backdrops of the places,
minigames, playdate and room) as one SD pack: web/sprites-habitats.pak.

    python tools/pack_habitats.py --from <TamaAnimal>/build     # habitats from Tamanimals
    python tools/pack_habitats.py --from-pak web/sprites-habitats.pak   # keep the ones already packed

The habitats and sceneries were painted for Tamanimals (the owner's own project, same
engine; see tools/gen/habitats.py and hd_scenes.py there). They hold no creatures. The
backdrops (plcNN.bin) are ours: tools/assets/places/*.png from tools/gen_places.py, turned
into the same "TSCN" format here (no lamp runs). Either way the files land in build/habitats/
(where the emulator also looks) and in the pak, which the installer sends to /mons/.
"""
import argparse
import glob
import os
import shutil
import struct
import sys

from PIL import Image

from pack_bundle import write_pak

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'build', 'habitats')
PAK = os.path.join(HERE, '..', 'web', 'sprites-habitats.pak')
PLACES = os.path.join(HERE, 'assets', 'places')
sys.path.insert(0, HERE)


def tscn(im):
    """An RGB picture as TSCN: magic, w, h, 0 runs, then w*h RGB565 little endian."""
    im = im.convert('RGB')
    w, h = im.size
    out = bytearray(b'TSCN' + struct.pack('<HHH', w, h, 0))
    for r, g, b in im.getdata():
        out += struct.pack('<H', ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3))
    return bytes(out)


def place_files():
    """tools/assets/places/<name>.png -> build/habitats/plcNN.bin; the playdate splits in two."""
    from gen_places import PICTURES
    made = []
    for name, (num, size, _, _) in PICTURES.items():
        src = os.path.join(PLACES, name + '.png')
        if not os.path.exists(src):
            print('  (no %s yet)' % os.path.relpath(src))
            continue
        im = Image.open(src)
        if im.size != size:
            raise SystemExit('%s is %dx%d, expected %dx%d' % (src, im.size[0], im.size[1], size[0], size[1]))
        parts = [im] if size[0] <= 480 else [im.crop((0, 0, size[0] // 2, size[1])), im.crop((size[0] // 2, 0, size[0], size[1]))]
        for k, part in enumerate(parts):
            p = os.path.join(OUT, 'plc%02d.bin' % (num + k))
            with open(p, 'wb') as f:
                f.write(tscn(part))
            made.append(p)
    return made


def unpack(pak):
    """The habitat and scenery files out of an existing pak (its plc files are rebuilt instead)."""
    d = open(pak, 'rb').read()
    if d[:4] != b'TPAK':
        raise SystemExit(pak + ' is not a TPAK')
    n = struct.unpack('<H', d[4:6])[0]
    p, ents = 6, []
    for _ in range(n):
        ln = d[p]; p += 1
        name = d[p:p + ln].decode(); p += ln
        ents.append((name, struct.unpack('<I', d[p:p + 4])[0])); p += 4
    out = []
    for name, size in ents:
        base = os.path.basename(name)
        if not base.startswith('plc'):
            dst = os.path.join(OUT, base)
            with open(dst, 'wb') as f:
                f.write(d[p:p + size])
            out.append(dst)
        p += size
    return out


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--from', dest='src', help='the build folder of Tamanimals')
    src.add_argument('--from-pak', dest='pak', help='an existing sprites-habitats.pak to keep the habitats from')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.src:
        found = (glob.glob(os.path.join(a.src, 'habitats', 'hab[0-9][0-9].bin'))
                 + glob.glob(os.path.join(a.src, 'scenes', 'scn[0-9][0-9].bin')))
        found = [shutil.copy(f, OUT) for f in found]
    else:
        found = unpack(a.pak)
    if len(found) != 48:
        raise SystemExit('expected 36 habitats and 12 sceneries, found %d files' % len(found))
    files = sorted(found + place_files())
    write_pak(PAK, files)
    print('%d pictures, %d bytes' % (len(files), os.path.getsize(PAK)))


if __name__ == '__main__':
    main()
