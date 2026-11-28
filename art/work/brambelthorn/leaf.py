# The leaf between his legs (user, 28 Nov: "make the leaf between his leggs have a little more detail and come to
# a point"), drawn into the 96-tall pixels the way Codixel says a flat leaf is drawn: dark at its base under the
# body, lighter toward the tip, the two halves of its fold one step apart (the left toward the light lighter),
# a midrib a step lighter running from base to point, side veins branching forward, a serrated edge, and dither
# only in a thin strip where two bands meet.
import math, sys, colorsys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
W, H = im.size
# the leaf's ramp, from the pinks already in him (darkest to lightest)
pinks = []
for y in range(H):
    for x in range(W):
        r, g, b, a = im.getpixel((x, y))
        if a < 128: continue
        h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
        if (h > 0.88 or h < 0.02) and s > 0.45 and v < 0.85:
            pinks.append((v, (r, g, b)))
pinks.sort()
# (the quantized pinks are too few to make a ramp: a five-step one round his crimson, shadows toward violet,
# lights toward a warm rose)
ramp = [(56, 16, 40), (88, 24, 52), (124, 34, 64), (156, 50, 78), (184, 76, 96)]
BAY = [[0.125, 0.625], [0.875, 0.375]]
def band(v, x, y, n=5, strip=0.07):
    v = max(0.0, min(0.999, v)) * n
    k = int(v); f = v - k
    if f > 1 - strip / 2 * n and k < n - 1 and BAY[y % 2][x % 2] < (f - (1 - strip / 2 * n)) / (strip / 2 * n): return k + 1
    if f < strip / 2 * n and k > 0 and BAY[y % 2][x % 2] > f / (strip / 2 * n) + 0.0 and BAY[y % 2][x % 2] > 0.5 + f: return k - 1
    return k
y0, y1, cx0 = (int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (54, 74, 36.0)
HW = float(sys.argv[6]) if len(sys.argv) > 6 else 7.2
# (the side view's skirt shrank to a pale bulb between his legs: cleared first, the leaf drawn in its place)
if len(sys.argv) > 10:
    cx_a, cy_a, cx_b, cy_b = (int(v) for v in sys.argv[7:11])
    for yy in range(cy_a, cy_b + 1):
        for xx in range(cx_a, cx_b + 1):
            im.putpixel((xx, yy), (0, 0, 0, 0))
for y in range(y0, y1 + 1):
    t = (y - y0) / (y1 - y0)
    hw = HW * (1 - t) ** 0.9 * min(1.0, 0.55 + t * 3.0)
    cx = cx0 + 0.6 * t
    for x in range(int(cx - hw - 1), int(cx + hw + 2)):
        d = (x + 0.5 - cx)
        if abs(d) > hw: continue
        # a serrated edge: a notch every other row near the edge, from a little below the base
        if abs(d) > hw - 1.0 and y0 + 4 < y < y1 - 3 and y % 3 == 0: continue
        cur = im.getpixel((x, y))
        # don't paint over his legs (brown) except at the leaf's root under the body
        r, g, b, a = cur
        hh, ss, vv = colorsys.rgb_to_hsv(r/255, g/255, b/255)
        if a > 128 and not ((hh > 0.85 or hh < 0.03) and ss > 0.3) and y > y0 + 2: continue
        v = 0.12 + 0.66 * min(1.0, t * 1.5) - 0.12 * max(0.0, t - 0.8) / 0.2
        k = band(v, x, y)
        if d > 0.5: k = max(0, k - 1)                   # the half away from the light, a step darker
        mid = int(round(cx - 0.5))
        if x == mid: k = min(4, k + 1)                  # the midrib, a step lighter
        # side veins: branching forward (down and out) from the midrib every three rows
        for vy in range(y0 + 3, y1 - 2, 3):
            dy = y - vy; dx = abs(x - mid)
            if 1 <= dx <= max(1, hw - 1.2) and dy == dx: k = min(4, k + 1)
        im.putpixel((x, y), ramp[k] + (255,))
im.save(dst)
print('ramp', ramp)
