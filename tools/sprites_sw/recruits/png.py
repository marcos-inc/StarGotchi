"""A tiny PNG writer (no Pillow needed) for the contact sheets.

    img = Canvas(w, h, bg=(242, 239, 225))
    img.put(x, y, (r, g, b)); img.save('out.png')
"""
import struct
import zlib


class Canvas:
    def __init__(self, w, h, bg=(242, 239, 225)):
        self.w, self.h = w, h
        self.px = [list(bg) * w for _ in range(h)]

    def put(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            row = self.px[y]
            row[x * 3:x * 3 + 3] = rgb

    def block(self, x, y, z, rgb):
        for dy in range(z):
            for dx in range(z):
                self.put(x + dx, y + dy, rgb)

    def rect(self, x0, y0, w, h, rgb):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.put(x, y, rgb)

    def save(self, path):
        raw = b''.join(b'\x00' + bytes(r) for r in self.px)

        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        with open(path, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            f.write(chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)))
            f.write(chunk(b'IDAT', zlib.compress(raw, 9)))
            f.write(chunk(b'IEND', b''))


# 3x5 caps font for labels on the sheets
_FONT = {
    'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110',
    'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101',
    'I': '111010010010111', 'J': '001001001101010', 'K': '101101110101101', 'L': '100100100100111',
    'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100',
    'Q': '010101101110011', 'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010',
    'U': '101101101101111', 'V': '101101101101010', 'W': '101101111111101', 'X': '101101010101101',
    'Y': '101101010010010', 'Z': '111001010100111', '0': '111101101101111', '1': '010110010010111',
    '2': '110001010100111', '3': '110001010001110', '4': '101101111001001', '5': '111100110001110',
    '6': '011100111101111', '7': '111001010010010', '8': '111101111101111', '9': '111101111001110',
    "'": '010010000000000', '-': '000000111000000', ' ': '000000000000000', '.': '000000000000010',
    ':': '000010000010000', '/': '001001010100100', '(': '010100100100010', ')': '010001001001010',
    '+': '000010111010000', '#': '101111101111101',
}


def text(img, x, y, s, rgb=(40, 40, 54), z=1):
    for ch in s.upper():
        g = _FONT.get(ch, _FONT[' '])
        for i, b in enumerate(g):
            if b == '1':
                img.block(x + (i % 3) * z, y + (i // 3) * z, z, rgb)
        x += 4 * z
