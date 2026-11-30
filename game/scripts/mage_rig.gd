extends RefCounted
## The mage's moving parts (30 Nov, the user's own 32 x 32 frames, art/work/mage/build_mage32.py): his cloak and hood
## are drawn into the frames now, so all that's simulated is the staff in his far hand. It's the user's own picture
## ("mstaff", 7 x 32), held at each frame's grip (Defs.MAGE_ANCHORS "grip", its pixel (3, 21) there) and turned on an
## angular spring: to the frame's own angle ("deg": upright walking, down in the dig, falling from his hand as he
## dies), and while he casts to where he aims. It's drawn between his two layers (the frame "<pose>" behind, the
## staff, "<pose>_f" in front: overlay `_draw_mage`), its gem in the chosen spell's colour (Defs.MAGE_GEM, the
## user's mask: colour times intensity / 255). What he carries floats on mana in front of him.
## (Before 30 Nov: a 16 x 24 hooded mage with a simulated hat tip and cloth cloak; in git history.)
##
## Everything lives in the frame's own pixel space (x forward, y down, 1 unit = 1 pixel, the frame's top-left pixel
## at 0, 0), so the parts are drawn as crisp pixels with the sprite's transform.

const OUTLINE := Color(0.07, 0.04, 0.1, 1.0)
const PixelKit := preload("res://scripts/pixel_kit.gd")
const WOOD := [Color("#24130a"), Color("#432612"), Color("#6a3f1e"), Color("#8e5c2c"), Color("#b48048")]
const GOLD := Color("#e2b048")        # (a carried door's knob)
const STAFF_W := 7
const STAFF_H := 32
const CARRY_X := 25          # the held thing's left column, in front of him
const CARRY_Y := 13          # its top row
## (static: the staff's pixels and the gem's mask, read once from Defs)
static var _staff_img: Array = []      # rows of Colors (alpha 0 = empty)
static var _gem := {}                  # Vector2i -> intensity 0..1

var staff_a := 0.0         # radians from straight up; positive leans the top forward
var staff_w := 0.0
var _prev_v := Vector2.ZERO
var _t := 0.0
var _anch := {}
var air_t := 0                        # frames in the air (overlay's _mage_frame: a landing after a real fall)
var land_t := 0
var dead_t := 0                       # frames since he fell (his death animation)
var stop_t := 0                       # ticks left of his stop (overlay's _mage_frame), after walking forward
var zg_jet := false                   # (zero gravity: the jet was pushing him last frame; then braking a moment)
var zg_brake := 0
var was_walk := false
var _placed := false
## What he carries ({} = nothing; else {"kind": "solid" | "powder" | "liquid" | "torch" | "door" | "piece" | "plan",
## "cols": [light, mid, dark]}; overlay `_carry_of` fills it each frame from the hand).
var carry := {}

static func _load_staff() -> void:
	if not _staff_img.is_empty():
		return
	var d: Dictionary = Defs.SPRITES["mstaff"]
	for r in d["rows"]:
		var line := []
		for ch in String(r):
			line.append(Color(0, 0, 0, 0) if ch == "." else Color.html(String(d["pal"][ch])))
		_staff_img.append(line)
	for gp in Defs.MAGE_GEM:
		_gem[Vector2i(int(gp[0]), int(gp[1]))] = float(gp[2]) / 255.0

## One frame of motion. pose: the frame's name (for its grip and angle). vel: the body's velocity in sprite space (x
## forward, y down). aim: the casting direction in sprite space. wind: unused (the cloak is drawn now). casting: the
## staff follows the aim, else it goes to the frame's own angle.
func update(pose: String, vel: Vector2, aim: Vector2, wind := Vector2.ZERO, casting := false) -> void:
	_t += 1.0
	_anch = Defs.MAGE_ANCHORS.get(pose, Defs.MAGE_ANCHORS["mage"])
	var acc := (vel - _prev_v).limit_length(3.0)
	_prev_v = vel
	var target := deg_to_rad(float(_anch.get("deg", 0.0)))
	var held := pose.begins_with("mage_die") or pose.begins_with("mage_dig") or pose.begins_with("mage_swim") \
		or pose.begins_with("mage_zg_thrust") or pose.begins_with("mage_zg_brake")
	if casting and aim != Vector2.ZERO and not held:
		target = clampf(atan2(aim.x, -aim.y), -0.35, 2.9)      # (it points where he casts)
	elif pose.begins_with("mage_walk"):
		target -= 0.05 + absf(vel.x) * 0.05                     # (leaning back a touch as he walks)
	if not _placed:
		staff_a = target
		_placed = true
	# close to critically damped: it settles without whipping back and forth
	var k := 0.32 if casting else 0.22
	var c := 0.85 if casting else 0.75
	staff_w += (target - staff_a) * k - staff_w * c - acc.x * 0.03 + acc.y * 0.01
	staff_w = clampf(staff_w, -0.35, 0.35)
	staff_a += staff_w

## the grip's centre in this frame (sprite space)
func grip() -> Vector2:
	var g: Array = _anch.get("grip", [24.5, 23.5])
	return Vector2(float(g[0]), float(g[1]))

## Pixels drawn behind his back layer: none now (kept for the callers)
func back_pixels() -> Dictionary:
	return {}

## The staff turned to its lean the way a sprite is turned (every pixel round the grip looks back into the staff's
## own picture and takes that pixel), so it has no gaps at any angle; the gem in `gem`'s colour. Drawn between his
## layers, with its own outline (`draw_pixels` ring false). Vector2i -> Color.
func staff_pixels(gem: Color) -> Dictionary:
	_load_staff()
	var px := {}
	var o := grip()
	var cs := cos(staff_a)
	var sn := sin(staff_a)
	var r := 24
	for y in range(floori(o.y) - r, floori(o.y) + r + 1):
		for x in range(floori(o.x) - r, floori(o.x) + r + 1):
			var rx := float(x) + 0.5 - o.x
			var ry := float(y) + 0.5 - o.y
			var sx := floori(cs * rx + sn * ry + Defs.MAGE_GRIP.x)
			var sy := floori(-sn * rx + cs * ry + Defs.MAGE_GRIP.y)
			if sx < 0 or sy < 0 or sx >= STAFF_W or sy >= STAFF_H:
				continue
			var col: Color = _staff_img[sy][sx]
			if col.a <= 0.0:
				continue
			var gk := Vector2i(sx, sy)
			if _gem.has(gk):
				col = Color(gem.r * _gem[gk], gem.g * _gem[gk], gem.b * _gem[gk], 1.0)
			px[Vector2i(x, y)] = col
	return px

## What's carried, drawn over his front layer ({} when nothing)
func carry_pixels() -> Dictionary:
	var px := {}
	if not carry.is_empty():
		_carry_pixels(px)
	return px

## (for callers drawing in one go: the staff and what's carried)
func front_pixels(gem: Color) -> Dictionary:
	var px := staff_pixels(gem)
	px.merge(carry_pixels(), true)
	return px

## what's in hand, held up on mana in front of him (30 Nov: the user's frames have no free palm to rest it on)
func _carry_pixels(px: Dictionary) -> void:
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
				px[Vector2i(x0 + 2, y0 + 1 + j)] = WOOD[1] if j % 2 == 1 else WOOD[0]
			var fl := int(_t * 0.25) % 3
			px[Vector2i(x0 + 2, y0)] = Color("#fff2b0")
			px[Vector2i(x0 + 1, y0)] = Color("#e2521c")
			px[Vector2i(x0 + 3, y0)] = Color("#e2521c")
			px[Vector2i(x0 + 2, y0 - 1)] = Color("#ffb53a")
			px[Vector2i(x0 + 2 + (fl - 1), y0 - 2)] = Color("#e2521c")
		"plan":
			# a rolled-up plan, tied at both ends
			for i in 5:
				px[Vector2i(x0 - 1 + i, y0 + 2)] = Color("#efe2b4")
				px[Vector2i(x0 - 1 + i, y0 + 3)] = Color("#c9b27a")
			for e in [x0 - 1, x0 + 3]:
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

## the gem's middle (for its glow, and where spells leave the staff), in sprite space
func crystal() -> Vector2:
	var d := Defs.MAGE_EMIT - Defs.MAGE_GRIP
	return grip() + Vector2(d.x * cos(staff_a) - d.y * sin(staff_a), d.x * sin(staff_a) + d.y * cos(staff_a))

## where his eyes are in this frame (sprite pixels; none while he blinks or lies dead), for their glow
func eyes() -> Array:
	return _anch.get("eyes", [])

## Draws a set of pixels (and their dark outline wherever it doesn't fall on the body, given by
## `mask`) on canvas item ci: pixel (x, y) at origin + (x, y) * unit, tinted by mod.
static func draw_pixels(ci: CanvasItem, px: Dictionary, origin: Vector2, unit: float, mod: Color, mask: Dictionary, ring := true) -> void:
	# (outlines in a deep shade of what they wrap: pixel_kit.gd, 28 Nov; `ring` false for a part with its own outline,
	# the user's staff)
	var edge := {}
	for p in (px if ring else {}):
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
