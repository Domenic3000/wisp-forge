# Shrinking the user's reference pictures to game size the way the mage was made (28 Nov): each block of the
# picture becomes its commonest colour; a small bright feature (an eye, a glow) that covers enough of its block
# wins over the commonest colour, so eyes aren't lost the way the mage's second eye was.
from PIL import Image
import numpy as np, colorsys
def shrink(img, w=None, h=None, glow_share=0.08, keep=0.45, dark_lum=0.16):
    A = np.array(img.convert('RGBA'))
    H0, W0 = A.shape[:2]
    if w is None: w = max(1, round(W0 * h / H0))
    if h is None: h = max(1, round(H0 * w / W0))
    out = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            blk = A[int(j * H0 / h):int((j + 1) * H0 / h), int(i * W0 / w):int((i + 1) * W0 / w)].reshape(-1, 4)
            op = blk[blk[:, 3] > 128]
            if len(op) < len(blk) * keep: continue
            rgb = op[:, :3].astype(float) / 255
            lum = rgb @ np.array([0.3, 0.59, 0.11])
            # the pictures' thick black outlines: a block that's partly outline takes the colour of what's in it (the
            # game draws its own outline round every sprite)
            dark = lum < dark_lum
            pool = op if dark.mean() > 0.62 else op[~dark]
            prgb = pool[:, :3].astype(float) / 255
            q = pool[:, :3] // 20
            keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
            base = pool[inv.ravel() == np.argmax(cnt)][:, :3].mean(axis=0)
            bh = colorsys.rgb_to_hsv(*(base / 255))
            # an eye or a glow: small, bright and saturated, and a different hue or much lighter than the rest
            mx = rgb.max(axis=1); mn = rgb.min(axis=1); sat = (mx - mn) / np.maximum(mx, 1e-6)
            hues = np.array([colorsys.rgb_to_hsv(*c)[0] for c in rgb]) if len(rgb) < 4000 else np.zeros(len(rgb))
            dh = np.minimum(np.abs(hues - bh[0]), 1 - np.abs(hues - bh[0]))
            glow = (mx > 0.7) & (sat > 0.35) & ((dh > 0.07) | (mx > bh[2] + 0.3))
            if glow_share <= glow.mean() < 0.55:
                c = op[glow][:, :3].mean(axis=0)
            else:
                c = base
            out[j, i, :3] = c; out[j, i, 3] = 255
    return Image.fromarray(out)
def cut_alpha(path, box=None, lab=None, idx=None):
    im = Image.open(path).convert('RGBA')
    A = np.array(im)
    if lab is not None:
        A[:, :, 3] = np.where(lab == idx, A[:, :, 3], 0)
    im = Image.fromarray(A)
    return im.crop(im.getbbox())
def cut_black(path, thr=40):
    im = Image.open(path).convert('RGB'); A = np.array(im).astype(int)
    from scipy import ndimage
    fg = A.sum(axis=2) > thr
    fg = ndimage.binary_fill_holes(ndimage.binary_closing(fg, iterations=2))
    # keep the big piece(s)
    lab, n = ndimage.label(fg); sizes = ndimage.sum(fg, lab, range(1, n + 1))
    keepl = [i + 1 for i, s in enumerate(sizes) if s > 2000]
    m = np.isin(lab, keepl)
    out = np.zeros(A.shape[:2] + (4,), np.uint8); out[:, :, :3] = A; out[:, :, 3] = m * 255
    im = Image.fromarray(out)
    return im.crop(im.getbbox())
