#!/usr/bin/env python3
"""The place backdrops (the places, the minigames' training yard, the playdate and the quarters)
as one SD pack: web/sprites-places.pak.

    python3 tools/gen_places.py && python3 tools/pack_habitats.py

The pictures are tools/assets/places/*.png, drawn in code by tools/gen_places.py, turned into the
"TSCN" format here (no lamp runs). The files land in build/habitats/ (where the emulator also
looks) and in the pak, which the installer sends to /mons/ as plcNN.bin. The TamaPoke habitat and
spooky-scenery paintings this pack used to carry are gone: they were not drawn here.
"""
import os
import struct
import sys

from PIL import Image

from pack_bundle import write_pak

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'build', 'habitats')
PAK = os.path.join(HERE, '..', 'web', 'sprites-places.pak')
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


def main():
    os.makedirs(OUT, exist_ok=True)
    files = sorted(place_files())
    if not files:
        raise SystemExit('no place pictures: run tools/gen_places.py first')
    write_pak(PAK, files)
    print('%d pictures, %d bytes -> %s' % (len(files), os.path.getsize(PAK), os.path.relpath(PAK)))


if __name__ == '__main__':
    main()
