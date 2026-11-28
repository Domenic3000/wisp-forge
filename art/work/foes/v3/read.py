# Reading the user's chunky foe pictures (28 Nov, the third set, on black) back to their own squares: the
# background is the black joined to the picture's edge; the square size is where the colour changes repeat
# (autocorrelation), its offset where most changes fall on the lines; each square takes its commonest colour.
from PIL import Image
import numpy as np
from scipy import ndimage
def bg_mask(A, thr=16):
    s = A[:, :, :3].astype(int).sum(axis=2)
    lab, n = ndimage.label(s < thr)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(edge))
def profile(A, ax):
    d = (np.abs(np.diff(A[:, :, :3].astype(int), axis=ax)).sum(axis=2) > 60)
    return d.sum(axis=0).astype(float) if ax == 1 else d.sum(axis=1).astype(float)
def pitch(pr, lo=12, hi=90):
    p = pr - pr.mean(); r = np.correlate(p, p, 'full')[len(p) - 1:]; r /= r[0]
    pk = [i for i in range(lo, hi) if r[i] > r[i - 1] and r[i] >= r[i + 1]]
    best = max(pk, key=lambda i: r[i])
    # the smallest peak nearly as strong (a multiple scores about the same)
    for i in pk:
        if r[i] > 0.8 * r[best]: return i
    return best
def phase(pr, p0):
    best = None
    for pp in np.arange(p0 - 1.5, p0 + 1.5, 0.02):
        for ph in np.arange(0, pp, 0.25):
            idx = np.round(np.arange(ph, len(pr) - 1, pp)).astype(int); sc = pr[idx].mean()
            if best is None or sc > best[0]: best = (sc, pp, ph)
    return best[1], best[2]
def read(path, p=None):
    A = np.array(Image.open(path).convert('RGBA'))
    bg = bg_mask(A)
    out = {}
    res = []
    for ax in (1, 0):
        pr = profile(A, ax)
        p0 = p if p else pitch(pr)
        res.append(phase(pr, p0))
    (px, phx), (py, phy) = res
    xs = np.arange((phx + 0.5) % px, A.shape[1], px); ys = np.arange((phy + 0.5) % py, A.shape[0], py)
    im = Image.new('RGBA', (len(xs) - 1, len(ys) - 1), (0, 0, 0, 0))
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            x0, x1 = int(xs[i] + px * 0.25), int(xs[i + 1] - px * 0.25)
            y0, y1 = int(ys[j] + py * 0.25), int(ys[j + 1] - py * 0.25)
            m = ~bg[y0:y1 + 1, x0:x1 + 1].reshape(-1)
            if m.mean() < 0.5: continue
            sel = A[y0:y1 + 1, x0:x1 + 1, :3].reshape(-1, 3)[m].astype(int)
            q = sel // 12
            keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
            c = sel[inv.ravel() == np.argmax(cnt)].mean(axis=0).astype(int)
            im.putpixel((i, j), tuple(c) + (255,))
    return im.crop(im.getbbox()), (round(px, 2), round(py, 2))
def strip_outline(im, dark=75):
    # the picture's own outermost dark outline taken off (the game draws its own round every sprite)
    A = np.array(im); a = A[:, :, 3] > 0
    s = A[:, :, :3].astype(int).sum(axis=2)
    n = np.zeros_like(a)
    n[1:] |= ~a[:-1]; n[:-1] |= ~a[1:]; n[:, 1:] |= ~a[:, :-1]; n[:, :-1] |= ~a[:, 1:]
    n[0, :] = n[-1, :] = True; n[:, 0] = n[:, -1] = True
    kill = a & n & (s < dark)
    A[kill] = 0
    out = Image.fromarray(A); return out.crop(out.getbbox())
