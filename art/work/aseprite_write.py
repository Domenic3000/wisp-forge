# Writes .aseprite files (28 Nov; user: "can you export it so i can open them i aseprite"): RGBA, one layer, one cel
# per frame (zlib-compressed), each frame's duration, and tags naming the parts of an animation. After the file
# format spec (aseprite/docs/ase-file-specs.md).
import struct, zlib
from PIL import Image
def _s(t):
    b = t.encode('utf-8'); return struct.pack('<H', len(b)) + b
def _chunk(kind, data):
    return struct.pack('<IH', 6 + len(data), kind) + data
def write(path, frames, durations, tags=(), layer='Layer 1'):
    # frames: equal-sized RGBA PIL images; durations: ms each; tags: [(name, first, last)]
    W, H = frames[0].size
    cols = []
    seen = set()
    for f in frames:
        for c in f.convert('RGBA').getdata():
            if c[3] and c not in seen and len(cols) < 256:
                seen.add(c); cols.append(c)
    if not cols: cols = [(0, 0, 0, 255)]
    body = b''
    for i, (f, d) in enumerate(zip(frames, durations)):
        chunks = []
        if i == 0:
            pal = struct.pack('<III', len(cols), 0, len(cols) - 1) + b'\0' * 8
            for c in cols: pal += struct.pack('<HBBBB', 0, *c)
            chunks.append(_chunk(0x2019, pal))
            chunks.append(_chunk(0x2004, struct.pack('<HHHHHHB', 3, 0, 0, 0, 0, 0, 255) + b'\0' * 3 + _s(layer)))
            if tags:
                td = struct.pack('<H', len(tags)) + b'\0' * 8
                for name, a, b in tags:
                    td += struct.pack('<HHBH', a, b, 0, 0) + b'\0' * 6 + bytes((0, 0, 0)) + b'\0' + _s(name)
                chunks.append(_chunk(0x2018, td))
        img = f.convert('RGBA')
        bb = img.getbbox()
        if bb:
            c = img.crop(bb)
            cel = struct.pack('<HhhBHh', 0, bb[0], bb[1], 255, 2, 0) + b'\0' * 5 + struct.pack('<HH', c.width, c.height) + zlib.compress(c.tobytes())
            chunks.append(_chunk(0x2005, cel))
        data = b''.join(chunks)
        n = len(chunks)
        body += struct.pack('<IHHH', 16 + len(data), 0xF1FA, min(n, 0xFFFF), int(d)) + b'\0\0' + struct.pack('<I', n) + data
    head = struct.pack('<IHHHHHIHIIB3sHBBhhHH', 128 + len(body), 0xA5E0, len(frames), W, H, 32, 1, 100, 0, 0, 0, b'\0\0\0', 0, 1, 1, 0, 0, 16, 16) + b'\0' * 84
    assert len(head) == 128
    open(path, 'wb').write(head + body)
