# The user's six slime frames (28 Nov: "can we make it look like this"), read back square for square: each frame
# found by its see-through gaps, its grid fitted on its own (the squares aren't quite the same size from frame to
# frame), and each square its commonest colour.
from PIL import Image
import numpy as np
def split(A):
    a = A[:, :, 3] > 128
    cols = np.where(a.any(axis=0))[0]
    spans = []; s = cols[0]; p = cols[0]
    for c in cols[1:]:
        if c - p > 12: spans.append((s, p + 1)); s = c
        p = c
    spans.append((s, p + 1))
    return spans
def fit(pr, p0):
    best = None
    for pp in np.arange(p0 - 2.0, p0 + 2.0, 0.05):
        for ph in np.arange(0, pp, 0.25):
            idx = np.round(np.arange(ph, len(pr) - 1, pp)).astype(int); sc = pr[idx].mean()
            if best is None or sc > best[0]: best = (sc, pp, ph)
    return best[1], best[2]
def read(A, p0=21.7):
    a = A[:, :, 3] > 128
    rgb = A[:, :, :3].astype(int)
    res = []
    for ax in (1, 0):
        d = np.abs(np.diff(rgb, axis=ax)).sum(axis=2) > 80
        d &= (a[:, 1:] | a[:, :-1]) if ax == 1 else (a[1:] | a[:-1])
        pr = d.sum(axis=0).astype(float) if ax == 1 else d.sum(axis=1).astype(float)
        res.append(fit(pr, p0))
    (px, phx), (py, phy) = res
    xs = np.arange((phx + 0.5) % px - px, A.shape[1] + px, px); ys = np.arange((phy + 0.5) % py - py, A.shape[0] + py, py)
    im = Image.new('RGBA', (len(xs) - 1, len(ys) - 1), (0, 0, 0, 0))
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            x0, x1 = max(0, int(xs[i] + px * 0.25)), int(xs[i + 1] - px * 0.25)
            y0, y1 = max(0, int(ys[j] + py * 0.25)), int(ys[j + 1] - py * 0.25)
            m = a[y0:y1 + 1, x0:x1 + 1].reshape(-1)
            if m.size == 0 or m.mean() < 0.5: continue
            sel = rgb[y0:y1 + 1, x0:x1 + 1].reshape(-1, 3)[m]
            q = sel // 16
            keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
            c = sel[inv.ravel() == np.argmax(cnt)].mean(axis=0).astype(int)
            im.putpixel((i, j), tuple(c) + (255,))
    return im.crop(im.getbbox()), (round(px, 2), round(py, 2))
def all6(path):
    A = np.array(Image.open(path).convert('RGBA'))
    out = []
    for s, e in split(A):
        B = A[:, max(0, s - 4):e + 4]
        rows = np.where((B[:, :, 3] > 128).any(axis=1))[0]
        B = B[max(0, rows.min() - 4):rows.max() + 5]
        out.append(read(B))
    return out
def lines(B, ax, med_guess=21.5, thr=0.18):
    # the frame's own grid lines along one axis: where colour changes line up; gaps far from a square split evenly
    a = B[:, :, 3] > 128; rgb = B[:, :, :3].astype(int)
    d = np.abs(np.diff(rgb, axis=ax)).sum(axis=2) > 80
    d &= (a[:, 1:] | a[:, :-1]) if ax == 1 else (a[1:] | a[:-1])
    # the outer edge counts too
    pr = d.sum(axis=0).astype(float) if ax == 1 else d.sum(axis=1).astype(float)
    n = len(pr)
    pk = [i for i in range(1, n - 1) if pr[i] >= pr[i - 1] and pr[i] >= pr[i + 1] and pr[i] > thr * pr.max()]
    m = []
    for i in pk:
        if m and i - m[-1][-1] <= 9: m[-1].append(i)
        else: m.append([i])
    L = [max(g, key=lambda i: pr[i]) + 0.5 for g in m]
    out = [L[0]]
    for x0, x1 in zip(L, L[1:]):
        k = max(1, int(round((x1 - x0) / med_guess)))
        out += [x0 + (x1 - x0) * t / k for t in range(1, k + 1)]
    while out[0] - med_guess > 0: out.insert(0, out[0] - med_guess)
    while out[-1] + med_guess < n: out.append(out[-1] + med_guess)
    return out
def read_lines(B):
    a = B[:, :, 3] > 128; rgb = B[:, :, :3].astype(int)
    xs = lines(B, 1); ys = lines(B, 0)
    im = Image.new('RGBA', (len(xs) - 1, len(ys) - 1), (0, 0, 0, 0))
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            wx = xs[i + 1] - xs[i]; wy = ys[j + 1] - ys[j]
            x0, x1 = max(0, int(xs[i] + wx * 0.25)), int(xs[i + 1] - wx * 0.25)
            y0, y1 = max(0, int(ys[j] + wy * 0.25)), int(ys[j + 1] - wy * 0.25)
            m = a[y0:y1 + 1, x0:x1 + 1].reshape(-1)
            if m.size == 0 or m.mean() < 0.5: continue
            sel = rgb[y0:y1 + 1, x0:x1 + 1].reshape(-1, 3)[m]
            q = sel // 16
            keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
            c = sel[inv.ravel() == np.argmax(cnt)].mean(axis=0).astype(int)
            im.putpixel((i, j), tuple(c) + (255,))
    return im.crop(im.getbbox())
def all6_lines(path):
    A = np.array(Image.open(path).convert('RGBA'))
    out = []
    for s, e in split(A):
        B = A[:, max(0, s - 4):e + 4]
        rows = np.where((B[:, :, 3] > 128).any(axis=1))[0]
        B = B[max(0, rows.min() - 4):rows.max() + 5]
        out.append(read_lines(B))
    return out
