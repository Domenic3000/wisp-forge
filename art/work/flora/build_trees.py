# The user's "Modular_Biome_Flora_1" kit (30 Nov) -> game/scripts/tree_art.gd: trees grown from the kit's parts by seed
# (the kit's own placement rule, written again here from its layout.js: the kit's scripts are not run), a few variants a
# species, each pixel with its colour (one shared palette) and what it is in the world (wood, leaves, roots, cactus,
# snow). gen.comp reads them from a buffer and grows each tree as background cells; render.comp draws each cell in
# its colour. python3 build_trees.py [preview.png]
import json, sys, base64, struct, zlib
from PIL import Image
R = '/home/claude/wisp-forge/art/references/flora/'
OUT = '/home/claude/wisp-forge/game/scripts/tree_art.gd'
SPECS = json.load(open(R + 'flora.json'))['species']
VARIANTS = 6
WOOD, LEAF, ROOT, CACTUS, SNOW, STALK, CAP = 1, 2, 3, 4, 5, 6, 7
FUNGI = {'mirecap_tower', 'shelf_fungus_column', 'glowing_stalk'}   # (their stalks STALK, their caps and shelves CAP)
CACTI = {'saguaro', 'prickly_pear'}
SNOWS = {'snow_spruce': {'#829fa5', '#b2cbd0', '#e2ece7'}}

def compose(spec, seed):
    M = 0xffffffff
    st = seed & M
    st = ((st ^ (st >> 16)) * 0x7feb352d) & M
    st = ((st ^ (st >> 15)) * 0x846ca68b) & M
    st ^= st >> 16
    box = [st]
    def draw():
        box[0] = (1664525 * box[0] + 1013904223) & M
        return box[0] / 4294967296
    def branch(group, x, y, flip):
        ch = spec['groups'][group]
        p = ch[int(draw() * len(ch))]
        w, h = p['size']; ax, ay = p['anchor']
        left = x - (w - 1 - ax if flip else ax); top = y - ay
        here = dict(file=p['file'], organ=p['organ'], x=left, y=top, w=w, h=h, flip=flip)
        before, after = [], []
        for s in p['sockets']:
            if draw() >= s.get('chance', 1):
                continue
            sx, sy = s['at']
            kid = branch(s['group'], left + (w - 1 - sx if flip else sx), top + sy, flip != bool(s.get('flip', False)))
            (before if s.get('behind', False) else after).extend(kid)
        return before + [here] + after
    return branch('base', 0, 0, False)

_img = {}
def img(f):
    if f not in _img:
        _img[f] = Image.open(R + f).convert('RGBA')
    return _img[f]

def hexc(c):
    return '#%02x%02x%02x' % c[:3]

def grow(sid, seed):
    spec = SPECS[sid]
    parts = compose(spec, seed)
    l = min(p['x'] for p in parts); t = min(p['y'] for p in parts)
    r = max(p['x'] + p['w'] for p in parts); b = max(p['y'] + p['h'] for p in parts)
    W, H = r - l, b - t
    col = [[None] * W for _ in range(H)]
    org = [[None] * W for _ in range(H)]
    for p in parts:
        im = img(p['file'])
        for j in range(p['h']):
            for i in range(p['w']):
                px = im.getpixel((p['w'] - 1 - i if p['flip'] else i, j))
                if px[3] == 0:
                    continue
                x, y = p['x'] - l + i, p['y'] - t + j
                col[y][x] = hexc(px); org[y][x] = p['organ']
    # the kit's join softening (botany.py `join_inks`, written again): a dark join colour with two or more
    # different neighbours, all of them filled, takes its lighter partner
    sh = dict(spec['join_shades'])
    new = [row[:] for row in col]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            c = col[y][x]
            if c in sh:
                ar = [col[y][x - 1], col[y][x + 1], col[y - 1][x], col[y + 1][x]]
                if all(a is not None for a in ar) and sum(a != c for a in ar) >= 2:
                    new[y][x] = sh[c]
    col = new
    # only what joins the root pixel (8 ways) stays: a loose speck would fall in the world
    rx, ry = -l, -t
    assert col[ry][rx] is not None, (sid, seed)
    seen = [[False] * W for _ in range(H)]
    q = [(rx, ry)]; seen[ry][rx] = True
    while q:
        x, y = q.pop()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and not seen[ny][nx] and col[ny][nx] is not None:
                    seen[ny][nx] = True; q.append((nx, ny))
    base_cols = set()
    for p in spec['groups']['base']:
        im = img(p['file'])
        base_cols |= {hexc(c) for c in im.getdata() if c[3]}
    mat = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not seen[y][x]:
                col[y][x] = None
                continue
            c, o = col[y][x], org[y][x]
            below = y - ry >= 1                       # (row 0 is the last above the ground; 1 down is the first underground)
            if o == 'root' or (below and c in base_cols and sid not in CACTI):
                m = ROOT if below else WOOD
            elif c in SNOWS.get(sid, ()):
                m = SNOW
            elif c in base_cols:
                m = CACTUS if sid in CACTI else (STALK if sid in FUNGI else WOOD)
            else:
                m = CAP if sid in FUNGI else LEAF
            mat[y][x] = m
    return dict(sid=sid, seed=seed, w=W, h=H, rx=rx, ry=ry, col=col, mat=mat, sig=tuple((p['file'], p['x'], p['y'], p['flip']) for p in parts))

trees = {}
for sid in SPECS:
    got, sigs, seed = [], set(), 1
    while len(got) < VARIANTS and seed < 400:
        t = grow(sid, seed * 7919 + 13)
        if t['sig'] not in sigs:
            sigs.add(t['sig']); got.append(t)
        seed += 1
    trees[sid] = got
pal = sorted({c for vs in trees.values() for t in vs for row in t['col'] for c in row if c})
assert len(pal) <= 511, len(pal)
pi = {c: k + 1 for k, c in enumerate(pal)}
order = list(SPECS)
# the buffer: [variant count, species count, per species (first | count << 16), per variant 4 words (pixel offset,
# w | h << 16, root x | root y << 16, crown x + 32768)], then the pixels two to a word (colour | what << 9)
nv = sum(len(trees[s]) for s in order)
head = [nv, len(order)]
vt, px = [], []
first = 0
for s in order:
    head.append(first | (len(trees[s]) << 16)); first += len(trees[s])
base_words = 2 + len(order) + nv * 4
for s in order:
    for t in trees[s]:
        off = base_words + len(px) // 2
        # (word 3: where its crown is, the mean column of its leaves (caps, snow) from the root, + 32768: gen.comp gives
        # overlapping leaves to the nearest crown, so a leaning tree keeps its own)
        lx = [x - t['rx'] for y in range(t['h']) for x in range(t['w']) if t['mat'][y][x] in (LEAF, SNOW, CAP)]
        co = int(round(sum(lx) / len(lx))) if lx else 0
        vt += [off, t['w'] | (t['h'] << 16), t['rx'] | (t['ry'] << 16), (co + 32768) & 0xFFFF]
        for y in range(t['h']):
            for x in range(t['w']):
                c = t['col'][y][x]
                px.append(0 if c is None else (pi[c] | (t['mat'][y][x] << 9)))
        if len(px) % 2:
            px.append(0)
words = head + vt + [px[k] | (px[k + 1] << 16) for k in range(0, len(px), 2)]
raw = struct.pack('<%dI' % len(words), *words)
up = max(t['ry'] + 1 for vs in trees.values() for t in vs)
down = max(t['h'] - t['ry'] - 1 for vs in trees.values() for t in vs)
side = max(max(t['rx'], t['w'] - 1 - t['rx']) for vs in trees.values() for t in vs)
src = '''## Trees from the user's "Modular_Biome_Flora_1" and "_2" kits (30 Nov; user: "i would like to start implementing this type of
## trees"). Written by art/work/flora/build_trees.py: each species grown from the kit's parts by %d seeds, every pixel
## a colour of PAL (1-based) and what it is in the world (1 wood, 2 leaves, 3 roots, 4 cactus, 5 snow, 6 a mushroom's
## stalk, 7 its cap). (Kit 2, 30 Nov: 37 species, 372 colours: a cell's colour is 9 bits.) gen_world
## loads DATA into a buffer gen.comp reads (`treePx`); render.comp colours a drawn tree's cells from PAL.
extends RefCounted

const SPECIES := %s
const PAL := %s
const UP := %d          # the most rows any tree reaches above its root pixel's row (inclusive)
const DOWN := %d        # and below it
const SIDE := %d        # and to either side
const RAW := %d         # (DATA is deflated)
const DATA := "%s"

static func data() -> PackedByteArray:
	return Marshalls.base64_to_raw(DATA).decompress(RAW, FileAccess.COMPRESSION_DEFLATE)

## for every shader (Defs.glsl_prefix): the palette, how far trees reach, and each species' number
static func glsl() -> String:
	var s := "#define TREE_UP %%d\\n#define TREE_DOWN %%d\\n#define TREE_SIDE %%d\\n" %% [UP, DOWN, SIDE]
	var pc := ["vec3(0.0)"]
	for h in PAL:
		var c := Color.html(h)
		pc.append("vec3(%%.4f, %%.4f, %%.4f)" %% [c.r, c.g, c.b])
	while pc.size() < 512:
		pc.append("vec3(0.0)")
	s += "const vec3 TREE_PAL[512] = vec3[512](%%s);\\n" %% ", ".join(pc)
	for k in SPECIES.size():
		s += "#define TS_%%s %%d\\n" %% [String(SPECIES[k]).to_upper(), k]
	return s
''' % (VARIANTS, json.dumps(order), json.dumps(pal), up, down, side, len(raw), base64.b64encode(zlib.compress(raw, 9)).decode())
open(OUT, 'w').write(src)
print(len(order), 'species', nv, 'variants', len(pal), 'colours', len(raw), 'bytes; up', up, 'down', down, 'side', side)
if len(sys.argv) > 1:
    # a sheet of every variant on a ground line, the soil below shown darker
    cw = max(t['w'] for vs in trees.values() for t in vs) + 4
    ch = up + down + 8
    sheet = Image.new('RGB', (cw * VARIANTS, ch * len(order)), (28, 32, 40))
    tint = {ROOT: 0.55}
    for si, s in enumerate(order):
        for vi, t in enumerate(trees[s]):
            ox = vi * cw + cw // 2 - t['rx']; oy = si * ch + 4 + up - t['ry']
            for y in range(si * ch + 4 + up + 1, (si + 1) * ch):
                for x in range(vi * cw, (vi + 1) * cw):
                    sheet.putpixel((x, y), (52, 42, 38))
            for y in range(t['h']):
                for x in range(t['w']):
                    c = t['col'][y][x]
                    if c:
                        rgb = tuple(bytes.fromhex(c[1:]))
                        k = tint.get(t['mat'][y][x], 1.0)
                        sheet.putpixel((ox + x, oy + y), tuple(int(v * k) for v in rgb))
    sheet.save(sys.argv[1])
