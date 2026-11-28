# His clawed hand, after the user's picture (28 Nov: "make his hand like this please"): a broad palm at the end of
# the forearm and four thick, jointed wooden fingers that curl down and back like a rake, each ending in a long
# curved crimson claw, thick at the root and pale at its point. Drawn as rounded capsules lit from up and to the
# left (each finger's upper side lit, its lower side shaded), on the first pixel version with the rest of him
# untouched.
import math, sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA')
W, H = im.size
BARK = [(40, 24, 24), (78, 48, 40), (120, 76, 58), (166, 110, 82), (202, 146, 108)]
CLAW = [(74, 10, 34), (140, 22, 58), (196, 48, 86), (236, 120, 140), (250, 206, 196)]
for y in range(33, 62):
    for x in range(0, 14):
        im.putpixel((x, y), (0, 0, 0, 0))
L = (-0.6, -0.8)                                   # the light: from up and to the left
def capsule(a, b, r0, r1, ramp, along=None):
    (ax, ay), (bx, by) = a, b
    ex = max(r0, r1) + 1
    for y in range(int(min(ay, by) - ex), int(max(ay, by) + ex) + 1):
        for x in range(int(min(ax, bx) - ex), int(max(ax, bx) + ex) + 1):
            px, py = x + 0.5, y + 0.5
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy or 1e-6
            t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
            qx, qy = ax + dx * t, ay + dy * t
            r = r0 + (r1 - r0) * t
            d = math.hypot(px - qx, py - qy)
            if d > r or not (0 <= x < W and 0 <= y < H): continue
            nx, ny = ((px - qx) / max(r, 0.5), (py - qy) / max(r, 0.5))
            lit = -(nx * L[0] + ny * L[1])           # 1 facing the light, -1 away
            if along is None:
                k = 2 + (1 if lit > 0.35 else 0) + (1 if lit > 0.8 else 0) - (1 if lit < -0.35 else 0) - (1 if lit < -0.8 else 0)
            else:
                k = along(t) + (1 if lit > 0.5 else 0) - (1 if lit < -0.5 else 0)
            im.putpixel((x, y), ramp[max(0, min(len(ramp) - 1, k))] + (255,))
def finger(pts, claw):
    # knuckle to knuckle, thinning; then the claw, curving on, crimson from root to a pale point
    for i in range(len(pts) - 1):
        capsule(pts[i], pts[i + 1], 1.9 - 0.35 * i, 1.6 - 0.35 * i, BARK)
    n = len(claw) - 1
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        capsule(claw[i], claw[i + 1], 1.2 - 0.7 * t0, 1.2 - 0.7 * t1, CLAW, along=lambda t, t0=t0, t1=t1: int(1 + 3 * (t0 + (t1 - t0) * t)))
# the palm and the wrist joining the forearm
capsule((15.5, 43.5), (11.5, 47.5), 2.6, 3.2, BARK)
capsule((11.0, 47.5), (9.0, 49.0), 3.0, 2.6, BARK)
# four fingers: the top one reaching up and hooking over, the others raking down and back
finger([(9.5, 45.5), (7.5, 41.5), (6.0, 38.5)], [(5.5, 37.0), (4.0, 35.5), (2.5, 35.5), (1.5, 37.0)])
finger([(8.0, 47.5), (4.5, 46.5), (2.5, 48.0)], [(1.8, 49.5), (1.2, 51.5), (1.6, 53.5), (2.6, 55.0)])
finger([(8.0, 50.5), (5.5, 53.0), (4.5, 56.0)], [(4.2, 57.5), (4.6, 59.2), (5.8, 60.4), (7.2, 60.8)])
finger([(11.5, 51.5), (11.5, 54.5), (12.5, 57.0)], [(13.2, 58.2), (14.6, 58.8), (16.0, 58.4), (17.0, 57.2)])
im.save(sys.argv[2])
