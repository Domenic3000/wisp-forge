# His antlers (user, 28 Nov: "can you put back his horns a little bit too we lost some of it"): at 96 tall they
# are thinner than a pixel, so shrinking him kept only stubs. Here every cell above his brow that the antlers
# cover even a sixth of becomes antler, coloured from the bark ramp: the edge toward the light (up and left) lit,
# the far edge in shade, a pale tip on each tine; nothing over what is already drawn.
import sys
from PIL import Image
cut = Image.open(sys.argv[3] if len(sys.argv) > 3 else '1_cut_b.png').convert('RGBA')
im = Image.open(sys.argv[1]).convert('RGBA')
W, H = (int(sys.argv[4]), 96) if len(sys.argv) > 4 else (79, 96)   # (the pixels' own size, before any widening)
sx, sy = cut.width / W, cut.height / H
BARK = [(52, 30, 28), (86, 54, 44), (128, 82, 62), (172, 116, 86), (206, 150, 112)]
TOP = int(sys.argv[5]) if len(sys.argv) > 5 else 13   # the brow: below it the shrunk pixels are fine
cov = {}
for y in range(TOP):
    for x in range(W):
        n = s = 0
        for j in range(int(y * sy), int((y + 1) * sy)):
            for i in range(int(x * sx), int((x + 1) * sx)):
                n += 1
                if cut.getpixel((i, j))[3] > 128: s += 1
        cov[(x, y)] = s / max(1, n)
mask = {p for p, c in cov.items() if c > 0.16}
for (x, y) in mask:
    if im.getpixel((x, y))[3] > 128: continue
    up = (x, y - 1) not in mask
    left = (x - 1, y) not in mask
    down = (x, y + 1) not in mask and y + 1 < TOP
    right = (x + 1, y) not in mask
    k = 2
    if up or left: k = 3
    if (up and left): k = 4
    if (down or right) and not (up or left): k = 1
    # a tine's tip: one neighbour only
    nb = sum((x + dx, y + dy) in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)))
    if nb <= 1: k = 4
    im.putpixel((x, y), BARK[k] + (255,))
im.save(sys.argv[2])
print(len(mask))
