## The shading kit (28 Nov; user, with reference sheets of small side-view pixel characters: "what would it take to
## move the artwork more towards this kind of level of detail?"). What gives such sprites their finish at our size,
## as parts any art can use (sprites from defs.gd, the mage's rig, and later the grown creatures, villagers and
## bosses):
##   - ramps that shift in hue as well as brightness: lights lean warm (toward yellow), shadows cool (toward violet)
##   - form shading: the edge facing the light gets a highlight, the edges away from it a shade
##   - outlines in a deep shade of the colour they wrap, not one near-black for everything
##   - a soft shadow on the ground under whoever stands there (overlay.gd draws it)
## Pixels are dictionaries Vector2i -> Color, in the sprite's own space (x forward, y down).
extends RefCounted

const WARM := 0.13          # the hue lights lean toward (a warm yellow)
const COOL := 0.72          # the hue shadows lean toward (a blue-violet)

## a hue `h` moved `amt` of the way round the shorter way toward `to`
static func _hue_toward(h: float, to: float, amt: float) -> float:
	var d := wrapf(to - h, -0.5, 0.5)
	return fposmod(h + d * amt, 1.0)

## a lighter step of c: brighter, a touch warmer, a little less saturated
static func light(c: Color, k: float) -> Color:
	var o := Color.from_hsv(_hue_toward(c.h, WARM, 0.25 * k), clampf(c.s * (1.0 - 0.25 * k), 0.0, 1.0), clampf(c.v + (1.0 - c.v) * 0.55 * k + 0.06 * k, 0.0, 1.0), c.a)
	return o

## a darker step of c: deeper, cooler, a little more saturated
static func dark(c: Color, k: float) -> Color:
	var o := Color.from_hsv(_hue_toward(c.h, COOL, 0.3 * k), clampf(c.s + (1.0 - c.s) * 0.25 * k, 0.0, 1.0), clampf(c.v * (1.0 - 0.38 * k), 0.0, 1.0), c.a)
	return o

## an outline's colour for an edge beside c: a deep, cool shade of it (dark enough to read on any ground)
static func outline_of(c: Color) -> Color:
	var o := Color.from_hsv(_hue_toward(c.h, COOL, 0.45), clampf(c.s * 0.8 + 0.25, 0.0, 1.0), clampf(c.v * 0.22 + 0.03, 0.04, 0.2), 1.0)
	return o

## form shading: each pixel whose neighbour toward the light is empty is lit, each whose neighbour away from it is
## empty is shaded. `toward` is the light's side (e.g. Vector2i(1, -1): from up and in front). Pixels listed in `keep`
## (eyes, gems, highlights already drawn) are left as they are.
static func form_shade(px: Dictionary, toward := Vector2i(1, -1), lit := 0.45, shade := 0.4, keep := {}) -> Dictionary:
	var out := {}
	var up := Vector2i(0, toward.y)
	var side := Vector2i(toward.x, 0)
	for p in px:
		var c: Color = px[p]
		if keep.has(p) or c.a < 0.5:
			out[p] = c
			continue
		var lit_edge := (up != Vector2i.ZERO and not px.has(p + up)) or (side != Vector2i.ZERO and not px.has(p + side))
		var dark_edge := (up != Vector2i.ZERO and not px.has(p - up)) or (side != Vector2i.ZERO and not px.has(p - side))
		if lit_edge and not dark_edge:
			out[p] = light(c, lit)
		elif dark_edge and not lit_edge:
			out[p] = dark(c, shade)
		else:
			out[p] = c
	return out

## the outline ring round px: each empty pixel beside a filled one, in a deep shade of the darkest neighbour it wraps
## (only the four sides, so corners stay round)
static func outline(px: Dictionary, skip := {}) -> Dictionary:
	var ring := {}
	for p in px:
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var q: Vector2i = p + o
			if px.has(q) or skip.has(q):
				continue
			var c: Color = px[p]
			if not ring.has(q) or (ring[q] as Color).v > outline_of(c).v:
				ring[q] = outline_of(c)
	return ring

## pixels -> an Image of size w x h (offset added to each pixel)
static func to_image(px: Dictionary, w: int, h: int, off := Vector2i.ZERO) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for p in px:
		var q: Vector2i = p + off
		if q.x >= 0 and q.y >= 0 and q.x < w and q.y < h:
			img.set_pixel(q.x, q.y, px[p])
	return img
