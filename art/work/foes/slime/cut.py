# The user's slime template (28 Nov; user: "lets try recreating the slime using this template. does this help?"):
# a sheet with the slime at rest, 8 frames of squashing as it lands and 8 of stretching as it jumps, each on a
# shadow. Each frame cut out, its shadow taken off, set on one canvas standing on the same ground and centred on
# its shadow, so the frames line up.
from PIL import Image
import numpy as np
SHEET = '/home/claude/codixel-work/foes/slime/sheet.png'
SQ = [435, 648, 859, 1074, 1293, 1507, 1722, 1935]
ST = [435, 649, 864, 1082, 1296, 1511, 1722, 1935]
def frames():
    A = np.array(Image.open(SHEET).convert('RGBA')).astype(int)
    rgb = A[:, :, :3]; mx = rgb.max(axis=2); mn = rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1); lum = (mx + mn) / 510
    shadow = (A[:, :, 3] > 60) & (sat < 0.65) & (lum < 0.42)
    out = []
    for row, xs, (y0, y1) in (('squash', SQ, (66, 192)), ('stretch', ST, (278, 482))):
        for i, x in enumerate(xs):
            B = A[y0:y1, x - 8:x + 185].copy(); sh = shadow[y0:y1, x - 8:x + 185]
            cx = np.where(sh.any(axis=0))[0]; ccx = (cx.min() + cx.max()) / 2
            B[sh] = 0
            B[:, :, 3] = np.where(B[:, :, 3] > 128, 255, 0)
            # only the slime itself, the biggest piece (the sheet's titles and frame lines run close by)
            from scipy import ndimage
            lab, n = ndimage.label(B[:, :, 3] > 0)
            if n > 1:
                big = 1 + int(np.argmax(ndimage.sum(B[:, :, 3] > 0, lab, range(1, n + 1))))
                B[lab != big] = 0
            ys = np.where((B[:, :, 3] > 0).any(axis=1))[0]
            bottom = ys.max()
            # the frames' labels (numbers) lie below the shadow, well under the body: anything below it is off
            B[bottom + 1:] = 0
            out.append((row, i, Image.fromarray(B.astype(np.uint8)), ccx, bottom))
    return out
def on_canvas(fr, W=200, H=230):
    row, i, im, ccx, bottom = fr
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.paste(im, (int(round(W / 2 - ccx)), H - 1 - bottom))
    return c
