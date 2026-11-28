# A preview of mage10 as the game draws him: the frame, the staff from mage_rig.gd's STAFF_SHAPE at a lean, the
# glove, the hood's tip at rest, the eyes' and jewel's glow; a sheet of every frame and a walking GIF.
import sys, re, math
sys.path.insert(0, '/home/claude/tools/art')
import mage10
from PIL import Image
rig = open('/home/claude/wisp-forge/game/scripts/mage_rig.gd').read()
shape = re.findall(r'\[(-?\d+), (-?\d+), ("?[0-9a-f]+"?)\]', rig[rig.index('const STAFF_SHAPE'):rig.index(']\n', rig.index('const STAFF_SHAPE')) + 2])
SH = {(int(u), int(v)): (val.strip('"') if val.startswith('"') else int(val)) for u, v, val in shape}
GEM = (0.75, 0.4, 1.0)
def gr(i):
    deep = (0.016, 0.04, 0.12); g = GEM
    l = lambda a, b, t: tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
    cs = [l(g, deep, 0.65), l(g, deep, 0.35), g, l(g, (1, 1, 1), 0.45), (0.98, 1, 1)]
    return tuple(int(c * 255) for c in cs[i])
def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
CLOAK = ['24132a', '3c1b40', '562453', '682a5c', '732e61', '863665']
def cape(an, out, t, cs, cl, cst, rows_s):
    import math as m
    if 'cape' not in an: return
    at = an['cape']; bob = at[1] - 17
    corner = {}
    for (x, y), c in mage10.CAPE_PX.items():
        if sum(c) < 0x40: continue
        corner.setdefault(y - mage10.CAPE_AT[1], {})[x - mage10.CAPE_AT[0]] = c
    hem = max(corner)
    y0 = 10 + bob; y1 = at[1] + hem
    for y in range(y0, y1 + 1):
        r = rows_s[y]; back = next((x for x, ch in enumerate(r) if ch != '.'), -1)
        if back < 0: continue
        w = 0.2 + 0.8 * max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))
        ripple = m.sin(t * 0.21 - y * 0.9) * (0.35 + 0.25 * min(abs(cs), 3)) * w
        breeze = m.sin(t * 0.045) * 0.4 * w
        reach = max(0.0, cs * w + max(cl, 0) * w * w * 0.8 + ripple + breeze)
        row = corner.get(y - at[1], {})
        far = min(row) if row else 0
        cw = round(-far * (1 + cst * w))
        edge = back - round(reach)
        if row: edge = min(edge, at[0] + 1 - round(reach))
        for x in range(edge, back):
            d = back - x
            fold = m.sin(d * 0.8 - y * 0.55 + t * 0.18)
            k = 2 + round(fold)
            if d == 1: k = 1
            out[(x, y)] = hexc(CLOAK[max(0, min(5, k))])
        for kk in range(1, cw + 1):
            src = max(far, min(-1, -round(kk / (1 + cst * w))))
            if src in row: out[(edge - kk, y)] = row[src]
        if not row and edge < back:
            out[(edge - 1, y)] = hexc(CLOAK[4] if y < y1 else CLOAK[3])
def render(name, lean=0.0, t=0, cs=0.0, cl=0.0, cst=0.0):
    rows = mage10.FRAMES[name]; an = mage10.ANCHORS[name]
    W, H = 30, 32; OX, OY = 6, 7
    body = {}
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': body[(x, y)] = hexc(mage10.PAL[c][1:])
    front, back = {}, {}
    cape(an, back, t, cs, cl, cst, rows)
    hx, hy = an['hand']; o = (hx + 0.5, hy + 0.5)
    d = (math.sin(lean), -math.cos(lean)); n = (math.cos(lean), math.sin(lean))
    for y in range(-6, 30):
        for x in range(4, 26):
            cp = (x + 0.5 - o[0], y + 0.5 - o[1])
            k = (math.floor(cp[0] * d[0] + cp[1] * d[1] + 0.5), math.floor(cp[0] * n[0] + cp[1] * n[1] + 0.5))
            if k in SH:
                e = SH[k]; c = gr(e) if isinstance(e, int) else hexc(e)
                (back if k[0] < 0 else front)[(x, y)] = c
    front[(hx, hy - 1)] = hexc('53253a'); front[(hx, hy)] = hexc('7f3462'); front[(hx + 1, hy)] = hexc('53253a')
    hxa, hya = an['hat']; p = (hxa + 0.5, hya + 0.5)
    for i, (dx, dy) in enumerate([(-0.8, 0.5), (-0.5, 0.8)]):
        q = (p[0] + dx, p[1] + dy)
        for t in range(4):
            s = (p[0] + (q[0] - p[0]) * t / 3, p[1] + (q[1] - p[1]) * t / 3)
            front[(math.floor(s[0]), math.floor(s[1]))] = hexc('863665' if i == 0 else '3c1b40')
        p = q
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    OUT = (18, 10, 22, 255)
    ring = set()
    for (x, y) in body:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ox, y + oy) not in body: ring.add((x + ox, y + oy))
    mask = set(body) | ring
    def put(dct):
        for (x, y) in dct:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (x + ox, y + oy)
                if nb not in dct and nb not in mask and 0 <= nb[0] + OX < W and 0 <= nb[1] + OY < H:
                    im.putpixel((nb[0] + OX, nb[1] + OY), OUT)
        for (x, y), c in dct.items():
            if 0 <= x + OX < W and 0 <= y + OY < H: im.putpixel((x + OX, y + OY), c + (255,))
    put(back)
    for (x, y) in ring:
        if 0 <= x + OX < W and 0 <= y + OY < H: im.putpixel((x + OX, y + OY), OUT)
    for (x, y), c in body.items(): im.putpixel((x + OX, y + OY), c + (255,))
    put(front)
    for e in an['eyes']:
        im.putpixel((e[0] + OX, e[1] + OY), (244, 186, 255, 255))
    return im
if __name__ == '__main__':
    names = list(mage10.FRAMES)
    S = 6
    sheet = Image.new('RGBA', (len(names) * 30 * S // 2, 2 * 32 * S), (38, 33, 44, 255))
    for i, n in enumerate(names):
        f = render(n, 0.9 if n == 'mage_cast' else 0.0)
        sheet.alpha_composite(f.resize((30 * S, 32 * S), Image.NEAREST), ((i % 7) * 30 * S, (i // 7) * 32 * S))
    sheet.save('/mnt/user-data/outputs/mage_hooded_frames.png')
    frames = []
    for k in range(18):
        n = ['mage_walk1', 'mage_walk2', 'mage_walk3', 'mage_walk4', 'mage_walk5', 'mage_walk6'][k % 6]
        f = render(n, -0.12 - 0.05, t=k * 7, cs=3.0, cst=0.6)
        bg = Image.new('RGBA', (60, 34), (38, 33, 44, 255))
        for x in range(60):
            bg.putpixel((x, 31), (120, 92, 66, 255)); bg.putpixel((x, 32), (72, 50, 40, 255)); bg.putpixel((x, 33), (72, 50, 40, 255))
        bg.alpha_composite(f, (14, 0))
        frames.append(bg.resize((60 * 6, 34 * 6), Image.NEAREST))
    # standing, then setting off and walking (the cloak swept back), then stopping (it swings forward and settles)
    seq = []
    cs = cv = 0.0; cst = 0.0
    for k in range(60):
        moving = 12 <= k < 44
        vx = 1.6 if moving else 0.0
        acc = vx - (1.6 if 13 <= k < 45 else 0.0) if False else 0.0
        prev = 1.6 if 12 <= k - 1 < 44 else 0.0
        acc = vx - prev
        ts = max(-2, min(6, vx * 1.6 + acc * 2.0))
        cv += (ts - cs) * 0.12 - cv * 0.22; cs += cv
        cst += (max(0, min(1.2, max(cs, 0) * 0.22)) - cst) * 0.15
        n = ['mage_walk1', 'mage_walk2', 'mage_walk3', 'mage_walk4', 'mage_walk5', 'mage_walk6'][(k // 2) % 6] if moving else ('mage_idle2' if (k // 12) % 2 else 'mage')
        f = render(n, -0.15 if moving else 0.0, t=k * 2, cs=cs, cst=cst)
        bg = Image.new('RGBA', (60, 34), (38, 33, 44, 255))
        off = int(k * 1.6 if moving else (12 * 1.6 if k < 12 else 0)) % 6 if False else 0
        for x in range(60):
            g = (120, 92, 66, 255) if ((x + (int(min(max(k - 12, 0), 32) * 1.6))) % 5) else (104, 78, 56, 255)
            bg.putpixel((x, 31), g); bg.putpixel((x, 32), (72, 50, 40, 255)); bg.putpixel((x, 33), (72, 50, 40, 255))
        bg.alpha_composite(f, (14, 0))
        seq.append(bg.resize((60 * 6, 34 * 6), Image.NEAREST))
    seq[0].save('/mnt/user-data/outputs/mage_hooded_walk.gif', save_all=True, append_images=seq[1:], duration=70, loop=0)
    strip = Image.new('RGBA', (8 * 60 * 3, 34 * 3))
    for i, k in enumerate([0, 14, 20, 26, 32, 46, 50, 56]):
        strip.paste(seq[k].resize((180, 102), Image.NEAREST), (i * 180, 0))
    strip.save('/tmp/walkstrip.png')
