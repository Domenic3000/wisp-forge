# Kit 2's undergrowth (30 Nov, the user's "Modular_Biome_Flora_2": 12 biomes, each 10 still plants and 2 animated) into
# game/scripts/undergrowth.gd: one palette for all of them, each plant's pixels, how it plays, and each biome's set.
# python3 -I build_undergrowth.py
import json, zlib, base64, colorsys
from PIL import Image

R = '/home/claude/wisp-forge/art/references/flora/undergrowth/'
OUT = '/home/claude/wisp-forge/game/scripts/undergrowth.gd'

# biome folder -> (flora type, snow: 0 either, 1 only off the snow, 2 only on it, density a slot)
BIOMES = [
	("sunscar_dunes", 3, 0, 0.35), ("murkfen_bog", 4, 0, 0.55), ("greyspire_peaks", 2, 1, 0.4),
	("rimefrost_steppe", 2, 2, 0.45), ("cinderwaste", 5, 0, 0.4), ("goldgrass_savanna", 8, 0, 0.6),
	("basalt_columns", 11, 0, 0.4), ("saltglass_flats", 13, 0, 0.35), ("sunken_mangroves", 14, 0, 0.45),
	("crystal_fields", 15, 0, 0.45), ("elder_canopy", 16, 0, 0.6), ("flower_meadows", 17, 0, 0.75),
]
# floating on water (the kit: "align that anchor with the water surface"): not on the ground; later, on water
FLOAT = {"split_lily_pads", "frogbit"}
# what a still is in the world: wood (logs, stumps, roots) or stone (crystals, salt, stones, mounds); else leaves
WOOD = {"nurse_log", "blackened_stump", "drift_stick", "breathing_roots", "barnacled_root", "cone_husks"}
STONE = {("crystal_fields", x) for x in ["amethyst_cluster", "opal_rosette", "glass_sedge", "tourmaline_fan", "quartz_cups",
	"sunstone_nodule", "shard_broom"]} | {("saltglass_flats", x) for x in ["salt_crust", "halite_knuckles", "salt_buttons"]} \
	| {("sunken_mangroves", x) for x in ["crab_burrow", "oyster_fan"]} | {("sunscar_dunes", "living_stones"),
	("basalt_columns", "scoria_moss"), ("basalt_columns", "rust_lichen"), ("basalt_columns", "basalt_blister"),
	("cinderwaste", "slag_lichen"), ("goldgrass_savanna", "termite_mound")}
# holding still in the wind (besides wood and stone): cacti, fungi, cups
RIGID = {"ribbed_barrel", "coinpad", "sulfur_cups", "staghorn_fungus", "turkey_tail"}
# rarer than the rest
RARE = {"termite_mound": 0.45, "nurse_log": 0.5, "blackened_stump": 0.6, "crab_burrow": 0.6, "smoking_vent": 0.5}
# plants whose bright colours shine (their own light): a colour only these use, bright and saturated
GLOW = {"banked_buds", "heat_calyx", "smoking_vent", "ember_shrub", "singing_quartz", "scoria_rosette", "sulfur_cups"}
# how an animated plant plays (render.comp `ugAnimPx`): reversible flowers open with the daylight (the kit: "advance to
# the open pose on the game trigger"; edelweiss's own trigger is the day), ping-pong forth and back, loops round
PLAY = {"reversible": 0, "loop": 2, "pingpong": 6}

plants = []     # dicts: name, biome, w, h, root, frames [list of rows of rgb or None], mat, rigid, anim, play, ticks
for folder, ft, snow, dens in BIOMES:
	a = json.load(open(R + folder + '/assets.json'))
	for x in a['assets']:
		if x['id'] in FLOAT:
			continue
		w, h = x['size']
		frs = []
		for f in x['frames']:
			im = Image.open(R + folder + '/' + f['file']).convert('RGBA')
			assert im.size == (w, h), (x['id'], im.size)
			frs.append([[(im.getpixel((i, j))[:3] if im.getpixel((i, j))[3] > 0 else None) for i in range(w)] for j in range(h)])
		anim = x['kind'] == 'sprite_animated'
		assert (len(frs) == 4) if anim else (len(frs) == 1), x['id']
		assert w <= 31 and h <= 31, x['id']
		mat = 1 if x['id'] in WOOD else (2 if (folder, x['id']) in STONE else 0)
		plants.append({"name": x['id'], "biome": folder, "w": w, "h": h, "root": int(x['ground_anchor_pixel'][0]),
			"frames": frs, "mat": mat, "rigid": mat != 0 or x['id'] in RIGID, "anim": anim,
			"play": PLAY[x['playback']] if anim else 0,
			"ticks": max(1, round(sum(x['durations_ms']) / len(x['durations_ms']) / 16.667)) if anim else 0})

# the palette: every colour, darkest first (index 0 empty)
cols = sorted({c for p in plants for fr in p['frames'] for row in fr for c in row if c}, key=lambda c: (sum(c), c))
assert len(cols) <= 1023, len(cols)
ci = {c: i + 1 for i, c in enumerate(cols)}
users = {}
for p in plants:
	for fr in p['frames']:
		for row in fr:
			for c in row:
				if c:
					users.setdefault(c, set()).add(p['name'])
glow = set()
for c, us in users.items():
	if us <= GLOW:
		hh, ll, ss = colorsys.rgb_to_hls(*(v / 255 for v in c))
		if ll > 0.5 and ss > 0.45:
			glow.add(ci[c])

def flood(px, keep, w, h, start):
	st = [start]
	while st:
		i = st.pop()
		if keep[i] or px[i] == 0:
			continue
		keep[i] = True
		x, y = i % w, i // w
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				xx, yy = x + dx, y + dy
				if 0 <= xx < w and 0 <= yy < h and not keep[yy * w + xx] and px[yy * w + xx]:
					st.append(yy * w + xx)

# every loose piece (not joined to the root, diagonals joining) gets a line of unseen cells to the nearest joined pixel,
# as foliage.gd `_rooted`: those hold it up and are never drawn (value 0 in every frame, 1 where they are)
def rooted(un, w, h, root):
	out = list(un)
	keep = [False] * (w * h)
	r0 = (h - 1) * w + min(max(root, 0), w - 1)
	if out[r0] == 0:
		r0 = next((h - 1) * w + x for x in range(w) if out[(h - 1) * w + x])
	flood(out, keep, w, h, r0)
	bridges = 0
	while True:
		best, bk, bd = -1, -1, w + h
		for i in range(w * h):
			if out[i] == 0 or keep[i]:
				continue
			for k in range(w * h):
				if keep[k]:
					d = max(abs(i % w - k % w), abs(i // w - k // w))
					if d < bd:
						bd, best, bk = d, i, k
		if best < 0:
			break
		bx, by, kx, ky = best % w, best // w, bk % w, bk // w
		for t in range(1, bd):
			j = round(by + (ky - by) * t / bd) * w + round(bx + (kx - bx) * t / bd)
			if out[j] == 0:
				out[j] = 1
				bridges += 1
		flood(out, keep, w, h, best)
	return out, bridges

px = []          # u16 values
loose = {}
for p in plants:
	w, h = p['w'], p['h']
	p['off'] = len(px)
	frames = [[ci[c] if c else 0 for row in fr for c in row] for fr in p['frames']]
	un = [1 if any(f[i] for f in frames) else 0 for i in range(w * h)]
	un2, nb = rooted(un, w, h, p['root'])
	if nb:
		loose[p['name']] = nb
	if p['anim']:
		for f in frames:
			px += f
		px += un2                                            # the fifth frame: where its cells are
	else:
		# (a still's unseen holding cells: value 1023, never drawn)
		px += [f if f else (1023 if un2[i] else 0) for i, f in enumerate(frames[0])]
if len(px) % 2:
	px.append(0)

words = []
words += [0] + [(c[0] << 16) | (c[1] << 8) | c[2] for c in cols] + [0] * (1023 - len(cols))   # 1024: the palette
gb = [0] * 32
for g in glow:
	gb[g >> 5] |= 1 << (g & 31)
words += gb                                                                                    # 32: the glow bits
words += [px[i] | (px[i + 1] << 16) for i in range(0, len(px), 2)]                             # the pixels, 2 a word
raw = b''.join(w.to_bytes(4, 'little') for w in words)
z = zlib.compress(raw, 9)
b64 = base64.b64encode(z).decode()

# the sets
sets = []
items = []
for folder, ft, snow, dens in BIOMES:
	mine = [(k, p) for k, p in enumerate(plants) if p['biome'] == folder]
	wts = [RARE.get(p['name'], 0.45 if p['anim'] else 1.0) for k, p in mine]
	tot = sum(wts)
	a0 = len(items)
	acc = 0.0
	for (k, p), wt in zip(mine, wts):
		acc += wt
		items.append(k | (min(255, round(acc / tot * 255)) << 8))
	sets.append((ft | (snow << 8), dens, a0, len(items)))
anims = [k for k, p in enumerate(plants) if p['anim']]
assert len(anims) <= 32 and len(plants) <= 255

def flag(p):
	return p['mat'] | (4 if p['anim'] else 0) | (8 if p['rigid'] else 0) | (p['play'] << 4) | (p['ticks'] << 16)

ln = lambda xs: ", ".join(xs)
lines = []
for i in range(0, len(b64), 160):
	lines.append('\t"%s",' % b64[i:i + 160])
gd = '''## Undergrowth from the user's "Modular_Biome_Flora_2" (30 Nov; user, of kit 1: "can we use this for the foliage?"): 12
## biomes' plants, ten still and two animated each, %d in all (the two floating on water wait for plants on water). Written
## by art/work/flora/build_undergrowth.py. gpu_world loads `data()` into a buffer gen.comp, render.comp and light.comp
## read (shaders/inc/ugart.comp): words 0-1023 the palette (0xRRGGBB, 0 empty: %d colours), 1024-1055 which colours
## shine (a bit each), then every plant's pixels as palette indices, two a word (a still's unseen holding cells 1023;
## an animated plant's four frames then where its cells are, 1 where only an unseen holding cell is).
## docs/generation.md "Kit 2's undergrowth" has the rest.
extends RefCounted

const PLANTS := [%s]
## each plant's w | h << 8 | its root's column << 16, its first pixel, and its flags (as the GLSL's below), and the animated ones
const DIM := [%s]
const OFF := [%s]
const FLAG := [%s]
const ANIM := [%s]
const RAW := %d
const DATA := "%s"

static func data() -> PackedByteArray:
	return Marshalls.base64_to_raw(DATA).decompress(RAW, FileAccess.COMPRESSION_DEFLATE)

## for every shader (Defs.glsl_prefix): UG_N plants with UG_DIM (w | h << 8 | its root's column << 16), UG_OFF (its first
## pixel, in pixels from the pixels' start) and UG_FLAG (0-1 what it is: 0 leaves, 1 wood, 2 stone; 4 animated; 8 holds
## still; its play << 4: 0 opens with the day, 2 loops, 6 there and back; ticks a frame << 16), UG_ANIM (the animated
## plants, by their number in a FOLIANIM2 cell), and the sets: UG_SET_N, UG_SET_FT (flora type | snow << 8: 1 only off
## the snow, 2 only on it), UG_SET_DENS, UG_SET_A / UG_SET_B (from, to in UG_ITEM), UG_ITEM (plant | its cumulative
## weight in 1/255ths << 8)
static func glsl() -> String:
	return """%s"""
'''
gl = ''
gl += '#define UG_N %d\\n' % len(plants)
gl += 'const uint UG_DIM[%d] = uint[%d](%s);\\n' % (len(plants), len(plants), ln('%du' % (p['w'] | (p['h'] << 8) | (min(p['root'], p['w'] - 1) << 16)) for p in plants))
gl += 'const uint UG_OFF[%d] = uint[%d](%s);\\n' % (len(plants), len(plants), ln('%du' % p['off'] for p in plants))
gl += 'const uint UG_FLAG[%d] = uint[%d](%s);\\n' % (len(plants), len(plants), ln('%du' % flag(p) for p in plants))
gl += '#define UG_ANIM_N %d\\n' % len(anims)
gl += 'const int UG_ANIM[%d] = int[%d](%s);\\n' % (len(anims), len(anims), ln(str(k) for k in anims))
gl += '#define UG_SET_N %d\\n' % len(sets)
gl += 'const int UG_SET_FT[%d] = int[%d](%s);\\n' % (len(sets), len(sets), ln(str(s[0]) for s in sets))
gl += 'const float UG_SET_DENS[%d] = float[%d](%s);\\n' % (len(sets), len(sets), ln('%.3f' % s[1] for s in sets))
gl += 'const int UG_SET_A[%d] = int[%d](%s);\\n' % (len(sets), len(sets), ln(str(s[2]) for s in sets))
gl += 'const int UG_SET_B[%d] = int[%d](%s);\\n' % (len(sets), len(sets), ln(str(s[3]) for s in sets))
gl += 'const uint UG_ITEM[%d] = uint[%d](%s);\\n' % (len(items), len(items), ln('%du' % i for i in items))
names = ln('"%s/%s"' % (p['biome'], p['name']) for p in plants)
open(OUT, 'w').write(gd % (len(plants), len(cols), names, ln(str(p['w'] | (p['h'] << 8) | (min(p['root'], p['w'] - 1) << 16)) for p in plants),
	ln(str(p['off']) for p in plants), ln(str(flag(p)) for p in plants), ln(str(k) for k in anims), len(raw), b64, gl))
print(len(plants), 'plants,', len(cols), 'colours,', len(glow), 'glowing,', len(anims), 'animated;', len(raw), 'bytes raw,', len(z), 'deflated; loose pieces held:', loose)
