# The foes from the user's pictures (28 Nov; user: "can we do these next?"): each picture cut out and shrunk to game
# size the way the mage was (shrink.py: each block its commonest colour, the black outlines left to the game's
# own, eyes and glows kept), then its frames made from it: a bat's and an imp's wings flapping, a slime squashing,
# a skeleton's and an archer's steps, the archer drawing his bow. Writes them into defs.gd's SPRITES.
import sys; sys.path.insert(0, '/home/claude/codixel-work/foes')
from PIL import Image
from shrink import shrink
D = '/home/claude/codixel-work/foes/'
def load(name, **kw):
    return shrink(Image.open(D + 'cut_%s.png' % name), **kw)
def px_of(im):
    return {(x, y): im.getpixel((x, y))[:3] for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))[3]}
def wings(p, W, cx, body, k, ymax=999):
    # wings outside the body's half-width move by k pixels per 3 columns out (k < 0 up, > 0 down); only rows
    # down to ymax are wing, so a tail, hands or feet out to the side stay where they are
    q = {}
    for (x, y), c in p.items():
        d = abs(x - cx) - body
        dy = round(k * d / 3.0) if d > 0 and y <= ymax else 0
        q[(x, y + dy)] = c
    return q
def shift(p, cond, dx, dy):
    q = {k: c for k, c in p.items() if not cond(*k)}
    for (x, y), c in p.items():
        if cond(x, y): q[(x + dx, y + dy)] = c
    return q
def fit(p, W, H):
    # trimmed to W x H with whatever fell outside dropped
    return {k: c for k, c in p.items() if 0 <= k[0] < W and 0 <= k[1] < H}
SPR = {}
# the bat: 22 wide; its wings down for the second frame
bat = load('bat', w=22); W, H = bat.width, bat.height + 3
b = {(x, y + 1): c for (x, y), c in px_of(bat).items()}
SPR['bat1'] = (fit(b, W, H), W, H)
SPR['bat2'] = (fit(wings(b, W, 13, 3, 2), W, H), W, H)
# the slime: 16 wide, and squashed flat and wide for its hop
sl = load('slime', w=16)
W, H = 18, sl.height + 2
s1 = {(x + 1, y + 2): c for (x, y), c in px_of(sl).items()}
sq = sl.resize((sl.width + 2, max(2, sl.height - 2)), Image.NEAREST)
s2 = {(x, y + 4): c for (x, y), c in px_of(sq).items()}
SPR['slime'] = (s1, W, H); SPR['slime2'] = (fit(s2, W, H), W, H)
# the imp: 36 wide (the user's third picture, 28 Nov: "ok that still sucks try this one": already chunky pixel
# art, about 36 of its pixels across, so it shrinks to its own grid cleanly); its wings beating down
imp = load('imp', w=36, glow_share=0.3, keep=0.4); W, H = imp.width, imp.height + 3
i1 = {(x, y + 2): c for (x, y), c in px_of(imp).items()}
SPR['imp'] = (fit(i1, W, H), W, H)
# (28 Nov: "all the parts except the wings have errors where they are cut": the tail's flame, a hand and the
# feet were out past the body's width and moved with the wings; now only the wings' rows, down to row 18, move)
SPR['imp2'] = (fit(wings(i1, W, 18, 6, 1.2, 18), W, H), W, H)
SPR['imp3'] = (fit(wings(i1, W, 18, 6, -0.9, 18), W, H), W, H)
# the skeleton: 24 tall; a step (the far leg forward, the body up a pixel)
sk = load('skeleton', h=24); W, H = sk.width, 24
k1 = px_of(sk)
k2 = shift(k1, lambda x, y: y < 18, 0, -1)
k2 = shift(k2, lambda x, y: y >= 20 and x < W // 2, 1, 0)
SPR['skeleton'] = (k1, W, H); SPR['skeleton2'] = (fit(k2, W, H), W, H)
# the archer: 24 tall; a step; drawing his bow (an arrow nocked across it at his hand)
ar = load('archer', h=24); W, H = ar.width, 24
a1 = px_of(ar)
a2 = shift(a1, lambda x, y: y < 18, 0, -1)
a2 = shift(a2, lambda x, y: y >= 20 and x < W // 2, 1, 0)
a3 = dict(a1)
for x in range(W // 2 - 2, W):
    a3[(x, 11)] = (226, 214, 190)
a3[(W - 1, 11)] = (140, 210, 255)
SPR['archer'] = (a1, W, H); SPR['archer2'] = (fit(a2, W, H), W, H); SPR['archer_draw'] = (fit(a3, W, H), W, H)
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-+=[]{};:,<>?/|~'
def encode(groups):
    # one palette per foe (its frames share it): its colours gathered to at most 48 (median cut)
    allc = []
    for k in groups: allc += list(SPR[k][0].values())
    q = Image.new('RGB', (len(allc), 1)); [q.putpixel((i, 0), c) for i, c in enumerate(allc)]
    qq = q.quantize(48, method=Image.Quantize.MEDIANCUT).convert('RGB')
    m = {c: qq.getpixel((i, 0)) for i, c in enumerate(allc)}
    cols = sorted(set(m.values()), key=sum)
    ch = {c: CH[i] for i, c in enumerate(cols)}
    out = {}
    for k in groups:
        p, W, H = SPR[k]
        rows = [''.join(ch[m[p[(x, y)]]] if (x, y) in p else '.' for x in range(W)) for y in range(H)]
        out[k] = (rows, {v: '#%02x%02x%02x' % c for c, v in ch.items()})
    return out
FRAMES = {}
for g in (['bat1', 'bat2'], ['slime', 'slime2'], ['imp', 'imp2', 'imp3'], ['skeleton', 'skeleton2'], ['archer', 'archer2', 'archer_draw']):
    FRAMES.update(encode(g))
if __name__ == '__main__':
    import re
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    for k, (rows, pal) in FRAMES.items():
        if ('\t"%s": {"rows": [' % k) not in s:
            # a new frame goes in after its foe's last one (imp3 after imp2)
            prev = k[:-1] + str(int(k[-1]) - 1)
            a = s.index('}},', s.index('\t"%s": {"rows": [' % prev)) + 3
            s = s[:a] + '\n\t"%s": {"rows": []}},' % k + s[a:]
        a = s.index('\t"%s": {"rows": [' % k)
        b = s.index('}},', a) + 3
        body = '\t"%s": {"rows": [\n' % k + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % ', '.join('"%s": "%s"' % kv for kv in pal.items())
        s = s[:a] + body + s[b:]
    open(P, 'w').write(s)
    print('ok', {k: (len(r[0][0]), len(r[0])) for k, r in FRAMES.items()})
