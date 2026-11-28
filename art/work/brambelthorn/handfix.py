# His clawed hand and the rose's lower petals (user, 28 Nov: "make his left hand look more like a hand, and make
# the petals on the bottom of his right hand a bit pointier"). The hand: a palm at the end of the forearm and four
# long jointed fingers and a thumb spreading from it, each a bark-brown two pixels thick at the knuckle and one at
# the end, lit on the side toward the light, ending in a curved crimson claw with a pale point. The rose: its
# lower edge cut into pointed petals hanging down, a notch between each, dark in the bloom's own shadow with a
# lit left edge and a lighter tip.
import math, sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA')
W, H = im.size
BARK = [(40, 24, 24), (78, 48, 40), (120, 76, 58), (166, 110, 82), (202, 146, 108)]
CLAW = [(84, 12, 38), (164, 28, 66), (226, 96, 120), (246, 196, 186)]
ROSE = [(40, 8, 34), (72, 14, 48), (112, 22, 64), (152, 32, 80), (194, 56, 100), (228, 110, 140)]
def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((int(x), int(y)), c + (255,))
# --- the hand: clear the old blob left of the wrist
for y in range(34, 61):
    for x in range(0, 14):
        im.putpixel((x, y), (0, 0, 0, 0))
# the palm, at the forearm's end
pcx, pcy = 11.5, 48.5
for y in range(44, 54):
    for x in range(7, 17):
        dx, dy = (x + 0.5 - pcx) / 4.2, (y + 0.5 - pcy) / 3.6
        if dx * dx + dy * dy <= 1.0:
            k = 2 + (1 if dx + dy < -0.5 else 0) - (1 if dx + dy > 0.7 else 0)
            put(x, y, BARK[k])
def finger(pts, claw):
    # a jointed finger along pts (two pixels thick for its first half, one after), then a claw curling on
    n = len(pts) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for s in range(steps + 1):
            t = s / steps
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            put(x, y - 1, BARK[3 if i % 2 == 0 else 4])  # its lit upper side
            put(x, y, BARK[2])
            put(x + 1, y, BARK[1])                       # its shaded side
            if i == 0 and t < 0.5:
                put(x + 1, y + 1, BARK[1])               # thick at the root
        # a knuckle: a lit pixel on the joint
        put(x1, y1 - 1 if i < n - 1 else y1, BARK[4]) if i < n - 1 else None
    for j, (cx, cy) in enumerate(claw):
        put(cx, cy, CLAW[min(3, j)])
        if j == 0:
            put(cx + 1, cy, CLAW[0])                     # a claw is thick where it leaves the finger
# four fingers fanning from the palm, reaching back and down, and a thumb under them
finger([(9, 45), (7, 41), (6, 38)], [(5, 36), (5, 35), (6, 34)])
finger([(8, 47), (5, 45), (3, 43)], [(2, 42), (1, 42), (1, 41)])
finger([(8, 49), (5, 49), (2, 50)], [(1, 51), (0, 52), (0, 53)])
finger([(8, 51), (6, 54), (4, 56)], [(3, 57), (3, 58), (4, 59)])
finger([(12, 52), (12, 55)], [(12, 56), (13, 57), (14, 57)])
# --- the rose's lower petals: pointed tips hanging from row 56, a notch between each
tips = [(63, 64), (68, 66), (73, 65), (78, 62)]
base_y = 56
def in_tip(x, y):
    for (tx, ty) in tips:
        if y < base_y or y > ty: continue
        t = (y - base_y) / max(1, ty - base_y)
        hw = 2.8 * (1 - t) + 0.4
        if abs(x + 0.5 - (tx + 0.5)) <= hw:
            return (tx, ty, t, x + 0.5 - (tx + 0.5), hw)
    return None
for y in range(base_y, 68):
    for x in range(58, 84):
        if x >= W or y >= H: continue
        r, g, b, a = im.getpixel((x, y))
        pinkish = a > 128 and r > g * 1.6
        p = in_tip(x, y)
        if p is None:
            if pinkish and y > base_y + 1: im.putpixel((x, y), (0, 0, 0, 0))
            continue
        tx, ty, t, off, hw = p
        k = 2 if t < 0.5 else 3                   # in the bloom's own shadow, lighter toward the point
        if off < -hw + 1.1: k = 4                 # its lit left edge
        elif off > hw - 1.1: k = 1                # the crease against the next petal
        if y >= ty - 1: k = 4                     # a lighter, curled tip
        if y < base_y + 2 and not pinkish: continue
        im.putpixel((x, y), ROSE[k] + (255,))
im.save(sys.argv[2])
