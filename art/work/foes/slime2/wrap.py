# The slime in the look of the user's six frames (28 Nov: "can we make it look like this"), moving like the
# template ("yes that template motion looks good"): the user's rest frame (read back square for square, 18 x 10,
# the same size as the template's rest pose) is laid over each of the template's 16 outlines, row for row (its
# top row to the top, its bottom rim and drip foot to the bottom, each row stretched across the outline's width),
# so the dark face patch, the shine, the rim's bubbles and the foot go wherever the body goes. The eyes are taken
# out first and set back afterwards at their own shape, so stretching never warps them.
import sys
sys.path.insert(0, '/home/claude/codixel-work/foes/slime')
from draw import frames, on_canvas, mask_of, CW, CH, GW, GH
from PIL import Image
import numpy as np
SRC = '/home/claude/codixel-work/foes/slime2/l0.png'
def source():
    S = np.array(Image.open(SRC).convert('RGBA')).astype(int)
    H, W = S.shape[:2]
    rgb = S[:, :, :3]; lum = rgb.mean(axis=2)
    # the eyes: pale yellow (and the white beside each, inside the dark patch)
    eye = (S[:, :, 3] > 0) & (rgb[:, :, 0] > 200) & (rgb[:, :, 1] > 200) & (rgb[:, :, 2] < 200)
    dark = np.array([8, 58, 29])
    E = []
    for y, x in zip(*np.where(eye)): E.append((x, y))
    eyecol = tuple(int(v) for v in np.median(rgb[eye], axis=0))
    white = (rgb.mean(axis=2) > 200)
    # the whites that sit beside an eye are part of it
    for y, x in zip(*np.where(white)):
        if any(abs(x - ex) <= 1 and abs(y - ey) <= 1 for ex, ey in E) and y > 3: S[y, x, :3] = dark
    for x, y in E: S[y, x, :3] = dark
    return S, E, eyecol
def wrap(m, S, E, eyecol, own_edge=False):
    H, W = m.shape; Hs, Ws = S.shape[:2]
    ys = np.where(m.any(axis=1))[0]; top, bot = ys.min(), ys.max()
    srows = [y for y in range(Hs) if (S[y, :, 3] > 0).any()]; st, sb = srows[0], srows[-1]
    out = np.zeros((H, W, 4), np.uint8)
    n = bot - top
    def src_row(y):
        # the bottom two rows (the rim and the foot) stay the bottom two; the rest spread over the height
        # (the top row is the top row, once)
        if y >= bot - 1: return sb - (bot - y)
        if y == top: return st
        a, b = top + 1, bot - 2
        if b <= a: return st + 1
        return int(round(st + 1 + (y - a) * (sb - 2 - (st + 1)) / (b - a)))
    for y in range(top, bot + 1):
        xs = np.where(m[y])[0]
        if not len(xs): continue
        x0, x1 = xs.min(), xs.max()
        sy = min(max(src_row(y), st), sb)
        sxs = np.where(S[sy, :, 3] > 0)[0]
        if not len(sxs): continue
        s0, s1 = sxs.min(), sxs.max()
        for x in range(x0, x1 + 1):
            t = 0.5 if x1 == x0 else (x - x0) / (x1 - x0)
            sx = int(round(s0 + t * (s1 - s0)))
            c = S[sy, sx]
            if c[3] == 0: c = S[sy, int(round((s0 + s1) / 2))]
            out[y, x] = c
    # the outline is the game's: the frame's own dark edge goes, except where the source had colour on its edge
    # (the drip foot)
    if not own_edge:
        a = m.copy()
        edge = np.zeros_like(a)
        edge[1:] |= ~a[:-1]; edge[:-1] |= ~a[1:]; edge[:, 1:] |= ~a[:, :-1]; edge[:, :-1] |= ~a[:, 1:]
        edge[0, :] = edge[-1, :] = True; edge[:, 0] = edge[:, -1] = True
        edge &= a
        darkpx = out[:, :, :3].astype(int).sum(axis=2) < 110
        out[edge & darkpx] = 0
    # the eyes, back at their own shape: where they sat on the rest frame, carried to this outline
    img = Image.fromarray(out)
    rows_src = {}
    for x, y in E: rows_src.setdefault(y, []).append(x)
    ey_src = min(rows_src)
    h_now = bot - top + 1
    tall = 2 if h_now >= 8 else 1
    # the eye row: the same share of the height down the body as on the rest frame
    fy = (ey_src - st) / (sb - st)
    ey = int(round(top + fy * (bot - top)))
    ey = min(ey, bot - 1 - tall)
    xs = np.where(m[ey])[0]; x0, x1 = xs.min(), xs.max()
    sxs = np.where(S[ey_src, :, 3] > 0)[0]; s0, s1 = sxs.min(), sxs.max()
    cols = sorted(set(x for x, y in E if y == ey_src))
    def carry(sx): return int(round(x0 + (sx - s0) / max(1, s1 - s0) * (x1 - x0)))
    lx, rx = carry(cols[0]), carry(cols[-1])
    if rx - lx < 4: lx, rx = int(round((lx + rx) / 2 - 2)), int(round((lx + rx) / 2 - 2)) + 4
    if rx - lx > 5: c = (lx + rx) / 2; lx, rx = int(round(c - 2)), int(round(c + 2))
    for y in range(ey, ey + tall):
        img.putpixel((lx, y), eyecol + (255,)); img.putpixel((rx, y), eyecol + (255,))
    if tall == 2:
        # the white pixel at the inner foot of each (the angry slant)
        img.putpixel((lx + 1, ey + 1), (251, 249, 242, 255)); img.putpixel((rx - 1, ey + 1), (251, 249, 242, 255))
    return img
def profile_mask(S, Wt, Ht):
    # the user's rest frame's own outline (its peaked dome), made Wt wide and Ht tall: the template gives each
    # frame's size, the user's frame its shape (28 Nov: the template's outline was rounder and flatter on top)
    Hs, Ws = S.shape[:2]
    a = S[:, :, 3] > 0
    srows = [y for y in range(Hs) if a[y].any()]; st, sb = srows[0], srows[-1]
    cx = (Ws - 1) / 2.0
    m = np.zeros((GH, GW), bool)
    top = GH - Ht
    for y in range(top, GH):
        bot = GH - 1
        if y >= bot - 1: sy = sb - (bot - y)
        elif y == top: sy = st
        else:
            a0, b0 = top + 1, bot - 2
            sy = st + 1 if b0 <= a0 else int(round(st + 1 + (y - a0) * (sb - 2 - (st + 1)) / (b0 - a0)))
        xs = np.where(a[sy])[0]
        l, r = xs.min() - cx, xs.max() - cx
        k = (Wt - 1) / (Ws - 1)
        x0 = int(round(GW / 2 - 0.5 + l * k)); x1 = int(round(GW / 2 - 0.5 + r * k))
        m[y, max(0, x0):min(GW, x1 + 1)] = True
    return m
PROFILES = []
for _i in range(6):
    _P = np.array(Image.open('/home/claude/codixel-work/foes/slime2/l%d.png' % _i).convert('RGBA')).astype(int)
    PROFILES.append((_P, _P.shape[0] / _P.shape[1]))
def all_frames():
    S, E, eyecol = source()
    out = []
    for f in frames():
        big = on_canvas(f, CW, CH)
        tm = mask_of(big)
        ys, xs = np.where(tm)
        Wt = xs.max() - xs.min() + 1; Ht = ys.max() - ys.min() + 1
        # the outline from whichever of the user's six frames is shaped most like this one (tall, flat or
        # in between), its colours always from the rest frame
        best = min(PROFILES, key=lambda P: abs(P[1] - Ht / Wt))
        out.append((f[0], f[1], wrap(profile_mask(best[0], Wt, Ht), S, E, eyecol)))
    return out
