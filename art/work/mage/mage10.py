# The mage, tenth pass (28 Nov): the user's hooded reference picture shrunk straight to the game's 24 pixels tall,
# kept as the shrinking made it (user: "can you just go as close as possible to the downsampled reference image,
# but just with the eyes the same color", then "yes like that"). The picture (art/references/mage/1_hooded.png)
# was cut out and shrunk by taking each block's commonest colour (art/work/mage/mage_from_ref24.png, both eyes lit
# the same pale violet). Here: the staff is lifted out of it into the rig (mage_rig.gd turns it with his casting),
# the body kept 16 x 24, and the poses made from it: breathing, blinking, hurt, six steps of walking, in the air,
# casting.
from PIL import Image
SRC = '/home/claude/wisp-forge/art/work/mage/mage_from_ref24.png'
im = Image.open(SRC).convert('RGBA')
W, H = 16, 24
px = {}
for y in range(H):
    for x in range(im.width):
        c = im.getpixel((x, y))
        if c[3]:
            px[(x, y)] = c[:3]
def wood(c):
    r, g, b = c
    return 0x60 <= r <= 0xb5 and 0x30 <= g <= 0x5a and b <= 0x32 and r > g * 1.6
# the staff: everything right of the body, the crook and shaft over the hood's side, the shaft below the fist
STAFF_PX = {}
for (x, y), c in list(px.items()):
    if x >= 16 or (x >= 14 and y <= 10) or (x == 15) or (x == 14 and y >= 15 and wood(c)):
        STAFF_PX[(x, y)] = c
        del px[(x, y)]
GLOVE = {(14, 12): px.get((14, 12)), (14, 13): px.get((14, 13))}
# the cloak flaring out behind him, below the capelet: lifted out of the frames, so mage_rig.gd can let it flow
# (user, 28 Nov: "if you could make his cape flow around"); at rest the rig puts it back exactly where it was
CAPE_AT = (4, 17)             # where it hangs from: the back of the robe, just above the cape
CAPE_PX = {k: v for k, v in px.items() if 17 <= k[1] <= 21 and k[0] <= 3}
for k in CAPE_PX: del px[k]
for k in [(14, 14)]:
    px.pop(k, None)
EYES = [(10, 7), (12, 7)]
FACE = px[(11, 7)]
# the palette: the shrinking left 188 slightly different colours; they're gathered into 48 (median cut, which
# changes no pixel by more than a shade) so each has a character in the frames
_q = Image.new('RGB', (len(px), 1))
_keys = list(px)
for i, k in enumerate(_keys): _q.putpixel((i, 0), px[k])
_qq = _q.quantize(48, method=Image.Quantize.MEDIANCUT).convert('RGB')
for i, k in enumerate(_keys): px[k] = _qq.getpixel((i, 0))
# the free hand, a brown fist at his front (user, 28 Nov: "his front hand bothers me a little it looks backwards
# like his thumb is in the back ... can you make his hand a little smaller looking"): the shrinking left it three
# wide with a lighter pixel on its back edge, read as a thumb behind; now two by two, the light on its front
# (the thumb toward where he faces), the column behind it the robe's shadow
# (then: "can you move that hand back by one pixel and remove these 2 pixels": the fist a column further back,
# and two dark pixels that poked out of his outline, beside the hood's opening and under the capelet at his back)
_light, _fist, _dark = px[(3, 15)], px[(5, 15)], px[(4, 15)]
px[(3, 15)] = _dark
px[(4, 15)], px[(5, 15)] = _fist, _light
px[(4, 16)], px[(5, 16)] = px[(5, 16)], px[(6, 16)]
px[(6, 15)], px[(6, 16)] = px[(7, 15)], px[(7, 16)]
del px[(3, 15)]
for k in [(12, 5), (3, 13)]:
    px.pop(k, None)
cols = sorted(set(px.values()), key=lambda c: sum(c))
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-+=[]{};:,<>?/|~'
assert len(cols) + 2 <= len(CH), len(cols)
ch = {c: CH[i] for i, c in enumerate(cols)}
DIM = (0x5a, 0x3a, 0x6a)
for extra in (DIM, FACE):
    if extra not in ch:
        ch[extra] = CH[len(ch)]
PAL = {v: '#%02x%02x%02x' % k for k, v in ch.items()}
BACK_BOOT = [(6, 22), (7, 22), (6, 23), (7, 23)]
FRONT_BOOT = [(11, 22), (12, 22), (13, 22), (11, 23), (12, 23), (13, 23)]
# the back arm (user, 28 Nov: "can he move his arm a bit too"): its gold cuff and brown fist at his front, moved
# as a piece; what it uncovers is filled from the robe just behind it
ARM = [(x, y) for y in (14, 15, 16) for x in (3, 4, 5, 6) if (x, y) in px]
def frame(boots=(0, 0, 0, 0), breathe=False, eyes='open', bob=0, arm=(0, 0), squash=False, look=False, lean=0,
          fall=0):
    p = dict(px)
    if arm != (0, 0):
        ax, ay = arm
        piece = {k: p.pop(k) for k in ARM}
        for (x, y), c in piece.items():
            if (x + 1, y) in p and (x, y) not in p and x < 6:
                pass
        for (x, y) in ARM:              # fill the uncovered robe from the pixel just behind the arm (or in front)
            if (x, y) not in p:
                src = (7, y) if (7, y) in px else None
                if src and not (x == 3 and ax > 0): p[(x, y)] = px[src]
        for (x, y), c in piece.items():
            p[(x + ax, y + ay)] = c
    if lean:         # thrown back by a blow: the hood and shoulders a pixel back
        q = {}
        for (x, y), c in p.items():
            q[(x + lean, y) if y <= 12 else (x, y)] = c
        p = q
    bdx, fdx, bdy, fdy = boots
    bb = {k: p.pop(k) for k in BACK_BOOT if k in p}
    fb = {k: p.pop(k) for k in FRONT_BOOT if k in p}
    for (x, y), c in bb.items(): p[(x + bdx, y + bdy)] = c
    for (x, y), c in fb.items(): p[(x + fdx, y + fdy)] = c
    if eyes != 'open':
        for e in EYES: p[e] = FACE if eyes == 'shut' else DIM
    if look:         # glancing back: the eyes a pixel back in the dark of the hood
        for e in EYES: p[e] = FACE
        for (x, y) in EYES: p[(x - 1, y)] = px[EYES[0]]
    if squash:       # landing: everything over the boots sinks a pixel (the robe a row shorter)
        q = {}
        for (x, y), c in p.items():
            if y <= 20: q[(x, y + 1)] = c
            else: q[(x, y)] = c if (x, y) not in q else q[(x, y)]
        p = q
    if bob:          # walking, his body rides up a pixel as a foot passes under him (the robe a row longer)
        q = {}
        for (x, y), c in p.items():
            q[(x, y - 1) if y <= 17 else (x, y)] = c
        for x in range(W):
            if (x, 18) in p and (x, 17) not in q: q[(x, 17)] = p[(x, 18)]
        p = q
    if breathe:      # the hood, head and shoulders rise a pixel; the robe under the belt a row longer
        q = {}
        for (x, y), c in p.items():
            if y <= 14: q[(x, y - 1)] = c
            else: q[(x, y)] = c
        for x in range(W):
            if (x, 15) in p and (x, 14) not in q: q[(x, 14)] = p[(x, 15)]
        p = q
    if fall:         # dying: he sinks, the robe folding under him, the hood slumping forward over the hem
        keep = {k: c for k, c in p.items() if k[1] >= 20}             # the hem and boots stay where they are
        q = dict(keep)
        for (x, y), c in sorted(p.items(), key=lambda kv: kv[0][1]):
            if y < 20 - fall + 1 or y < 20:
                ny = y + fall
                nx = x + (fall * (19 - y)) // 40                     # (the higher, the further it slumps forward)
                if ny >= 20 and (x, y) in px and y >= 20 - fall:
                    continue
                if ny <= 23: q[(nx, min(ny, 23))] = c
        if fall >= 6:  # pooled cloth either side of him on the ground
            for x in range(1, 4): q.setdefault((x, 23), px[(6, 19)])
            for x in range(13, 15): q.setdefault((x, 23), px[(10, 19)])
        p = q
    rows = []
    for y in range(H):
        rows.append(''.join(ch[p[(x, y)]] if (x, y) in p else '.' for x in range(W)))
    return rows
STEP = {   # (back boot dx, front boot dx, back boot dy, front boot dy): the feet shuffle; the one going forward lifts
    'mage_walk1': (-1, 1, 0, 0), 'mage_walk2': (0, 0, -1, 0), 'mage_walk3': (1, -1, -1, 0),
    'mage_walk4': (1, -1, 0, 0), 'mage_walk5': (0, 0, 0, -1), 'mage_walk6': (-1, 1, 0, -1),
}
ARMS = {'mage_walk1': (1, 0), 'mage_walk2': (0, 0), 'mage_walk3': (-1, 0), 'mage_walk4': (-1, 0), 'mage_walk5': (0, 0), 'mage_walk6': (1, 0)}
BOB = {'mage_walk1': 0, 'mage_walk2': 1, 'mage_walk3': 0, 'mage_walk4': 0, 'mage_walk5': 1, 'mage_walk6': 0}
FRAMES = {
    'mage': frame(), 'mage_idle2': frame(breathe=True), 'mage_blink': frame(eyes='shut'),
    **{n: frame(b, bob=BOB[n], arm=ARMS[n]) for n, b in STEP.items()},
    'mage_jump': frame((0, 0, -1, -1), arm=(0, -1)), 'mage_fall': frame((-1, 1, 0, 0), arm=(-1, -1)),
    'mage_float': frame((0, -1, -1, -1)),
    'mage_cast': frame(arm=(1, -1)), 'mage_hurt': frame(eyes='dim', lean=-1, arm=(-1, 0)),
    # (user: "any other animations the new character is missing"): landing, swimming, a glance back
    'mage_land': frame((-1, 1, 0, 0), squash=True),
    'mage_swim1': frame((-1, 0, -1, 0), arm=(1, -1)), 'mage_swim2': frame((0, 1, 0, -1), arm=(-1, 0)),
    'mage_look': frame(look=True),
    # (user, 28 Nov: "a death animation would be nice too"): he staggers, sinks to his knees, folds forward and
    # lies still in a heap of his cloak, his eyes going out
    'mage_die1': frame(eyes='dim', lean=1, arm=(0, 1), fall=1),
    'mage_die2': frame(eyes='dim', arm=(0, 1), fall=4),
    'mage_die3': frame(eyes='dim', fall=7),
    'mage_die4': frame(eyes='shut', fall=9),
    # digging: leaning into it, the free hand forward on the staff's work, a little heave between the two
    'mage_dig1': frame(lean=1, arm=(1, -1)), 'mage_dig2': frame(lean=1, arm=(1, 0), bob=1),
}
def anchors(name):
    up = 1 if name == 'mage_idle2' or BOB.get(name) else 0
    cup = 1 if BOB.get(name) else 0
    a = {'hat': [3, 4 - up], 'hand': [15, 13 - up], 'eyes': [[10, 7 - up], [12, 7 - up]], 'cape': [CAPE_AT[0], CAPE_AT[1] - cup]}
    if name == 'mage_cast':
        a['hand'] = [15, 11]
    if name == 'mage_land':
        a = {'hat': [3, 5], 'hand': [15, 14], 'eyes': [[10, 8], [12, 8]], 'cape': [CAPE_AT[0], CAPE_AT[1] + 1]}
    if name.startswith('mage_die'):
        n = {'mage_die1': 1, 'mage_die2': 4, 'mage_die3': 7, 'mage_die4': 9}[name]
        a = {'hat': [3 + n // 3, 4 + n], 'hand': [15, min(13 + n, 22)], 'eyes': []}
        if n == 1: a['cape'] = [CAPE_AT[0], CAPE_AT[1] + 1]
    if name in ('mage_dig1', 'mage_dig2'):
        b = 1 if name == 'mage_dig2' else 0
        a = {'hat': [4, 4 - b], 'hand': [15, 13 - b], 'eyes': [[11, 7 - b], [13, 7 - b]], 'cape': [CAPE_AT[0], CAPE_AT[1] - b]}
    if name == 'mage_look':
        a['eyes'] = [[9, 7], [11, 7]]
    if name == 'mage_hurt':
        a['hat'] = [2, 4]
    if name in ('mage_blink', 'mage_hurt'):
        a['eyes'] = []
    return a
ANCHORS = {n: anchors(n) for n in FRAMES}
# the staff for the rig, in its own frame: u up along it from the fist at (15, 13), v across it (+ forward)
def staff_template():
    t = []
    for (x, y), c in STAFF_PX.items():
        if sum(c) < 0x60:
            continue                     # (its dark outline: the rig draws its own)
        u, v = 13 - y, x - 15
        if 8 <= u or (u >= 5 and v >= 1 and v <= 4 and y in (3, 4, 5, 6) and not wood(c)):
            pass
        t.append((u, v, c, not wood(c)))
    return t
if __name__ == '__main__':
    print(len(cols), 'colours')
    for n, r in FRAMES.items():
        assert len(r) == 24 and all(len(x) == 16 for x in r), n
    for u, v, c, gem in sorted(staff_template()):
        print(u, v, '#%02x%02x%02x' % c, 'gem' if gem else '')
