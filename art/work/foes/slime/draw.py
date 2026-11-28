# The slime, grown by code (28 Nov): the user's two pictures put together. Its shape in every frame comes from the
# template sheet ("lets try recreating the slime using this template"): 8 frames squashing as it lands, 8
# stretching as it jumps, each frame's outline brought down to game size (the rest pose 18 x 10). Its look comes
# from the user's four key frames (keys.svg, "or this maybe"): a dark green edge, the top bright on its left,
# a lighter left side, a small shine, and two slanted angry eyes. Any colours can be given, so other slimes can
# share it.
import sys; sys.path.insert(0, '/home/claude/codixel-work/foes/slime')
from cut import frames, on_canvas
from small import eyes_of
from PIL import Image
import numpy as np
GREEN = {'edge': (0x10, 0x35, 0x26), 'top': (0xa6, 0xef, 0x28), 'body': (0x23, 0x83, 0x38),
         'side': (0x65, 0xba, 0x13), 'shine': (0xe6, 0xff, 0xba), 'eye': (0xff, 0xff, 0xc2)}
KX, KY = 154 / 18.0, 101 / 10.0      # the template's rest pose (154 x 101 of its pixels) to 18 x 10
CW, CH = 200, 230                    # the canvas the frames stand on (cut.on_canvas)
GW, GH = 24, 20                      # game-size canvas: the frame's middle at GW / 2, its feet on the last row
def mask_of(big):
    A = np.array(big)[:, :, 3] > 0
    m = np.zeros((GH, GW), bool)
    for r in range(GH):
        y1 = CH - r * KY; y0 = y1 - KY
        for i in range(GW):
            x0 = CW / 2 + (i - GW / 2) * KX; x1 = x0 + KX
            blk = A[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))]
            if blk.size and blk.mean() >= 0.5: m[GH - 1 - r, i] = True
    # (a lone pixel sticking out isn't kept; a hole is filled)
    from scipy import ndimage
    m = ndimage.binary_fill_holes(m)
    # a clean dome or bell: each row no wider than the row under it, with no gaps (the template's soft edges
    # left single pixels jutting out)
    rows = [y for y in range(GH) if m[y].any()]
    widest = max(rows, key=lambda y: (m[y].sum(), y))
    for y in reversed([r for r in rows if r < widest]):
        xs = np.where(m[y])[0]; xb = np.where(m[y + 1])[0]
        if not len(xb): continue
        m[y] = False
        x0, x1 = max(xs.min(), xb.min()), min(xs.max(), xb.max())
        m[y, x0:x1 + 1] = True
    return m
def eyes_at(big):
    # the template's eyes, where they sit on this frame, in game pixels
    eyes, _ = eyes_of(big)
    out = []
    for cnt, cx, cy, hh, _ in eyes:
        out.append(((cx - CW / 2) / KX + GW / 2, GH - (CH - cy) / KY))
    return out
def paint(m, eyes, P=GREEN, own_edge=False):
    H, W = m.shape
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ys, xs = np.where(m)
    top = ys.min(); bot = ys.max()
    inside = lambda x, y: 0 <= x < W and 0 <= y < H and m[y, x]
    def put(x, y, c):
        if inside(x, y): img.putpixel((x, y), tuple(c) + (255,))
    for y in range(top, bot + 1):
        row = np.where(m[y])[0]
        if not len(row): continue
        x0, x1 = row.min(), row.max(); w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            edge = not (inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1)) or y == bot
            if edge:
                # (the game draws a dark outline round every sprite, so the slime's own edge is left to it)
                if not own_edge: continue
                c = P['edge']
            elif y - top <= 2:
                # the top bright on its left, darker to the right
                c = P['top'] if x - x0 < w * 0.58 else P['body']
            elif x - x0 <= (3 if (bot - y) <= max(2, (bot - top) // 3) else 2):
                c = P['side']
            elif x1 - x == 1 and (bot - y) <= 3 and (bot - top) >= 5:
                c = P['side']
            else:
                c = P['body']
            put(x, y, c)
    # the shine: two pixels just under the bright top, near its left
    sy = top + 3 if bot - top >= 6 else top + 1
    row = np.where(m[sy])[0]
    if len(row):
        put(row.min() + 3, sy, P['shine']); put(row.min() + 4, sy, P['shine'])
    # the eyes, set the way the key frames set them: two slanted pairs (angry), half way down the body, a little
    # forward of its middle (it faces right), 5 pixels apart on a wide body and closer on a narrow one
    h = bot - top + 1
    ey = top + max(1, int(round(h * 0.5)))
    ey = min(ey, bot - 2)
    row = np.where(m[ey + 1])[0]
    x0, x1 = row.min(), row.max(); w = x1 - x0 + 1
    s = 5 if w >= 16 else (4 if w >= 12 else 3)
    ec = (x0 + x1) / 2 + 0.5
    lx = int(round(ec - s / 2)); rx = lx + s
    put(lx, ey, P['eye']); put(lx + 1, ey + 1, P['eye'])
    put(rx, ey, P['eye']); put(rx - 1, ey + 1, P['eye'])
    return img
def all_frames(P=GREEN):
    out = []; last_eyes = None
    for f in frames():
        big = on_canvas(f, CW, CH)
        m = mask_of(big)
        e = eyes_at(big)
        if len(e) != 2: e = last_eyes
        last_eyes = e
        out.append((f[0], f[1], paint(m, e, P)))
    return out
