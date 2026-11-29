extends RefCounted
## The mage's secondary motion: the tip of his hat and the staff in his hand are simulated, not drawn into the
## sprite frames. The hat's tip is a short chain of points (Verlet) pulled toward its rest shape, weighed down by
## gravity, thrown about by the body's own acceleration (inertia: it lags when he sets off, swings on when he
## stops, flops when he lands) and blown back by the air when he runs or falls. The staff is a stiff pole on an
## angular spring that leans with his movement and points where he casts.
## (28 Nov, the new look: the dark wizard of the user's reference pictures; no beard or scarf any more, a twisted
## staff held in his far hand, so below the fist it passes behind him; his eyes and the staff's jewel glow, drawn
## by overlay.gd round `eyes()` and `crystal()`.)
## (28 Nov, later: the hooded mage, his frames the user's hooded reference shrunk straight to 24 pixels (user: "go
## as close as possible to the downsampled reference image"; tools/art/mage10.py). The hat's tip is the hood's
## point now, the staff the picture's own: a crook hooked round the jewel, copied pixel for pixel into
## STAFF_SHAPE and turned with his casting; a violet glove holds it.)
##
## Everything lives in the sprite's own pixel space (x forward, y down, 1 unit = 1 sprite pixel,
## the frame's top-left pixel at 0, 0), so the parts are drawn as crisp pixels with the sprite's
## transform and outline. Anchors per frame come from Defs.MAGE_ANCHORS.

const OUTLINE := Color(0.07, 0.04, 0.1, 1.0)
const PixelKit := preload("res://scripts/pixel_kit.gd")
## the hat's tip: two short links drooping back from where the drawn hat bends
const HAT_REST := [Vector2(-0.8, 0.5), Vector2(-0.5, 0.8)]
const HAT_COLS := [Color("#863665"), Color("#3c1b40")]
## the staff's wood, darkest to lightest
const WOOD := [Color("#24130a"), Color("#432612"), Color("#6a3f1e"), Color("#8e5c2c"), Color("#b48048")]
const SKIN := [Color("#7f3462"), Color("#53253a")]     # (his gloves)
const GOLD := Color("#e2b048")        # (a carried door's knob)
## the staff in its own frame (u along it from the fist, v across it: 0 the middle, + the front): the hooded
## reference's staff as the shrinking left it (tools/art/mage10.py): a shaft of orange-brown wood, at the top a
## crook hooked forward over the jewel; each cell its wood colour, or for the jewel a step of the gem's ramp
## (0 darkest .. 4 the glint), so the jewel takes the chosen spell's colour
const STAFF_U0 := -10         # its foot, below the fist
const STAFF_U1 := 16          # the top of the crook (4 longer than the picture's: user, 28 Nov: "extend his staff
                              # higher just a bit since i rarely see the bottom of it which makes it look a bit stubby")
const JEWEL_U := 12.5         # the jewel's middle, up the staff
const JEWEL_V := 2.0          # and forward of the shaft
const STAFF_SHAPE := [
	[-10, -1, "6c371f"], [-9, -1, "984d27"], [-8, -1, "9b4e27"], [-7, -1, "9e5129"], [-6, -1, "9c5129"], [-5, -1, "9d4f28"],
	[-5, 0, "9e5229"], [-4, 0, "994e28"], [-3, 0, "9a4f29"], [-2, 0, "994d27"], [-1, 0, "9a4f29"], [1, 0, "9a4f29"],
	[2, 0, "9a4f29"], [3, 0, "9d5128"], [4, 0, "9a4f29"], [5, 0, "994e28"], [6, 0, "9e5229"], [7, 0, "9d5128"],
	[8, 0, "6a351e"], [8, 1, "964b25"], [9, 0, "6e361d"], [9, 1, "9e5027"], [10, 0, "69321c"], [10, 1, "9c4e27"],
	[10, 2, "ae5a2b"], [10, 3, "9f5128"], [11, 0, "9f4f29"], [11, 1, 1], [11, 2, 2], [11, 3, 1],
	[12, -1, "68331d"], [12, 0, 1], [12, 1, 2], [12, 2, 3], [12, 3, 2], [12, 4, 0],
	[13, -1, "813f21"], [13, 0, 0], [13, 1, 2], [13, 2, 4], [13, 3, 2], [13, 4, 0],
	[14, 0, "ab5731"], [14, 1, 1], [14, 2, 2], [14, 3, 0], [14, 4, 0], [14, 5, "a3542a"],
	[15, 0, "9f5129"], [15, 1, "a1532b"], [15, 2, "a2532c"], [15, 3, "a3542b"], [15, 4, "9f5128"], [15, 5, "aa572b"],
	[16, 3, "a2532a"],
]
var _staff_shape := {}        # Vector2i(u, v) -> [is_jewel, step]

class Chain:
	var rest: Array
	var p := PackedVector2Array()
	var q := PackedVector2Array()
	var stiff := 0.2
	var grav := 0.05
	var drag := 0.3
	var damp := 0.9
	var placed := false
	func _init(r: Array, s: float, g: float, d: float, dm: float) -> void:
		rest = r
		stiff = s
		grav = g
		drag = d
		damp = dm
		p.resize(r.size() + 1)
		q.resize(r.size() + 1)
	func place(anchor: Vector2) -> void:
		p[0] = anchor
		for i in rest.size():
			p[i + 1] = p[i] + rest[i]
		q = p.duplicate()
		placed = true
	func step(anchor: Vector2, inertia: Vector2, air: Vector2, flutter: float, t: float) -> void:
		if not placed:
			place(anchor)
		# the anchor moves with the frame (breathing, walking): carry the chain along with it
		var shift := anchor - p[0]
		p[0] = anchor
		q[0] = anchor
		for i in range(1, p.size()):
			var cur := p[i] + shift
			var vel := (cur - q[i]) * damp
			q[i] = cur
			var target: Vector2 = p[i - 1] + rest[i - 1]
			var f := (target - cur) * stiff + Vector2(0.0, grav) - inertia + air * drag
			if flutter > 0.0:
				f.y += sin(t * 0.45 + i * 1.3) * flutter * float(i) / p.size()
			var np := cur + vel + f
			# keep each link its own length
			var d := np - p[i - 1]
			var L: float = rest[i - 1].length()
			if d.length() > 0.0001:
				np = p[i - 1] + d.normalized() * L
			p[i] = np
	## keep point i at or behind column x (the cloak can't pass through him), its swing stopped there
	func hold_back(i: int, x: float) -> void:
		if p[i].x > x:
			var v := p[i]
			v.x = x
			p[i] = v
			q[i] = v

var hat := Chain.new(HAT_REST, 0.22, 0.03, 0.12, 0.55)
## the cloak's trailing edge, from the shoulder down to the hem: hanging down his back, flaring out at the hem so
## its corner shows behind his legs standing (as in the reference)
const CLOTH_REST := [Vector2(-0.2, 1.7), Vector2(-0.3, 1.7), Vector2(-0.5, 1.6), Vector2(-0.9, 1.5), Vector2(-1.3, 1.2), Vector2(-1.2, 0.9)]
var cloth := Chain.new(CLOTH_REST, 0.08, 0.09, 0.06, 0.7)
var staff_a := -0.1       # radians from straight up; positive leans the top forward
var staff_w := 0.0
var _prev_v := Vector2.ZERO
var _t := 0.0
var _anch := {}
## the cloak (user, 28 Nov: "if you could make his cape flow around"): its pixels lifted out of the frames
## (Defs.MAGE_CAPE), hung from MAGE_ANCHORS "cape"; a damped spring for how far it's swept back (cape_s, in
## pixels at its hem) and how far it's lifted (cape_l), driven by the air of his moving and his inertia, and a
## ripple running down it; swept back it also streams out longer behind him
## (28 Nov: the cloak is drawn from the `cloth` chain now, `_cape_pixels`; these springs are kept but draw nothing)
var cape_s := 0.0
var cape_sv := 0.0
var cape_l := 0.0
var cape_lv := 0.0
var cape_st := 0.0
var _rows: Array = []                 # this frame's rows (for where his back is)
var air_t := 0                        # frames in the air (overlay's _mage_frame: a landing after a real fall)
var land_t := 0
var dead_t := 0                       # frames since he fell (his death animation)
## What he carries out in front of him (user, 26 Nov: "the main character holding blocks is just it sitting on
## his head"): the near arm reaches out over the beard and the thing in hand rests just over his palm, bobbing.
## {} = nothing; else {"kind": "solid" | "powder" | "liquid" | "torch" | "door" | "piece" | "plan",
## "cols": [light, mid, dark]} (overlay `_carry_of` fills it each frame from the hand).
var carry := {}
const SLEEVE := [Color("#381a3d"), Color("#552451"), Color("#6a2a5b"), Color("#843561")]
const CARRY_X := 15          # the held thing's left column, in front of the staff
const CARRY_Y := 11          # its top row (one over the palm, which is at row 16)

## One frame of motion. vel: the body's velocity in sprite space (x forward, y down, cells per
## frame). pose: the frame's name (for its anchors). aim: the casting direction in sprite space
## (zero when not casting). wind: a breeze in sprite space (the title screen's).
func update(pose: String, vel: Vector2, aim: Vector2, wind := Vector2.ZERO, casting := false) -> void:
	_t += 1.0
	_anch = Defs.MAGE_ANCHORS.get(pose, Defs.MAGE_ANCHORS["mage"])
	_rows = Defs.SPRITES.get(pose, Defs.SPRITES["mage"])["rows"]
	var acc := (vel - _prev_v).limit_length(3.0)
	_prev_v = vel
	var air := -vel.limit_length(4.0) + wind
	var run := absf(vel.x)
	hat.step(_v(_anch["hat"]) + Vector2(0.5, 0.5), acc * 0.5, air, 0.0, _t)
	if _anch.has("cape"):
		# the cloak's edge: hung inside his back at the shoulder, a little breeze standing; it can't pass through him
		var ca := Vector2(float(_anch["cape"][0]) + 1.5, float(_cape_top()) + 0.5)
		cloth.step(ca, acc * 0.6, air + Vector2(sin(_t * 0.045) * 0.15, 0.0), 0.0, _t)
		for i in range(1, cloth.p.size()):
			var cb := _back_edge(floori(cloth.p[i].y))
			if cb >= 0:
				cloth.hold_back(i, float(cb) + 1.0)
	# the cloak: swept back by the air as he runs (and forward as he stops, by its own weight), lifted as he
	# falls, dropped as he rises; it settles back slowly, with a little sway even standing (a breeze)
	var ts := clampf(-air.x * 1.6 + acc.x * 2.0, -2.0, 6.0)
	var tl := clampf(vel.y * 0.9 - acc.y * 1.5, -1.5, 3.0)
	cape_sv += (ts - cape_s) * 0.12 - cape_sv * 0.22
	cape_s += cape_sv
	cape_lv += (tl - cape_l) * 0.12 - cape_lv * 0.25
	cape_l += cape_lv
	cape_st = lerpf(cape_st, clampf(maxf(cape_s, 0.0) * 0.22 + absf(vel.y) * 0.12, 0.0, 1.2), 0.15)
	# the staff: an angular spring toward a lean that suits what he's doing
	var target := 0.0
	if aim != Vector2.ZERO:
		target = clampf(atan2(aim.x, -aim.y), -0.35, 2.9)     # the staff follows the cursor
	elif run > 0.2:
		target = -0.12 - run * 0.12
	if vel.y < -0.5 and aim == Vector2.ZERO:
		target -= 0.15
	if pose.begins_with("mage_die"):
		target = 0.0 if pose == "mage_die1" else 1.45     # (it falls from his hand and lies on the ground)
	# close to critically damped: it settles without whipping back and forth
	var k := 0.32 if casting else 0.22
	var c := 0.85 if casting else 0.75
	staff_w += (target - staff_a) * k - staff_w * c - acc.x * 0.03 + acc.y * 0.01
	staff_w = clampf(staff_w, -0.35, 0.35)
	staff_a += staff_w

func _v(a) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

## Pixels of the parts drawn behind the body (the staff below his fist): Vector2i -> Color
func back_pixels() -> Dictionary:
	var px := {}
	_cape_pixels(px)
	_staff_pixels(px, Color(0.35, 0.95, 1.0), true)
	return px

## The cloak as one cloth (user, 28 Nov: "fix the cape physics a bit so they dont split the cloak into pieces",
## "maybe if you track it behind the mage as a cloth object or something?", "and only show what comes out the
## side"). Its trailing edge is a chain of points (`cloth`, Verlet like the hat's tip) hung inside his back at the
## shoulder: the air sweeps it back as he runs, his stopping swings it forward, falling lifts it, and it can't pass
## through him. The cloth is everything between that edge and his back, filled as one shape and drawn behind him, so
## only what comes out past him shows; a pixel or two the sampling cuts off from the rest is dropped, so it stays
## one piece. Lit along its outer edge, a shade lighter along its hem, in his shadow against his back, folds between.
const CAPE_TOP := 10        # (the shoulder: the cloak hangs from here)
const CLOAK := [Color("#24132a"), Color("#3c1b40"), Color("#562453"), Color("#682a5c"), Color("#732e61"), Color("#863665")]
const NB4 := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
func _cape_top() -> int:
	return CAPE_TOP + int(_anch["cape"][1]) - 17          # (the frame's rows ride up with a bob or a breath)

func _on_frame(x: int, y: int) -> bool:
	if y < 0 or y >= _rows.size() or x < 0:
		return false
	var r: String = _rows[y]
	return x < r.length() and r[x] != "."

func _cape_pixels(px: Dictionary) -> void:
	if not _anch.has("cape") or not cloth.placed:
		return
	var y0 := _cape_top()
	var y1 := int(_anch["cape"][1]) + 3
	var hb := _back_edge(y1)
	if hb < 0:
		return
	# the shape: down the edge, across the hem to his back, up his back (inside him) to the shoulder
	var poly := PackedVector2Array()
	for cp in cloth.p:
		poly.append(cp)
	poly.append(Vector2(float(hb) + 2.0, float(y1) + 1.0))
	for y in range(y1, y0 - 1, -1):
		var b := _back_edge(y)
		if b >= 0:
			poly.append(Vector2(float(b) + 2.0, float(y) + 0.5))
	var lo := INF
	var hi := -INF
	for cp in poly:
		lo = minf(lo, cp.y)
		hi = maxf(hi, cp.y)
	var cl := {}
	var n := poly.size()
	for y in range(floori(lo), ceili(hi) + 1):
		var yc := float(y) + 0.5
		var xs: Array[float] = []
		for i in n:
			var pa: Vector2 = poly[i]
			var pb: Vector2 = poly[(i + 1) % n]
			if (pa.y <= yc) != (pb.y <= yc):
				xs.append(pa.x + (yc - pa.y) / (pb.y - pa.y) * (pb.x - pa.x))
		xs.sort()
		for k in range(0, xs.size() - 1, 2):
			for x in range(floori(xs[k] - 0.5) + 1, floori(xs[k + 1] - 0.5) + 1):
				var xc := float(x) + 0.5
				if xc > xs[k] and xc < xs[k + 1] and not _on_frame(x, y):
					cl[Vector2i(x, y)] = true
	# one piece: only cloth joined to him through other cloth
	var keep := {}
	var stack: Array[Vector2i] = []
	for cq in cl:
		for o in NB4:
			if _on_frame(cq.x + o.x, cq.y + o.y):
				stack.append(cq)
				break
	while not stack.is_empty():
		var sq: Vector2i = stack.pop_back()
		if keep.has(sq):
			continue
		keep[sq] = true
		for o in NB4:
			var nq: Vector2i = sq + o
			if cl.has(nq) and not keep.has(nq):
				stack.append(nq)
	# no lone pixel poking out past the rows above and below it (user, 28 Nov, of the corner standing: "one black
	# pixel in the back needs to shift right by one"): a row's outermost pixel one further out than both its
	# neighbours (his back where they have no cloth) is taken off
	var lefts := {}
	for kq in keep:
		lefts[kq.y] = mini(int(lefts.get(kq.y, 1 << 20)), kq.x)
	for ly in lefts.keys():
		var up := int(lefts[ly - 1]) if lefts.has(ly - 1) else _back_edge(ly - 1)
		var dn := int(lefts[ly + 1]) if lefts.has(ly + 1) else _back_edge(ly + 1)
		if up < 0 or dn < 0:
			continue
		var lx: int = lefts[ly]
		if lx == mini(up, dn) - 1 and keep.has(Vector2i(lx + 1, ly)):
			keep.erase(Vector2i(lx, ly))
	for kq in keep:
		var d := 0
		while keep.has(Vector2i(kq.x + d + 1, kq.y)):
			d += 1
		var shade := 2 + roundi(sin(float(kq.x) * 0.8 - float(kq.y) * 0.55 + _t * 0.18))
		if d == 0:
			shade = 1                                   # (in his shadow, against his back)
		if not keep.has(Vector2i(kq.x - 1, kq.y)):
			shade = 4                                   # (its outer edge, lit)
		elif not keep.has(Vector2i(kq.x, kq.y + 1)):
			shade = 3                                   # (the hem)
		px[kq] = CLOAK[clampi(shade, 0, CLOAK.size() - 1)]

## the first opaque column of this frame's row y (his back), or -1
func _back_edge(y: int) -> int:
	if y < 0 or y >= _rows.size():
		return -1
	var r: String = _rows[y]
	for x in r.length():
		if r[x] != ".":
			return x
	return -1

## Pixels of the parts drawn in front (the hat's tip, the staff above the fist, its jewel, the fist).
## gem: the jewel's colour (the selected spell's).
func front_pixels(gem: Color) -> Dictionary:
	var px := {}
	_raster(hat.p, [1, 1], 1, px)
	_staff_pixels(px, gem, false)
	# the fist closes over the staff
	var hand := _v(_anch.get("hand", [13, 13]))
	var hi := Vector2i(floori(hand.x), floori(hand.y))
	# (a small grip: the fingers over the shaft, the thumb lit on its front; user, 28 Nov: "it looks backwards like
	# his thumb is in the back ... make his hand a little smaller looking")
	px[hi] = SKIN[1]
	px[hi + Vector2i(1, 0)] = SKIN[0]
	if not carry.is_empty():
		_carry_pixels(px)
	return px

## The staff turned to its lean the way a sprite is turned: every pixel round it looks back into the staff's own
## frame and takes the nearest cell there, so a leaning staff has no gaps or doubled pixels. back: only the part
## below the fist (it passes behind him), else only the rest.
func _staff_pixels(px: Dictionary, gem: Color, back: bool) -> void:
	if _staff_shape.is_empty():
		for e in STAFF_SHAPE:
			_staff_shape[Vector2i(int(e[0]), int(e[1]))] = e[2]
	var deep := Color(0.016, 0.04, 0.12)
	var gr := [gem.lerp(deep, 0.65), gem.lerp(deep, 0.35), gem, gem.lerp(Color.WHITE, 0.45), Color(0.98, 1.0, 1.0)]
	var o := _v(_anch.get("hand", [13, 13])) + Vector2(0.5, 0.5)
	var d := Vector2(sin(staff_a), -cos(staff_a))
	var n := Vector2(cos(staff_a), sin(staff_a))
	var u_lo := STAFF_U0 if back else 0
	var u_hi := -1 if back else STAFF_U1
	# the box the staff's part covers
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for cn in [o + d * (u_lo - 1) + n * 6.0, o + d * (u_lo - 1) - n * 2.0, o + d * (u_hi + 1) + n * 6.0, o + d * (u_hi + 1) - n * 2.0]:
		lo = lo.min(cn)
		hi = hi.max(cn)
	for y in range(floori(lo.y), ceili(hi.y) + 1):
		for x in range(floori(lo.x), ceili(hi.x) + 1):
			var cp := Vector2(x + 0.5, y + 0.5) - o
			var k := Vector2i(floori(cp.dot(d) + 0.5), floori(cp.dot(n) + 0.5))
			if k.x < u_lo or k.x > u_hi or not _staff_shape.has(k):
				continue
			var e = _staff_shape[k]
			px[Vector2i(x, y)] = gr[int(e)] if e is int else Color(String(e))

## the near arm out over the beard, the palm up in front of the staff, and what's in hand over it
func _carry_pixels(px: Dictionary) -> void:
	for a in [[9, 14, 1], [10, 14, 2], [9, 15, 1], [10, 15, 2], [10, 16, 1], [11, 16, 2], [12, 16, 2], [13, 16, 2], [14, 16, 3]]:
		px[Vector2i(a[0], a[1])] = SLEEVE[a[2]]
	px[Vector2i(15, 16)] = SLEEVE[3]              # (the cuff, lit)
	px[Vector2i(16, 16)] = SKIN[0]
	px[Vector2i(17, 16)] = SKIN[0]
	px[Vector2i(17, 15)] = SKIN[1]                 # (the thumb)
	var cols: Array = carry.get("cols", [])
	if cols.size() < 3:
		cols = [Color.WHITE, Color.GRAY, Color.DIM_GRAY]          # (a plan or a torch has colours of its own)
	var hi: Color = cols[0]
	var mid: Color = cols[1]
	var lo: Color = cols[2]
	var bob := 1 if sin(_t * 0.07) > 0.3 else 0
	var x0 := CARRY_X
	var y0 := CARRY_Y - bob
	match String(carry.get("kind", "solid")):
		"torch":
			# held by its stick, the flame flickering over it
			for j in 4:
				px[Vector2i(17, y0 + 1 + j)] = WOOD[1] if j % 2 == 1 else WOOD[0]
			var fl := int(_t * 0.25) % 3
			px[Vector2i(17, y0)] = Color("#fff2b0")
			px[Vector2i(16, y0)] = Color("#e2521c")
			px[Vector2i(18, y0)] = Color("#e2521c")
			px[Vector2i(17, y0 - 1)] = Color("#ffb53a")
			px[Vector2i(17 + (fl - 1), y0 - 2)] = Color("#e2521c")
		"plan":
			# a rolled-up plan, tied at both ends
			for i in 5:
				px[Vector2i(14 + i, y0 + 2)] = Color("#efe2b4")
				px[Vector2i(14 + i, y0 + 3)] = Color("#c9b27a")
			for e in [14, 18]:
				px[Vector2i(e, y0 + 1)] = Color("#8a2a12")
				px[Vector2i(e, y0 + 4)] = Color("#8a2a12")
		"door":
			# a little door: planks, a dark seam and a gold knob
			for j in 5:
				for i in 3:
					px[Vector2i(x0 + i, y0 - 1 + j)] = hi if i == 0 else (lo if i == 2 or j == 4 else mid)
			px[Vector2i(x0 + 2, y0 + 1)] = GOLD
		"liquid":
			# a round drop held in the air, a glint on it, wobbling
			var wob := int(_t * 0.15) % 2
			for j in 4:
				for i in 4:
					if (i == 0 or i == 3) and (j == 0 or j == 3):
						continue
					px[Vector2i(x0 + i, y0 + j)] = lo if (i == 3 or j == 3) else mid
			px[Vector2i(x0 + 1, y0 + 1)] = hi
			if wob == 1:
				px[Vector2i(x0 + 4, y0 + 2)] = mid
			else:
				px[Vector2i(x0 + 1, y0 + 4)] = lo
		"powder":
			# a little heap of grains, loose at the top
			for j in 4:
				for i in 4:
					if j == 0 and (i == 0 or i == 3):
						continue
					var c := mid
					if (i + j * 3 + int(_t * 0.05)) % 4 == 0:
						c = hi
					elif i == 3 or j == 3:
						c = lo
					px[Vector2i(x0 + i, y0 + j)] = c
		"piece":
			# a crate-like piece in its colour, banded
			for j in 4:
				for i in 4:
					var c2 := mid
					if j == 0:
						c2 = hi
					elif j == 3 or i == 3:
						c2 = lo
					elif j == 1:
						c2 = mid.darkened(0.2)
					px[Vector2i(x0 + i, y0 + j)] = c2
		_:
			# a block of the material: lit from the top left
			for j in 4:
				for i in 4:
					var c3 := mid
					if j == 0 or (i == 0 and j < 3):
						c3 = hi
					if i == 3 or j == 3:
						c3 = lo
					px[Vector2i(x0 + i, y0 + j)] = c3

## the held thing's middle, in sprite space (for its glow), or NAN when nothing is held
func carry_mid() -> Vector2:
	if carry.is_empty():
		return Vector2(NAN, NAN)
	var bob := 1 if sin(_t * 0.07) > 0.3 else 0
	return Vector2(CARRY_X + 2.0, CARRY_Y - bob + 2.0)

## the jewel's middle (for its glow and a light), in sprite space
func crystal() -> Vector2:
	var hand := _v(_anch.get("hand", [13, 13])) + Vector2(0.5, 0.5)
	return hand + Vector2(sin(staff_a), -cos(staff_a)) * JEWEL_U + Vector2(cos(staff_a), sin(staff_a)) * JEWEL_V

## where his eyes are in this frame (sprite pixels; none while he blinks or is hurt), for their glow
func eyes() -> Array:
	return _anch.get("eyes", [])

## the colour of the hat tip's pixel (k = which link)
func _col(_part: int, _x: int, _y: int, k: int) -> Color:
	return HAT_COLS[mini(k, HAT_COLS.size() - 1)]

func _raster(pts: PackedVector2Array, widths: Array, part: int, out: Dictionary) -> void:
	for k in range(pts.size() - 1):
		var a := pts[k]
		var b := pts[k + 1]
		var n := int(maxf(absf(b.x - a.x), absf(b.y - a.y)) * 2.0) + 1
		for t in n + 1:
			var s := a.lerp(b, float(t) / n)
			var x := floori(s.x)
			var y := floori(s.y)
			out[Vector2i(x, y)] = _col(part, x, y, k)
			if int(widths[k]) > 1:
				out[Vector2i(x - 1, y)] = _col(part, x - 1, y, k)

## Draws a set of pixels (and their dark outline wherever it doesn't fall on the body, given by
## `mask`) on canvas item ci: pixel (x, y) at origin + (x, y) * unit, tinted by mod.
static func draw_pixels(ci: CanvasItem, px: Dictionary, origin: Vector2, unit: float, mod: Color, mask: Dictionary) -> void:
	# (outlines in a deep shade of what they wrap: pixel_kit.gd, 28 Nov)
	var edge := {}
	for p in px:
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = p + o
			if not px.has(n) and not mask.has(n):
				var oc0: Color = PixelKit.outline_of(px[p]) if Defs.kit_sprites else OUTLINE
				if not edge.has(n) or (edge[n] as Color).v > oc0.v:
					edge[n] = oc0
	for e in edge:
		var oc: Color = edge[e] * mod
		oc.a = mod.a
		ci.draw_rect(Rect2(origin + Vector2(e) * unit, Vector2(unit, unit)), oc)
	for p in px:
		var c: Color = px[p] * mod
		c.a = mod.a
		ci.draw_rect(Rect2(origin + Vector2(p) * unit, Vector2(unit, unit)), c)

## The opaque pixels of a sprite frame plus its outline ring (where a part's own outline would
## draw a dark line across the body), as a set of Vector2i.
static func body_mask(key: String) -> Dictionary:
	var rows: Array = Defs.SPRITES[key]["rows"]
	var m := {}
	for y in rows.size():
		var r: String = rows[y]
		for x in r.length():
			if r[x] != ".":
				for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					m[Vector2i(x, y) + o] = true
	return m
