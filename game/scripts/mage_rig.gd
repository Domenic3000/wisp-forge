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
## (28 Nov, the user's drawing of him standing: the staff's foot straight down under his fist, all of it in front
## of him, with its outline against his robe)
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
	[-10, 0, "6c371f"], [-9, 0, "984d27"], [-8, 0, "9b4e27"], [-7, 0, "9e5129"], [-6, 0, "9c5129"], [-5, 0, "9e5229"], [-4, 0, "994e28"], [-3, 0, "9a4f29"], [-2, 0, "994d27"], [1, 0, "9a4f29"],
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

var hat := Chain.new(HAT_REST, 0.22, 0.03, 0.12, 0.55)
var staff_a := -0.1       # radians from straight up; positive leans the top forward
var staff_w := 0.0
var _prev_v := Vector2.ZERO
var _t := 0.0
var _anch := {}
## the cloak (user, 28 Nov: "if you could make his cape flow around"): its pixels lifted out of the frames
## (Defs.MAGE_CAPE), hung from MAGE_ANCHORS "cape"; a damped spring for how far it's swept back (cape_s, in
## pixels at its hem) and how far it's lifted (cape_l), driven by the air of his moving and his inertia, and a
## ripple running down it; swept back it also streams out longer behind him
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

## Pixels of the parts drawn behind the body (the cloak where it shows past him): Vector2i -> Color
func back_pixels() -> Dictionary:
	var px := {}
	_cape_pixels(px)
	for p in px.keys():
		# (hidden behind him: no outline of its own, unless it's the cloth against his back where the cloth runs out
		# from him, so the outline along the cloak's top runs on into his; user, 28 Nov: "the black outline always
		# need to connect to him across the top of the cape")
		if _on_body(p) and not (px.has(p + Vector2i(-1, 0)) and not _on_body(p + Vector2i(-1, 0))):
			px.erase(p)
	return px

## his frame's pixels, or the ring of outline round them
func _on_body(p: Vector2i) -> bool:
	for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var q: Vector2i = p + o
		if q.y >= 0 and q.y < _rows.size() and q.x >= 0 and q.x < String(_rows[q.y]).length() and String(_rows[q.y])[q.x] != ".":
			return true
	return false

func _opaque(p: Vector2i) -> bool:
	return p.y >= 0 and p.y < _rows.size() and p.x >= 0 and p.x < String(_rows[p.y]).length() and String(_rows[p.y])[p.x] != "."

## The rim light where the cloak meets him (28 Nov; user: "the games physics engine should have that rim lighting",
## the blue line on their drawing "where the cape started"): under his back arm the cloak is drawn over his
## outline, lit, and his robe's back edge takes its light below that; drawn with what's in front of him.
func _cape_over(px: Dictionary) -> void:
	if not _anch.has("cape"):
		return
	var cape := {}
	_cape_pixels(cape)
	var at := int(_v(_anch["cape"]).y)
	for p in cape:
		if not _on_body(p):
			px[p] = cape[p]               # (what shows past him, again: so nothing outlines over it)
	# (where cloth streams out past him, it joins his back over his outline, not cut off by it: the title screen's
	# breeze, user, 28 Nov: "the cape still broken on the main menu")
	for p in cape:
		# (user, 28 Nov: "the black outline sometimes goes down through the cape which looks weird. shadows are
		# fine but not a hard black line going down into it": the cloth against him covers his outline wherever
		# cloth runs out from there)
		if _on_body(p) and not _opaque(p) and cape.has(p + Vector2i(-1, 0)) and not _on_body(p + Vector2i(-1, 0)):
			px[p] = cape[p]
	for y in [at + 1, at + 2, at + 3]:
		var b := _back_edge(y)
		if b < 0 or not cape.has(Vector2i(b - 1, y)):
			continue
		if y < at + 3:
			px[Vector2i(b - 1, y)] = CLOAK[3] if y == at + 1 else CLOAK[4]
		if y > at + 1:
			px[Vector2i(b, y)] = CLOAK[4] if y == at + 2 else CLOAK[3]

## The cloak, row by row (user, 28 Nov: "his cape needs parts that fill in the empty space when it flows backwards
## since just a corner was showing in the reference"). It hangs from his back all the way down, from the
## shoulders (CAPE_TOP) to the hem: at rest only the picture's corner shows past his robe; swept back by cape_s it
## streams out behind him as whole cloth, more toward the hem (the shoulders hardly move), its folds running down
## it and rippling, a lit edge, a ragged hem. Each row's cloth reaches from his back (the frame's first pixel in
## that row) out to the swept edge; the picture's corner rides on the end of it.
const CAPE_TOP := 10        # (the shoulder: the cloak hangs from here)
const CLOAK := [Color("#24132a"), Color("#3c1b40"), Color("#562453"), Color("#682a5c"), Color("#732e61"), Color("#863665")]
func _cape_pixels(px: Dictionary) -> void:
	if not _anch.has("cape"):
		return
	var at := _v(_anch["cape"])
	var bob := int(at.y) - 17                     # (the frame's rows ride up with a bob or a breath)
	var corner := {}                              # the picture's corner: row -> {dx: colour}
	for e in Defs.MAGE_CAPE:
		var c := Color(String(e[2]))
		if c.r + c.g + c.b < 0.25:
			continue
		var cr: int = int(e[1])
		if not corner.has(cr):
			corner[cr] = {}
		corner[cr][int(e[0])] = c
	var hem := 0
	for ck in corner:
		hem = maxi(hem, int(ck))
	var y0 := CAPE_TOP + bob
	var y1 := int(at.y) + hem
	# where each row's cloth ends, first: then it narrows toward his shoulders gently, so the cloth runs on up his
	# back from a streaming hem (user, 28 Nov: "sometimes it renders the lower part of the cape without the part
	# connected to the neck"; then "it doesnt need to always connect to his neck")
	var edges := {}
	for y in range(y0, y1 + 1):
		var back := _back_edge(y)
		if back < 0:
			continue
		# (straight from the shoulder to the hem, the shoulder already a little out from his back, so the swept
		# cloak's edge is one line running down from his shoulder; user: "it doesnt look like its coming from his
		# shoulder")
		var w := 0.2 + 0.8 * clampf(float(y - y0) / float(maxi(1, y1 - y0)), 0.0, 1.0)
		var ripple := sin(_t * 0.21 - float(y) * 0.9) * (0.35 + 0.25 * clampf(absf(cape_s), 0.0, 3.0)) * w
		var breeze := sin(_t * 0.045) * 0.4 * w
		var reach := maxf(0.0, cape_s * w + maxf(cape_l, 0.0) * w * w * 0.8 + ripple + breeze)
		var row: Dictionary = corner.get(y - int(at.y), {})
		var edge := back - roundi(reach)          # where the cloth ends before the corner
		if not row.is_empty():
			edge = mini(edge, int(at.x) + 1 - roundi(reach))
		edges[y] = edge
	# (it narrows toward his shoulders by half a pixel a row)
	for y in range(y1 - 1, y0 - 1, -1):
		if edges.has(y) and edges.has(y + 1):
			edges[y] = mini(int(edges[y]), int(edges[y + 1]) + (1 if (y1 - y) % 2 == 0 else 0))
	for y in range(y0, y1 + 1):
		if not edges.has(y):
			continue
		var back := _back_edge(y)
		var w := 0.2 + 0.8 * clampf(float(y - y0) / float(maxi(1, y1 - y0)), 0.0, 1.0)
		var row: Dictionary = corner.get(y - int(at.y), {})
		var far := 0
		for dx in row:
			far = mini(far, int(dx))
		# the corner's own width (stretched as it streams out), then the cloth between it and his back
		var cw := roundi(float(-far) * (1.0 + cape_st * w))
		var edge: int = edges[y]
		for x in range(edge, back):
			var d := back - x
			var fold := sin(float(d) * 0.8 - float(y) * 0.55 + _t * 0.18)
			var k := 2 + roundi(fold)
			if d == 1:
				k = 1                              # (in his shadow, against his back)
			px[Vector2i(x, y)] = CLOAK[clampi(k, 0, CLOAK.size() - 1)]
		# (the corner a column further in than the picture had it: at rest its inner column is behind his robe and
		# only one shows past his back; user, 28 Nov, marking the column of purple behind his back foot)
		for kk in range(1, cw + 1):
			var src := clampi(-roundi(float(kk) / (1.0 + cape_st * w)), far, -1)
			if row.has(src):
				px[Vector2i(edge - kk + 1, y)] = row[src]
		if row.is_empty() and edge < back:
			# a lit edge where there's no corner to finish it; the hem ragged
			px[Vector2i(edge - 1, y)] = CLOAK[4] if y < y1 else CLOAK[3]
		# (its rim lit: the furthest-out pixel of the row, if the row has two or more out past him; user, 28 Nov)
		var out := 999
		var cnt := 0
		for x in range(edge - cw - 2, back):
			if px.has(Vector2i(x, y)):
				out = mini(out, x)
				cnt += 1
		if cnt >= 2:
			px[Vector2i(out, y)] = CLOAK[5]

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
	_cape_over(px)
	var hp := {}
	_raster(hat.p, [1, 1], 1, hp)
	for p in hp:
		# (the floppy tip's rim lit: a pixel with nothing of the tip behind it; user, 28 Nov, the circled tip)
		px[p] = HAT_COLS[0] if not hp.has(p + Vector2i(-1, 0)) else hp[p]
	var sp := {}
	_staff_pixels(sp, gem, false)
	var hand0 := _v(_anch.get("hand", [13, 13]))
	for p in sp.keys():
		# (its foot is in front of him only where it hangs beside him: tilted across him, as he casts, it passes
		# behind; user, 28 Nov, the title screen)
		if float(p.y) > hand0.y and _opaque(p):
			sp.erase(p)
	for p in sp:
		# (its foot in front of his robe gets its outline against it)
		if float(p.y) > hand0.y:
			for o in [Vector2i(1, 0), Vector2i(-1, 0)]:
				var q: Vector2i = p + o
				if not sp.has(q) and _opaque(q):
					px[q] = OUTLINE
	for p in sp:
		px[p] = sp[p]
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
	# (all of it in front of him, its foot too: the user's drawing, 28 Nov; `back` draws nothing)
	if back:
		return
	var u_lo := STAFF_U0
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
