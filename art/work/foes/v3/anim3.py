# The foes' frames from the user's chunky pictures (28 Nov; user: "they look fine the problem is animating them
# after that"). Old frames pushed rows of the small sprite about and tore whatever they cut across. Here the
# sprite is blown up 8 times, a whole part (a wing) turns about its joint there, bending in gradually from the
# joint so it never comes apart, or the whole body squashes, and it's brought back down 8 to 1, each square
# taking its commonest colour (a rotation that stays crisp pixel art, in the way of RotSprite).
from PIL import Image
import numpy as np, math
S = 8
def up(im):
    return np.array(im.convert('RGBA').resize((im.width * S, im.height * S), Image.NEAREST))
def down(A, W, H):
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for j in range(H):
        for i in range(W):
            blk = A[j * S:(j + 1) * S, i * S:(i + 1) * S].reshape(-1, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) * 2 < len(blk): continue
            keys, inv, cnt = np.unique(op[:, :3], axis=0, return_inverse=True, return_counts=True)
            out.putpixel((i, j), tuple(int(v) for v in keys[np.argmax(cnt)]) + (255,))
    return out
def pad(im, l, t, r, b):
    o = Image.new('RGBA', (im.width + l + r, im.height + t + b), (0, 0, 0, 0)); o.paste(im, (l, t)); return o
def swing(im, parts, top=None):
    # parts: [(mask(x, y) on sprite pixels, (px, py) the joint in sprite pixels, degrees, bend start, bend end)]
    # (+ degrees turns clockwise on screen; the bend eases the turn in between the two distances from the joint)
    A = up(im); H, W = A.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(float) + 0.5
    base = A.copy(); layers = []
    for mask, (px, py), deg, r0, r1 in parts:
        m = mask(np.floor(X / S), np.floor(Y / S)) & (A[:, :, 3] > 0)
        base[m] = 0
        cx, cy = px * S, py * S
        dx, dy = X - cx, Y - cy
        r = np.hypot(dx, dy) / S
        t = np.clip((r - r0) / max(0.1, r1 - r0), 0, 1); t = t * t * (3 - 2 * t)
        th = -math.radians(deg) * t
        sx = cx + dx * np.cos(th) - dy * np.sin(th); sy = cy + dx * np.sin(th) + dy * np.cos(th)
        ix = np.clip(np.floor(sx).astype(int), 0, W - 1); iy = np.clip(np.floor(sy).astype(int), 0, H - 1)
        inside = (sx >= 0) & (sy >= 0) & (sx < W) & (sy < H) & m[iy, ix]
        L = np.zeros_like(A); L[inside] = A[iy[inside], ix[inside]]
        layers.append(L)
    out = base
    for L in layers:
        a = L[:, :, 3] > 0; out[a] = L[a]
    if top is not None:
        # a part kept over the swung ones (the bat's head over its near wing)
        tm = top(np.floor(X / S), np.floor(Y / S)) & (A[:, :, 3] > 0)
        out[tm] = A[tm]
    return down(out, im.width, im.height)
def squash(im, sx, sy):
    # the whole body wider and flatter (or narrower and taller), standing where it stood
    A = up(im); H, W = A.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(float) + 0.5
    srcx = W / 2 + (X - W / 2) / sx; srcy = H - (H - Y) / sy
    ok = (srcx >= 0) & (srcx < W) & (srcy >= 0) & (srcy < H)
    out = np.zeros_like(A)
    ix = np.clip(srcx.astype(int), 0, W - 1); iy = np.clip(srcy.astype(int), 0, H - 1)
    out[ok] = A[iy[ok], ix[ok]]
    return down(out, im.width, im.height)
def shift(im, dx, dy):
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.paste(im, (dx, dy)); return o
