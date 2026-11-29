# A preview of the mage moving as the game draws him (28 Nov; user: "can i see a preview of the animations"): his
# frames, anchors and cloak corner read from defs.gd, and mage_rig.gd's motion ported line for line (the hat tip's
# chain, the cloak's spring, ripple and breeze, the staff's spring), drawn in the game's order: what's behind him
# with its outline (none over his body or its outline), his frame with the game's outline, what's in front, his
# eyes. Standing, walking off, stopping, a jump and landing, and a cast.
import re, math
from PIL import Image, ImageDraw
D = open('/home/claude/wisp-forge/game/scripts/defs.gd').read()
R = open('/home/claude/wisp-forge/game/scripts/mage_rig.gd').read()
sp = D.index('const SPRITES := {')
FR, PAL = {}, None
for m in re.finditer(r'\n\t"(mage[a-z0-9_]*)": \{"rows": \[\n(.*?)\t\t\],\n\t\t"pal": \{(.*?)\}\}', D[sp:], re.S):
    FR[m.group(1)] = re.findall(r'"([^"]*)"', m.group(2))
    PAL = dict(re.findall(r'"(.)": "(#[0-9a-f]{6})"', m.group(3)))
ANCH = {}
a = D.index('const MAGE_ANCHORS := {'); b = D.index('\n}', a)
for m in re.finditer(r'"(mage[a-z0-9_]*)": (\{.*?\}),?\n', D[a:b] + '\n'):
    ANCH[m.group(1)] = eval(m.group(2))
CAPE = eval(re.search(r'const MAGE_CAPE := (\[.*\])', D).group(1))
sh = R[R.index('const STAFF_SHAPE := ['):]
sh = sh[:sh.index('\n]\n')]
SHAPE = {(int(u), int(v)): (int(c) if not c.startswith('"') else c.strip('"')) for u, v, c in re.findall(r'\[(-?\d+), (-?\d+), ("?[0-9a-f]+"?)\]', sh)}
hx = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
CLOAK = [hx(c) for c in ['24132a', '3c1b40', '562453', '682a5c', '732e61', '863665']]
HAT_COLS = [hx('863665'), hx('3c1b40')]
SKIN = [hx('7f3462'), hx('53253a')]
OUT = (18, 10, 26)
EYE = (244, 186, 255)
GEM = (0.75, 0.4, 1.0)
def lim(v, L):
    l = math.hypot(*v); return v if l <= L or l == 0 else (v[0] / l * L, v[1] / l * L)
class Chain:
    def __init__(s, rest, stiff, grav, drag, damp):
        s.rest, s.stiff, s.grav, s.drag, s.damp = rest, stiff, grav, drag, damp; s.p = None
    def step(s, anchor, inertia, air):
        if s.p is None:
            s.p = [anchor]
            for r in s.rest: s.p.append((s.p[-1][0] + r[0], s.p[-1][1] + r[1]))
            s.q = list(s.p)
        shift = (anchor[0] - s.p[0][0], anchor[1] - s.p[0][1])
        s.p[0] = anchor; s.q[0] = anchor
        for i in range(1, len(s.p)):
            cur = (s.p[i][0] + shift[0], s.p[i][1] + shift[1])
            vel = ((cur[0] - s.q[i][0]) * s.damp, (cur[1] - s.q[i][1]) * s.damp)
            s.q[i] = cur
            tg = (s.p[i - 1][0] + s.rest[i - 1][0], s.p[i - 1][1] + s.rest[i - 1][1])
            f = ((tg[0] - cur[0]) * s.stiff - inertia[0] + air[0] * s.drag, (tg[1] - cur[1]) * s.stiff + s.grav - inertia[1] + air[1] * s.drag)
            np_ = (cur[0] + vel[0] + f[0], cur[1] + vel[1] + f[1])
            d = (np_[0] - s.p[i - 1][0], np_[1] - s.p[i - 1][1]); L = math.hypot(*s.rest[i - 1]); dl = math.hypot(*d)
            if dl > 1e-4: np_ = (s.p[i - 1][0] + d[0] / dl * L, s.p[i - 1][1] + d[1] / dl * L)
            s.p[i] = np_
CLOTH_REST = [(-0.2, 1.7), (-0.3, 1.7), (-0.5, 1.6), (-0.9, 1.5), (-1.3, 1.2), (-1.2, 0.9)]
class Rig:
    def __init__(s):
        s.hat = Chain([(-0.8, 0.5), (-0.5, 0.8)], 0.22, 0.03, 0.12, 0.55)
        s.cloth = Chain(CLOTH_REST, 0.08, 0.09, 0.06, 0.7)
        s.cs = s.csv = s.cl = s.clv = s.cst = 0.0; s.t = 0.0; s.pv = (0.0, 0.0); s.sa = -0.1; s.sw = 0.0
    def update(s, pose, vel, aim=(0, 0), casting=False):
        s.t += 1; s.pose = pose; s.an = ANCH.get(pose, ANCH['mage']); s.rows = FR.get(pose, FR['mage'])
        acc = lim((vel[0] - s.pv[0], vel[1] - s.pv[1]), 3.0); s.pv = vel
        air = lim((-vel[0], -vel[1]), 4.0); run = abs(vel[0])
        s.hat.step((s.an['hat'][0] + 0.5, s.an['hat'][1] + 0.5), (acc[0] * 0.5, acc[1] * 0.5), air)
        ts = max(-2.0, min(6.0, -air[0] * 1.6 + acc[0] * 2.0)); tl = max(-1.5, min(3.0, vel[1] * 0.9 - acc[1] * 1.5))
        s.csv += (ts - s.cs) * 0.12 - s.csv * 0.22; s.cs += s.csv
        s.clv += (tl - s.cl) * 0.12 - s.clv * 0.25; s.cl += s.clv
        s.cst += (max(0.0, min(1.2, max(s.cs, 0.0) * 0.22 + abs(vel[1]) * 0.12)) - s.cst) * 0.15
        target = 0.0
        if aim != (0, 0): target = max(-0.35, min(2.9, math.atan2(aim[0], -aim[1])))
        elif run > 0.2: target = -0.12 - run * 0.12
        if vel[1] < -0.5 and aim == (0, 0): target -= 0.15
        k, c = (0.32, 0.85) if casting else (0.22, 0.75)
        s.sw += (target - s.sa) * k - s.sw * c - acc[0] * 0.03 + acc[1] * 0.01
        s.sw = max(-0.35, min(0.35, s.sw)); s.sa += s.sw
        # the cloak's edge (mage_rig.gd `cloth`): hung inside his back at the shoulder; it can't pass through him
        y0 = s.top()
        s.cloth.step((s.an['cape'][0] + 1.5, y0 + 0.5), (acc[0] * 0.6, acc[1] * 0.6), (air[0] + math.sin(s.t * 0.045) * 0.15, air[1]))
        for i in range(1, len(s.cloth.p)):
            x, y = s.cloth.p[i]; bb = s.back_edge(math.floor(y))
            if bb >= 0 and x > bb + 1.0:
                s.cloth.p[i] = (bb + 1.0, y); s.cloth.q[i] = s.cloth.p[i]
    def top(s):
        return 10 + s.an['cape'][1] - 17
    def back_edge(s, y):
        if y < 0 or y >= len(s.rows): return -1
        for x, ch in enumerate(s.rows[y]):
            if ch != '.': return x
        return -1
    def cape(s, px):
        y0=s.top(); y1=s.an['cape'][1]+3
        pts=list(s.cloth.p)
        side=[]
        for y in range(y1,y0-1,-1):
            b=s.back_edge(y)
            if b>=0: side.append((b+2.0,y+0.5))
        hb=s.back_edge(y1)
        poly=pts+[(hb+2.0,y1+1.0)]+side
        ys=[p[1] for p in poly]; xs=[p[0] for p in poly]
        body={(x,y) for y,r in enumerate(s.rows) for x,c in enumerate(r) if c!='.'}
        cl={}
        for y in range(math.floor(min(ys)),math.ceil(max(ys))+1):
            yc=y+0.5; xsx=[]
            for i in range(len(poly)):
                a=poly[i]; c=poly[(i+1)%len(poly)]
                if (a[1]<=yc)!=(c[1]<=yc):
                    xsx.append(a[0]+(yc-a[1])/(c[1]-a[1])*(c[0]-a[0]))
            xsx.sort()
            for k in range(0,len(xsx)-1,2):
                for x in range(math.floor(xsx[k]-0.5)+1, math.floor(xsx[k+1]-0.5)+1):
                    if x+0.5>xsx[k] and x+0.5<xsx[k+1]: cl[(x,y)]=1
        # one piece: only cloth joined to him (through other cloth) is kept; a sliver the sampling cut off is dropped
        cl={q:1 for q in cl if q not in body}
        seen=set(); stack=[q for q in cl if any((q[0]+dx,q[1]+dy) in body for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))]
        while stack:
            q=stack.pop()
            if q in seen: continue
            seen.add(q)
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                n=(q[0]+dx,q[1]+dy)
                if n in cl and n not in seen: stack.append(n)
        cl={q:1 for q in seen}
        # no lone pixel poking out past the rows above and below it (mage_rig.gd)
        lefts={}
        for (x,y) in cl: lefts[y]=min(lefts.get(y,1<<20),x)
        for ly in list(lefts):
            up=lefts.get(ly-1, s.back_edge(ly-1)); dn=lefts.get(ly+1, s.back_edge(ly+1))
            if up<0 or dn<0: continue
            lx=lefts[ly]
            if lx==min(up,dn)-1 and (lx+1,ly) in cl: del cl[(lx,ly)]
        for (x,y) in cl:
            left=(x-1,y) not in cl; below=(x,y+1) not in cl
            d=0
            while (x+d+1,y) in cl and (x+d+1,y) not in body: d+=1
            fold=math.sin(x*0.8-y*0.55+s.t*0.18)
            k=2+round(fold)
            if d==0: k=1
            if left: k=4
            elif below: k=3
            px[(x,y)]=CLOAK[max(0,min(5,k))]
    def staff(s, px, back):
        deep = (0.016, 0.04, 0.12); g = GEM
        L = lambda a, b, t: tuple(int((a[i] + (b[i] - a[i]) * t) * 255) for i in range(3))
        gr = [L(g, deep, 0.65), L(g, deep, 0.35), tuple(int(v * 255) for v in g), L(g, (1, 1, 1), 0.45), (250, 255, 255)]
        o = (s.an['hand'][0] + 0.5, s.an['hand'][1] + 0.5)
        d = (math.sin(s.sa), -math.cos(s.sa)); n = (math.cos(s.sa), math.sin(s.sa))
        lo, hi = (-10, -1) if back else (0, 16)
        for y in range(-12, 34):
            for x in range(-8, 30):
                cp = (x + 0.5 - o[0], y + 0.5 - o[1])
                k = (math.floor(cp[0] * d[0] + cp[1] * d[1] + 0.5), math.floor(cp[0] * n[0] + cp[1] * n[1] + 0.5))
                if lo <= k[0] <= hi and k in SHAPE:
                    e = SHAPE[k]; px[(x, y)] = gr[e] if isinstance(e, int) else hx(e)
    def hatpx(s, px):
        p = s.hat.p
        for k in range(len(p) - 1):
            a, b = p[k], p[k + 1]; n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 1
            for t in range(n + 1):
                x = a[0] + (b[0] - a[0]) * t / n; y = a[1] + (b[1] - a[1]) * t / n
                px[(math.floor(x), math.floor(y))] = HAT_COLS[min(k, 1)]
    def draw(s, W=44, H=40, O=(14, 9)):
        im = Image.new('RGB', (W, H), (52, 48, 62)); P = im.load()
        body = {(x, y): hx(PAL[c]) for y, r in enumerate(s.rows) for x, c in enumerate(r) if c != '.'}
        ring = {(x + dx, y + dy) for (x, y) in body for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(body)
        mask = set(body) | ring
        def put(q, c):
            x, y = q[0] + O[0], q[1] + O[1]
            if 0 <= x < W and 0 <= y < H: P[x, y] = c
        def pixels(px):
            edge = {}
            for (x, y) in px:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if q not in px and q not in mask: edge[q] = 1
            for q in edge: put(q, OUT)
            for q, c in px.items(): put(q, c)
        for x in range(W): P[x, H - 1 - (O[1] < 0)] = P[x, H - 1]
        back = {}; s.cape(back); s.staff(back, True); pixels(back)
        for q in ring: put(q, OUT)
        for q, c in body.items(): put(q, c)
        front = {}; s.hatpx(front); s.staff(front, False)
        hd = s.an['hand']; front[(hd[0], hd[1])] = SKIN[1]; front[(hd[0] + 1, hd[1])] = SKIN[0]
        pixels(front)
        for e in s.an.get('eyes', []): put(tuple(e), EYE)
        return im
def scene():
    # (pose, velocity, aim, casting, label) for each game frame, at 60 a second
    out = []
    anim = 0.0
    for i in range(70):
        out.append(('mage_blink' if 40 <= i < 46 else ('mage_idle2' if (i // 30) % 2 else 'mage'), (0.0, 0.0), (0, 0), False, 'standing'))
    for i in range(90):
        vx = min(1.5, 0.15 * (i + 1)); anim += vx * 0.13
        out.append(('mage_walk%d' % (1 + int(anim) % 6), (vx, 0.0), (0, 0), False, 'walking'))
    for i in range(60):
        out.append(('mage' if i > 4 else 'mage_walk1', (max(0.0, 1.5 - 0.4 * i), 0.0), (0, 0), False, 'stopping'))
    vy = -4.2
    for i in range(80):
        if i < 52:
            pose = 'mage_jump' if vy < 0 else 'mage_fall'; out.append((pose, (0.0, vy), (0, 0), False, 'jumping')); vy += 0.17
        else:
            out.append(('mage_land' if i < 60 else 'mage', (0.0, 0.0), (0, 0), False, 'landing'))
    for i in range(50):
        out.append(('mage_cast' if 10 <= i < 30 else 'mage', (0.0, 0.0), (0.9, -0.5) if 10 <= i < 30 else (0, 0), 10 <= i < 30, 'casting'))
    return out
if __name__ == '__main__':
    rig = Rig(); frames = []; S = 6
    sc = scene()
    ground_y = 9 + 24  # (his feet's row on the canvas, plus his outline)
    for k, (pose, vel, aim, casting, label) in enumerate(sc):
        rig.update(pose, vel, aim, casting)
        if k % 2: continue                                   # (every other game frame: 30 a second)
        im = rig.draw()
        # the ground under him (in the air he's lifted: the jump's height)
        lift = 0
        if label == 'jumping':
            j = k - 220; h = 0.0; v = -4.2
            for _ in range(j + 1): h -= v; v += 0.17
            lift = int(max(0, h) / 3)
        cv = Image.new('RGB', (im.width, im.height + 26), (52, 48, 62))
        cv.paste(im, (0, 26 - lift))
        d = ImageDraw.Draw(cv); d.rectangle([0, 26 + ground_y, im.width, im.height + 26], fill=(84, 62, 48)); d.line([(0, 26 + ground_y), (im.width, 26 + ground_y)], fill=(110, 150, 70))
        big = cv.resize((cv.width * S, cv.height * S), Image.NEAREST)
        ImageDraw.Draw(big).text((8, 6), label, fill=(235, 235, 240))
        frames.append(big)
    frames[0].save('/mnt/user-data/outputs/mage_animations.gif', save_all=True, append_images=frames[1:], duration=33, loop=0)
    print(len(frames), 'frames')
