## The story's illustrated panels (story.gd, cutscene.gd): each grown in code at 320 x 180 from a seed, in the
## game's pixel style (no hand-drawn layouts: skies, ridgelines, trees, fire and the wisp's glow are made from
## parts, so they match the world's own look). `panel(name)` returns the Image; cutscene.gd scales it up crisp.
extends RefCounted

const MageRig := preload("res://scripts/mage_rig.gd")

const W := 320
const H := 180

static func panel(name: String) -> Image:
	var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(name) & 0x7fffffff
	match name:
		"hush": _hush_panel(img, rng)
		"fall": _fall_panel(img, rng)
		"camp": _camp_panel(img, rng)
		"wisp": _wisp_panel(img, rng)
		_: img.fill(Color(0.02, 0.02, 0.05))
	return img

# ------------------------------------------------------------------ parts ---
static func _put(img: Image, x: int, y: int, c: Color) -> void:
	if x >= 0 and y >= 0 and x < W and y < H:
		img.set_pixel(x, y, c)

static func _mix(img: Image, x: int, y: int, c: Color, a: float) -> void:
	if x >= 0 and y >= 0 and x < W and y < H and a > 0.0:
		img.set_pixel(x, y, img.get_pixel(x, y).lerp(c, clampf(a, 0.0, 1.0)))

## a night sky: dark at the top to a deep teal at the horizon `hz`, in bands (the game's sky has hard bands)
static func _sky(img: Image, hz: int, top: Color, low: Color) -> void:
	for y in H:
		var k := clampf(float(y) / float(maxi(hz, 1)), 0.0, 1.0)
		k = floorf(k * 7.0) / 7.0
		var c := top.lerp(low, k)
		for x in W:
			img.set_pixel(x, y, c)

static func _stars(img: Image, rng: RandomNumberGenerator, n: int, below: int) -> void:
	for k in n:
		var x := rng.randi_range(0, W - 1)
		var y := rng.randi_range(0, below)
		var b := rng.randf()
		var c := Color(1.0, 0.95, 0.85) if b < 0.2 else (Color(0.75, 0.85, 1.0) if b < 0.5 else Color(1, 1, 1))
		_mix(img, x, y, c, 0.35 + b * 0.65)
		if b > 0.93:
			for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				_mix(img, x + o.x, y + o.y, c, 0.35)

## the Hush: a patch where the stars are gone, ringed with a faint violet and reaching out in tendrils
static func _hush(img: Image, cx: float, cy: float, r: float, ph: float) -> void:
	var x0 := int(cx - r * 1.6)
	var x1 := int(cx + r * 1.6)
	var y0 := int(cy - r * 1.6)
	var y1 := int(cy + r * 1.6)
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var dx := float(x) - cx
			var dy := (float(y) - cy) * 1.1
			var ang := atan2(dy, dx)
			var wob := 1.0 + 0.2 * sin(ang * 5.0 + ph) + 0.12 * sin(ang * 13.0 - ph * 2.0) + 0.3 * maxf(0.0, sin(ang * 3.0 + ph * 0.5)) ** 6.0
			var d := sqrt(dx * dx + dy * dy) / (r * wob)
			if d < 0.92:
				_put(img, x, y, Color(0.008, 0.0, 0.02))
			elif d < 1.25:
				var rim := exp(-pow((d - 1.0) * 7.0, 2.0))
				var band := floorf(rim * 4.0) / 4.0
				_mix(img, x, y, Color(0.42, 0.16, 0.62), band * 0.75)
				if d < 1.0:
					_mix(img, x, y, Color(0.02, 0.0, 0.04), 0.7)

## a ridgeline of hills or mountains from `base` up, by the sum of a few waves; returns nothing, fills below it
static func _ridge(img: Image, rng: RandomNumberGenerator, base: float, amp: float, col: Color, rough: float) -> void:
	var p1 := rng.randf() * TAU
	var p2 := rng.randf() * TAU
	var p3 := rng.randf() * TAU
	for x in W:
		var fx := float(x)
		var h := base - amp * (0.5 + 0.35 * sin(fx * 0.013 + p1) + 0.25 * sin(fx * 0.031 + p2) + rough * 0.15 * sin(fx * 0.11 + p3))
		for y in range(int(h), H):
			_put(img, x, y, col)

## pines along a line: tiered dark triangles of their own heights
static func _pines(img: Image, rng: RandomNumberGenerator, base: float, n: int, hmin: int, hmax: int, col: Color) -> void:
	for k in n:
		var cx := rng.randi_range(-4, W + 4)
		var h := rng.randi_range(hmin, hmax)
		var top := int(base) - h
		for y in range(top, int(base) + 2):
			var t := float(y - top) / float(h)
			var tier := fmod(t * 3.0, 1.0)
			var half := int(1.0 + t * float(h) * 0.28 * (0.6 + 0.4 * tier))
			for x in range(cx - half, cx + half + 1):
				_put(img, x, y, col)
		for y in range(int(base), int(base) + 3):
			_put(img, cx, y, col.darkened(0.2))

## a glow: soft rings banded like the game's light
static func _glow(img: Image, cx: float, cy: float, r: float, col: Color, strength: float) -> void:
	for y in range(int(cy - r), int(cy + r) + 1):
		for x in range(int(cx - r), int(cx + r) + 1):
			var d := Vector2(float(x) - cx, float(y) - cy).length() / r
			if d < 1.0:
				var a := floorf((1.0 - d) * (1.0 - d) * 5.0) / 5.0
				_mix(img, x, y, col, a * strength)

## the wisp: a bright core and a cross of light
static func _wisp(img: Image, cx: int, cy: int, size: int) -> void:
	_glow(img, float(cx), float(cy), float(size) * 6.0, Color(0.35, 0.62, 1.0), 0.75)
	_glow(img, float(cx), float(cy), float(size) * 2.5, Color(0.7, 0.88, 1.0), 0.9)
	for k in range(-size * 2, size * 2 + 1):
		_mix(img, cx + k, cy, Color(0.6, 0.85, 1.0), 0.8 - absf(float(k)) / float(size * 2 + 1) * 0.7)
		_mix(img, cx, cy + k, Color(0.6, 0.85, 1.0), 0.8 - absf(float(k)) / float(size * 2 + 1) * 0.7)
	for y in range(cy - size / 2, cy + size / 2 + 1):
		for x in range(cx - size / 2, cx + size / 2 + 1):
			_put(img, x, y, Color(0.96, 0.99, 1.0))

## is this a thing (leaf, bark, stone, cloth) rather than the night sky? (the sky is dark and blue)
static func _solidish(c: Color) -> bool:
	return c.g > c.b * 0.95 or c.r > c.b * 0.95

# ----------------------------------------------------------------- panels ---
## the stars going out: deep space, a band of the galaxy, and the Hush eating into it
static func _hush_panel(img: Image, rng: RandomNumberGenerator) -> void:
	_sky(img, H, Color(0.01, 0.012, 0.04), Color(0.03, 0.035, 0.09))
	# the galaxy's band, a soft diagonal haze of violet and blue
	for y in H:
		for x in W:
			var d := absf(float(y) - (float(x) * 0.35 + 30.0)) / 34.0
			if d < 1.0:
				var n := 0.5 + 0.25 * sin(float(x) * 0.07 + float(y) * 0.11) + 0.25 * sin(float(x) * 0.023 - float(y) * 0.05)
				_mix(img, x, y, Color(0.22, 0.2, 0.42), floorf((1.0 - d) * n * 4.0) / 4.0 * 0.5)
	_stars(img, rng, 420, H - 1)
	_hush(img, 92.0, 92.0, 52.0, 1.3)
	# stars at its edge going dim, one with a dying flicker
	for k in 9:
		var a := rng.randf() * TAU
		var rr := 58.0 + rng.randf() * 10.0
		var sx := int(92.0 + cos(a) * rr)
		var sy := int(92.0 + sin(a) * rr / 1.1)
		_mix(img, sx, sy, Color(0.6, 0.55, 0.8), 0.45)
	_glow(img, 160.0, 64.0, 7.0, Color(0.85, 0.75, 1.0), 0.6)
	_put(img, 160, 64, Color(0.9, 0.85, 1.0))

## a light falling over Verdance's forests by night
static func _fall_panel(img: Image, rng: RandomNumberGenerator) -> void:
	_sky(img, 130, Color(0.015, 0.02, 0.06), Color(0.07, 0.14, 0.2))
	_stars(img, rng, 170, 120)
	_hush(img, 52.0, 30.0, 22.0, 0.4)
	_ridge(img, rng, 128.0, 34.0, Color(0.05, 0.07, 0.11), 1.0)
	_ridge(img, rng, 150.0, 18.0, Color(0.03, 0.05, 0.07), 0.6)
	_pines(img, rng, 156.0, 44, 10, 22, Color(0.02, 0.035, 0.04))
	_ridge(img, rng, 176.0, 8.0, Color(0.01, 0.02, 0.02), 0.3)
	# the falling light: a long tail from the upper right, its head bright
	var hx := 196.0
	var hy := 92.0
	for k in 120:
		var t := float(k) / 120.0
		var x := hx + t * 110.0
		var y := hy - t * 78.0
		var a := (1.0 - t) * (1.0 - t)
		_mix(img, int(x), int(y), Color(0.65, 0.85, 1.0), a * 0.9)
		_mix(img, int(x), int(y) + 1, Color(0.4, 0.6, 1.0), a * 0.5)
		if k % 9 == 0:
			_mix(img, int(x) + rng.randi_range(-3, 3), int(y) + rng.randi_range(1, 5), Color(0.8, 0.9, 1.0), a * 0.6)
	_wisp(img, int(hx), int(hy), 2)

## the young mage's fire, and the light come down beside it (28 Nov; user: "the part with the mage by the fire looks
## like very basic art"): the game's own mage (his sprite and the rig's hat, beard, scarf and staff, doubled), lit by
## the fire on the side that faces it and by the wisp's blue from above; an oak and pines round a clearing, a ring of
## stones with crossed logs and layered flames, sparks and smoke going up, a bedroll and a pack, grass in front
static func _camp_panel(img: Image, rng: RandomNumberGenerator) -> void:
	var gy := 146                                   # the ground's top
	var fx := 186.0                                 # the fire
	var fy := float(gy) + 1.0
	_sky(img, 118, Color(0.012, 0.016, 0.05), Color(0.06, 0.1, 0.15))
	_stars(img, rng, 170, 110)
	_hush(img, 262.0, 26.0, 15.0, 2.2)
	_ridge(img, rng, 112.0, 30.0, Color(0.04, 0.06, 0.1), 1.0)
	_ridge(img, rng, 126.0, 14.0, Color(0.03, 0.045, 0.07), 0.6)
	_pines(img, rng, 136.0, 30, 12, 26, Color(0.02, 0.032, 0.045))
	# the ground: soil under a grassy top, two tones, darker away from the fire
	for y in range(gy, H):
		for x in W:
			var c := Color(0.07, 0.05, 0.035) if (x * 7 + y * 13) % 11 > 2 else Color(0.09, 0.065, 0.045)
			if y < gy + 3:
				c = Color(0.06, 0.11, 0.05) if (x + y) % 3 != 0 else Color(0.08, 0.14, 0.06)
			_put(img, x, y, c)
	# an oak at the left: a broad trunk with bark, roots, and a crown of leaf clumps
	_oak(img, rng, 52, gy)
	# pines near at the right, their trunks over the ground
	_pine(img, 274, gy, 74, Color(0.016, 0.04, 0.026))
	_pine(img, 300, gy, 56, Color(0.014, 0.034, 0.022))
	_pine(img, 246, gy, 46, Color(0.02, 0.046, 0.03))
	# the fire's light: on the ground, the trunks and the trees' near sides (banded, warm)
	for y in range(40, H):
		for x in W:
			var d := Vector2((float(x) - fx) / 1.25, float(y) - (fy - 6.0)).length()
			var li := clampf(1.0 - d / 92.0, 0.0, 1.0)
			li = floorf(li * li * 6.0) / 6.0
			if li > 0.0:
				var c0 := img.get_pixel(x, y)
				# (things and the ground take the light; the open sky only the faintest of it)
				var takes := (0.45 + c0.v * 2.0) if (y >= gy or _solidish(c0)) else 0.08
				img.set_pixel(x, y, c0 + Color(0.55, 0.26, 0.09) * li * takes)
	# a bedroll and a pack by the oak
	for y in range(gy - 5, gy):
		for x in range(76, 104):
			var e := x == 76 or x == 103 or y == gy - 5
			_put(img, x, y, Color(0.4, 0.16, 0.14) if not e else Color(0.24, 0.09, 0.08))
	for x in range(76, 104, 6):
		for y in range(gy - 5, gy):
			_put(img, x, y, Color(0.55, 0.42, 0.22))
	for y in range(gy - 11, gy):
		for x in range(106, 114):
			_put(img, x, y, Color(0.34, 0.22, 0.12) if x > 106 and y > gy - 11 else Color(0.2, 0.12, 0.06))
	_put(img, 109, gy - 12, Color(0.5, 0.35, 0.15))
	# the ring of stones and the crossed logs
	for k in 9:
		var sx := int(fx) - 15 + k * 4
		var sh := 2 + (k * 5) % 2
		for y in range(gy - sh, gy + 1):
			for x in range(sx, sx + 3):
				_put(img, x, y, Color(0.33, 0.32, 0.34) if y == gy - sh else Color(0.2, 0.19, 0.22))
	for k in 16:
		_put(img, int(fx) - 8 + k, gy - 2 - k / 4, Color(0.3, 0.17, 0.08))
		_put(img, int(fx) - 8 + k, gy - 1 - k / 4, Color(0.18, 0.1, 0.05))
		_put(img, int(fx) + 8 - k, gy - 2 - k / 4, Color(0.34, 0.19, 0.09))
		_put(img, int(fx) + 8 - k, gy - 1 - k / 4, Color(0.2, 0.11, 0.05))
	# the flames: three layers of tongues, outer red to a white heart
	for layer in 4:
		var hmul: float = [1.0, 0.78, 0.55, 0.3][layer]
		var col: Color = [Color(0.85, 0.22, 0.08), Color(1.0, 0.5, 0.12), Color(1.0, 0.82, 0.3), Color(1.0, 0.97, 0.8)][layer]
		var wid: float = [9.0, 7.0, 5.0, 2.5][layer]
		for x in range(int(fx - wid), int(fx + wid) + 1):
			var dx := (float(x) - fx) / wid
			var h := (1.0 - dx * dx) * 24.0 * hmul * (0.75 + 0.25 * sin(float(x) * 1.7 + float(layer)))
			var tip := 2.0 + 3.0 * absf(sin(float(x) * 2.3))
			for y in range(int(fy - 3.0 - h - tip), int(fy - 2.0)):
				if float(y) < fy - 3.0 - h and (x + layer) % 2 == 0:
					continue
				_put(img, x, y, col)
	# sparks and a little smoke going up
	for k in 22:
		var t := rng.randf()
		var sx2 := fx + sin(t * 9.0 + float(k)) * (3.0 + t * 12.0)
		var sy2 := fy - 28.0 - t * 70.0
		_mix(img, int(sx2), int(sy2), Color(1.0, 0.7, 0.3), 1.0 - t * 0.8)
	for k in 70:
		var t2 := float(k) / 70.0
		var sx3 := fx + 4.0 + sin(t2 * 7.0) * 6.0 + t2 * 18.0
		var sy3 := fy - 30.0 - t2 * 80.0
		var r := 2.0 + t2 * 5.0
		for y in range(int(sy3 - r), int(sy3 + r) + 1):
			for x in range(int(sx3 - r), int(sx3 + r) + 1):
				if Vector2(float(x) - sx3, float(y) - sy3).length() < r and (x + y) % 2 == 0:
					_mix(img, x, y, Color(0.3, 0.28, 0.32), 0.12 * (1.0 - t2))
	# the mage, standing at the fire's left and facing it, looking up at what's coming down
	_mage(img, 150, gy, fx, fy - 10.0, Vector2(222.0, 92.0))
	# the wisp coming down over the fire, its trail of sparkles behind it, its light blue on the grass
	for k in 60:
		var t3 := float(k) / 60.0
		var wx := 222.0 + t3 * 70.0
		var wy := 92.0 - t3 * 60.0 + sin(t3 * 9.0) * 3.0
		_mix(img, int(wx), int(wy), Color(0.6, 0.82, 1.0), (1.0 - t3) * 0.7)
		if k % 5 == 0:
			_mix(img, int(wx) + rng.randi_range(-2, 2), int(wy) + rng.randi_range(-3, 3), Color(0.9, 0.96, 1.0), (1.0 - t3) * 0.9)
	_wisp(img, 222, 92, 2)
	# grass blades in front, dark against the light
	for x in W:
		if (x * 37) % 7 < 3:
			var h2 := 2 + (x * 13) % 5
			for y in range(H - h2, H):
				_put(img, x, y, Color(0.02, 0.05, 0.025))

## an oak: a broad trunk with bark and roots, boughs, and a crown of overlapping leaf clumps lit from above
static func _oak(img: Image, rng: RandomNumberGenerator, cx: int, gy: int) -> void:
	var th := 70
	for y in range(gy - th, gy + 1):
		var t := float(gy - y) / float(th)
		var hw := int(5.0 - t * 2.0 + (3.0 if y > gy - 6 else 0.0) * float(y - (gy - 6)) / 6.0)
		for x in range(cx - hw, cx + hw + 1):
			var bark := (x + y / 5) % 3 == 0
			var edge := x == cx + hw                       # (the side toward the fire, a little lighter)
			_put(img, x, y, Color(0.22, 0.14, 0.08) if edge else (Color(0.1, 0.065, 0.04) if bark else Color(0.15, 0.095, 0.055)))
	for b in [[-1, 48, 18], [1, 56, 16], [-1, 62, 10]]:
		for k in int(b[2]):
			_put(img, cx + int(b[0]) * k, gy - int(b[1]) - k / 2, Color(0.14, 0.09, 0.05))
			_put(img, cx + int(b[0]) * k, gy - int(b[1]) - k / 2 + 1, Color(0.14, 0.09, 0.05))
	for k in 34:
		var a := rng.randf() * TAU
		var rr := rng.randf() * 26.0
		var cx2 := float(cx) + cos(a) * rr * 1.3
		var cy2 := float(gy - th - 6) + sin(a) * rr * 0.6
		var r := 7.0 + rng.randf() * 6.0
		for y in range(int(cy2 - r), int(cy2 + r) + 1):
			for x in range(int(cx2 - r), int(cx2 + r) + 1):
				var dv := Vector2(float(x) - cx2, float(y) - cy2)
				if dv.length() < r:
					# lit from above (the moon) and from the lower right (the fire): four bands, darkest underneath
					var shade := clampf(0.45 - dv.y / r * 0.45 + dv.x / r * 0.25, 0.0, 1.0)
					shade = floorf(shade * 4.0) / 4.0
					var c := Color(0.02, 0.045, 0.028).lerp(Color(0.07, 0.15, 0.075), shade)
					var hsh := absi((x * 73856093) ^ (y * 19349663)) % 13
					if hsh == 0:
						c = c.lightened(0.2)
					elif hsh == 1:
						c = c.darkened(0.3)
					_put(img, x, y, c)

## a near pine: a trunk and tiers of boughs, each tier's edge a little lighter
static func _pine(img: Image, cx: int, gy: int, h: int, col: Color) -> void:
	for y in range(gy - 8, gy + 1):
		_put(img, cx, y, Color(0.1, 0.06, 0.04))
		_put(img, cx + 1, y, Color(0.08, 0.05, 0.03))
	var tiers := 5
	for k in tiers:
		var top := gy - h + k * (h - 8) / tiers
		var bot := top + (h - 8) / tiers + 6
		for y in range(top, bot):
			var t := float(y - top) / float(bot - top)
			var half := int(1.0 + t * (4.0 + float(k) * 2.6))
			for x in range(cx - half, cx + half + 2):
				var c := col
				if x == cx - half:
					c = col.lightened(0.22)                   # (toward the fire)
				elif x == cx + half + 1 or y == bot - 1:
					c = col.darkened(0.4)
				elif (y + x / 2) % 3 == 0:
					c = col.lightened(0.08)                   # (rows of needles)
				_put(img, x, y, c)

## the game's mage (his sprite "mage" and the rig's simulated parts at rest, as the overlay draws him), doubled, with
## his feet at (fx0, gy): lit warm on the side toward the fire at (lx, ly), blue on top from the wisp at `wisp`
static func _mage(img: Image, fx0: int, gy: int, lx: float, ly: float, wisp: Vector2) -> void:
	# (30 Nov, the user's own frames: his back layer, the staff, his front layer)
	var rows: Array = Defs.SPRITES["mage"]["rows"]
	var rig = MageRig.new()
	for k in 60:
		rig.update("mage", Vector2.ZERO, Vector2.ZERO)
	var px := {}
	for lk in ["mage", "staff", "mage_f"]:
		if lk == "staff":
			var st: Dictionary = rig.staff_pixels(Color(0.45, 0.75, 1.0))
			for p in st:
				px[p] = st[p]
			continue
		var lr: Array = Defs.SPRITES[lk]["rows"]
		var lp: Dictionary = Defs.SPRITES[lk]["pal"]
		for y in lr.size():
			var row: String = lr[y]
			for x in row.length():
				if row[x] != ".":
					px[Vector2i(x, y)] = Color.html(lp[row[x]])
	# its outline ring
	var ring := {}
	for p in px:
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if not px.has(p + o):
				ring[p + o] = true
	var hgt := rows.size()
	var ox := fx0 - String(rows[0]).length()
	var oy := gy - hgt * 2
	for p in ring:
		for d in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
			_put(img, ox + p.x * 2 + d.x, oy + p.y * 2 + d.y, MageRig.OUTLINE)
	for p in px:
		var c: Color = px[p]
		var wx := float(ox + p.x * 2)
		var wy := float(oy + p.y * 2)
		# night: dim and cool; the fire's warmth on what faces it; the wisp's blue from above
		var lit := c * Color(0.42, 0.42, 0.58)
		var toward := clampf(1.0 - Vector2(wx - lx, wy - ly).length() / 70.0, 0.0, 1.0)
		var side := 1.0 if not px.has(p + Vector2i(1, 0)) else 0.55
		lit += Color(c.r * 0.9 + 0.12, c.g * 0.55 + 0.05, c.b * 0.25, 0.0) * toward * side
		if not px.has(p + Vector2i(0, -1)):
			lit = lit.lerp(Color(0.55, 0.78, 1.0), 0.35 * clampf(1.0 - Vector2(wx - wisp.x, wy - wisp.y).length() / 120.0, 0.0, 1.0))
		lit.a = 1.0
		for d in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
			_put(img, int(wx) + d.x, int(wy) + d.y, lit)

## the wisp up close, frightened and bright, the dark at the edges
static func _wisp_panel(img: Image, rng: RandomNumberGenerator) -> void:
	img.fill(Color(0.01, 0.01, 0.03))
	_stars(img, rng, 90, H - 1)
	for y in H:
		for x in W:
			var e := minf(minf(float(x), float(W - 1 - x)), minf(float(y), float(H - 1 - y)))
			var ang := atan2(float(y) - 90.0, float(x) - 160.0)
			var reach := 26.0 + 12.0 * sin(ang * 7.0) + 8.0 * sin(ang * 17.0 + 1.0)
			if e < reach:
				_mix(img, x, y, Color(0.008, 0.0, 0.02), floorf((1.0 - e / reach) * 4.0) / 4.0 * 0.95)
	_glow(img, 160.0, 90.0, 80.0, Color(0.2, 0.36, 0.8), 0.45)
	_wisp(img, 160, 90, 6)
	for k in 14:
		var a := rng.randf() * TAU
		var rr := 18.0 + rng.randf() * 34.0
		_mix(img, int(160.0 + cos(a) * rr), int(90.0 + sin(a) * rr * 0.8), Color(0.8, 0.92, 1.0), 0.8)
