# The rose's lower petals (user, 28 Nov: "go back to the other one. there is just a little bit of rounding on the
# petals ... right here"): the first pixel version kept, with only the rounded bottom of each petal brought to a
# point: a pixel or two hanging down from each petal's lowest pixel, coloured like the petal just above it, and
# the corner pixel beside a tip taken away so it narrows instead of rounding off.
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA')
tips = [(62, 57, 2, []), (66, 59, 2, []), (70, 62, 2, []), (77, 63, 1, [(76, 63)]), (80, 59, 2, [])]
for (x, y, n, cut) in tips:
    c = im.getpixel((x, y))
    for i in range(1, n + 1):
        # the point a step lighter at its very end, as the picture's petals catch the light at their tips
        cc = c if i < n else tuple(min(255, int(v * 1.18)) for v in c[:3]) + (255,)
        im.putpixel((x, y + i), cc)
    for p in cut:
        im.putpixel(p, (0, 0, 0, 0))
im.save(sys.argv[2])
