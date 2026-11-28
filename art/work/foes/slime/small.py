# Each template frame brought down to game size (28 Nov): the rest pose about 18 pixels wide, like the slime we
# picked. Each block of the picture takes its commonest colour, except that the eyes and the shine (near white)
# win a block they cover a third of, so they're never lost; all frames share one grid, so they line up.
import sys; sys.path.insert(0, '/home/claude/codixel-work/foes/slime')
from cut import frames, on_canvas
from PIL import Image
import numpy as np
K = 200 / 23.0
def reduce(img, k=K, white_share=0.3, keep=0.45):
    A = np.array(img).astype(int); H0, W0 = A.shape[:2]
    w, h = int(round(W0 / k)), int(round(H0 / k))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for j in range(h):
        for i in range(w):
            blk = A[int(j * k):int((j + 1) * k), int(i * k):int((i + 1) * k)].reshape(-1, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) < len(blk) * keep: continue
            rgb = op[:, :3]; mx = rgb.max(axis=1); mn = rgb.min(axis=1)
            white = (mn > 190)
            if white.mean() >= white_share:
                c = rgb[white].mean(axis=0)
            else:
                q = rgb[~white] // 24 if (~white).any() else rgb // 24
                pool = rgb[~white] if (~white).any() else rgb
                keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
                c = pool[inv.ravel() == np.argmax(cnt)].mean(axis=0)
            out.putpixel((i, j), tuple(int(v) for v in c) + (255,))
    return out
def all_small(W=200, H=226):
    fs = frames()
    return [(f[0], f[1], reduce(on_canvas(f, W, H))) for f in fs]
from scipy import ndimage
def eyes_of(big):
    # the two eyes on a big frame: the biggest white pieces right of its middle
    A = np.array(big).astype(int)
    white = (A[:, :, 3] > 0) & (A[:, :, :3].min(axis=2) > 170)
    lab, n = ndimage.label(white)
    xs = np.where((A[:, :, 3] > 0).any(axis=0))[0]; mid = (xs.min() + xs.max()) / 2
    comps = []
    for i in range(1, n + 1):
        ys, xs_ = np.where(lab == i)
        if xs_.mean() > mid and len(xs_) > 20:
            comps.append((len(xs_), xs_.mean(), ys.mean(), ys.max() - ys.min() + 1, i))
    comps.sort(reverse=True)
    return sorted(comps[:2], key=lambda c: c[1]), lab
def with_eyes(big, k=K):
    # the eyes taken off the big frame (filled with the colour round them), the rest brought down, and the eyes
    # put back as clean white bars of one width, as tall as they were in the template (at least a pixel)
    A = np.array(big).astype(int)
    eyes, lab = eyes_of(big)
    for e in eyes:
        m = ndimage.binary_dilation(lab == e[4], iterations=3)
        ring = m & ~ndimage.binary_dilation(lab == e[4], iterations=1) & (A[:, :, 3] > 0)
        A[lab == e[4], :3] = np.median(A[ring][:, :3], axis=0)
    small = reduce(Image.fromarray(A.astype(np.uint8)), k)
    for cnt, cx, cy, hh, _ in eyes:
        x = int(cx / k); eh = max(1, int(round(hh / k)))
        y1 = int((cy + hh / 2) / k - 0.35)
        for y in range(y1 - eh + 1, y1 + 1):
            small.putpixel((x, y), (238, 248, 255, 255))
    return small, eyes
def all_small2(W=200, H=226):
    fs = frames()
    return [(f[0], f[1]) + with_eyes(on_canvas(f, W, H)) for f in fs]
