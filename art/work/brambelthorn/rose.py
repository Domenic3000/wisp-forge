# The rose fist (user, 28 Nov: "can you also fix the arm on the right in the same way"): redrawn from its
# structure, as the leaf was: rings of pointed petals round a glowing core. Outer petals large and dark at the
# base with lit, curled tips; a middle ring a step lighter, turned half a petal; the inner petals wound in a
# spiral; a hot core with a crack of light through it; creases between petals one step darker; light from up
# and to the left; dither only where two bands meet. Two thorns jut from its rim, pale at the point.
import math, sys, colorsys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im0 = Image.open(src).convert('RGBA')
# (room on the right for the bloom and its thorns: it ran off the picture's edge)
im = Image.new('RGBA', (im0.width + 6, im0.height), (0, 0, 0, 0)); im.alpha_composite(im0, (0, 0))
W, H = im.size
cx, cy, R = 66.5, 43.5, 12.0
RAMP = [(40, 8, 34), (72, 14, 48), (112, 22, 64), (152, 32, 80), (194, 56, 100), (228, 110, 140)]
CORE = [(255, 196, 222), (255, 236, 246)]
BAY = [[0.125, 0.625], [0.875, 0.375]]
def band(v, x, y, n=6, strip=0.06):
    v = max(0.0, min(0.999, v)) * n
    k = int(v); f = v - k; s = strip * n / 2
    th = BAY[y % 2][x % 2]
    if f > 1 - s and k < n - 1 and (f - (1 - s)) / (2 * s) > th: return k + 1
    if f < s and k > 0 and (s - f) / (2 * s) > th: return k - 1
    return k
def is_pink(c):
    r, g, b, a = c
    if a < 128: return False
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    return (h > 0.85 or h < 0.03) and s > 0.3 or (s < 0.3 and v > 0.7)
# clear the old blob
for y in range(int(cy - R - 3), int(cy + R + 4)):
    for x in range(int(cx - R - 3), min(W, int(cx + R + 4))):
        if 0 <= x < W and 0 <= y < H and math.hypot(x + 0.5 - cx, y + 0.5 - cy) < R + 2.5 and is_pink(im.getpixel((x, y))):
            im.putpixel((x, y), (0, 0, 0, 0))
def petal(r, th, r0, r1, n, rot, width):
    # which petal of a ring this point is in (None: none), how far along it (0 base .. 1 tip), how far off its middle
    if r < r0 or r > r1: return None
    k = round((th - rot) / (2 * math.pi / n))
    d = th - rot - k * 2 * math.pi / n
    t = (r - r0) / (r1 - r0)
    half = width * (1 - t ** 1.6)                      # narrowing to a point
    if abs(d) > half: return None
    return (k, t, d / max(half, 1e-3))
out = {}
for y in range(int(cy - R - 2), int(cy + R + 3)):
    for x in range(int(cx - R - 2), min(W, int(cx + R + 3))):
        if not (0 <= x < W and 0 <= y < H): continue
        dx, dy = x + 0.5 - cx, y + 0.5 - cy
        r = math.hypot(dx, dy) * (1.0 + 0.04 * math.sin(math.atan2(dy, dx) * 3))
        th = math.atan2(dy, dx)
        light = -0.2 * (dx + dy) / R                      # up and to the left is lit
        col = None
        if r < 1.1:
            col = CORE[1]
        elif r < 2.2:
            col = CORE[0] if (x + y) % 2 == 0 or r < 1.7 else RAMP[5]
        elif r < 5.0:
            # the inner petals, wound in a spiral: a crease line follows it
            sp = math.sin(th * 2 + r * 1.9)
            v = 0.72 + 0.12 * sp + light
            k = band(v, x, y)
            if sp < -0.75: k = max(0, k - 2)
            col = RAMP[k]
        else:
            mid = petal(r, th, 4.2, 9.6, 6, 0.5, 0.62)
            out_p = petal(r, th, 6.0, R + 1.5, 7, 0.0, 0.5)
            p = mid if mid is not None and r < 8.6 else (out_p if out_p is not None else mid)
            if p is None: continue
            kk, t, off = p
            outer = p is out_p
            # dark at the base, lit toward the curled tip; the side away from the light a step darker
            v = (0.22 if outer else 0.42) + 0.5 * t + light - 0.08 * off
            k = band(v, x, y)
            if abs(off) > 0.78: k = max(0, k - 1)       # the crease between it and the next
            if t > 0.82 and off < 0.2: k = min(5, k + 1) # the lit curl of the tip
            col = RAMP[k]
        out[(x, y)] = col
for (x, y), col in out.items():
    cur = im.getpixel((x, y))
    if cur[3] > 128 and not is_pink(cur) and math.hypot(x + 0.5 - cx, y + 0.5 - cy) > R - 2: continue  # (the arm stays in front of the rim)
    im.putpixel((x, y), col + (255,))
# a crack of light through the core, as in the picture
for (x, y) in [(65, 41), (66, 42), (67, 43), (67, 44), (68, 45)]:
    im.putpixel((x, y), CORE[1] + (255,))
# two thorns off the rim, dark at the root, pale at the point
TH = [(110, 60, 50), (160, 96, 70), (226, 190, 150)]
for base, step, n in [((cx + 5, cy - 7), (1, -1), 5), ((cx + 9, cy + 3), (1, 0), 4)]:
    bx, by = int(base[0]), int(base[1])
    for i in range(n):
        px, py = bx + step[0] * i, by + step[1] * i
        if 0 <= px < W and 0 <= py < H:
            im.putpixel((px, py), TH[min(2, i * 3 // n)] + (255,))
            # thick at the root: a second pixel beside the first two
            if i < 2 and 0 <= py + 1 < H:
                im.putpixel((px - step[1] if step[1] else px, py + 1), TH[0] + (255,))
im.save(dst)
