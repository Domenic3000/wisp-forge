## The guardians' bodies, grown from parts into pixel frames (no hand-drawn sprites).
##
## `frames(id, body)` draws every frame a guardian needs into Images, keyed "<id>", "<id>_walk0".. etc.
## A body plan (body["plan"]) puts parts together: blobs (shaded ellipses with a skin: fur, moss,
## warts, spots, scales), limbs (tapered capsules), polygons (horns, beaks, feathers, spikes), eyes;
## a dark outline goes round the whole. Plans and their features:
##   beast   four legs, a neck and head; antlers (forest), a mane (savanna), crystal spikes along the
##           back (tundra), ears, a short, long or tufted tail. Frames: idle, walk0-3, wind (head
##           down, crouched, jaws open), air (legs tucked)
##   bird    body, hooked beak, crest, two wings and a fanned tail. Frames: fly0-3 (wingbeat), wind
##           (wings raised, talons out), dive (wings swept back)
##   toad    a broad squat body, eyes on top, throat sac, folded hind legs. Frames: idle, walk0-3
##           (a hop's squash and stretch), wind (crouched, sac puffed), air
##   fungus  a stalk on writhing roots under a spotted cap, eyes in the stalk. Frames: idle, walk0-3, wind, air
##   serpent a head (head, head_open) and round body segments (seg0..segN-1, shrinking to the tail),
##           drawn along its trail by overlay.gd
## The art faces right; overlay.gd mirrors it. Feet rest on the bottom row (the sprite hangs from them).
extends RefCounted

# --------------------------------------------------------------- canvas ---
## (28 Nov, the art pass after the mage's new look; user: "fix up the boss artwork as well and make them more
## detailed too"): five tones a colour, not four, shifting in hue as well as brightness (shadows lean cool,
## lights warm); a 2x2 ordered dither only where one tone turns into the next, so a form's shading reads as
## soft without a checker over everything; each part drawn over another casts a thin shade on it along its
## edge (so a near leg stands off the body, a head off its neck); a rim of light along the edges facing the
## light; and an outline in a deep shade of whatever it wraps rather than one black.
class Canvas:
	var img: Image
	var w := 0
	var h := 0
	var seed_ := 0
	var part := PackedInt32Array()     # which part drew each pixel (0 none), in drawing order
	var cur := 0
	var _ramps := {}
	var part_skin := {}                # part -> its skin ("fur", "moss", "feathers"...), for the edges' tufts
	func _init(ww: int, hh: int, sd: int) -> void:
		w = ww
		h = hh
		seed_ = sd
		img = Image.create(w, h, false, Image.FORMAT_RGBA8)
		img.fill(Color(0, 0, 0, 0))
		part.resize(w * h)
		part.fill(0)

	func px(x: int, y: int, c: Color) -> void:
		if x >= 0 and y >= 0 and x < w and y < h:
			img.set_pixel(x, y, c)
			part[y * w + x] = cur

	## a new part begins (each blob, limb and polygon is one)
	func begin(kind := "") -> void:
		cur += 1
		if kind != "":
			part_skin[cur] = kind

	func hash01(x: int, y: int) -> float:
		var n := (x * 374761393 + y * 668265263 + seed_ * 2147483) & 0x7fffffff
		n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
		return float(n & 0xffff) / 65535.0

	## a hue moved `amt` of the way round the shorter way toward `to`
	static func _hue_to(hh: float, to: float, amt: float) -> float:
		return fposmod(hh + wrapf(to - hh, -0.5, 0.5) * amt, 1.0)

	## the five tones of a colour: deep shadow, shadow, the colour, light, highlight
	func ramp(base: Color) -> Array:
		var key := base.to_rgba32()
		if _ramps.has(key):
			return _ramps[key]
		var hh := base.h
		var ss := base.s
		var vv := base.v
		var r := [
			Color.from_hsv(_hue_to(hh, 0.7, 0.14 * ss), clampf(ss * 1.12 + 0.04, 0.0, 1.0), vv * 0.5, base.a),
			Color.from_hsv(_hue_to(hh, 0.7, 0.07 * ss), clampf(ss * 1.05 + 0.02, 0.0, 1.0), vv * 0.74, base.a),
			base,
			Color.from_hsv(_hue_to(hh, 0.12, 0.06 * ss), ss * 0.9, vv + (1.0 - vv) * 0.24 + 0.03, base.a),
			Color.from_hsv(_hue_to(hh, 0.12, 0.12 * ss), ss * 0.74, vv + (1.0 - vv) * 0.48 + 0.06, base.a),
		]
		_ramps[key] = r
		return r

	## a tone of base for shade s (0 shadow .. 1 lit), at pixel x, y: five bands, dithered only close to where
	## one band meets the next
	func tone(base: Color, s: float, x := 0, y := 0) -> Color:
		var r := ramp(base)
		var bands := [0.16, 0.42, 0.76, 0.94]
		var k := 0
		while k < 4 and s >= bands[k]:
			k += 1
		# near a band's edge: a 2x2 ordered dither between the two tones
		var bay: float = [0.125, 0.625, 0.875, 0.375][(y & 1) * 2 + (x & 1)]
		for e in 4:
			var dd: float = s - bands[e]
			if absf(dd) < 0.035:
				k = e + 1 if dd / 0.035 * 0.5 + 0.5 > bay else e
				break
		return r[k]

	## a skin's pattern over a lit pixel
	func skin(c: Color, kind: String, alt: Color, x: int, y: int, s: float) -> Color:
		var r := hash01(x, y)
		match kind:
			"fur":
				# short strands slanting back and down, darker in a strand's shadow, a lit tip now and then
				if (x + y + int(r * 2.0)) % 4 == 0 and r < 0.7:
					return c.darkened(0.14)
				if (x + y) % 4 == 1 and r > 0.88 and s > 0.5:
					return c.lightened(0.1)
			"moss":
				if r < 0.2 + 0.25 * s:
					return tone(alt, s, x, y)
			"warts":
				# a wart: a lit bump with its shadow under it
				if r < 0.06:
					return c.lightened(0.25)
				if hash01(x, y - 1) < 0.06:
					return c.darkened(0.22)
			"spots":
				if hash01(x / 4, y / 4) < 0.22 and r < 0.85:
					return tone(alt, s, x, y).lightened(0.1)
			"feathers":
				# small overlapping feathers: each a scallop, dark along its lower edge
				var fx := posmod(x + (y / 2) * 2, 4)
				if posmod(y, 2) == 1 and (fx == 0 or fx == 3):
					return c.darkened(0.13)
				if posmod(y, 2) == 0 and fx == 1 and s > 0.45:
					return c.lightened(0.08)
			"scales":
				# rows of overlapping scales: each a curve, dark along its lower edge, lit along its upper
				var sx := posmod(x + (y / 3) * 2, 4)
				var sy := posmod(y, 3)
				if sy == 2 and sx != 0:
					return c.darkened(0.16)
				if sy == 0 and sx == 2 and s > 0.4:
					return c.lightened(0.1)
		return c

	## a shaded ellipse (turned by rot), with a skin
	func blob(cx: float, cy: float, rx: float, ry: float, base: Color, kind := "", alt := Color(), rot := 0.0, top_only := false) -> void:
		begin(kind)
		var ext := maxf(rx, ry) + 1.0
		var cr := cos(-rot)
		var sr := sin(-rot)
		for y in range(int(cy - ext), int(cy + ext) + 1):
			for x in range(int(cx - ext), int(cx + ext) + 1):
				var ox := x + 0.5 - cx
				var oy := y + 0.5 - cy
				var lx := ox * cr - oy * sr
				var ly := ox * sr + oy * cr
				var u := lx / rx
				var v := ly / ry
				var d := u * u + v * v
				if d > 1.0 or (top_only and ly > 0.0):
					continue
				# a rounded form lit from up and behind (upper left): bright toward the light, falling off to the
				# far side, and a band of reflected dark just inside the edge away from it
				var s := 0.62 - 0.5 * (u * 0.5 + v * 0.75) - (0.16 if d > 0.74 and (u * 0.5 + v * 0.75) > -0.1 else 0.0)
				px(x, y, skin(tone(base, s, x, y), kind, alt, x, y, s))

	## a tapered capsule from a (radius r0) to b (radius r1), shaded across its width
	func limb(a: Vector2, b: Vector2, r0: float, r1: float, base: Color, kind := "", alt := Color()) -> void:
		begin(kind)
		var ab := b - a
		var l2 := maxf(ab.length_squared(), 0.0001)
		var ext := maxf(r0, r1) + 1.0
		var lo := Vector2(minf(a.x, b.x), minf(a.y, b.y)) - Vector2(ext, ext)
		var hi := Vector2(maxf(a.x, b.x), maxf(a.y, b.y)) + Vector2(ext, ext)
		for y in range(int(lo.y), int(hi.y) + 1):
			for x in range(int(lo.x), int(hi.x) + 1):
				var p := Vector2(x + 0.5, y + 0.5)
				var t := clampf((p - a).dot(ab) / l2, 0.0, 1.0)
				var q := a + ab * t
				var r := lerpf(r0, r1, t)
				var o := p - q
				if o.length() > r:
					continue
				var n := o / maxf(r, 0.5)
				var s := 0.64 - 0.52 * (n.x * 0.5 + n.y * 0.75)
				px(x, y, skin(tone(base, s, x, y), kind, alt, x, y, s))

	func poly(pts: PackedVector2Array, c: Color, shade := true) -> void:
		begin()
		var lo := Vector2(1e9, 1e9)
		var hi := Vector2(-1e9, -1e9)
		for p in pts:
			lo = lo.min(p)
			hi = hi.max(p)
		for y in range(int(lo.y), int(hi.y) + 1):
			for x in range(int(lo.x), int(hi.x) + 1):
				var p2 := Vector2(x + 0.5, y + 0.5)
				if Geometry2D.is_point_in_polygon(p2, pts):
					var s := 0.68 - 0.6 * ((p2.y - lo.y) / maxf(hi.y - lo.y, 1.0) - 0.5) if shade else 0.6
					px(x, y, tone(c, s, x, y))

	func line(a: Vector2, b: Vector2, c: Color, thick := 1.0) -> void:
		var n := int(ceil(a.distance_to(b) * 2.0)) + 1
		for k in n + 1:
			var p := a.lerp(b, float(k) / float(n))
			if thick <= 1.0:
				px(int(p.x), int(p.y), c)
			else:
				for dy in range(-1, 1):
					for dx in range(-1, 1):
						if Vector2(dx + 0.5, dy + 0.5).length() <= thick * 0.6:
							px(int(p.x) + dx, int(p.y) + dy, c)

	## a glowing eye: a bright pixel pair with a dark pupil edge, and a white glint (on bigger bodies a dark
	## socket round it, so it reads against the face)
	func eye(x: float, y: float, c: Color) -> void:
		var ix := int(x)
		var iy := int(y)
		px(ix, iy, c.lightened(0.4))
		px(ix + 1, iy, c)
		px(ix, iy + 1, c.darkened(0.3))
		# (the socket and glint only where the face is: on a small body they'd stick out of it)
		if ix + 1 < w and iy + 1 < h and img.get_pixel(ix + 1, iy + 1).a > 0.5:
			px(ix + 1, iy + 1, c.darkened(0.5))
		if ix + 1 < w and iy >= 1 and img.get_pixel(ix + 1, iy - 1).a > 0.5:
			px(ix + 1, iy - 1, Color(1, 1, 0.95).lerp(c, 0.2))

	## A furred or mossy part's edge broken into tufts (user, 28 Nov: "give the impression of fur especially
	## the silhouette"): along its top and bottom edges every few columns a strand sticks out a pixel or two
	## (up off the back, down off the belly and legs), and now and then one off its sides; feathers get a
	## smaller, softer fringe
	func _tufts() -> void:
		if part_skin.is_empty():
			return
		var src: Image = img.duplicate()
		var pa: PackedInt32Array = part.duplicate()
		for y in h:
			for x in w:
				if src.get_pixel(x, y).a > 0.5:
					continue
				for o in [Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 0), Vector2i(-1, 0)]:
					var q: Vector2i = Vector2i(x, y) + o
					if q.x < 0 or q.y < 0 or q.x >= w or q.y >= h or src.get_pixel(q.x, q.y).a < 0.5:
						continue
					var kind: String = part_skin.get(pa[q.y * w + q.x], "")
					if kind != "fur" and kind != "moss":
						continue
					var r := hash01(x, y)
					var every := 3 if kind != "feathers" else 4
					var ok := false
					if o.y != 0:
						ok = posmod(x + int(hash01(x / 3, 7) * 3.0), every) == 0 and r < 0.85
					else:
						ok = r < (0.25 if kind != "feathers" else 0.12)
					if not ok:
						continue
					var nc: Color = src.get_pixel(q.x, q.y)
					img.set_pixel(x, y, nc.darkened(0.12))
					part[y * w + x] = pa[q.y * w + q.x]
					# a longer strand now and then, off the back and the belly
					var y2: int = y - int(o.y)
					if o.y != 0 and kind != "feathers" and r < 0.35 and y2 >= 0 and y2 < h and src.get_pixel(x, y2).a < 0.5:
						img.set_pixel(x, y2, nc.darkened(0.2))
						part[y2 * w + x] = pa[q.y * w + q.x]
					break

	## The finish, then a dark outline round every drawn pixel: each part's pixels beside a part drawn later
	## (in front of it) take a step of shade (it casts a thin shadow there, so the parts stand apart); the
	## pixels with open air toward the light (up and to the left) catch a rim of it; then the outline, in a
	## deep shade of whatever it wraps, mixed with c.
	func outline(c: Color) -> void:
		_tufts()
		var src: Image = img.duplicate()
		var pa: PackedInt32Array = part.duplicate()
		for y in h:
			for x in w:
				var col: Color = src.get_pixel(x, y)
				if col.a < 0.5:
					continue
				var me: int = pa[y * w + x]
				# a part drawn later just up or to the left of this pixel (toward the light) shades it: its shadow
				# falls down and away; deeper where the two are different stuff (a leg over a belly, a mane over a
				# neck) than where they're the same hide
				var front := 0.0
				for o in [Vector2i(-1, 0), Vector2i(0, -1)]:
					var q: Vector2i = Vector2i(x, y) + o
					if q.x >= 0 and q.y >= 0 and src.get_pixel(q.x, q.y).a > 0.5 and pa[q.y * w + q.x] > me:
						var qc: Color = src.get_pixel(q.x, q.y)
						var diff := absf(qc.h - col.h) + absf(qc.v - col.v) + absf(qc.s - col.s)
						front = maxf(front, 0.3 if diff > 0.25 else 0.14)
				var open_l: bool = x == 0 or src.get_pixel(x - 1, y).a < 0.5
				var open_u: bool = y == 0 or src.get_pixel(x, y - 1).a < 0.5
				if front > 0.0:
					img.set_pixel(x, y, Color.from_hsv(_hue_to(col.h, 0.7, 0.08), clampf(col.s * 1.06, 0.0, 1.0), col.v * (1.0 - front), col.a))
				elif open_u or open_l:
					var lit := Color.from_hsv(_hue_to(col.h, 0.12, 0.08), col.s * 0.85, minf(1.0, col.v + (1.0 - col.v) * (0.3 if open_u and open_l else 0.18) + 0.03), col.a)
					img.set_pixel(x, y, lit)
		var fin: Image = img.duplicate()
		for y in h:
			for x in w:
				if fin.get_pixel(x, y).a > 0.5:
					continue
				var best := Color(0, 0, 0, 0)
				for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var q: Vector2i = Vector2i(x, y) + o
					if q.x >= 0 and q.y >= 0 and q.x < w and q.y < h:
						var nc: Color = fin.get_pixel(q.x, q.y)
						if nc.a > 0.5 and (best.a < 0.5 or nc.v < best.v):
							best = nc
				if best.a > 0.5:
					var deep := Color.from_hsv(_hue_to(best.h, 0.7, 0.2), clampf(best.s * 0.9 + 0.1, 0.0, 1.0), best.v * 0.22 + 0.02, 1.0)
					img.set_pixel(x, y, deep.lerp(c, 0.45))

# ---------------------------------------------------------------- frames ---
static func frames(id: String, b: Dictionary) -> Dictionary:
	var out := {}
	var sd := id.hash() & 0xffff
	match String(b["plan"]):
		"beast":
			out[id] = _beast(b, sd, {})
			# (six steps, each foot lifted as it swings forward and the body down a pixel as the feet land: user,
			# 26 Nov, the art pass; with four and the feet never leaving the ground they seemed to slide)
			for k in 6:
				out["%s_walk%d" % [id, k]] = _beast(b, sd, {"phase": float(k) / 6.0, "bob": 1.0 if k % 3 == 0 else 0.0})
			out[id + "_breathe"] = _beast(b, sd, {"breath": 1.0, "tail": 0.12})
			out[id + "_blink"] = _beast(b, sd, {"shut": 1.0})
			out[id + "_wind"] = _beast(b, sd, {"lower": 1.0, "crouch": 0.6, "mouth": 1.0})
			out[id + "_air"] = _beast(b, sd, {"tuck": 1.0, "mouth": 1.0})
			# its daily life (ecology.gd): head down to the grass or the water, and asleep, lying down
			out[id + "_graze"] = _beast(b, sd, {"graze": 1.0, "crouch": 0.15})
			# (asleep its head lies low in front and its ears and antlers lie back: held up, over a body flat on
			# the ground they read as legs in the air, and deer and hares looked upside down: user, 22 Nov)
			out[id + "_sleep"] = _beast(b, sd, {"crouch": 1.0, "lie": 1.0, "graze": 0.9, "shut": 1.0})
		"toad":
			out[id] = _toad(b, sd, {})
			for k in 4:
				out["%s_walk%d" % [id, k]] = _toad(b, sd, {"squash": [0.15, 0.0, -0.12, 0.0][k]})
			out[id + "_wind"] = _toad(b, sd, {"squash": 0.3, "sac": 1.0})
			out[id + "_air"] = _toad(b, sd, {"squash": -0.25, "legs": 1.0})
			out[id + "_croak"] = _toad(b, sd, {"sac": 1.0})
			out[id + "_crouch"] = _toad(b, sd, {"squash": 0.22})
			out[id + "_sleep"] = _toad(b, sd, {"squash": 0.18, "shut": 1.0})
		"fungus":
			out[id] = _fungus(b, sd, {})
			for k in 4:
				out["%s_walk%d" % [id, k]] = _fungus(b, sd, {"phase": float(k) / 4.0})
			out[id + "_wind"] = _fungus(b, sd, {"swell": 1.0})
			out[id + "_air"] = _fungus(b, sd, {"phase": 0.25, "tuck": 1.0})
		"bird":
			for k in 4:
				out["%s_fly%d" % [id, k]] = _bird(b, sd, {"flap": [1.0, 0.3, -0.8, 0.2][k]})
			out[id] = out[id + "_fly0"]
			out[id + "_wind"] = _bird(b, sd, {"flap": 1.25, "talons": 1.0})
			out[id + "_dive"] = _bird(b, sd, {"flap": 0.0, "swept": 1.0, "talons": 1.0})
			out[id + "_perch"] = _bird(b, sd, {"fold": 1.0, "talons": 1.0})
			out[id + "_sleep"] = _bird(b, sd, {"fold": 1.0, "talons": 1.0, "shut": 1.0})
		"serpent":
			out[id + "_head"] = _serpent_head(b, sd, false)
			out[id + "_head_open"] = _serpent_head(b, sd, true)
			var n: int = int(b.get("segs", 10))
			for k in n:
				out["%s_seg%d" % [id, k]] = _segment(b, sd, seg_radius(b, k), k)
			out[id] = out[id + "_head"]
	return out

## One pose for a statue of the guardian at its lair (lairs.gd carves it in stone): a beast with its
## jaws open, a toad croaking, a fungus swollen, a bird with its wings raised, a serpent reared up out of
## its coils. Cropped to the figure; it faces right.
static func statue(id: String, b: Dictionary) -> Image:
	var sd := id.hash() & 0xffff
	var img: Image
	match String(b["plan"]):
		"beast":
			img = _beast(b, sd, {"mouth": 1.0, "lower": 0.25})
		"toad":
			img = _toad(b, sd, {"sac": 1.0})
		"fungus":
			img = _fungus(b, sd, {"swell": 0.6})
		"bird":
			img = _bird(b, sd, {"flap": 1.25, "talons": 1.0})
		"serpent":
			img = _serpent_reared(b, sd)
		_:
			return null
	var ur := img.get_used_rect()
	if ur.size.x <= 0 or ur.size.y <= 0:
		return null
	return img.get_region(ur)

## a serpent reared up: its tail curled on the ground, its body rising in an S, its head on top, jaws open
static func _serpent_reared(b: Dictionary, sd: int) -> Image:
	var n: int = int(b.get("segs", 10))
	var r: float = float(b["rad"])
	var head := _serpent_head(b, sd, true)
	var rise := r * float(n) * 0.62
	var W := int(r * 9.0) + head.get_width() + 8
	var H := int(rise + r * 3.0) + head.get_height() + 8
	var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var base := Vector2(float(W) * 0.38, float(H) - r * 1.3 - 2.0)
	var pts := []
	for k in n:
		var t := 1.0 - float(k) / float(maxi(1, n - 1))          # 0 at the tail, 1 behind the head
		pts.append(base + Vector2(sin(t * PI * 1.7) * r * 2.4 * (1.0 - t * 0.45), -t * rise))
	for k2 in range(n - 1, -1, -1):
		var sg := _segment(b, sd, seg_radius(b, k2), k2)
		var at: Vector2 = pts[k2] - Vector2(sg.get_width(), sg.get_height()) * 0.5
		img.blend_rect(sg, Rect2i(Vector2i.ZERO, sg.get_size()), Vector2i(at.round()))
	var hp: Vector2 = pts[0] + Vector2(r * 0.4, -r * 0.7) - Vector2(float(head.get_width()) * 0.35, float(head.get_height()) * 0.55)
	img.blend_rect(head, Rect2i(Vector2i.ZERO, head.get_size()), Vector2i(hp.round()))
	return img

## how far below its picture's middle a bird's perched talons reach (cells): where it stands on a branch
static func bird_feet(b: Dictionary) -> float:
	var L: float = b["len"]
	var S: float = b["span"]
	var H := int(S * 1.4 + 16.0)
	return float(H) * 0.58 + L * 0.18 + 8.0 * minf(1.0, L / 12.0) - float(int(float(H) * 0.5))

## a serpent's k-th segment radius (cells): full behind the head, thinning to the tail
static func seg_radius(b: Dictionary, k: int) -> float:
	var n: int = int(b.get("segs", 10))
	var r: float = float(b["rad"])
	return maxf(minf(2.0, r * 0.6), r * (1.0 - 0.7 * pow(float(k) / float(n), 1.4)))

static func _cols(b: Dictionary) -> Array:
	return [Color(b["base"]), Color(b["belly"]), Color(b["accent"]), Color(b["dark"]), Color(b["eye"])]

# ---------------------------------------------------------------- beast ---
## how far a beast's tail reaches behind its rump (cells)
static func _tail_len(kind: String, L: float) -> float:
	match kind:
		"long":
			return clampf(L * 0.75, 9.0, 22.0)
		"tuft":
			return clampf(L * 0.5, 7.0, 13.0)
	return clampf(L * 0.28, 4.0, 7.0)

## A tail from its root `a`, `len` cells back: a chain of short tapering limbs along a curve, leaving at
## `lift` (radians above straight back; negative droops) and turning up by `bend` along its length, swaying
## with the walk; its radius runs from r0 to a point. Returns the tip.
static func _tail(c, a: Vector2, tlen: float, r0: float, lift: float, bend: float, ph: float, bob: float, base: Color, skin: String, acc: Color) -> Vector2:
	var n := maxi(3, int(tlen / 2.5))
	var sway := sin(TAU * ph) * 0.25
	var prev := a
	var ang := PI + lift                      # (screen y is down: PI + x points back and up)
	for k in n:
		var t1 := float(k + 1) / float(n)
		var seg := tlen / float(n)
		ang += (bend + sway) / float(n)
		var p := prev + Vector2(cos(ang), sin(ang)) * seg + Vector2(0.0, -bob * t1 * 0.5)
		var ra := lerpf(r0, 0.5, float(k) / float(n))
		var rb := lerpf(r0, 0.5, t1)
		c.limb(prev, p, ra, rb, base, skin, acc)
		prev = p
	return prev
static func _beast(b: Dictionary, sd: int, pose: Dictionary) -> Image:
	var cs := _cols(b)
	var base: Color = cs[0]
	var belly: Color = cs[1]
	var acc: Color = cs[2]
	var dark: Color = cs[3]
	var L: float = b["len"]
	var T: float = b["tall"]
	var leg: float = b["leg"]
	var hd: float = b["head"]
	var neck: float = b["neck"]
	var skin: String = b.get("skin", "")
	var ant: int = int(b.get("antlers", 0))
	var tail := String(b.get("tail", "short"))
	var tl := _tail_len(tail, L)
	# (the fixed-size details shrink with a small body, so a hare is drawn as a hare, not a dog's parts:
	# user, 21 Nov, creatures true to size beside you)
	var ks := minf(1.0, L / 18.0)
	# room for the tail behind: both sides grow alike, so the body keeps its place in the frame
	var pad := maxf(0.0, ceilf(tl + (3.0 if tail == "tuft" else 1.0) - 6.0))
	var W := int(L + hd * 3.0 + 14.0 + pad * 2.0)
	var H := int(leg + T + neck + hd * 2.0 + (ant * 5) + 8.0 + (hd if b.get("long_ears", false) else 0.0))
	var c := Canvas.new(W, H, sd)
	var ph: float = pose.get("phase", 0.0)
	var crouch: float = pose.get("crouch", 0.0)
	var lower: float = pose.get("lower", 0.0)
	var tuck: float = pose.get("tuck", 0.0)
	var bob: float = pose.get("bob", 0.0)
	var ground := float(H) - 2.0
	var lie: float = pose.get("lie", 0.0)
	var graze: float = pose.get("graze", 0.0)
	var walking := pose.has("phase")
	var lg := leg * (1.0 - 0.3 * crouch) * (1.0 - 0.35 * tuck) * (1.0 - 0.75 * lie)
	var cx := 6.0 + pad + L * 0.5 + 2.0
	var cy := ground - lg - T * 0.42 + bob - tuck * leg * 0.25 - float(pose.get("breath", 0.0))
	# the legs on the far side first, darker
	var hips := [Vector2(cx - L * 0.32, cy + T * 0.18), Vector2(cx + L * 0.3, cy + T * 0.18)]
	for side in [1, 0]:
		for hi in 2:
			var hip: Vector2 = hips[hi] + Vector2(-2.0 if side == 1 else 0.0, -1.0 if side == 1 else 0.0)
			var off := 0.5 * float(side) + 0.25 * float(hi)
			var sw := sin(TAU * (ph + off)) * 0.5 * (1.0 - tuck)
			var foot := Vector2(hip.x + sin(sw) * lg * 0.7 + tuck * (4.0 if hi == 0 else -4.0) * ks, minf(ground, hip.y + lg))
			if walking:
				foot.y -= maxf(0.0, cos(TAU * (ph + off))) * lg * 0.24          # (lifted as it swings forward)
			if tuck > 0.0:
				foot.y = hip.y + lg * 0.75
			var knee := (hip + foot) * 0.5 + Vector2((2.5 if hi == 1 else -2.5) * (1.0 - tuck * 0.5) * ks, 0.0)
			var lc := base.darkened(0.3) if side == 1 else base
			# (28 Nov; user: "the dog/horse shaped things look a little chunky"): slimmer legs, a thigh
			# tapering to a thin shank
			c.limb(hip, knee, maxf(0.7, T * 0.22), maxf(0.6, T * 0.12), lc, skin, acc)
			c.limb(knee, foot, maxf(0.6, T * 0.12), maxf(0.5, T * 0.08), lc, "", acc)
			c.blob(foot.x + ks, foot.y - 0.5, maxf(0.7, T * 0.12), maxf(0.7, 1.3 * ks), dark)
	# the tail: sized to the body, curving and tapering to a point (it used to be a fixed length, so a small
	# beast's ran off the picture's edge and was cut square)
	var tb := Vector2(cx - L * 0.5 + 1.0, cy - T * 0.15)
	var tr0 := clampf(T * 0.3, 1.2, 3.0)
	match tail:
		"short":
			_tail(c, tb, tl, tr0, 0.6, 0.0, ph + float(pose.get("tail", 0.0)), bob, base, skin, acc)
		"long":
			_tail(c, tb, tl, tr0, -0.25, 0.7, ph + float(pose.get("tail", 0.0)), bob, base, skin, acc)
		"tuft":
			var tip := _tail(c, tb, tl, tr0 * 0.6, -0.7, 0.6, ph + float(pose.get("tail", 0.0)), bob, base, "", acc)
			c.blob(tip.x - 0.5, tip.y + 0.5, 2.6 * ks, 2.6 * ks, acc, "fur")
	# the body: a deep chest and a lighter rump, the waist tucked up between them (it was one oval)
	c.blob(cx - L * 0.2, cy - T * 0.04, L * 0.31, T * 0.4, base, skin, acc)
	c.blob(cx + L * 0.15, cy + T * 0.02, L * 0.35, T * 0.48, base, skin, acc)
	c.blob(cx + L * 0.16, cy + T * 0.27, L * 0.25, T * 0.15, belly, skin, acc)
	# spikes of crystal along the back
	var nsp: int = int(b.get("spikes", 0))
	for kspk in nsp:
		var t := float(kspk + 1) / float(nsp + 1)
		var bx := cx - L * 0.38 + t * L * 0.72
		var by := cy - T * 0.5 * sqrt(maxf(0.0, 1.0 - pow((bx - cx) / (L * 0.5), 2.0))) + 1.0
		var hgt := (4.0 + 3.0 * sin(t * PI)) * ks
		c.poly(PackedVector2Array([Vector2(bx - 2.0 * ks, by + 1.0), Vector2(bx + 0.5 * ks, by - hgt), Vector2(bx + 2.5 * ks, by + 1.0)]), acc)
	# (28 Nov, more detail) the haunch and the shoulder: rounded masses over the near legs' tops, lit on top,
	# shaded below, so the body has muscle under its hide rather than being one oval
	if ks > 0.55 and lie < 0.5:
		c.blob(hips[0].x + 0.5, hips[0].y - T * 0.1, T * 0.3, T * 0.34, base, skin, acc)
		c.blob(hips[1].x - 0.5, hips[1].y - T * 0.14, T * 0.27, T * 0.34, base, skin, acc)
	# the near legs
	for hi2 in 2:
		var hip2: Vector2 = hips[hi2]
		var sw2 := sin(TAU * (ph + 0.25 * float(hi2))) * 0.5 * (1.0 - tuck)
		var foot2 := Vector2(hip2.x + sin(sw2) * lg * 0.7 + tuck * (4.0 if hi2 == 0 else -4.0) * ks, minf(ground, hip2.y + lg))
		if walking:
			foot2.y -= maxf(0.0, cos(TAU * (ph + 0.25 * float(hi2)))) * lg * 0.24
		if tuck > 0.0:
			foot2.y = hip2.y + lg * 0.75
		var knee2 := (hip2 + foot2) * 0.5 + Vector2((2.5 if hi2 == 1 else -2.5) * (1.0 - tuck * 0.5) * ks, 0.0)
		c.limb(hip2, knee2, maxf(0.7, T * 0.23), maxf(0.6, T * 0.13), base, skin, acc)
		c.limb(knee2, foot2, maxf(0.6, T * 0.13), maxf(0.5, T * 0.09), base, "", acc)
		c.blob(foot2.x + ks, foot2.y - 0.5, maxf(0.7, T * 0.13), maxf(0.7, 1.4 * ks), dark)
		if ks > 0.6 and lie < 0.5:
			# claws: two pale points at the front of the foot
			var cl := Color(0.9, 0.86, 0.76)
			c.px(int(foot2.x + ks + T * 0.13), int(foot2.y - 0.5), cl)
			c.px(int(foot2.x + ks + T * 0.13) - 2, int(foot2.y - 0.5), cl.darkened(0.2))
	# neck and head (lowered to charge)
	var nb := Vector2(cx + L * 0.36, cy - T * 0.12)
	var hp := Vector2(cx + L * 0.5 + hd * 0.55, cy - T * 0.4 - neck)
	hp = hp.lerp(Vector2(cx + L * 0.5 + hd * 0.9, cy + T * 0.05), lower)
	hp = hp.lerp(Vector2(cx + L * 0.5 + hd * 0.75, ground - hd * 0.55), graze)    # (nose to the ground)
	if b.get("mane", false):
		c.blob(hp.x - hd * 0.5, hp.y + hd * 0.25, hd * 1.15, hd * 1.2, acc, "fur", acc.darkened(0.3))
	c.limb(nb, hp, T * 0.28, hd * 0.4, base, skin, acc)
	c.blob(hp.x, hp.y, hd * 0.72, hd * 0.56, base, skin, acc)
	var sn := hp + Vector2(hd * 0.62, hd * 0.18)
	c.blob(sn.x, sn.y, hd * 0.48, hd * 0.32, belly.lerp(base, 0.4), skin, acc)
	var mouth: float = pose.get("mouth", 0.0)
	if mouth > 0.0:
		c.poly(PackedVector2Array([sn + Vector2(-hd * 0.3, ks), sn + Vector2(hd * 0.55, 0.0), sn + Vector2(hd * 0.45, 3.5 * ks)]), Color(0.25, 0.04, 0.06), false)
		c.px(int(sn.x + hd * 0.2), int(sn.y + 1.0), Color(0.95, 0.92, 0.85))
	c.px(int(sn.x + hd * 0.42), int(sn.y - 1.0), dark)
	if b.get("tusks", false):
		# a boar's tusks curling up from the jaw
		var tb2 := sn + Vector2(hd * 0.1, hd * 0.25)
		c.poly(PackedVector2Array([tb2, tb2 + Vector2(hd * 0.35, -hd * 0.1), tb2 + Vector2(hd * 0.5, -hd * 0.55), tb2 + Vector2(hd * 0.2, 0.0)]), Color(0.95, 0.92, 0.82))
	if b.get("horns", false):
		# a ram's horns, curled round beside the head
		var hc := hp + Vector2(-hd * 0.25, -hd * 0.3)
		var prev := hc
		for k5 in 9:
			var aa := -1.9 + float(k5) * 0.62
			var rr := hd * (0.75 - 0.05 * float(k5))
			var q := hc + Vector2(cos(aa), sin(aa)) * rr
			c.line(prev, q, belly.darkened(0.25), 2.0 if k5 < 6 and ks > 0.6 else 1.0)
			prev = q
	if b.get("long_ears", false):
		# a hare's: long, laid back a little, the far one darker
		for side3 in [1, 0]:
			var eb := hp + Vector2(-hd * (0.2 + 0.2 * side3), -hd * 0.3)
			var tip3 := eb + Vector2(-hd * (0.55 + 0.15 * side3), -hd * 1.7).lerp(Vector2(-hd * (1.7 + 0.2 * side3), -hd * (0.45 - 0.15 * side3)), lie)
			c.limb(eb, tip3, maxf(0.7, 1.3 * ks * 1.6), maxf(0.5, 0.9 * ks * 1.6), base.darkened(0.25 * side3))
			if side3 == 0:
				c.line(eb + Vector2(0.0, -1.0), tip3 + Vector2(0.5, 1.0), belly.lerp(Color(0.95, 0.7, 0.7), 0.4))
	elif b.get("ears", false) or b.get("mane", false):
		c.poly(PackedVector2Array([hp + Vector2(-hd * 0.45, -hd * 0.3), hp + Vector2(-hd * 0.2, -hd * 1.0), hp + Vector2(hd * 0.05, -hd * 0.35)]), base)
	if pose.get("shut", 0.0) > 0.0:
		c.line(Vector2(hp.x + hd * 0.02, hp.y - hd * 0.15), Vector2(hp.x + hd * 0.3, hp.y - hd * 0.15), dark)
	else:
		c.eye(hp.x + hd * 0.12, hp.y - hd * 0.2, cs[4])
	# antlers: a beam each side, tines off it, moss and leaves hanging on them
	var sides: Array = [0, 1] if ant > 0 else []
	for side2 in sides:
		var root := hp + Vector2(-hd * (0.15 + 0.25 * side2), -hd * 0.45)
		var dirn := Vector2(-0.35 - 0.25 * side2 - 0.9 * lie, -1.0 + 0.35 * lie).normalized()
		var p0 := root
		for k2 in ant:
			var p1 := p0 + dirn * (6.0 - k2 * 0.6) * ks
			c.line(p0, p1, belly.darkened(0.15 + 0.2 * side2), 2.0 if ks > 0.6 else 1.0)
			var tine := p1 + Vector2(3.5 - side2, -3.0) * ks
			c.line(p1, tine, belly.darkened(0.1 + 0.2 * side2), 1.0)
			if c.hash01(k2, side2) < 0.7 and ks > 0.6:
				c.blob(p1.x, p1.y + 1.5, 1.8, 1.4, acc, "moss", acc.darkened(0.3))
			p0 = p1
			dirn = dirn.rotated(0.32)
	c.outline(Color(0.06, 0.04, 0.05))
	return c.img

# ----------------------------------------------------------------- toad ---
static func _toad(b: Dictionary, sd: int, pose: Dictionary) -> Image:
	var cs := _cols(b)
	var L: float = b["len"]
	var T: float = b["tall"]
	var W := int(L + 16.0)
	var H := int(T * 1.5 + 10.0)
	var c := Canvas.new(W, H, sd)
	var kt := minf(1.0, L / 15.0)          # (fixed details shrink with a small frog)
	var sq: float = pose.get("squash", 0.0)
	var ground := float(H) - 2.0
	var rx := L * 0.5 * (1.0 + sq * 0.3)
	var ry := T * 0.5 * (1.0 - sq)
	# (28 Nov; user: "the frog looks a little fat as well. if you could move more towards a frog shape"): a
	# frog's wedge rather than a ball: low and narrow at the snout, rising to high hips at the back, the hind leg
	# folded in a Z along its side (a big thigh, a shin back under it, long toes forward), a thin front leg
	# propping the chest up, eyes bulging on top of the head
	ry *= 0.78
	var cx := float(W) * 0.5 - 2.0
	var cy := ground - ry - (6.0 * kt if pose.get("legs", 0.0) > 0.0 else 2.5 * kt + 1.0)
	var cb: Color = cs[0]
	var leap: bool = float(pose.get("legs", 0.0)) > 0.0
	# the hind leg: thigh, shin and foot (stretched out behind when it leaps)
	var hip := Vector2(cx - rx * 0.5, cy + ry * 0.15)
	if leap:
		c.limb(hip, Vector2(cx - rx * 0.95, cy + ry * 0.9), maxf(0.8, ry * 0.55), maxf(0.6, 2.0 * kt), cb.darkened(0.08), "warts")
		c.limb(Vector2(cx - rx * 0.95, cy + ry * 0.9), Vector2(cx - rx * 1.25, ground), maxf(0.6, 2.0 * kt), maxf(0.5, 1.2 * kt), cb.darkened(0.12))
		c.limb(Vector2(cx - rx * 1.25, ground - 0.5), Vector2(cx - rx * 1.55, ground - 0.5), maxf(0.5, 1.2 * kt), maxf(0.4, 0.7 * kt), cs[3])
	else:
		c.blob(hip.x, hip.y + ry * 0.25, rx * 0.4, ry * 0.62, cb.darkened(0.05), "warts", cs[2], 0.35)
		var knee := Vector2(cx - rx * 0.05, ground - 1.5 * kt - 0.5)
		c.limb(Vector2(cx - rx * 0.78, ground - 1.0), knee, maxf(0.6, 2.2 * kt), maxf(0.5, 1.5 * kt), cb.darkened(0.1))
		c.limb(knee, knee + Vector2(rx * 0.35, 0.8), maxf(0.5, 1.2 * kt), maxf(0.4, 0.6 * kt), cs[3])
	# the body: a wedge tipped down toward the snout
	c.blob(cx - rx * 0.1, cy, rx * 0.78, ry * 0.95, cb, b.get("skin", ""), cs[2], 0.22)
	c.blob(cx + rx * 0.5, cy + ry * 0.3, rx * 0.5, ry * 0.62, cb, b.get("skin", ""), cs[2], 0.1)
	c.blob(cx + rx * 0.2, cy + ry * 0.62, rx * 0.55, ry * 0.3, cs[1], "", Color(), 0.15)
	# throat sac
	var sac: float = pose.get("sac", 0.0)
	if sac > 0.0:
		c.blob(cx + rx * 0.68, cy + ry * 0.72, rx * 0.3, ry * 0.42, cs[1].lightened(0.15))
	# the front leg: thin, propping the chest up, the hand splayed
	var sh := Vector2(cx + rx * 0.5, cy + ry * 0.55)
	c.limb(sh, Vector2(sh.x + rx * 0.08, ground - 0.5), maxf(0.6, 1.6 * kt), maxf(0.5, 1.1 * kt), cb.darkened(0.04))
	c.limb(Vector2(sh.x + rx * 0.05, ground - 0.5), Vector2(sh.x + rx * 0.25, ground - 0.5), maxf(0.5, 0.9 * kt), maxf(0.4, 0.6 * kt), cs[3])
	# eyes bulging on top of the head, the mouth a long line from the snout back under them
	for k2e in 2:
		var ex := cx + rx * (0.5 + 0.18 * k2e)
		var ey := cy - ry * (0.62 - 0.12 * k2e)
		c.blob(ex, ey, maxf(1.0, 2.8 * kt), maxf(0.9, 2.6 * kt), cb.darkened(0.12 * k2e))
		if pose.get("shut", 0.0) > 0.0:
			c.line(Vector2(ex - 1.5 * kt, ey - 0.5), Vector2(ex + kt, ey - 0.5), cs[3])
		elif kt < 0.5:
			c.px(int(ex), int(ey - 0.5), cs[4])          # (a small frog's eye: one bright pixel)
		else:
			c.eye(ex - 0.5, ey - 1.0, cs[4])
	c.line(Vector2(cx + rx * 0.28, cy + ry * 0.28), Vector2(cx + rx * 1.0, cy + ry * 0.38), cs[3], 1.0)
	c.outline(Color(0.05, 0.05, 0.03))
	return c.img

# --------------------------------------------------------------- fungus ---
static func _fungus(b: Dictionary, sd: int, pose: Dictionary) -> Image:
	var cs := _cols(b)
	var L: float = b["len"]
	var T: float = b["tall"]
	var W := int(L + 18.0)
	var H := int(T + 8.0)
	var c := Canvas.new(W, H, sd)
	var kf := minf(1.0, L / 12.0)         # (fixed details shrink with a small one)
	var ph: float = pose.get("phase", 0.0)
	var swell: float = pose.get("swell", 0.0)
	var ground := float(H) - 2.0
	var cx := float(W) * 0.5
	var tk: float = pose.get("tuck", 0.0)
	var base_y := ground - (4.0 + tk * 4.0) * kf
	# roots: writhing legs
	for k in 5:
		var a := -0.9 + 0.45 * k
		var wig := sin(TAU * (ph + k * 0.23)) * 2.5 * kf
		var r0 := Vector2(cx + a * 4.0 * kf, base_y)
		var r1 := Vector2(cx + a * 11.0 * kf + wig, ground - 1.0)
		var mid := (r0 + r1) * 0.5 + Vector2(0, (-2.0 + wig * 0.3) * kf)
		c.limb(r0, mid, maxf(0.6, 2.4 * kf), maxf(0.5, 1.6 * kf), cs[1].darkened(0.25))
		c.limb(mid, r1, maxf(0.5, 1.6 * kf), maxf(0.4, 1.0 * kf), cs[1].darkened(0.3))
	# the stalk
	var top := Vector2(cx, ground - T * 0.62)
	c.limb(Vector2(cx, base_y), top, (6.0 + swell) * kf, maxf(0.8, 4.5 * kf), cs[1], "scales")
	if kf < 0.6:
		c.px(int(cx + 1.0), int(top.y + T * 0.25), cs[4])
	else:
		c.eye(cx + 1.0 * kf, top.y + T * 0.2, cs[4])
		c.eye(cx + 4.0 * kf, top.y + T * 0.19, cs[4])
		c.line(Vector2(cx - 1.0 * kf, top.y + T * 0.3), Vector2(cx + 5.0 * kf, top.y + T * 0.3), cs[3])
	# the cap: a dome, gills under it, spots on it
	var capr := L * 0.5 * (1.0 + 0.12 * swell)
	c.blob(cx, top.y + 2.0 * kf, capr, T * 0.32, cs[1].darkened(0.35), "", Color(), 0.0, false)
	# (28 Nov, more detail) the gills: dark lines fanning from the stalk to the cap's rim
	if kf > 0.6:
		for kg in 7:
			var gx := cx - capr * 0.9 + capr * 1.8 * float(kg) / 6.0
			c.line(Vector2(cx + (gx - cx) * 0.25, top.y + 2.0 * kf + T * 0.12), Vector2(gx, top.y + 2.0 * kf + 0.5), cs[1].darkened(0.55))
	c.blob(cx, top.y + kf, capr, T * 0.38 * (1.0 + 0.1 * swell), cs[0], "spots", cs[2], 0.0, true)
	c.outline(Color(0.06, 0.03, 0.08))
	return c.img

# ----------------------------------------------------------------- bird ---
static func _bird(b: Dictionary, sd: int, pose: Dictionary) -> Image:
	var cs := _cols(b)
	var L: float = b["len"]
	var S: float = b["span"]
	var W := int(L + S * 0.7 + 20.0)
	var H := int(S * 1.4 + 16.0)
	var c := Canvas.new(W, H, sd)
	var flap: float = pose.get("flap", 0.0)
	var swept: float = pose.get("swept", 0.0)
	var cx := float(W) * 0.48
	var cy := float(H) * 0.58
	var kb := minf(1.0, L / 12.0)          # (fixed details shrink with a small bird)
	var root := Vector2(cx - 2.0 * kb, cy - 3.0 * kb)
	# far wing, darker; then tail, body, near wing
	var wing := func(dark_by: float, lift: float) -> void:
		var ang := -PI * 0.5 - (flap * 0.9) + swept * 1.6 + lift
		var dirv := Vector2(cos(ang), sin(ang))
		var back := Vector2(-1.0, 0.0)
		var tip := root + dirv * S * (1.0 - 0.45 * swept) + back * S * 0.25
		# (28 Nov; user: "the birds could use some work to make them look more feathery"): the long flight
		# feathers, each its own part, fanning from the wing's arm (short near the body, long out at the tip,
		# swinging toward the tip's line), then the arm over their roots and a row of coverts over that
		var arm := tip - root
		var perp := Vector2(-arm.y, arm.x).normalized()
		if perp.x > 0.0:
			perp = -perp                       # (they trail behind the arm)
		# (all laid the same way, a little toward the tip, the outer ones longest: an orderly row, not a fan)
		var nf := 6 if kb > 0.6 else 4
		var fd := perp.lerp(arm.normalized(), 0.35).normalized()
		# the web under them (so there are no gaps between feathers, only their shaded edges)
		var l0 := S * (0.22 + 0.26 * 0.25) * (1.0 - 0.3 * swept)
		var l1 := S * 0.48 * (1.0 - 0.3 * swept)
		c.poly(PackedVector2Array([root + arm * 0.2, tip, tip + fd.rotated(-0.12) * l1 * 0.62, root + arm * 0.25 + fd * l0 * 0.62]), cs[0].darkened(dark_by + 0.14))
		for kf in nf:
			var t := 0.25 + 0.75 * float(kf) / float(nf - 1)
			var fa := root + arm * t
			var fl := S * (0.22 + 0.26 * t) * (1.0 - 0.3 * swept)
			c.limb(fa, fa + fd.rotated(-0.12 * t) * fl, maxf(0.6, 2.0 * kb), maxf(0.4, 0.7 * kb), cs[0].darkened(dark_by + 0.04 * float(kf % 2)))
		c.limb(root, tip, maxf(0.8, 2.4 * kb), maxf(0.5, 0.9 * kb), cs[0].darkened(dark_by), "feathers")
		for kc in (5 if kb > 0.6 else 2):
			var cp2 := root + arm * (0.1 + 0.16 * float(kc)) + perp * 1.8 * kb
			c.blob(cp2.x, cp2.y, maxf(0.8, 2.1 * kb), maxf(0.7, 1.5 * kb), cs[0].lerp(cs[1], 0.25).darkened(dark_by), "feathers")
	var fold: float = pose.get("fold", 0.0)
	if fold <= 0.0:
		wing.call(0.35, 0.25)
	# the tail: a fan of long feathers
	for kt2 in 5:
		var tr := Vector2(cx - L * 0.32, cy + kb)
		var te := Vector2(cx - L * 0.84 + absf(float(kt2) - 2.0) * kb, cy + (-4.5 + 2.6 * float(kt2)) * kb)
		c.limb(tr, te, maxf(0.6, 1.7 * kb), maxf(0.5, 1.0 * kb), cs[0].darkened(0.08 + 0.08 * float(kt2 % 2)))
	var bskin: String = b.get("skin", "")
	if bskin == "" or bskin == "fur":
		bskin = "feathers"
	c.blob(cx, cy, L * 0.42, L * 0.22, cs[0], bskin, cs[2])
	c.blob(cx + 2.0 * kb, cy + L * 0.08, L * 0.3, L * 0.12, cs[1], "feathers")
	# talons
	if pose.get("talons", 0.0) > 0.0:
		for k2 in 2:
			var tp := Vector2(cx + (-2.0 + k2 * 6.0) * kb, cy + L * 0.18)
			c.limb(tp, tp + Vector2(2.0, 7.0) * kb, maxf(0.6, 1.6 * kb), maxf(0.5, 1.2 * kb), cs[2].darkened(0.2))
			c.line(tp + Vector2(2.0, 7.0) * kb, tp + Vector2(5.0, 8.0) * kb, cs[3])
	# head, crest, hooked beak
	var hp := Vector2(cx + L * 0.45, cy - L * 0.12)
	c.blob(hp.x, hp.y, L * 0.17, L * 0.15, cs[0], "feathers", cs[2])
	for k3 in (3 if kb > 0.6 else 1):
		c.poly(PackedVector2Array([hp + Vector2(-2.0 - k3 * 2.0, -L * 0.1) * Vector2(kb, 1.0), hp + Vector2((-6.0 - k3 * 3.0) * kb, -L * 0.25 - k3 * kb), hp + Vector2(-k3 * 2.0 * kb, -L * 0.13)]), cs[2])
	var bk := hp + Vector2(L * 0.13, 0.0)
	c.poly(PackedVector2Array([bk + Vector2(0, -2.5) * kb, bk + Vector2(7.0, 0.5) * kb, bk + Vector2(5.0, 4.0) * kb, bk + Vector2(0, 2.0) * kb]), cs[2])
	if pose.get("shut", 0.0) > 0.0:
		c.line(Vector2(hp.x - 0.5, hp.y - 1.0), Vector2(hp.x + 2.0, hp.y - 1.0), cs[3])
	else:
		c.eye(hp.x + 1.0, hp.y - 1.5, cs[4])
	if fold > 0.0:
		# perched: the wing folded along its side, its tip over the tail
		c.blob(cx - 2.0 * kb, cy - kb, L * 0.4, L * 0.17, cs[0].darkened(0.18), b.get("skin", ""), cs[2])
		c.line(Vector2(cx + L * 0.15, cy - 2.0 * kb), Vector2(cx - L * 0.6, cy + 2.0 * kb), cs[1].darkened(0.2))
	else:
		wing.call(0.0, 0.0)
	c.outline(Color(0.05, 0.04, 0.04))
	return c.img

# -------------------------------------------------------------- serpent ---
static func _serpent_head(b: Dictionary, sd: int, open: bool) -> Image:
	var cs := _cols(b)
	var r: float = maxf(float(b["rad"]), 1.4)       # (a thin snake's head is a little wider than its neck)
	var W := int(r * 4.0 + 8.0)
	var H := int(r * 3.0 + 8.0)
	var c := Canvas.new(W, H, sd)
	var cx := float(W) * 0.42
	var cy := float(H) * 0.5
	# frill behind the head
	for k in 4:
		var a := -2.2 + k * 0.45
		c.poly(PackedVector2Array([Vector2(cx - r * 0.3, cy), Vector2(cx - r * 0.3, cy) + Vector2(cos(a), sin(a)) * r * 1.5, Vector2(cx - r * 0.3, cy) + Vector2(cos(a + 0.3), sin(a + 0.3)) * r * 1.1]), cs[2])
	# (28 Nov; user: "the worm mouths look a little square for the jaw"): a skull that tapers to a pointed snout,
	# its lower jaw a separate, curved piece that hinges back under the eye; opened, the jaw drops away and two
	# fangs hang from the upper jaw with a forked tongue between
	var snout := Vector2(cx + r * 2.0, cy + r * 0.05)
	if open:
		var jaw_tip := Vector2(cx + r * 1.65, cy + r * 1.05)
		# the mouth's inside, then the lower jaw: thick at its hinge, thin at its tip
		c.poly(PackedVector2Array([Vector2(cx + r * 0.1, cy + r * 0.2), snout + Vector2(-r * 0.1, r * 0.2), jaw_tip, Vector2(cx + r * 0.2, cy + r * 0.7)]), Color(0.32, 0.05, 0.08), false)
		c.limb(Vector2(cx + r * 0.05, cy + r * 0.55), jaw_tip, maxf(0.7, r * 0.38), maxf(0.5, r * 0.14), cs[1].darkened(0.08))
		# a forked tongue
		var tg := Vector2(cx + r * 0.7, cy + r * 0.55)
		c.line(tg, tg + Vector2(r * 1.2, r * 0.05), Color(0.85, 0.2, 0.3))
		c.px(int(tg.x + r * 1.3), int(tg.y - 0.5), Color(0.85, 0.2, 0.3))
		c.px(int(tg.x + r * 1.3), int(tg.y + 1.0), Color(0.85, 0.2, 0.3))
	else:
		c.limb(Vector2(cx + r * 0.05, cy + r * 0.45), snout + Vector2(-r * 0.25, r * 0.35), maxf(0.7, r * 0.36), maxf(0.5, r * 0.12), cs[1].darkened(0.05))
	# the skull and its tapering snout
	c.blob(cx + r * 0.2, cy - r * 0.05, r * 1.05, r * 0.82, cs[0], "scales", cs[2], -0.05)
	c.limb(Vector2(cx + r * 0.55, cy - r * 0.05), snout, maxf(0.8, r * 0.68), maxf(0.5, r * 0.2), cs[0], "scales", cs[2])
	# the mouth's line (closed), fangs (open)
	if open:
		if b.get("teeth", true):
			for kf3 in 2:
				var fx3 := snout.x - r * (0.3 + 0.55 * float(kf3))
				var fy3 := snout.y + r * 0.22 - float(kf3) * r * 0.05
				c.px(int(fx3), int(fy3), Color(0.95, 0.93, 0.85))
				c.px(int(fx3), int(fy3 + 1.0), Color(0.85, 0.82, 0.74))
	else:
		c.line(Vector2(cx + r * 0.25, cy + r * 0.38), snout + Vector2(-r * 0.15, r * 0.22), cs[3])
	# a heavy brow over the eye, the eye, a nostril
	c.line(Vector2(cx + r * 0.45, cy - r * 0.68), Vector2(cx + r * 1.15, cy - r * 0.5), cs[0].darkened(0.4))
	c.eye(cx + r * 0.75, cy - r * 0.45, cs[4])
	c.px(int(snout.x - r * 0.3), int(snout.y - r * 0.2), cs[3])
	c.outline(Color(0.04, 0.05, 0.03))
	return c.img

static func _segment(b: Dictionary, sd: int, r: float, k: int) -> Image:
	var cs := _cols(b)
	var W := int(r * 2.0 + 4.0)
	var c := Canvas.new(W, W, sd + k)
	var m := float(W) * 0.5
	c.blob(m, m, r, r, cs[0], "scales", cs[2])
	c.blob(m, m + r * 0.45, r * 0.8, r * 0.38, cs[1])
	if k % 2 == 0:
		c.blob(m - r * 0.1, m - r * 0.55, r * 0.35, r * 0.25, cs[2])
	c.outline(Color(0.04, 0.05, 0.03))
	return c.img
