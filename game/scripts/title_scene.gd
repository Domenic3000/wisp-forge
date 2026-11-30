extends Control
## The title screen's scene (30 Nov, the user's own art: title_art.gd from their "Wisp_Forge_Title" pack): a 720 x 180
## panorama of layers (the sky, stars and moon, Verdance, its drifting clouds, the cloud sea, the floating rock, the
## trees in four frames) and the mage on the ledge, in whole pixels. Their layout: the scale is the smaller of
## width / 320 and height / 180, whole numbers when at least 1x fits; between 320 and 720 columns of the panorama are
## shown, centred on its x 360; what's left round it is a dark indigo matte.
## The game adds: the stars' twinkle and a shooting star now and then, motes drifting up, the wisp (it arrives as he
## lifts his head), the wordmark's glints, the gem's and his eyes' glow, and the bolt he casts at Verdance as a
## journey starts.
## The mage's title animation (their timings): waking, once as the title opens (kneeling, head up, rising, standing,
## lifting the staff, raised); then channelling, looping; now and then a gust, or a glance at the wisp (about every 10
## s); a journey started (`start_journey`), drawing back, the cast (the bolt leaves the gem), held.

const Art := preload("res://scripts/title_art.gd")

var _tex := {}                 # layer name -> texture
var _trees := []
var _pclouds := []
var _mage: Texture2D
var _logo: Texture2D
var _logo_px: Array = []       # the wordmark's opaque pixels (for its glints)
var _t := 0.0
var _anim := "waking"
var _fi := 0                   # index into the animation's frames
var _ft := 0.0                 # time into this frame (s)
var _next_gust := 9.0
var _next_glance := 13.0
var _wisp_t := -1.0            # time since the wisp arrived (< 0: not yet)
var _bolt_t := -1.0            # time since the bolt (< 0: none)
var _shoot := []               # a shooting star: [x, y, vx, vy, age] in scene pixels, or []
var _next_shoot := 5.0
var _motes := []               # [x, y, vy, age, life]
var _rng := RandomNumberGenerator.new()
var _wisp_tex := []

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	for k in Art.ORDER:
		_tex[k] = ImageTexture.create_from_image(Art.image(Art.LAYERS[k]))
	for b in Art.TREES:
		_trees.append(ImageTexture.create_from_image(Art.image(b)))
	for b in Art.PLANET_CLOUDS:
		_pclouds.append(ImageTexture.create_from_image(Art.image(b)))
	_mage = ImageTexture.create_from_image(Art.image(Art.MAGE))
	var li := Art.image(Art.LOGO)
	_logo = ImageTexture.create_from_image(li)
	for y in li.get_height():
		for x in li.get_width():
			if li.get_pixel(x, y).a > 0.5 and li.get_pixel(x, y).get_luminance() > 0.55:
				_logo_px.append(Vector2(x, y))
	_rng.seed = 1234

## A journey is starting (a save picked): he draws back and casts at Verdance, and holds it while the world loads.
func start_journey() -> void:
	if _anim == "starting":
		return
	_anim = "starting"
	_fi = 0
	_ft = 0.0

## (back on the title, after a journey: wake again)
func restart() -> void:
	_anim = "waking"
	_fi = 0
	_ft = 0.0
	_wisp_t = -1.0
	_bolt_t = -1.0

## the layout: [scale, the panorama column shown at the left edge, columns shown, where the picture's top-left is]
func _fit() -> Array:
	var w := size.x
	var h := size.y
	var s := minf(w / 320.0, h / 180.0)
	if s >= 1.0:
		s = floorf(s)
	var cols := clampf(floorf(w / s), 320.0, 720.0)
	var src := 360.0 - floorf(cols * 0.5)
	var dst := Vector2(floorf((w - cols * s) * 0.5), floorf((h - 180.0 * s) * 0.5))
	return [s, src, cols, dst]

## a point of the 384-wide scene on the screen
func scene_to_screen(p: Vector2) -> Vector2:
	var f := _fit()
	return Vector2(f[3]) + (p + Vector2(Art.PAN_X, 0) - Vector2(f[1], 0)) * float(f[0])

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_t += delta
	_step_mage(delta)
	if _wisp_t >= 0.0:
		_wisp_t += delta
	if _bolt_t >= 0.0:
		_bolt_t += delta
	# a shooting star now and then, high in the sky
	_next_shoot -= delta
	if _shoot.is_empty() and _next_shoot <= 0.0:
		var f := _fit()
		var x0: float = float(f[1]) - Art.PAN_X + _rng.randf_range(40.0, float(f[2]) - 40.0)
		_shoot = [x0, _rng.randf_range(6.0, 50.0), _rng.randf_range(-1.6, -0.9) * (1.0 if _rng.randf() < 0.5 else -1.0), _rng.randf_range(0.5, 0.8), 0.0]
		_next_shoot = _rng.randf_range(7.0, 14.0)
	if not _shoot.is_empty():
		_shoot[0] += _shoot[2] * delta * 60.0
		_shoot[1] += _shoot[3] * delta * 60.0
		_shoot[4] += delta
		if _shoot[4] > 0.7:
			_shoot = []
	# motes of light drifting up from under the rock and the clouds
	if _motes.size() < 22 and _rng.randf() < delta * 6.0:
		var f2 := _fit()
		_motes.append([float(f2[1]) - Art.PAN_X + _rng.randf_range(0.0, float(f2[2])), 182.0, _rng.randf_range(4.0, 9.0), 0.0, _rng.randf_range(5.0, 9.0)])
	for m in _motes:
		m[1] -= m[2] * delta
		m[0] += sin(_t * 0.9 + m[4] * 3.0) * delta * 1.5
		m[3] += delta
	_motes = _motes.filter(func(m): return m[3] < m[4])
	queue_redraw()

func _frames_of(a: String) -> Array:
	return Art.ROWS[{"waking": "waking", "channel": "channelling", "gust": "gust", "glance": "glance", "starting": "starting"}[a]]

func _step_mage(delta: float) -> void:
	var fr: Array = _frames_of(_anim)
	var meta: Dictionary = Art.FRAMES[fr[_fi]]
	_ft += delta
	var ms := float(meta["ms"])
	if ms <= 0.0:
		return                                      # (the cast's last frame, held)
	if _ft * 1000.0 < ms:
		return
	_ft -= ms / 1000.0
	_fi += 1
	var nm: Dictionary = Art.FRAMES[fr[mini(_fi, fr.size() - 1)]]
	if String(nm.get("cue", "")) == "wisp_arrives" and _wisp_t < 0.0:
		_wisp_t = 0.0
	if String(nm.get("cue", "")) == "cast_bolt_from_gem":
		_bolt_t = 0.0
	if _fi < fr.size():
		return
	# the animation's done: what's next
	if _anim == "starting":
		_fi = fr.size() - 1
		return
	if _anim == "waking" and _wisp_t < 0.0:
		_wisp_t = 0.0
	_anim = "channel"
	_fi = 0
	if _t > _next_glance:
		_anim = "glance"
		_next_glance = _t + _rng.randf_range(9.0, 12.0)
	elif _t > _next_gust:
		_anim = "gust"
		_next_gust = _t + _rng.randf_range(6.0, 11.0)

func _draw() -> void:
	var f := _fit()
	var s: float = f[0]
	var src: float = f[1]
	var cols: float = f[2]
	var dst: Vector2 = f[3]
	draw_rect(Rect2(Vector2.ZERO, size), Art.MATTE)
	var dsz := Vector2(cols * s, 180.0 * s)
	var layer := func(t: Texture2D, off: float) -> void:
		draw_texture_rect_region(t, Rect2(dst, dsz), Rect2(src - off, 0.0, cols, 180.0))
	layer.call(_tex["sky"], 0.0)
	layer.call(_tex["stars_moon"], 0.0)
	_draw_stars(s, src, dst)
	layer.call(_tex["planet"], 0.0)
	layer.call(_pclouds[clampi(roundi(2.0 * sin(_t * 0.12)) + 2, 0, 4)], 0.0)
	layer.call(_tex["cloud_far"], roundf(3.0 * sin(_t * 0.09)))
	layer.call(_tex["cloud_near"], roundf(6.0 * sin(_t * 0.13 + 1.0)))
	_draw_motes(s, src, dst)
	layer.call(_tex["cliff"], 0.0)
	layer.call(_trees[int(_t / 0.32) % _trees.size()], 0.0)
	_draw_mage(s, src, dst)
	_draw_wisp(s, src, dst)
	_draw_bolt(s, src, dst)
	_draw_logo(s, src, dst)

## a pixel of the scene (the 384-wide canvas) at p, in screen space
func _px_rect(p: Vector2, s: float, src: float, dst: Vector2, n := 1.0) -> Rect2:
	return Rect2(dst + (p.floor() + Vector2(Art.PAN_X - src, 0.0)) * s, Vector2(n, n) * s)

func _draw_stars(s: float, src: float, dst: Vector2) -> void:
	for i in Art.STARS.size():
		var st: Array = Art.STARS[i]
		var tw := sin(_t * (0.7 + float(i % 7) * 0.23) + float(i) * 1.7)
		var p := Vector2(float(st[0]), float(st[1]))
		if tw > 0.82:
			var c := Color(String(st[2])).lightened(0.45)
			draw_rect(_px_rect(p, s, src, dst), c)
			if bool(st[3]):
				var g := Color(c, 0.35)
				for o in [Vector2(-2, 0), Vector2(2, 0), Vector2(0, -2), Vector2(0, 2)]:
					draw_rect(_px_rect(p + o, s, src, dst), g)
		elif tw < -0.85 and not bool(st[3]):
			draw_rect(_px_rect(p, s, src, dst), Color(0.02, 0.02, 0.06, 0.55))
	if not _shoot.is_empty():
		var hp := Vector2(_shoot[0], _shoot[1])
		var dirv := Vector2(_shoot[2], _shoot[3]).normalized()
		var fade := 1.0 - float(_shoot[4]) / 0.7
		for k in 8:
			draw_rect(_px_rect(hp - dirv * float(k), s, src, dst), Color(0.92, 0.9, 1.0, fade * (1.0 - float(k) / 8.0)))

func _draw_motes(s: float, src: float, dst: Vector2) -> void:
	for m in _motes:
		var k: float = 1.0 - absf(float(m[3]) / float(m[4]) * 2.0 - 1.0)
		draw_rect(_px_rect(Vector2(m[0], m[1]), s, src, dst), Color(0.75, 0.62, 1.0, 0.55 * k))

func _frame_now() -> int:
	var fr: Array = _frames_of(_anim)
	return int(fr[mini(_fi, fr.size() - 1)])

func _draw_mage(s: float, src: float, dst: Vector2) -> void:
	var fi := _frame_now()
	var tl := Art.FEET - Art.MAGE_ORIGIN
	var r := _px_rect(tl, s, src, dst)
	draw_texture_rect_region(_mage, Rect2(r.position, Art.MAGE_CELL * s), Rect2(float(fi) * Art.MAGE_CELL.x, 0.0, Art.MAGE_CELL.x, Art.MAGE_CELL.y))
	var meta: Dictionary = Art.FRAMES[fi]
	var pulse := 0.6 + 0.4 * sin(_t * 3.0)
	# the gem's glow (amethyst), brighter as he casts
	var gp: Vector2 = tl + Vector2(meta["gem"][0], meta["gem"][1])
	var gc := _px_rect(gp, s, src, dst).position + Vector2(0.0, 0.0)
	var cast_k := 1.8 if _anim == "starting" else 1.0
	draw_circle(gc, s * (3.5 + pulse * 1.5) * cast_k, Color(0.75, 0.45, 1.0, 0.12))
	draw_circle(gc, s * (1.6 + pulse * 0.6) * cast_k, Color(0.85, 0.6, 1.0, 0.22))
	for e in meta["eyes"]:
		var ep := _px_rect(tl + Vector2(e[0], e[1]), s, src, dst)
		draw_circle(ep.get_center(), s * (1.6 + pulse * 0.3), Color(0.85, 0.5, 1.0, 0.18))

func _draw_wisp(s: float, src: float, dst: Vector2) -> void:
	if _wisp_t < 0.0:
		return
	var head := Art.FEET + Vector2(2.0, -26.0)
	var circ := head + Vector2(cos(_t * 1.3) * 16.0, sin(_t * 2.1) * 6.0 - 4.0)
	# it arrives from out over the planet, settling into its circling round him
	var k := clampf(_wisp_t / 1.2, 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	var p := (head + Vector2(120.0, -40.0)).lerp(circ, k)
	var a := clampf(_wisp_t / 0.5, 0.0, 1.0)
	var r := _px_rect(p, s, src, dst)
	draw_circle(r.get_center(), s * 4.0, Color(0.5, 0.85, 1.0, 0.18 * a))
	# (the user's own wisp, 30 Nov: four frames of 110 ms)
	if _wisp_tex.is_empty():
		# (Defs looked up as the autoload it is, so this script compiles on its own: title_screen preloads it)
		var defs = get_node_or_null("/root/Defs")
		if defs == null:
			return
		for wi in 4:
			_wisp_tex.append(defs.sprite_texture("wisp%d" % (wi + 1)))
	var wt: Texture2D = _wisp_tex[int(_t / 0.11) % 4]
	var wsz := wt.get_size()
	draw_texture_rect(wt, Rect2(r.position - (wsz * 0.5).floor() * s, wsz * s), false, Color(1, 1, 1, a))

## the bolt he casts at Verdance as a journey starts: from the gem down to the planet, jagged, white in the middle and
## violet round it, a flash where it lands; fading over half a second (then held faint while the world loads)
func _draw_bolt(s: float, src: float, dst: Vector2) -> void:
	if _bolt_t < 0.0:
		return
	var meta: Dictionary = Art.FRAMES[_frame_now()]
	var from: Vector2 = Art.FEET - Art.MAGE_ORIGIN + Vector2(meta["gem"][0], meta["gem"][1])
	var to := Vector2(265.0, 150.0)
	var a := 1.0 if _bolt_t < 0.15 else clampf(1.0 - (_bolt_t - 0.15) / 0.5, 0.25, 1.0)
	var n := 22
	var bseed := int(_bolt_t * 20.0)
	var r := RandomNumberGenerator.new()
	r.seed = bseed
	var prev := from
	for i in range(1, n + 1):
		var q := from.lerp(to, float(i) / n)
		if i < n:
			q += Vector2(r.randf_range(-2.5, 2.5), r.randf_range(-2.5, 2.5))
		var steps := int(prev.distance_to(q)) + 1
		for k in steps:
			var p := prev.lerp(q, float(k) / steps)
			draw_rect(_px_rect(p + Vector2(0, -1), s, src, dst), Color(0.7, 0.45, 1.0, 0.5 * a))
			draw_rect(_px_rect(p + Vector2(0, 1), s, src, dst), Color(0.7, 0.45, 1.0, 0.5 * a))
			draw_rect(_px_rect(p, s, src, dst), Color(0.97, 0.92, 1.0, a))
		prev = q
	var hit := _px_rect(to, s, src, dst).get_center()
	draw_circle(hit, s * (6.0 + 4.0 * a), Color(0.8, 0.6, 1.0, 0.25 * a))
	draw_circle(hit, s * 2.5, Color(1.0, 0.95, 1.0, 0.6 * a))

func _draw_logo(s: float, src: float, dst: Vector2) -> void:
	var r := _px_rect(Art.LOGO_AT, s, src, dst)
	draw_texture_rect(_logo, Rect2(r.position, Vector2(180.0, 28.0) * s), false)
	# glints running over the letters now and then
	if _logo_px.is_empty():
		return
	for i in 3:
		var ph := fmod(_t * 0.5 + float(i) * 0.37, 1.0)
		if ph > 0.25:
			continue
		var idx := int(floorf(_t * 0.5 + float(i) * 0.37)) * 7919 + i * 104729
		var p: Vector2 = _logo_px[posmod(idx, _logo_px.size())]
		var k := 1.0 - absf(ph / 0.25 * 2.0 - 1.0)
		var c := _px_rect(Art.LOGO_AT + p, s, src, dst)
		draw_rect(c, Color(1, 1, 1, 0.85 * k))
		for o in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
			draw_rect(_px_rect(Art.LOGO_AT + p + o, s, src, dst), Color(1, 1, 0.9, 0.4 * k))
