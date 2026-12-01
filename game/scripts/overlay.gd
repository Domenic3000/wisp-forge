extends Node2D

const MysteryArt := preload("res://scripts/mystery.gd")
const WorkshopArt := preload("res://scripts/workshop_art.gd")
const FoeAI := preload("res://scripts/foe_ai.gd")
## Draws everything that isn't terrain, in screen pixels on top of the GPU
## picture: the mage, the wisp, foes, spells, particles and the reticle.

const MageRig := preload("res://scripts/mage_rig.gd")
const BossArt := preload("res://scripts/boss_art.gd")
const FolkArt := preload("res://scripts/folk_art.gd")
const PixelFont := preload("res://scripts/pixel_font.gd")
const Speech := preload("res://scripts/speech.gd")
const Ecology := preload("res://scripts/ecology.gd")
const BossAI := preload("res://scripts/boss_ai.gd")
const KeeperArt := preload("res://scripts/keeper_art.gd")
var _keeper_rise := {}      # a warden's instance id -> the frame it was first seen awake (its rising)
var _dying := []            # fallen keepers, their death playing: {type, pos, h, w, facing, f, acc}

var _art_jobs := {}         # foe type -> [worker task, {"fr", "gaps"}] (`_boss_art`)
var _gaps := {}             # empty rows under each sprite frame's feet (`_gap_under`)
var game
var tex := {}
var _door_keys := []          # pictures of damaged open doors made so far (oldest first)
var _masks := {}
var _own_drop := {}           # sprites drawn with their own outline: dropped a pixel so it reaches into the ground
var _boss_made := {}          # guardians whose frames have been grown (boss_art.gd), by type
var _bounds := {}             # picture -> the rectangle its pixels fill, less their outline (`_note_hit`)

func _ready() -> void:
	for k in Defs.SPRITES:
		tex[k] = Defs.sprite_texture(k)
		# (empty rows under the lowest drawn row: the outline takes one of them)
		var srows: Array = Defs.SPRITES[k]["rows"]
		var last := -1
		for sy in srows.size():
			if String(srows[sy]).replace(".", "") != "":
				last = sy
		_gaps[k] = float(maxi(0, srows.size() - 1 - last)) if last >= 0 else 0.0
		# (a sprite can say where its feet are: the skeleton's sword tip hangs below them as it follows through,
		# and lined up by that it hopped up as it swung: user, 28 Nov, "a bounce at the end")
		if Defs.SPRITES[k].has("gap"):
			_gaps[k] = float(Defs.SPRITES[k]["gap"])
		# (a sprite with its own outline: that outline is its lowest row, and it goes a pixel into the ground as
		# the outline drawn round the others does; user, 28 Nov: "i dont see an outline on the new chest that goes
		# one pixel into the ground like the rest of the sprites")
		if Defs.SPRITES[k].get("own_outline", false):
			_gaps[k] += 1.0
			_own_drop[k] = 1.0
		_bounds[k] = _rows_bounds(srows, Defs.SPRITES[k].get("own_outline", false))
	# (the mage's hits go by his body, his front layer, not the cloak streaming behind him: 30 Nov)
	for mk in Defs.MAGE_ANCHORS:
		if Defs.SPRITES.has(mk + "_f"):
			_bounds[mk] = _rows_bounds(Defs.SPRITES[mk + "_f"]["rows"], true)
	for hk in HAND_DRAWN:
		tex[hk] = tex[HAND_DRAWN[hk]]
		_gaps[hk] = _gaps[HAND_DRAWN[hk]]
		_bounds[hk] = _bounds[HAND_DRAWN[hk]]
	tex["door_open_30"] = ImageTexture.create_from_image(_door_open_image(30))
	# (a spear with no thrower's colours: the bone crypt's, its default accent)
	tex["fx_spear"] = ImageTexture.create_from_image(KeeperArt.spear("bone", Color("#68d9d1")))

## The summoned forge beside you (main `forge_at`, `forge_vis`): it rises out of the ground as it comes and
## sinks as it fades, its violet flame flickering on its own clock (`forge_t`)
func _draw_forge() -> void:
	if game.forge_vis <= 0.0:
		return
	if not tex.has("_spirit"):
		var fr: Dictionary = WorkshopArt.spirit_forge()
		_make_tex("_spirit", fr["body"])
		_make_tex("_spirit_f0", fr["fire0"])
		_make_tex("_spirit_f1", fr["fire1"])
	var v: float = game.forge_vis
	var rise := v * v * (3.0 - 2.0 * v)
	var z: float = game.zoom
	var up: Vector2 = game.view_up()
	var base: Vector2 = game.forge_at - up * (1.0 - rise) * 10.0 + up * sin(float(game.forge_t + game.frame) * 0.05) * 0.6
	var sp: Vector2 = game.world_to_screen(base)
	var t: Texture2D = tex["_spirit"]
	var ts := t.get_size()
	draw_set_transform(sp, 0.0, Vector2.ONE / z)
	var at := Vector2(-floorf(ts.x * 0.5), -ts.y + 1.0)
	draw_texture(t, at, Color(1, 1, 1, rise))
	var fk := "_spirit_f%d" % ((int(game.forge_t + game.frame) / 5) % 2)
	draw_texture(tex[fk], at, Color(1.2, 1.15, 1.3, rise * (0.75 + 0.25 * sin(float(game.forge_t) * 0.3))))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## Pages flying into your book as you learn recipes (main `pages`): a little parchment page turning over as it
## flies down to your satchel, then the book there a moment, its clasp glinting, fading away
func _draw_pages() -> void:
	if game.pages.is_empty() or game.player == null:
		return
	var z: float = game.zoom
	var m = game.player
	var up: Vector2 = game.view_up()
	var right: Vector2 = Vector2(-up.y, up.x)
	var book: Vector2 = m.pos + right * float(m.facing) * 4.0 - up * 1.0
	var c := 1.0 / z
	for pg in game.pages:
		var t := int(pg[1])
		if t < 0:
			continue
		if t < game.PAGE_FLY:
			var f := float(t) / float(game.PAGE_FLY)
			var e := f * f * (3.0 - 2.0 * f)
			var wp: Vector2 = (pg[0] as Vector2).lerp(book, e) + up * sin(f * PI) * 8.0
			var sp: Vector2 = game.world_to_screen(wp)
			var flip := absf(cos(float(t) * 0.35))
			var pw := maxf(1.0, roundf(4.0 * flip))
			var o := (sp - Vector2(pw * 0.5, 2.5) * c).floor()
			draw_rect(Rect2(o - Vector2.ONE * c, Vector2(pw + 2.0, 7.0) * c), Color(0.9, 0.95, 1.0, 0.18))
			draw_rect(Rect2(o, Vector2(pw, 5.0) * c), Color(0.93, 0.86, 0.66))
			if pw >= 3.0:
				draw_rect(Rect2(o + Vector2(1, 1) * c, Vector2(pw - 2.0, 1.0) * c), Color(0.35, 0.25, 0.15, 0.8))
				draw_rect(Rect2(o + Vector2(1, 3) * c, Vector2(pw - 2.0, 1.0) * c), Color(0.35, 0.25, 0.15, 0.6))
		else:
			var a := 1.0 - float(t - game.PAGE_FLY) / float(game.PAGE_BOOK)
			var bs: Vector2 = game.world_to_screen(book)
			var bo := (bs - Vector2(2.5, 2.0) * c).floor()
			draw_rect(Rect2(bo - Vector2.ONE * c, Vector2(7, 6) * c), Color(0.08, 0.05, 0.03, 0.8 * a))
			draw_rect(Rect2(bo, Vector2(5, 4) * c), Color(0.45, 0.2, 0.18, a))
			draw_rect(Rect2(bo, Vector2(1, 4) * c), Color(0.3, 0.12, 0.1, a))
			draw_rect(Rect2(bo + Vector2(3, 1) * c, Vector2(2, 2) * c), Color(1.0, 0.85, 0.4, a))

## What's in your hand, carried out in front of the mage while Conjure is held (user, 25 Nov; held in his
## hand, not floating over his head, 26 Nov): mage_rig.gd draws it (`carry`) with his near arm; here is what it
## is and its colours, or {} when nothing is carried.
func _carry_of(m) -> Dictionary:
	if m != game.player or game.build_on or m.dead or m.aboard != null or not game.conjuring(m) or game.hand_name() == "":
		return {}
	if game.hand_item.is_empty():
		var mt: int = game.mat
		var base := Color(0, 0, 0)
		for k in 4:
			base += Color.hex((Defs.PAL[mt * 4 + k] << 8) | 0xff) * 0.25
		base.a = 1.0
		var kind := "solid"
		if mt == Defs.TORCH:
			kind = "torch"
		elif mt == Defs.WOODDOOR:
			kind = "door"
		elif Defs.KIND[mt] == Defs.K_POWDER:
			kind = "powder"
		elif Defs.KIND[mt] == Defs.K_LIQUID or Defs.KIND[mt] == Defs.K_GAS:
			kind = "liquid"
		return {"kind": kind, "cols": [base.lightened(0.28), base, base.darkened(0.32)]}
	if String(game.hand_item["what"]) == "plan":
		return {"kind": "plan", "cols": []}
	var pc := Color(0.85, 0.62, 0.38) if String(game.hand_item["what"]) == "station" else Color(0.72, 0.5, 0.3)
	return {"kind": "piece", "cols": [pc.lightened(0.25), pc, pc.darkened(0.3)]}

## (the old floating block is gone: the mage carries it, `_carry_of`)
func _draw_hand() -> void:
	pass

## "+3 Sand" rising from where it was dug, fading (main `popups`)
func _draw_popups() -> void:
	if game.popups.is_empty():
		return
	var f: Font = PixelFont.make()
	var px: float = float(game.scale_px)
	var u: int = game.ui.U
	var fs := PixelFont.SIZE * u
	for pu in game.popups:
		var t := int(pu[3])
		var age := float(70 - t)                 # (main POPUP_TICKS)
		var wp: Vector2 = pu[0]
		var pup: Vector2 = pu[4] if pu.size() > 4 else wp.normalized()
		var sp: Vector2 = game.world_to_screen(wp + pup * age * 0.12)
		var col: Color = pu[2]
		col = col.lightened(0.25)
		col.a = clampf(float(t) / 20.0, 0.0, 1.0) * clampf(age / 6.0, 0.0, 1.0)
		var txt: String = pu[1]
		var sz := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
		draw_set_transform(sp.round(), 0.0, Vector2.ONE / px)
		var at := Vector2(-roundf(sz.x * 0.5 / u) * u, 0.0)
		for o2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
			draw_string(f, at + o2 * u, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.06, 0.04, 0.08, col.a * 0.85))
		draw_string(f, at, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## What F will use (27 Nov; user: "something that highlights whatever you are going to select when you press f and
## maybe a way to cycle through nearby objects"): gold corner brackets round it, pulsing, with what F does over it,
## and "Z: next 1/3" when there's more than one thing in reach (main.gd `f_list`, `f_target`, `f_cycle`)
func _draw_f_target() -> void:
	if game.state != "play" or game.f_list.is_empty() or not bool(game.settings.get("f_hint", true)):
		return
	var t: Dictionary = game.f_target()
	if t.is_empty():
		return
	var c: Vector2 = game.world_to_screen(t["pos"]).round()
	var hz: Vector2 = ((t["half"] as Vector2) / game.zoom + Vector2(2, 2)).round()
	var pl := 0.5 + 0.5 * sin(float(game.frame) * 0.12)
	var gold := Color(1.0, 0.85, 0.4, 0.65 + 0.35 * pl)
	var dark := Color(0.06, 0.04, 0.08, 0.6)
	var arm := clampf(minf(hz.x, hz.y) * 0.5, 2.0, 5.0)
	for sx in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			var k := c + Vector2(sx * hz.x, sy * hz.y)
			var hx: float = k.x - arm + 1.0 if sx > 0.0 else k.x       # (the arms reach in toward the middle)
			var vy: float = k.y - arm + 1.0 if sy > 0.0 else k.y
			for o in [Vector2(1, 1), Vector2.ZERO]:
				var col: Color = dark if o != Vector2.ZERO else gold
				draw_rect(Rect2(Vector2(hx, k.y) + o, Vector2(arm, 1)), col)
				draw_rect(Rect2(Vector2(k.x, vy) + o, Vector2(1, arm)), col)
	var txt := "%s  %s" % [game.key_label("interact"), String(t["name"])]
	var nf: int = game.f_list.size()
	if nf > 1:
		var at_k := 0
		for q in nf:
			if game._f_key(game.f_list[q]) == game._f_key(t):
				at_k = q
		txt += "    %s: next %d/%d" % [game.key_label("f_next"), at_k + 1, nf]
	var f: Font = PixelFont.make()
	var px: float = float(game.scale_px)
	var u: int = game.ui.U
	var fs := PixelFont.SIZE * u
	var sz := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
	var sp := c - Vector2(0.0, hz.y + 3.0)
	draw_set_transform(sp.round(), 0.0, Vector2.ONE / px)
	var at := Vector2(-roundf(sz.x * 0.5 / u) * u, 0.0)
	for o2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
		draw_string(f, at + o2 * u, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.06, 0.04, 0.08, 0.85))
	draw_string(f, at, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1.0, 0.92, 0.65, 0.95))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## Breath (27 Nov; user: "i don't see my breath level underwater. can we make a graphical meter that feels part of
## the world"): a row of air bubbles over your head, one for each eighth of your breath, bobbing; each pops (a burst
## and a blip) as it runs out, the last two flicker red, and with none left a red one pulses. They show while
## you're short of breath and a moment after it's back.
const BREATH_N := 8
var _br_shown := -1                 # bubbles last drawn (to pop the one lost)
var _br_full_t := 0                 # ticks since your breath came back full (the row fades out)

func _draw_breath() -> void:
	var m = game.player
	if m == null or m.dead or m.aboard != null or game.state != "play":
		_br_shown = -1
		return
	var f: float = clampf(m.breath / maxf(1.0, m.max_breath), 0.0, 1.0)
	if f >= 0.999:
		_br_full_t += 1
		if _br_full_t > 50 or _br_shown < 0:
			_br_shown = -1
			return
	else:
		_br_full_t = 0
	var n := int(ceil(f * float(BREATH_N) - 0.001))
	var up: Vector2 = game.view_up()
	var rt := Vector2(-up.y, up.x)
	var head: Vector2 = m.pos + up * (float(m.h) * 0.5 + 9.0)
	var t := float(game.frame)
	var fade := 1.0 - clampf(float(_br_full_t - 20) / 30.0, 0.0, 1.0)
	if _br_shown >= 0 and n < _br_shown:
		# (one popped: a ring of droplets where it was)
		for q in range(n, _br_shown):
			var pp: Vector2 = head + rt * ((float(q) - float(BREATH_N - 1) * 0.5) * 5.0 * game.zoom)
			for k in 6:
				var d := Vector2.from_angle(float(k) * TAU / 6.0)
				game.vfx.spawn(game.Vfx.DOT, pp + d, d * 0.35 + up * 0.15, 10 + randi() % 6, Color(0.8, 0.95, 1.0), Color(0.5, 0.8, 1.0, 0.0), 1.0, 1.0, true, 0.0, 0.9)
		game.audio.play("bubble_pop", m.pos, 0.5, 0.9 + 0.05 * float(n))
	_br_shown = n
	var low: bool = n <= 2
	for i in BREATH_N:
		var bob := sin(t * 0.09 + float(i) * 0.9) * 0.6
		var wp: Vector2 = head + rt * ((float(i) - float(BREATH_N - 1) * 0.5) * 5.0 * game.zoom) + up * bob * game.zoom
		var c: Vector2 = game.world_to_screen(wp).round()
		if i < n:
			var rim := Color(0.72, 0.92, 1.0, 0.9 * fade)
			var fill := Color(0.35, 0.65, 0.95, 0.35 * fade)
			if low and int(t / 8.0) % 2 == 0:
				rim = Color(1.0, 0.55, 0.5, 0.95 * fade)
				fill = Color(0.9, 0.3, 0.3, 0.35 * fade)
			# a 5-pixel round bubble: its rim, a glassy fill and a bright fleck
			draw_rect(Rect2(c + Vector2(-1, -2), Vector2(3, 1)), rim)
			draw_rect(Rect2(c + Vector2(-1, 2), Vector2(3, 1)), rim)
			draw_rect(Rect2(c + Vector2(-2, -1), Vector2(1, 3)), rim)
			draw_rect(Rect2(c + Vector2(2, -1), Vector2(1, 3)), rim)
			draw_rect(Rect2(c + Vector2(-1, -1), Vector2(3, 3)), fill)
			draw_rect(Rect2(c + Vector2(-1, -1), Vector2(1, 1)), Color(1, 1, 1, 0.9 * fade))
		else:
			# a spent one: a faint dotted ring where it was
			var gone := Color(0.45, 0.6, 0.8, 0.28 * fade)
			if n == 0:
				gone = Color(1.0, 0.35, 0.3, (0.45 + 0.4 * sin(t * 0.3)) * fade)
			draw_rect(Rect2(c + Vector2(0, -2), Vector2(1, 1)), gone)
			draw_rect(Rect2(c + Vector2(0, 2), Vector2(1, 1)), gone)
			draw_rect(Rect2(c + Vector2(-2, 0), Vector2(1, 1)), gone)
			draw_rect(Rect2(c + Vector2(2, 0), Vector2(1, 1)), gone)

const HAND_COL := Color(0.45, 0.85, 1.0)   # (vfx MANA_COL: the hand's ghost is drawn in the staff's light)

func _draw_build_preview() -> void:
	if (not game.build_on and not game.hand_live) or game.build_prev.is_empty():
		return
	var pv: Dictionary = game.build_prev
	var ok: bool = pv.get("ok", false)
	var z: float = game.zoom
	var hand: bool = not game.build_on
	var pulse := 0.55 + 0.2 * sin(float(game.frame) * 0.15)
	var mid := Vector2.ZERO
	var nmid := 0
	for c in pv.get("cells", []):
		var sp: Vector2 = game.world_to_screen(c[0])
		var col: Color = c[1]
		if not ok:
			col = col.lerp(Color(1, 0.2, 0.15), 0.6)
		elif hand:
			col = col.lightened(0.15).lerp(HAND_COL, 0.25)
		col.a = minf(1.0, pulse + (0.15 if hand else 0.0))
		draw_rect(Rect2(sp - Vector2(0.5, 0.5) / z, Vector2.ONE / z), col)
		if nmid < 400:
			mid += c[0]
			nmid += 1
	if hand and game.player.aboard == null:
		# (user, 25 Nov: "the preview drawn as a faint outline in mana-blue light off the staff tip")
		var to: Vector2 = (mid / nmid) if nmid > 0 else (pv["circle"][0] if pv.has("circle") else Vector2.ZERO)
		if to != Vector2.ZERO:
			var tip: Vector2 = game._staff(game.player, to)[0]
			var a0: Vector2 = game.world_to_screen(tip)
			var a1: Vector2 = game.world_to_screen(to)
			var n := int(a0.distance_to(a1) / 3.0)
			var lc := HAND_COL if ok else Color(1, 0.4, 0.35)
			for k in n:
				var f := (float(k) + fposmod(float(game.frame) * 0.15, 1.0)) / maxf(n, 1)
				lc.a = 0.35 * (1.0 - absf(f - 0.5))
				draw_rect(Rect2((a0.lerp(a1, f)).floor(), Vector2.ONE), lc)
	if pv.get("tex") != null:
		# a whole structure, as one picture, its top-left corner (on screen) on its corner cell
		var tx: Texture2D = pv["tex"]
		var csp: Vector2 = game.world_to_screen(pv["corner"]) - Vector2(0.5, 0.5) / z
		var rot := 0.0 if game.unrolled() else wrapf(game.view_angle() - atan2(pv["corner"].y, pv["corner"].x), -PI, PI)
		draw_set_transform(csp, rot, Vector2.ONE / z)
		draw_texture(tx, Vector2.ZERO, Color(1, 1, 1, pulse + 0.2))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if pv.has("circle"):
		var cp: Vector2 = game.world_to_screen(pv["circle"][0])
		var rr: float = float(pv["circle"][1]) / z
		draw_arc(cp, rr + 0.5, 0.0, TAU, 20, Color(0.6, 1.0, 0.6, 0.8) if ok else Color(1, 0.35, 0.3, 0.8), 1.0 / maxf(z, 1.0))

## An open door, swung open towards you and seen face-on (no perspective): a plank door with
## a frame, two iron straps with rivets, a little barred window and a brass handle on the far
## edge (the hinge edge is at the left; the overlay mirrors it for doors that swing the other way).
## (`cells`: the door's parts across its doorway, `dw` wide, -1 where a part is gone: that slice
## of the panel is missing, and the wood around a hole is charred dark)
static func _door_open_image(h: int, cells := [], dw := 3) -> Image:
	# (6 wide: swung open, the panel is seen at a slant, so it takes little room beside its doorway;
	# user, 23 Nov: doors took up a lot of space and got in the way of building)
	var w := 6
	var img := Image.create(w, h + 1, false, Image.FORMAT_RGBA8)   # an empty last row, like the sprites' outline
	var dk := Color("#3a2412")
	var md := Color("#6b4423")
	var lt := Color("#8f5f33")
	var hl := Color("#a8743e")
	var ir := Color("#50505a")
	var irl := Color("#8a8a96")
	for x in w:
		for y in h:
			var c := lt if (x % 2) != 0 else md
			if x == 1:
				c = hl
			if (y * 7 + x * 3) % 13 == 0:
				c = md                                   # grain
			if y == 4 or y == 5 or y == h - 6 or y == h - 5:
				c = ir
				if (y == 4 or y == h - 6) and x % 2 == 1:
					c = irl                              # rivets
			if y >= 8 and y <= 11 and x >= 2 and x <= 3:
				c = Color("#141018") if not (y == 10) else ir    # the barred window
			if x == 0 or x == w - 1 or y == 0 or y == h - 1:
				c = dk
			img.set_pixel(x, y, c)
	img.set_pixel(w - 2, h / 2, Color("#e2b048"))
	img.set_pixel(w - 2, h / 2 + 1, Color("#9a6c24"))
	if cells.size() == dw * h:
		var gone := func(x: int, y: int) -> bool:
			if x < 0 or y < 0 or x >= w or y >= h:
				return false
			return int(cells[y * dw + mini(int(float(x) * dw / w), dw - 1)]) < 0
		var out := img.duplicate()
		for x in w:
			for y in h:
				if gone.call(x, y):
					out.set_pixel(x, y, Color(0, 0, 0, 0))
				elif gone.call(x - 1, y) or gone.call(x + 1, y) or gone.call(x, y - 1) or gone.call(x, y + 1):
					out.set_pixel(x, y, img.get_pixel(x, y).lerp(Color("#1a1008"), 0.6))
		return out
	return img

# which animation frame a mage shows
## (30 Nov, the user's own 32 x 32 frames, their timings from its spec in ticks): dying, four frames; just hit; casting
## (raised 3 ticks, then the release, or the high or low cast when he aims steeply: more than about 60 degrees up or
## down from level); swimming; in the air, the jump's push-off then its rise, a fall's two frames looping (8 ticks
## each), levitating the hover's four (18 each); landing after a real fall; digging; walking (6 steps by distance),
## backwards when he walks away from the cursor (he faces it: the user's own backward steps); just stopped from a walk
## forward, its two frames once (8 and 9 ticks); a blink, a glance back now and then; else breathing, four frames of
## 23 ticks.
func _mage_frame(m) -> String:
	if m.dead:
		if m.rig == null:
			return "mage_die4"
		m.rig.dead_t += 1
		var dt: int = m.rig.dead_t
		return "mage_die1" if dt < 11 else ("mage_die2" if dt < 23 else ("mage_die3" if dt < 34 else "mage_die4"))
	if m.rig != null:
		m.rig.dead_t = 0
	var land := false
	if m.rig != null:
		if not m.on_ground and not m.in_liquid:
			m.rig.air_t += 1
		else:
			if m.rig.air_t > 14:
				m.rig.land_t = 7
			m.rig.air_t = 0
		if m.rig.land_t > 0:
			m.rig.land_t -= 1
			land = m.on_ground
	var walking: bool = absf(m.vx) > 0.15 and m.on_ground
	if m.rig != null:
		if walking and m.vx * float(m.facing) > 0.0:
			m.rig.was_walk = true
			m.rig.stop_t = 0
		elif m.rig.was_walk:
			m.rig.was_walk = false
			if m.on_ground and not walking:
				m.rig.stop_t = 17
	if m.iframes > 28 and m.iframes <= 40:
		return "mage_hurt"            # just hit (a hit gives 40 frames of grace)
	if m == game.player and game.space.active and game.space.zero_g and not m.on_ground:
		return _mage_zg_frame(m)
	var since: int = game.frame - m.cast_frame
	if since < 12:
		var up := _aim_from_up(m)
		if up < 0.5:
			return "mage_castup"
		if up > 2.6:
			return "mage_castdown"
		return "mage_cast" if since < 3 else "mage_cast2"
	if m.in_liquid and not m.on_ground:
		return "mage_swim%d" % (int(m.anim * 1.2 + float(game.frame) * 0.06) % 2 + 1)
	if not m.on_ground and not m.in_liquid:
		if m.floating:
			var fk: int = int(game.frame / 18) % 4
			return "mage_float" + ("" if fk == 0 else str(fk + 1))
		if m.vy < 0.0:
			return "mage_jump" if m.rig != null and m.rig.air_t < 6 else "mage_jump2"
		return "mage_fall" if int(game.frame / 8) % 2 == 0 else "mage_fall2"
	if land and absf(m.vx) <= 0.15:
		return "mage_land"
	if absf(m.vx) <= 0.15 and m.input.dig and m.on_ground:
		return "mage_dig1" if int(game.frame / 12) % 2 == 0 else "mage_dig2"   # (leaning into it, heaving)
	if absf(m.vx) > 0.15:
		var step := int(m.anim * 1.5) % 6
		if m.vx * float(m.facing) < 0.0:
			return "mage_back%d" % (step + 1)    # (walking backwards: the user's own steps back)
		return "mage_walk%d" % (step + 1)
	if m.rig != null and m.rig.stop_t > 0:
		m.rig.stop_t -= 1
		return "mage_stop1" if m.rig.stop_t > 8 else "mage_stop2"
	if game.frame % 260 < 7:
		return "mage_blink"
	if game.frame % 900 >= 600 and game.frame % 900 < 660:
		return "mage_look"
	var ik: int = int(game.frame / 23) % 4
	return "mage" if ik == 0 else "mage_idle%d" % (ik + 1)

## In zero gravity (30 Nov, the user's own frames from the derelict pack; out in space on foot, or a station's dead
## room): a spell cast, the staff drawn back then the release; the jet pushing him, thrusting (6-7 ticks a frame); just
## after it, while he's still moving, braking (6 then 9 ticks); else drifting, four frames of 13 ticks.
func _mage_zg_frame(m) -> String:
	var since: int = game.frame - m.cast_frame
	var jet: bool = game.space.jetting
	if m.rig != null:
		if jet:
			m.rig.zg_jet = true
		elif m.rig.zg_jet:
			m.rig.zg_jet = false
			if Vector2(m.vx, m.vy).length() > 0.6:
				m.rig.zg_brake = 15
	if since < 12 and not jet:
		return "mage_zg_cast1" if since < 3 else "mage_zg_cast2"
	if jet:
		var tk: int = int(game.frame / 7) % 3
		return "mage_zg_thrust%d" % (tk + 1)
	if m.rig != null and m.rig.zg_brake > 0:
		m.rig.zg_brake -= 1
		return "mage_zg_brake1" if m.rig.zg_brake > 9 else "mage_zg_brake2"
	return "mage_zg_drift%d" % (1 + int(game.frame / 13) % 4)

## how far from straight up he aims (0 up, PI down), in his own frame
func _aim_from_up(m) -> float:
	var a := atan2(m.pos.y, m.pos.x)
	if game.pocket.active:
		a = -PI * 0.5
	elif game.space.active:
		a = (m.pos - game.space.centre).angle()
	var d: Vector2 = m.input.aim - m.pos
	var x: float = d.dot(game.basis_r(a)) * float(m.facing)
	var y: float = d.dot(game.basis_d(a))
	if x == 0.0 and y == 0.0:
		return PI * 0.5
	return absf(atan2(x, -y))

# two-frame foes: slimes squash as they hop, imps and bats flap, skeletons and golems step, mimics bite
func _foe_frame(e) -> String:
	if e.d.has("def"):
		return _boss_frame(e)
	var key: String = e.d["spr"]
	match e.type:
		"bat":
			# (30 Nov, the user's redrawn bat)
			return _bat_frame(e)
		"slime":
			# (28 Nov, the user's slime moving like their template: "yes that template motion looks good")
			return _slime_frame(e)
		"imp":
			# (28 Nov, the user's imp)
			return _imp_frame(e)
		"skeleton":
			# (28 Nov, the user's skeleton swordsman, "skeleton sword guy")
			return _skeleton_frame(e)
		"archer":
			# (28 Nov, the user's skeleton archer)
			return _archer_frame(e)
		"mimic":
			# (28 Nov, the user's mimic)
			return _mimic_frame(e)
		"golem":
			# (28 Nov, the user's Vulkhar)
			return _golem_frame(e)
		_:
			if e.act == "windup" and tex.has(key + "_draw"):
				return key + "_draw"         # (an archer drawing its bow)
			if tex.has(key + "2") and absf(e.vx) > 0.1 and int(e.anim) % 2 == 1:
				return key + "2"
	return key

## A creature's life (ecology.gd) shown over it: a frog's tongue out, the "z"s of a sleeper.
func _eco_marks(e) -> void:
	if e.under:
		return
	if e.tongue > 0.5:
		var m: Vector2 = Ecology._mouth(game, e)
		var a0: Vector2 = game.world_to_screen(m)
		var a1: Vector2 = game.world_to_screen(m + e.aim * e.tongue)
		var lc := _lit(a0)
		var n := int(ceil(a0.distance_to(a1))) + 1
		for k in n + 1:
			var q := a0.lerp(a1, float(k) / float(n)).floor()
			draw_rect(Rect2(q, Vector2.ONE), Color(0.92, 0.42, 0.5) * lc)
		draw_rect(Rect2(a1.floor() - Vector2(1, 1), Vector2(2, 2)), Color(0.98, 0.55, 0.62) * lc)
	if e.asleep and e.pose != "hang":
		var a := atan2(e.pos.y, e.pos.x)
		var px: float = float(game.scale_px)
		var u: int = game.ui.U
		var fb: Font = PixelFont.make(true)
		for k2 in 2:
			var ph := fposmod(float(game.frame) * 0.008 + float(k2) * 0.5 + e.phase, 1.0)
			var zp: Vector2 = game.world_to_screen(e.pos - game.basis_d(a) * (e.h * 0.5 + 2.0 + ph * 8.0) + game.basis_r(a) * float(e.facing) * (e.w * 0.3 + ph * 3.0))
			draw_set_transform(zp.round(), 0.0, Vector2.ONE / px)
			draw_string(fb, Vector2.ZERO, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, PixelFont.SIZE * u, Color(0.85, 0.9, 1.0, sin(ph * PI) * 0.7 * _lit(zp).a))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## Ore Sense (the quest's gift for the skiff): the ore the wisp's last pulse found, drawn over rock and fog as a
## wave spreads from where it pulsed, then fading. Each ore cell a pixel of its own colour with a faint halo.
## the resonance pillars' glyphs over them: dim, lit (rung in turn, or all once the song is sung), or a red
## flash for a wrong note
func _draw_mystery() -> void:
	var md: Dictionary = game.mystery.data()
	var view := Rect2(-12.0, -12.0, float(game.VW) + 24.0, float(game.VH) + 24.0)
	var pil: Array = md.get("pillars", [])
	for k in pil.size():
		var pw: Vector2 = pil[k]["pos"]
		var sp: Vector2 = game.world_to_screen(pw - game.basis_d(atan2(pw.y, pw.x)) * 31.0)
		if not view.has_point(sp):
			continue
		var col := Color(0.45, 0.55, 0.75, 0.55)
		if game.mystery.flash.has(k):
			col = Color(1.0, 0.35, 0.3, 0.9)
		elif game.mystery.lit.has(k):
			var pulse := 0.8 + 0.2 * sin(float(game.frame) * 0.1 + float(k))
			col = Color(0.6 * pulse, 0.95 * pulse, 1.0, 1.0)
			for q in 10:
				var a := float(q) / 10.0 * TAU + float(game.frame) * 0.02
				draw_rect(Rect2((sp + Vector2(cos(a), sin(a)) * 7.0).floor(), Vector2.ONE), Color(0.6, 0.9, 1.0, 0.4))
		_glyph(sp, int(pil[k]["glyph"]), col)
	if md.has("lenses"):
		_draw_lenses(md, view)
		var echl: Array = md.get("echoes", [])
		for pk in game.mystery.path:
			if int(pk) > 0 and int(pk) - 1 < echl.size():
				_flame(game.world_to_screen(echl[int(pk) - 1]), 0.6, int(pk) + 7, view)
	# a gas giant's beacons: a flame in each basin that burns (mystery.gd `burn`), and the Eye's braziers that
	# answer them
	var bcs: Array = md.get("beacons", [])
	var ech: Array = md.get("echoes", [])
	var solved := bool(game.mystery.st.get("solved", false))
	for k2 in bcs.size():
		if not (solved or game.mystery.burn.has(k2)):
			continue
		_flame(game.world_to_screen(bcs[k2]["pos"]), 1.0, k2, view)
		if k2 < ech.size():
			_flame(game.world_to_screen(ech[k2]), 0.6, k2 + 7, view)

## a sealed sanctum's braziers (places.gd): an iron bowl on each pedestal, a flame in it while it burns, a puff of
## red for a wrong one
func _draw_places() -> void:
	var view := Rect2(-12.0, -12.0, float(game.VW) + 24.0, float(game.VH) + 24.0)
	for pl in game.places.list():
		if String(pl["kind"]) != "sanctum":
			continue
		var mid: Vector2 = pl["mid"]
		if mid.distance_to(game.player.pos) > 400.0:
			continue
		var bz: Array = pl["braziers"]
		for k in bz.size():
			var bw: Vector2 = bz[k]["pos"]
			var sp: Vector2 = game.world_to_screen(bw)
			if not view.has_point(sp):
				continue
			var z: float = game.zoom
			var lc: Color = _lit(sp)
			var iron := Color(0.3, 0.29, 0.32) * Color(lc.r, lc.g, lc.b, 1.0)
			var rim := Color(0.5, 0.47, 0.44) * Color(lc.r, lc.g, lc.b, 1.0)
			draw_set_transform(sp.floor(), 0.0, Vector2.ONE / z)
			draw_rect(Rect2(-3, -2, 7, 1), rim)
			draw_rect(Rect2(-2, -1, 5, 1), iron)
			draw_rect(Rect2(-1, 0, 3, 1), iron)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			var fk := "%s:%d" % [String(pl["id"]), k]
			if game.places.flash.has(fk):
				draw_rect(Rect2((sp - Vector2(1, 2) / z).floor(), Vector2(2, 2) / z), Color(1.0, 0.35, 0.3, 0.8))
			elif game.places.is_lit(String(pl["id"]), k):
				_flame(sp - Vector2(0, 2.0 / z), 0.8, k + 3, view)

## a dying star's sun lenses: the light from the well, lens to lens, as bright beams (into the eye once it gets
## there), the last one fading out where it reaches nothing; each lens's way shown as a short dim tick
func _draw_lenses(md: Dictionary, view: Rect2) -> void:
	var lzs: Array = md.get("lenses", [])
	if lzs.is_empty():
		return
	var face: Array = game.mystery.st.get("face", [])
	var pth: Array = game.mystery.path
	var t := float(game.frame)
	var big := view.grow(400.0)
	for k in lzs.size():
		var lp: Vector2 = lzs[k]["pos"]
		var sp: Vector2 = game.world_to_screen(lp)
		if not big.has_point(sp) or k >= face.size():
			continue
		var tip: Vector2 = game.world_to_screen(lp + Defs.octant_dir(lp, int(face[k])) * 9.0)
		draw_line(sp, tip, Color(1.0, 0.8, 0.4, 0.5 if pth.has(k) else 0.28), 1.0)
	for q in pth.size():
		var a: Vector2 = lzs[int(pth[q])]["pos"]
		var b: Vector2
		var end := q == pth.size() - 1
		if not end:
			b = lzs[int(pth[q + 1])]["pos"]
		else:
			b = game.mystery.path_end
		var sa: Vector2 = game.world_to_screen(a)
		var sb: Vector2 = game.world_to_screen(b)
		if not (big.has_point(sa) or big.has_point(sb) or view.intersects(Rect2(sa, Vector2.ZERO).expand(sb))):
			continue
		var fade := 1.0
		if end and not game.mystery.path_eye:
			fade = 0.55
		var pulse := 0.85 + 0.15 * sin(t * 0.13 + float(q))
		draw_line(sa, sb, Color(1.0, 0.55, 0.15, 0.22 * fade), 5.0)
		draw_line(sa, sb, Color(1.0, 0.85, 0.45, 0.6 * fade * pulse), 2.0)
		draw_line(sa, sb, Color(1.0, 1.0, 0.85, 0.9 * fade), 1.0)
		# motes running along it, toward where it goes
		var ln: float = sa.distance_to(sb)
		for m in int(ln / 24.0):
			var u := fposmod(t * 0.012 + float(m) * 24.0 / maxf(ln, 1.0), 1.0)
			var mp: Vector2 = sa.lerp(sb, u)
			draw_rect(Rect2(mp.floor(), Vector2.ONE * 2.0), Color(1.0, 0.95, 0.7, 0.8 * fade * (1.0 - u * (0.0 if not end or game.mystery.path_eye else 0.9))))

## the wisplights (main `_wisplight`): a little orb of wisp-fire each, breathing, with motes circling it
func _draw_wisplights() -> void:
	var wl: Array = game.planet_state.get("wisplights", [])
	if wl.is_empty() or game.space.active:
		return
	var view := Rect2(-12.0, -12.0, float(game.VW) + 24.0, float(game.VH) + 24.0)
	var t := float(game.frame)
	for k in wl.size():
		var sp: Vector2 = game.world_to_screen(Vector2(float(wl[k][0]), float(wl[k][1])))
		if not view.has_point(sp):
			continue
		var br := 0.85 + 0.15 * sin(t * 0.06 + float(k) * 2.1)
		var c := sp.floor()
		draw_rect(Rect2(c - Vector2(2, 2), Vector2(5, 5)), Color(0.55, 0.85, 1.0, 0.35 * br))
		draw_rect(Rect2(c - Vector2(1, 2), Vector2(3, 5)), Color(0.7, 0.92, 1.0, 0.7 * br))
		draw_rect(Rect2(c - Vector2(2, 1), Vector2(5, 3)), Color(0.7, 0.92, 1.0, 0.7 * br))
		draw_rect(Rect2(c - Vector2(1, 1), Vector2(3, 3)), Color(0.92, 1.0, 1.0, br))
		for q in 3:
			var a := t * 0.04 + float(q) / 3.0 * TAU + float(k)
			draw_rect(Rect2((sp + Vector2(cos(a), sin(a) * 0.6) * 6.0).floor(), Vector2.ONE), Color(0.75, 0.95, 1.0, 0.6))

## a pixel flame standing on screen point sp (s: its size), flickering
func _flame(sp: Vector2, s: float, fseed: int, view: Rect2) -> void:
	if not view.has_point(sp):
		return
	var t := float(game.frame) * 0.25 + float(fseed) * 1.7
	var hgt := (7.0 + 2.0 * sin(t) + randf()) * s
	var base := sp.floor()
	for y in int(hgt):
		var f := float(y) / maxf(hgt, 1.0)
		var wv := maxf(1.0, (3.5 * s) * (1.0 - f * 0.85))
		var sway := sin(t * 1.3 + f * 3.0) * f * 1.5 * s
		var col := Color(1.0, 0.95, 0.6).lerp(Color(1.0, 0.45, 0.15), f)
		col.a = 1.0 - f * 0.4
		draw_rect(Rect2((base + Vector2(-wv * 0.5 + sway, -1.0 - float(y))).floor(), Vector2(ceil(wv), 1.0)), col)

func _glyph(sp: Vector2, g: int, col: Color) -> void:
	var art: Array = MysteryArt.GLYPH_ART[g]
	var o := (sp - Vector2(3.5, 3.5)).floor()
	for y in 7:
		var line: String = art[y]
		for x in 7:
			if line[x] == "#":
				draw_rect(Rect2(o + Vector2(x, y), Vector2.ONE), col)

## creatures killed by others (ecology.gd): on their backs, darkened, fading as they go
func _draw_carcasses() -> void:
	for cc in game.eco_carcasses:
		var key: String = cc["type"]
		if not tex.has(key):
			continue
		var t: Texture2D = tex[key]
		var sp: Vector2 = game.world_to_screen(cc["pos"])
		if sp.x < -60 or sp.y < -60 or sp.x > game.VW + 60 or sp.y > game.VH + 60:
			continue
		var z: float = game.zoom
		var ts := t.get_size()
		var mod := _lit(sp) * Color(0.62, 0.55, 0.52)
		mod.a = clampf(float(cc["t"]) / 300.0, 0.0, 1.0) * _lit(sp).a
		# (flipped top to bottom: its back on the ground, the empty margin over its head sunk into it)
		draw_set_transform(_snap(sp), 0.0, Vector2(-1.0 if int(cc["facing"]) < 0 else 1.0, -1.0) / z)
		draw_texture(t, Vector2(-floorf(ts.x * 0.5), -floorf(ts.y - float(cc["h"]) - 3.0)), mod)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## The slime's frame (30 Nov, the user's redrawn sheet: idle 2, crouch, hop 2, landing, wind-up 2, asleep 2; timings
## from its spec in ticks): in the air, stretched tall rising and round falling; just landed, splatted flat (8 ticks);
## winding up to leap at you, its two squashes (the second from halfway); about to hop after you (its hop timer nearly
## run down), crouched; long sat with nothing about (5 s), dozing melted flat with a slow bubble (47 ticks a frame);
## else its wobble (21 ticks a frame).
func _slime_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.off_t > 1:
		return "slime_h1" if e.vy < 0.0 else "slime_h2"
	if e.ground_n < 8:
		return "slime_l"
	if e.act == "windup":
		return "slime_wu2" if float(e.act_t) <= float(e.act_len) * 0.5 else "slime_wu1"
	if e.see and e.t <= 8.0:
		return "slime_c"
	if not e.see and e.alert_t <= 0 and e.ground_n > 300:
		return "slime_s%d" % (1 + (t / 47) % 2)
	return "slime_i2" if (t / 21) % 2 == 1 else "slime"

## The skeleton swordsman's frame (30 Nov, the user's redrawn sheet: idle 2, walk 4, wind-up 2, slash 2, recover;
## timings from its spec in ticks): winding up, the sword drawn back then raised (half the wind-up each); striking,
## the slash then its follow-through (half its 12 ticks each); the first half of its recovery, the sword down; walking,
## four by how far it's gone; else its idle (21 ticks a frame).
func _skeleton_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	match e.act:
		"windup":
			return "skeleton_wu1" if e.act_t > e.act_len / 2 else "skeleton_wu2"
		"strike":
			return "skeleton_sl1" if e.act_t > 6 else "skeleton_sl2"
		"recover":
			if e.act_t > 12:
				return "skeleton_r"
	if absf(e.vx) > 0.1 or not e.on_ground:
		return "skeleton_w%d" % (1 + int(e.anim) % 4)
	return "skeleton_i2" if (t / 21) % 2 == 1 else "skeleton"

## The imp's frame (28 Nov, the user's own: its flap, its cast and its blink): flapping (4 frames, 5 game frames
## each); through the wind-up the flame gathers in its hands and is raised high (imp_c1..4, a quarter each); thrown
## for 5 frames after the shot, following through for 10 (c5, c6); and for 12 frames after a blink it comes back as
## the blink-out played backwards: an ember, a fireball, a flash (b3, b2, b1), while the blink-out plays where it was
## (`_imp_blink_out`).
const IMP_BLINK := 12
func _imp_frame(e) -> String:
	var bt: int = game.frame - e.blink_f
	if bt >= 0 and bt < IMP_BLINK:
		return "imp_b%d" % (3 - bt / 4)
	if e.act == "windup":
		var k := 1.0 - float(e.act_t) / maxf(float(e.act_len), 1.0)
		return "imp_c%d" % mini(1 + int(k * 4.0), 4)
	var since: int = int(e.d["ai"]["ranged"]["cd"]) - e.act_cd
	if since >= 0 and since < 15:
		return "imp_c5" if since < 5 else "imp_c6"
	var fl := int((game.frame + e.get_instance_id() % 20) / 5) % 4
	return "imp" if fl == 0 else "imp_f%d" % fl

## where an imp has just blinked from: its blink-out (a flash, a fireball, an ember), 4 frames each
func _imp_blink_out(e, tint: Color) -> void:
	var bt: int = game.frame - e.blink_f
	if bt < 0 or bt >= IMP_BLINK:
		return
	_sprite("imp_b%d" % (1 + bt / 4), e.blink_from, e.facing < 0, false, e.h, false, 1.0, 1.0, tint, false, e.w, false, null)

## Vulkhar's frame (28 Nov, the user's two sheets): the enraged sheet below 40% health (as his AI enrages); asleep,
## breathing slowly; rising as he wakes (GOLEM_WAKE frames, still); a fist raised then a punch as he smashes a wall;
## arms up calling imps; the fire held back through the last 18 frames before he throws, the throw for 14 after (the
## throw itself keeps its time: the wind-up only shows it coming); crouched for the last 14 frames before a leap, in
## the air, landing hard for 14 frames; walking, four steps; standing, two.
const GOLEM_WAKE := 52             # (main's: his four waking frames, 180, 180, 300 and 200 ms)
func _golem_frame(e) -> String:
	var p: String = "golemr" if e.awake and e.hp < e.max_hp * 0.4 else "golem"
	var t: int = game.frame
	# (the timings are the user's animation spec's, art/references/vulkhar/animation_spec.json, at 60 frames a second)
	if not e.awake:
		return p + ("_s1" if t % 120 < 66 else "_s2")               # (1100 and 900 ms)
	var wk: int = t - e.woke_f
	if wk >= 0 and wk < GOLEM_WAKE:
		return p + ("_k1" if wk < 11 else ("_k2" if wk < 22 else ("_k3" if wk < 40 else "_k4")))
	var sm: int = t - e.smash_f
	if sm >= 0 and sm < 17:
		return p + ("_p1" if sm < 4 else "_p2")                      # (the contact 220 ms)
	var cl: int = t - e.call_f
	if cl >= 0 and cl < 34:
		return p + ("_c1" if cl < 19 else "_c2")                      # (320 and 250 ms)
	if e.leaping or not e.on_ground:
		return p + "_l2"
	var ld: int = t - e.slam_f
	if ld >= 0 and ld < 11:
		return p + "_l3"                                             # (the landing 180 ms)
	var sh: int = t - e.shot_f
	if sh >= 0 and sh < 11:
		return p + "_t2"                                             # (the release 180 ms)
	if e.shoot_t > 0.0 and e.shoot_t <= 16.0:
		return p + "_t1"                                             # (the wind-up 260 ms)
	if e.t > 0.0 and e.t <= 13.0:
		return p + "_l1"                                             # (the crouch 220 ms)
	if absf(e.vx) > 0.1:
		return p + "_m%d" % (1 + int(e.anim * 0.7) % 4)
	return p + "_i2" if (t / 25) % 2 == 1 else p                     # (420 ms each)

## where Vulkhar fell: he crumbles (his five death frames), the cracks cooling, and the heap of
## his stones lies there a while, then fades
func _draw_golem_fall() -> void:
	var gf: Dictionary = game.golem_fall
	if gf.is_empty():
		return
	var dt: int = game.frame - int(gf["f"])
	if dt < 0 or dt > 1200:
		return
	var k := 1 if dt < 8 else (2 if dt < 19 else (3 if dt < 30 else (4 if dt < 43 else 5)))   # (140, 180, 180, 220 ms, then the heap)
	var al := 1.0 if dt < 900 else 1.0 - float(dt - 900) / 300.0
	_sprite("golem_d%d" % k, gf["pos"], int(gf["facing"]) < 0, false, float(gf["h"]), true, al, 1.0, Color(1, 1, 1), false, float(gf["w"]), false, null)

## The skeleton archer's frame (28 Nov, the user's sheet): drawing its bow through the windup (archer_d1..3, a
## third of it each), the bow loosed for a moment after the arrow flies (the shot resets act_cd to the full
## cooldown), a 4-frame walk, a slow 2-frame idle.
func _archer_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.act == "windup":
		var k := 1.0 - float(e.act_t) / maxf(float(e.act_len), 1.0)
		return "archer_d%d" % mini(1 + int(k * 3.0), 3)
	# (just after the shot, the string let go; then, 30 Nov, the user's redrawn sheet, the bow lowered)
	var since: int = int(e.d["ai"]["ranged"]["cd"]) - e.act_cd
	if since < 7:
		return "archer_shot"
	if since < 19:
		return "archer_r"
	if absf(e.vx) > 0.1 or not e.on_ground:
		return "archer_w%d" % (1 + int(e.anim) % 4)
	return "archer_i2" if (t / 21) % 2 == 1 else "archer"

## The cave bat's frame (30 Nov, the user's redrawn sheet, the birds' rows; timings from its spec in ticks): hanging
## from the roof (main `_bat_roost`), awake and watching while you're near (30 ticks a frame), else asleep (47);
## winding up a swoop, its two frames (half each); diving, its two (8 each); else its wingbeat (7 each).
func _bat_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.pose == "hang":
		if game.player.pos.distance_to(e.pos) < 110.0:
			return "bat_p%d" % (1 + (t / 30) % 2)
		return "bat_s%d" % (1 + (t / 47) % 2)
	match e.act:
		"windup":
			return "bat_w1" if e.act_t > e.act_len / 2 else "bat_w2"
		"dive":
			return "bat_d%d" % (1 + (t / 8) % 2)
	var fl := (t / 7) % 4
	return "bat" if fl == 0 else "bat_f%d" % (fl + 1)

## The mimic's frame (28 Nov, the user's sheet): its teeth bared as it winds up to lunge, mouth wide and tongue
## out as it flies at you, closing as it comes down; mouth open on its ordinary hops; and sat shut on the ground,
## now and then peeking its teeth.
func _mimic_frame(e) -> String:
	match e.act:
		"windup":
			return "mimic_w1" if e.act_t > e.act_len / 2 else "mimic_w2"
		"air":
			return "mimic_leap" if e.vy < 0.0 else "mimic_leap2"
	if e.off_t > 1:
		if e.vy < -1.0:
			return "mimic_c2"
		return "mimic_hop" if e.vy < 1.0 else "mimic_hop2"
	if e.land_t > 0:
		return "mimic_c1"
	return "mimic_peek" if int(game.frame / 12 + e.get_instance_id()) % 5 == 4 else "mimic"

## creatures drawn from the user's own frames (Defs.SPRITES) instead of frames grown from parts
const HAND_DRAWN := {"c_boar": "boar", "c_greenwing": "greenwing", "c_viper": "viper", "c_hare": "hare",
	"c_snowhare": "snowhare", "c_deer": "deer", "c_crawler": "crawler", "c_reedfrog": "reedfrog", "c_redfrog": "redfrog",
	"c_bogtoad": "bogtoad", "c_stonetoad": "stonetoad", "c_mosslurker": "mosslurker", "c_glowmoth": "glowmoth",
	"c_rootcrawler": "rootcrawler", "c_frostwolf": "frostwolf", "c_snowowl": "snowowl",
	"c_craghawk": "craghawk", "c_ram": "ram", "c_sporepuff": "sporepuff", "c_mycelite": "mycelite", "c_leech": "leech",
	"c_hyena": "hyena", "c_jackal": "jackal", "c_vulture": "vulture", "c_sandviper": "sandviper", "c_skink": "skink",
	"c_prismbeetle": "prismbeetle", "c_shardbat": "shardbat", "c_glowworm": "glowworm", "c_icecrawler": "icecrawler",
	"c_rimebat": "rimebat", "c_cinderslug": "cinderslug", "c_ashbeetle": "ashbeetle", "c_magmahound": "magmahound",
	"boss_marsh": "bogmother", "boss_forest": "brambel", "boss_tundra": "rimefang", "boss_grove": "mycelord",
	"boss_savanna": "sunmane", "boss_mountain": "skarn", "boss_jungle": "ssirra", "boss_desert": "dunewyrm",
	"boss_ashland": "kragmor", "boss_ocean": "thalassor", "boss_kelp": "marelle", "boss_basalt": "basalthor",
	"boss_saltflats": "brinemaw", "boss_mangrove": "rootmother", "boss_crystalfields": "prismara", "boss_elder": "mossjaw",
	"boss_meadow": "bombyla", "c_salthopper": "salthopper", "c_mirecroc": "mirecroc", "c_reefeel": "reefeel",
	"c_kelpserpent": "kelpserpent", "c_bumblewing": "bumblewing"}     # foe type -> its picture standing (a carcass is drawn with it)
## the hand-drawn guardians on four legs (and any drawn the same way): foe type -> the name its frames go by
## (`_guardian_frame`)
const HAND_GUARDIANS := {"boss_tundra": "rimefang", "boss_savanna": "sunmane", "boss_grove": "mycelord", "boss_jungle": "ssirra", "boss_ashland": "kragmor",
	"boss_ocean": "thalassor", "boss_kelp": "marelle", "boss_basalt": "basalthor", "boss_saltflats": "brinemaw",
	"boss_mangrove": "rootmother", "boss_crystalfields": "prismara", "boss_elder": "mossjaw", "boss_meadow": "bombyla"}
## the hand-drawn frogs and toads: foe type -> the name its frames go by (`_hopper_frame`)
const HAND_HOPPERS := {"c_salthopper": "salthopper", "c_reedfrog": "reedfrog", "c_redfrog": "redfrog", "c_bogtoad": "bogtoad", "c_stonetoad": "stonetoad",
	"c_mycelite": "mycelite"}
## the hand-drawn walkers that burst into a cloud: foe type -> the name its frames go by (`_puffer_frame`)
const HAND_PUFFERS := {"c_sporepuff": "sporepuff"}
## the hand-drawn walkers that charge you: foe type -> the name its frames go by (`_charger_frame`)
const HAND_CHARGERS := {"c_mirecroc": "mirecroc", "c_reefeel": "reefeel", "c_kelpserpent": "kelpserpent", "c_crawler": "crawler", "c_mosslurker": "mosslurker", "c_frostwolf": "frostwolf", "c_ram": "ram",
	"c_hyena": "hyena", "c_jackal": "jackal", "c_prismbeetle": "prismbeetle", "c_icecrawler": "icecrawler",
	"c_ashbeetle": "ashbeetle", "c_magmahound": "magmahound"}
## the hand-drawn spitters that crawl (on the ground or the roof): foe type -> the name its frames go by
## (`_spitter_frame`)
const HAND_SPITTERS := {"c_glowworm": "glowworm", "c_cinderslug": "cinderslug"}
## the hand-drawn grazers: foe type -> the name its frames go by (`_grazer_frame`; the Snow Hare is the Meadow Hare
## recoloured)
const HAND_GRAZERS := {"c_hare": "hare", "c_snowhare": "snowhare", "c_deer": "deer", "c_skink": "skink"}
## the hand-drawn burrowers: foe type -> the name its frames go by (`_burrower_frame`, `_burrow_peek`)
const HAND_BURROWERS := {"c_sandviper": "sandviper"}
## the hand-drawn birds: foe type -> the name its frames go by (`_bird_frame`)
const HAND_BIRDS := {"c_bumblewing": "bumblewing", "c_greenwing": "greenwing", "c_glowmoth": "glowmoth", "c_snowowl": "snowowl", "c_craghawk": "craghawk",
	"c_vulture": "vulture", "c_shardbat": "shardbat", "c_rimebat": "rimebat"}
## the hand-drawn birds that hang from a cave roof (their perched and asleep frames upside down, by the top row: drawn
## with that row on the roof)
const HAND_HANGERS := {"c_shardbat": true, "c_rimebat": true}
## each hand-drawn flier's timings in ticks, from its spec: asleep, perched and flying a frame, the dive a frame, and
## where in the wind-up (the share of it still to go) the second wind-up frame comes in
const BIRD_TICKS := {
	"skarn": {"s": 54, "p": 25, "f": 6.5, "d": 10, "w": 0.5, "glide": 300, "g": 18},   # (30 Nov, Skarn's spec: 900, 420, 110, 170, 300 ms)
	"shardbat": {"s": 60, "p": 42, "f": 6.6, "d": 6, "w": 0.5},       # (30 Nov, its spec: 1000, 700, 110, 100 ms)
	"rimebat": {"s": 39, "p": 27, "f": 6.0, "d": 8, "w": 0.5},        # (30 Nov, its spec: 650, 450, 100, 130 ms)
	"vulture": {"s": 54, "p": 42, "f": 9.6, "d": 6, "w": 0.5, "glide": 300, "g": 30},  # (30 Nov, its spec: 900, 700, 160, 100, 500 ms; it soars)
	"greenwing": {"s": 66, "p": 48, "f": 6.25, "d": 6, "w": 0.42},      # (the Greenwing's spec: 1100, 800, 100, 100 ms)
	"glowmoth": {"s": 50, "p": 30, "f": 5.0, "d": 6, "w": 0.5},        # (29 Nov, the moth's spec: 50, 30, 5, 6 ticks)
	"snowowl": {"s": 50, "p": 40, "f": 6.0, "d": 6, "w": 0.5},         # (29 Nov, the owl's spec: 50, 40, 6, 6 ticks)
	"craghawk": {"s": 50, "p": 40, "f": 6.0, "d": 4, "w": 0.5, "glide": 180, "g": 30},   # (29 Nov, the hawk's spec: 50, 40, 6, 4)
}
## (a "glide" bird soars while it circles or soars: its glide frames (_g1, _g2, the user's, 29 Nov) taking turns every
## `g` ticks, and one wingbeat every `glide` ticks: the Crag Hawk, art/references/foes/hawk)

## The Thornback Boar's frame (28 Nov, the user's sheet: "here is the thornback boar"): braced through the wind-up,
## driving and gathering (boar_c2..5) as it charges, settling for the first moments after; a 4-frame walk (a
## passing frame in the air); asleep or resting it lies down breathing (boar_s1, s2: the user's second sheet), grazing
## or drinking it roots with its head down (boar_g1..4), growling at you it braces; else it breathes slowly standing.
func _boar_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return "boar_s%d" % (1 + (t / 50) % 2)
	if e.act == "windup":
		return "boar_c1"
	if e.act == "go":
		return "boar_c%d" % (2 + int(float(game.frame) / 4.0 + e.phase * 7.0) % 4)
	if e.act == "recover" and e.act_len - e.act_t < 16:
		return "boar_c6"
	if e.leaping or e.air_on:
		return "boar_walk2"
	if e.act == "" and e.pose == "graze" and absf(e.vx) < 0.3:
		return "boar_g%d" % (1 + (t / 8) % 4)
	if e.act == "" and e.pose == "wind":
		return "boar_c1"
	if absf(e.vx) > 0.1:
		return "boar_walk%d" % (1 + int(e.anim * 0.6) % 4)
	return "boar_breathe" if (t / 45) % 2 == 1 else "boar"

## The Vine Viper's frame (28 Nov, the user's sheet, 24 x 16, timings from its spec in ticks): asleep or resting, coiled
## with its head down; winding up, drawn back into a coil then reared (15 ticks each, as shares of the game's wind-up);
## through its lunge, stretched out; just after, the spit for 10 ticks (it spits as the wind-up ends) or, after a
## lunge, the recovery for 10; for 30 ticks after it catches a frog, the bulge; crawling, the S-wave four frames by
## how far it's gone; still, the two idle frames (its tongue out on the second), 20 ticks each.
func _viper_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return "viper_s"
	if e.act == "windup":
		return "viper_w1" if e.act_t > e.act_len / 2 else "viper_w2"
	if e.act == "go" and e.move == "lunge":
		return "viper_l"
	if e.act == "recover":
		var since: int = e.act_len - e.act_t
		if e.move.begins_with("spit") and since < 10:
			return "viper_sp"
		if since < (20 if e.move.begins_with("spit") else 10):
			return "viper_r"
	if e.eat_t > 330:
		return "viper_sw"                 # (a frog just caught: ecology.gd sets 360 as it's caught)
	if e.leaping or e.air_on:
		# (30 Nov; user: "a snake jumping without using a jumping animation": a hop up a step or over a gap was drawn as
		# a crawling frame in mid-air; it springs stretched out now, its lunge frame)
		return "viper_l"
	if absf(e.vx) > 0.1:
		return "viper_c%d" % (1 + int(e.anim * 0.6) % 4)
	return "viper_i2" if (t / 20) % 2 == 1 else "viper"

## The Mire Leech's frame (30 Nov, the user's sheet, 14 x 10; timings from its spec in ticks): asleep or resting,
## curled up; winding up, rearing back then its sucker opening (half the wind-up each); lunging, stretched full length
## until it bites, then latched, and still latched for the first 6 ticks of its recovery after a bite (or with a frog
## just caught), then pulling back; in water, the body wave (8 ticks a frame); in the air, stretched out; crawling,
## the inchworm by how far it's gone; still, its slow pulse (39 ticks a frame).
func _leech_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return "leech_s"
	if e.act == "windup":
		return "leech_wu1" if e.act_t > e.act_len / 2 else "leech_wu2"
	if e.act == "go" and e.move.begins_with("lunge"):
		return "leech_l2" if e.hit_done else "leech_l1"
	if e.act == "recover" and e.act_len - e.act_t < 10:
		return "leech_l2" if e.act_len - e.act_t < 6 and game.frame - e.bite_f < 40 else "leech_r"
	if e.eat_t > 330:
		return "leech_l2"                  # (a frog just caught: ecology.gd sets 360 as it's caught)
	if e.in_liquid:
		return "leech_sw%d" % (1 + (t / 8) % 4)
	if e.leaping or e.air_on:
		return "leech_l1"
	if absf(e.vx) > 0.1:
		return "leech_c%d" % (1 + int(e.anim * 0.5) % 4)
	return "leech_i2" if (t / 39) % 2 == 1 else "leech"

## A burrower's frame out of the ground (30 Nov, the user's Sand Viper; any burrower drawn the same way: `<n>` idle 1,
## `<n>_i2`, `_c1..4` sidewinding, `_bu1..2` half buried (see `_burrow_peek`), `_b1..2` the breach, `_r` recovering,
## `_s` asleep; timings from its spec in ticks): breaching, rising out of the sand until it spits, then the spit and
## the fall; basking on the sand (ecology.gd `surface`), coiled (39 ticks a frame), dozing for its last 4 s; dug out
## of its ground, sidewinding as it writhes (9 ticks a frame), else lying stunned; moving, sidewinding; else coiled.
func _burrower_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.act == "go" and e.move.begins_with("breach"):
		return n + ("_b1" if e.act_t > 112 and e.gvel.dot(e.pos.normalized()) > 0.0 else "_b2")
	if e.stranded_t > 0 and not e.under:
		if e.basking:
			if e.stranded_t < 240:
				return n + "_s"
			return n + ("_i2" if (t / 39) % 2 == 1 else "")
		if absf(e.vx) > 0.05:
			return n + "_c%d" % (1 + (t / 9) % 4)
		return n + "_r"
	if e.asleep:
		return n + "_s"
	if e.act == "recover":
		return n + "_r"
	if absf(e.vx) > 0.1:
		return n + "_c%d" % (1 + (t / 9) % 4)
	return n + ("_i2" if (t / 39) % 2 == 1 else "")

## A hand-drawn burrower under the ground, peeking out where it's about to breach or just went back in: the last part
## of its wind-up, rising (the lower half-buried frame, then the higher), and its first 16 ticks back under, sinking
## (14 ticks a frame, about its spec's 240 ms); "" for nothing over the mound.
func _burrow_peek(e, n: String) -> String:
	if not e.move.begins_with("breach"):
		return ""
	if e.act == "windup":
		var left: float = float(e.act_t) / maxf(float(e.act_len), 1.0)
		if left < 0.2:
			return n + "_bu1"
		if left < 0.45:
			return n + "_bu2"
	elif e.act == "recover":
		var since: int = e.act_len - e.act_t
		if since < 8:
			return n + "_bu1"
		if since < 16:
			return n + "_bu2"
	return ""

## the ground's surface right over a burrower, or INF when it's deep under (nothing shows)
func _mound_top(e) -> Vector2:
	var up: Vector2 = e.pos.normalized()
	var p: Vector2 = e.pos
	for k in 48:
		if Defs.KIND[game.type_at(p + up)] == Defs.K_EMPTY:
			return p
		p += up
	return Vector2.INF

## The Bog Mother's frame (30 Nov, the user's sheet, 64 x 48; timings from its spec in ticks): asleep, settled flat;
## winding up her slam, reared up on her hind feet; her spit, drawing in; her call for slimes, the sac swelling; through
## the slam's leap, reared rising and hopping down; just after it lands, spread wide on the impact (14 ticks); just
## after a spit, mouth open (9); after a call, the sac full (28); else the first part of a recovery, settling (16);
## crouched before a hop, rising and falling in it; else her throat pulsing (27 ticks a frame).
func _bogmother_frame(e) -> String:
	var n := "bogmother"
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return n + "_s"
	var mk: String = String(e.move).rstrip("0123456789")
	if e.act == "windup":
		match mk:
			"slam":
				return n + "_sl1"
			"spit":
				return n + "_sp1"
			"summon":
				return n + "_su1"
		return n + "_h1"
	if e.act == "go" and mk == "slam":
		return n + ("_sl1" if e.vy < 0.0 else "_h3")
	if e.act == "recover":
		var since: int = e.act_len - e.act_t
		if mk == "slam" and since < 14:
			return n + "_sl2"
		if mk == "spit" and since < 9:
			return n + "_sp2"
		if mk == "summon" and since < 28:
			return n + "_su2"
		if since < 16:
			return n + "_r"
	if e.crouch_t > 0:
		return n + "_h1"
	if e.off_t > 1:
		return n + ("_h2" if e.vy < 0.0 else "_h3")
	return n + ("_i2" if (t / 27) % 2 == 1 else "")

## A four-legged guardian's frame (30 Nov, the user's Rimefang; any drawn the same way: `<n>` idle 1, `<n>_i2`, `_w1..4`,
## `_wu`, `_c1..4` the charge, and where it has them `_hw1..2` a howl (its rain), `_sp` a spit, `_sl1..2` a slam
## (leaping, landing), `_ro` / `_ro1..2` a roar, then `_r`, `_s`; timings from its spec in ticks): asleep, curled up;
## winding up, head low (the howl's first frame for a rain, the slam's leap for a slam, the roar's first for a roar);
## charging, the gallop (6 ticks a frame); through a rain, howling; in a slam's leap, leaping; then just after each,
## its own: the spit (10 ticks), the landing (14), the roar (24); else settling (16); walking; else idle (23).
func _guardian_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return n + "_s"
	var mk: String = String(e.move).rstrip("0123456789")
	var ro: String = n + ("_ro1" if tex.has(n + "_ro1") else "_ro")
	if e.act == "windup":
		if mk == "cloud" and tex.has(n + "_cl1"):
			return n + "_cl1"
		if mk == "erupt" and tex.has(n + "_gb1"):
			return n + "_gb1"
		if mk == "spit" and tex.has(n + "_sp1"):
			return n + "_sp1"
		if mk == "rain" and tex.has(n + "_hw1"):
			return n + "_hw1"
		if mk == "slam" and tex.has(n + "_sl1"):
			return n + "_sl1"
		if mk == "roar" and tex.has(ro):
			return ro
		# (30 Nov, the user's Guardian_Sheets: a call for help, a gust, and a two-frame wind-up)
		if mk == "summon" and tex.has(n + "_su1"):
			return n + "_su1"
		if mk == "gust" and tex.has(n + "_gu1"):
			return n + "_gu1"
		if tex.has(n + "_wu2"):
			return n + ("_wu" if e.act_t > e.act_len / 2 else "_wu2")
		return n + ("_wu" if tex.has(n + "_wu") else "")
	if e.act == "go":
		if mk == "charge" and tex.has(n + "_c1"):
			return n + "_c%d" % (1 + (t / 6) % 4)
		if mk == "erupt" and tex.has(n + "_gb2"):
			return n + "_gb2"
		if mk == "rain" and tex.has(n + "_hw2"):
			return n + "_hw2"
		if mk == "slam" and tex.has(n + "_sl1"):
			return n + "_sl1"
		if mk == "lunge" and tex.has(n + "_st1"):
			# (Ssirra's strike: the launch, then its full reach: 90 and 140 ms in its spec)
			return n + ("_st1" if e.act_len - e.act_t < 5 else "_st2")
		if mk == "dive" and tex.has(n + "_dv1"):
			# (the wyrms' and the Queen's dive: the plunge, then its reach)
			return n + ("_dv1" if e.act_len - e.act_t < 8 else "_dv2")
	if e.act == "recover":
		var since: int = e.act_len - e.act_t
		if mk == "spit" and since < 10 and tex.has(n + "_sp2"):
			return n + "_sp2"
		if mk == "spit" and since < 10 and tex.has(n + "_sp"):
			return n + "_sp"
		if mk == "cloud" and since < 12 and tex.has(n + "_cl2"):
			return n + "_cl2"
		if mk == "erupt" and since < 20 and tex.has(n + "_gb2"):
			return n + "_gb2"
		if mk == "lunge" and since < 10 and tex.has(n + "_st2"):
			return n + "_st2"
		if mk == "slam" and since < 14 and tex.has(n + "_sl2"):
			return n + "_sl2"
		if mk == "roar" and since < 24 and tex.has(ro):
			return n + ("_ro2" if tex.has(n + "_ro2") else "_ro")
		if mk == "summon" and since < 28 and tex.has(n + "_su2"):
			return n + "_su2"
		if mk == "gust" and since < 24 and tex.has(n + "_gu2"):
			return n + "_gu2"
		if mk == "dive" and since < 10 and tex.has(n + "_dv2"):
			return n + "_dv2"
		if since < 16 and tex.has(n + "_r"):
			return n + "_r"
	# (a hopper, Brinemaw: crouched before a hop, rising and falling in it, as the Bog Mother)
	if tex.has(n + "_h1"):
		if e.crouch_t > 0:
			return n + "_h1"
		if e.off_t > 1:
			return n + ("_h2" if e.vy < 0.0 else "_h3")
	if (e.leaping or e.air_on) and tex.has(n + "_c3"):
		return n + "_c3"
	if absf(e.vx) > 0.1 and tex.has(n + "_w1"):
		return n + "_w%d" % (1 + int(e.anim * 0.5) % 4)
	return n + ("_i2" if (t / 23) % 2 == 1 else "")

## A crypt warden's frame (30 Nov, the user's Fallen Keepers; their spec's poses in ticks): kneeling until it wakes
## (you come into its hall), then rising (two frames, 12 ticks each); its wind-ups and moves by build (the Knight's
## shield-first charge and overhead slam, the Sentinel's thrust, leap and landing slam and its spear throw, the Seer's
## cast, call-down and veil; any of them raising the dead, the Knight's howl enraged); just after a move, its own
## frame a moment, else the recovery; walking (4 steps by distance); else breathing (two frames, 23 ticks).
func _keeper_frame(e) -> String:
	var n: String = e.type + "_"
	var b: String = e.d["def"]["body"]["keeper"]
	var t: int = game.frame + int(e.phase * 977.0)
	if not e.awake:
		_keeper_rise.erase(e.get_instance_id())
		return n + "kneeling1"
	var iid: int = e.get_instance_id()
	if not _keeper_rise.has(iid):
		_keeper_rise[iid] = game.frame
	var rise: int = game.frame - int(_keeper_rise[iid])
	if rise < 24 and e.act == "":
		return n + ("rising1" if rise < 12 else "rising2")
	var mk: String = String(e.move).rstrip("0123456789")
	var since: int = e.act_len - e.act_t
	var wu := {"knight": {"charge": "charge_wind_up1", "slam": "slam_wind_up1", "summon": "summon1", "roar": "roar1"},
		"sentinel": {"lunge": "thrust_wind_up1", "slam": "leap_wind_up1", "spit": "spear_throw_wind_up1", "summon": "summon1"},
		"seer": {"spit": "cast_wind_up1", "rain": "call_down1", "cloud": "veil1", "summon": "summon1"}}
	if e.act == "windup":
		return n + String(wu[b].get(mk, "recover1"))
	if e.act == "go":
		match b + ":" + mk:
			"knight:charge":
				return n + "charge%d" % (1 + (t / 6) % 4)
			"knight:slam":
				return n + "slam1"
			"sentinel:lunge":
				return n + ("thrust1" if since < 5 else "thrust2")
			"sentinel:slam":
				return n + "leap1"
			"seer:rain":
				return n + "call_down2"
	if e.act == "recover":
		match b + ":" + mk:
			"knight:slam":
				if since < 14:
					return n + "slam2"
			"knight:roar":
				if since < 24:
					return n + "roar1"
			"sentinel:slam":
				if since < 14:
					return n + "landing_slam1"
			"sentinel:spit":
				if since < 10:
					return n + "throw1"
			"sentinel:lunge":
				if since < 10:
					return n + "thrust2"
			"seer:spit":
				if since < 10:
					return n + "cast_release1"
			"seer:cloud":
				if since < 12:
					return n + "veil2"
		if mk == "summon" and since < 14:
			return n + "summon2"
		if since < 16:
			return n + "recover1"
	if e.leaping or e.air_on:
		return n + ("leap1" if b == "sentinel" else ("charge3" if b == "knight" else "walk2"))
	if absf(e.vx) > 0.1:
		return n + "walk%d" % (1 + int(e.anim * 0.5) % 4)
	return n + ("idle2" if (t / 23) % 2 == 1 else "idle1")

## A keeper has fallen (main `_warden_falls`): its death plays where it stood (staggering, to its knees, collapsing,
## and its light leaving it: the user's four frames, then a spark of the accent rising: the verse it gives back),
## then it fades.
func keeper_falls(e) -> void:
	if not e.d["def"]["body"].has("keeper"):
		return
	_dying.append({"type": e.type, "pos": e.pos, "h": e.h, "w": e.w, "facing": e.facing, "f": game.frame,
		"acc": Color(String(e.d["def"]["body"]["accent"]))})

func _draw_dying() -> void:
	var keep := []
	for dd in _dying:
		var age: int = game.frame - int(dd["f"])
		if age > 330:
			continue
		keep.append(dd)
		var k := "death4"
		if age < 10:
			k = "death1"
		elif age < 21:
			k = "death2"
		elif age < 32:
			k = "death3"
		var key: String = String(dd["type"]) + "_" + k
		if not tex.has(key):
			continue
		var a := 1.0 if age < 270 else 1.0 - float(age - 270) / 60.0
		_sprite(key, dd["pos"], int(dd["facing"]) < 0, false, float(dd["h"]), true, a, 1.0, Color(1, 1, 1), false, float(dd["w"]))
		# the spark of its light, rising out of it and away (the verse returned)
		if age >= 32 and age < 150:
			var up: Vector2 = (dd["pos"] as Vector2).normalized()
			var rise := float(age - 32)
			var sp: Vector2 = dd["pos"] + up * (6.0 + rise * 0.45) + game.basis_r(atan2(dd["pos"].y, dd["pos"].x)) * sin(rise * 0.12) * 3.0
			var sa := 1.0 if age < 120 else 1.0 - float(age - 120) / 30.0
			var acc: Color = dd["acc"]
			var ss: Vector2 = _snap(game.world_to_screen(sp))
			var z: float = game.zoom
			draw_circle(ss, 5.0 / z, Color(acc, 0.22 * sa))
			draw_rect(Rect2(ss - Vector2(1.5, 0.5) / z, Vector2(3, 1) / z), Color(acc.lightened(0.4), sa))
			draw_rect(Rect2(ss - Vector2(0.5, 1.5) / z, Vector2(1, 3) / z), Color(acc.lightened(0.4), sa))
			draw_rect(Rect2(ss - Vector2(0.5, 0.5) / z, Vector2(1, 1) / z), Color(1, 1, 1, sa))
	_dying = keep

## The Dune Wyrm's frame (30 Nov, the user's whole-body sheets; timings from its spec, the reared head held longer so
## you can hit it): dug out of its sand, thrashing on the open ground (`dunewyrm_x1`/`2`, 10 ticks a frame); resting,
## its head half buried (`_s`); through its rise (boss_ai `_rise`, RISE ticks): emerging, reared, spraying (its sand
## leaves it at RISE_SPRAY), sinking; just back under, the last sliver of its crown (14 ticks); else "" (hidden under
## the sand: only its mound shows). Drawn by `_draw_wyrm`.
func _wyrm_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.stranded_t > 0 and not e.under:
		return "dunewyrm_x%d" % (1 + (t / 10) % 2)
	if e.asleep or not e.awake:
		return "dunewyrm_s"
	var since: int = e.act_len - e.act_t
	if e.act == "go" and e.move.begins_with("breach"):
		if since < 8:
			return "dunewyrm_e1"
		if since < 18:
			return "dunewyrm_e2"
		if since < 30:
			return "dunewyrm"
		if since < BossAI.RISE_SPRAY:
			return "dunewyrm_rr2"
		if since < BossAI.RISE_SPRAY + 10:
			return "dunewyrm_sp1"
		if since < BossAI.RISE_SPRAY + 26:
			return "dunewyrm_sp2"
		if since < BossAI.RISE_SPRAY + 36:
			return "dunewyrm_sk1"
		return "dunewyrm_sk2"
	if e.act == "recover" and e.move.begins_with("breach") and since < 14:
		return "dunewyrm_r"
	return ""

## The Dune Wyrm drawn (30 Nov): risen or stranded, its feet on the ground under it as a walker's; under the sand its
## mound, and over it what shows of it (resting, or just gone back in), the picture's bottom row on the surface.
func _draw_wyrm(e, tint: Color) -> void:
	var k := _wyrm_frame(e)
	if not e.under:
		if k != "" and tex.has(k):
			_sprite(k, e.pos, e.facing < 0, e.flash > 0, e.h, true, 1.0, 1.0, tint, false, e.w, false, e)
		return
	_draw_mound(e)
	if k == "" or not tex.has(k):
		return
	var top: Vector2 = e.spot if k == "dunewyrm_r" and e.spot != Vector2.ZERO else _mound_top(e)
	if top.is_finite():
		_sprite(k, top + top.normalized() * (float(e.h) * 0.5 + 0.5), e.facing < 0, e.flash > 0, e.h, true, 1.0, 1.0, tint, false, e.w)

## Skarn's frame (30 Nov, the user's sheet, 72 x 48; timings from its spec): its gust, the great wingbeat drawn back
## through the wind-up and the blast just after (14 ticks); dropping its rocks (the rain), talons open; else as any
## hand-drawn bird (`_bird_frame`: flying, gliding as it soars and circles, winding up and diving, perched), asleep in
## its one frame.
func _skarn_frame(e) -> String:
	var mk: String = String(e.move).rstrip("0123456789")
	if e.asleep:
		return "skarn_s1"
	if mk == "gust":
		if e.act == "windup":
			return "skarn_gu1"
		if e.act == "recover" and e.act_len - e.act_t < 14:
			return "skarn_gu2"
	if mk == "rain" and e.act == "go":
		return "skarn_rd"
	var k: String = _bird_frame(e, "skarn")
	return "skarn_s1" if k.begins_with("skarn_s") else k

## Brambelthorn's frame (30 Nov, the user's sheets, 88 x 92, normal and below half health enraged (`brambelr`), the same
## row, frame and moment; timings from its spec in ticks): asleep, rooted still; winding up each move in its own first
## pose (head down for the charge, the plunge for the root burst, crouched for the slam, the rose charging for the
## cannon, raised for the petal storm, the head drawn back for the thorns, the roar's first); charging, the stampede
## (6 ticks a frame); the slam's leap, airborne; then just after each, its own: the smash (14 ticks), held planted (22),
## the shot then the recoil (6, then to 20), spun then flung (8, 18), the spit (9), the roar (20); else settling (17);
## walking by how far he's gone; else his heart pulsing (23 ticks a frame).
func _brambel_frame(e) -> String:
	var n := "brambelr" if e.raged else "brambel"
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return n + "_s"
	var mv: String = String(e.move)
	var mk: String = mv.rstrip("0123456789")
	var thorns: bool = mv == "spit2"
	if e.act == "windup":
		match mk:
			"charge":
				return n + "_wu"
			"erupt":
				return n + "_rb1"
			"slam":
				return n + "_sl1"
			"spit":
				return n + ("_ts1" if thorns else "_rc1")
			"cloud":
				return n + "_ps1"
			"roar":
				return n + "_ro1"
		return n + "_wu"
	if e.act == "go":
		if mk == "charge":
			return n + "_c%d" % (1 + (t / 6) % 4)
		if mk == "slam":
			return n + "_sl2"
		if mk == "erupt":
			return n + "_rb2"
	if e.act == "recover":
		var since: int = e.act_len - e.act_t
		match mk:
			"slam":
				if since < 14:
					return n + "_sl3"
			"erupt":
				if since < 22:
					return n + "_rb2"
			"spit":
				if thorns and since < 9:
					return n + "_ts2"
				if not thorns and since < 6:
					return n + "_rc2"
				if not thorns and since < 20:
					return n + "_rc3"
			"cloud":
				if since < 8:
					return n + "_ps2"
				if since < 18:
					return n + "_ps3"
			"roar":
				if since < 20:
					return n + "_ro2"
		if since < 17:
			return n + "_r"
	if absf(e.vx) > 0.1:
		return n + "_w%d" % (1 + int(e.anim * 0.5) % 4)
	return n + ("_i2" if (t / 23) % 2 == 1 else "")

## A crawling spitter's frame (30 Nov, the user's Glow Worm, drawn hanging from the roof, and Cinder Slug; any drawn
## the same way: `<n>` idle 1, `<n>_i2`, `_c1..4` crawling, `_wu1..2` the wind-up, `_sp` the spit, `_r` recovering,
## `_s` asleep; timings from their specs in ticks): asleep or resting, curled up; winding up a spit, half the wind-up
## each frame; for 10 ticks after it spits, the spit, then recovering; crawling (or climbing to the roof), the crawl
## (11 ticks a frame); else its idle (30 ticks a frame).
func _spitter_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on and e.climb <= 0):
		return n + "_s"
	if e.act == "windup":
		return n + ("_wu1" if e.act_t > e.act_len / 2 else "_wu2")
	if e.act == "recover":
		var since: int = e.act_len - e.act_t
		if since < 10:
			return n + "_sp"
		if since < 20:
			return n + "_r"
	if e.climb > 0 or absf(e.vx) > 0.1:
		return n + "_c%d" % (1 + (t / 11) % 4)
	return n + ("_i2" if (t / 30) % 2 == 1 else "")

## the Glow Worm's frame (`_spitter_frame`)
func _glowworm_frame(e) -> String:
	return _spitter_frame(e, "glowworm")

## A grazer's frame (29 Nov, the user's Meadow Hare and Glade Deer sheets; the Snow Hare the hare in its colours; any
## grazer drawn the same way: `<n>` idle 1, `<n>_i2`, `_h1..4` the bound or run, `_w1..4` a walk if it has one, `_g1..2`
## grazing, `_a` alert, `_r1..2` resting): resting or asleep, lying down breathing slowly (50 ticks a frame); just
## startled and not yet up to speed, or sniffing round, the alert frame; moving, its walk (if it has one) when it
## ambles and the run when it flees or hurries, by how far it's gone; grazing or drinking, nibbling (12); else standing,
## a twitch of the nose or ear (30).
func _grazer_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return n + "_r%d" % (1 + (t / 50) % 2)
	if e.fear_t > 0 and absf(e.vx) < 0.5 and e.on_ground:
		return n + "_a"
	if e.leaping or e.air_on:
		return n + "_h3"
	if absf(e.vx) > 0.15:
		if tex.has(n + "_w1") and e.fear_t <= 0 and absf(e.vx) < float(e.d["def"]["speed"]) * 1.15:
			return n + "_w%d" % (1 + int(e.anim * 0.5) % 4)
		return n + "_h%d" % (1 + int(e.anim * 0.7) % 4)
	if e.pose == "graze":
		return n + "_g%d" % (1 + (t / 12) % 2)
	if e.doing == "bask" and tex.has(n + "_g1"):
		return n + "_g%d" % (1 + (t / 42) % 2)         # (the Dune Skink sunning itself: its spec's 700 ms)
	if e.doing == "sniff":
		return n + "_a"
	return n + ("_i2" if (t / 30) % 2 == 1 else "")

## A charging walker's frame (29 Nov, the user's Cave Crawler; any walker drawn the same way: `<n>` idle 1, `<n>_i2`,
## `_w1..4` walking, `_wu` the wind-up, `_c1..4` the charge, `_r` recovering, `_s` asleep, and `_l` a leap if it has one
## (the Moss Lurker's, for its slam); timings from the crawler's spec in ticks): asleep or resting, its sleep; through
## the wind-up (and growling at you), coiled; charging, four frames 4 ticks each; leaping (its slam, or any time it's
## off the ground), the leap; for 15 ticks after an attack, the recovery; walking, four by how far it's gone; still,
## the two idle frames, 30 ticks each.
func _charger_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		# (a second resting frame where there is one, the Rock Ram's: 50 ticks each, from its spec)
		return n + ("_s2" if tex.has(n + "_s2") and (t / 50) % 2 == 1 else "_s")
	if e.act == "windup" or (e.act == "" and e.pose == "wind"):
		# (a two-frame wind-up, the Rock Ram's: the second from halfway through)
		if e.act == "windup" and tex.has(n + "_wu2") and float(e.act_t) <= float(e.act_len) * 0.5:
			return n + "_wu2"
		return n + "_wu"
	var mk: String = String(e.move).rstrip("0123456789")       # (the kind of move: boss_ai `kind_of`)
	if e.act == "go" and mk == "charge":
		return n + "_c%d" % (1 + (t / 4) % 4)
	if mk == "slam" and tex.has(n + "_sl1"):
		# (the Rock Ram's slam, 29 Nov: rearing as it leaps, the crash as it comes down and just after it lands)
		if e.act == "go":
			return n + ("_sl1" if e.vy < 0.0 else "_sl2")
		if e.act == "recover" and e.act_len - e.act_t < 10:
			return n + "_sl2"
		if e.act == "recover" and e.act_len - e.act_t < 25:
			return n + "_r"
	if e.act == "go" or e.leaping or e.air_on:
		return n + ("_l" if tex.has(n + "_l") else "_w2")
	if e.act == "recover" and mk == "spit" and e.act_len - e.act_t < 12 and tex.has(n + "_sp"):
		return n + "_sp"                 # (jaws open as it spits: the Magma Hound's, 30 Nov)
	if e.act == "recover" and e.act_len - e.act_t < 15:
		return n + "_r"
	if absf(e.vx) > 0.1:
		return n + "_w%d" % (1 + int(e.anim * 0.5) % 4)
	if e.pose == "graze" and tex.has(n + "_g1"):
		return n + "_g%d" % (1 + (t / 12) % 2)         # (the Rock Ram grazing: 12 ticks a frame, its spec)
	return n + ("_i2" if (t / 30) % 2 == 1 else "")

## A frog's or toad's frame (29 Nov, the user's Reed Frog, Ember Frog, Bog Toad and Stone Toad; any hopper drawn the same
## way: `<n>` idle 1, `<n>_i2`, `_k1..2` croaking, `_c` crouched, `_h1..2` the hop rising and falling, `_m` mouth open,
## `_s` asleep): asleep, flat with its eyes shut; its tongue out (at a fly, or lashing at you), winding up a tongue or a
## spit, or just after a spit, mouth open; winding up a slam, crouched; in the air or swimming, the hop, rising or
## falling; crouching to hop or squashed as it lands, crouched; croaking, its throat in and out with the croak
## (ecology.gd, 14 ticks a puff); else sitting, its throat pulsing (30 ticks a frame).
func _hopper_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return n + "_s"
	var mk: String = String(e.move).rstrip("0123456789")       # (the kind of move: boss_ai `kind_of`)
	if e.tongue > 0.5:
		return n + "_m"
	if e.act == "windup":
		return n + ("_m" if mk == "tongue" or mk == "spit" else "_c")
	if e.act == "recover" and mk == "spit" and e.act_len - e.act_t < 10:
		return n + "_m"
	if e.leaping or e.air_on or e.in_liquid:
		return n + ("_h1" if e.vy < 0.0 else "_h2")
	if e.crouch_t > 0 or e.land_t > 0:
		return n + "_c"
	if e.doing == "croak":
		return n + ("_k2" if (e.doing_t / 14) % 2 == 0 else "_k1")
	return n + ("_i2" if (t / 30) % 2 == 1 else "")

## A puffer's frame (30 Nov, the user's Spore Puff; any walker drawn the same way: `<n>` idle 1, `<n>_i2`, `_w1..4`
## walking, `_wu1..2` the wind-up (swelling), `_b1..2` the burst, `_r` deflated, `_s1..2` asleep; timings from its
## spec in ticks): asleep or resting, breathing (51 ticks a frame); winding up its cloud, swelling (the second frame
## from halfway); just after it lets the cloud go, the burst (8 ticks, then 11), then deflated for the rest of its
## recovery; walking, four by how far it's gone; still, the two idle frames, 33 ticks each.
func _puffer_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on):
		return n + "_s%d" % (1 + (t / 51) % 2)
	if e.act == "windup" or (e.act == "" and e.pose == "wind"):
		return n + ("_wu2" if e.act == "windup" and float(e.act_t) <= float(e.act_len) * 0.5 else "_wu1")
	if e.act == "recover":
		var since: int = e.act_len - e.act_t
		if since < 8:
			return n + "_b1"
		if since < 19:
			return n + "_b2"
		return n + "_r"
	if absf(e.vx) > 0.1:
		return n + "_w%d" % (1 + int(e.anim * 0.5) % 4)
	return n + ("_i2" if (t / 33) % 2 == 1 else "")

## The Rootcrawler's frame (29 Nov, the user's sheet, 22 x 8, legs down; drawn flipped while it clings to a roof:
## `_draw_foes`; timings from its spec in ticks): asleep or resting, flat with its glow dimmed; winding up (over you,
## about to let go), curled with its fangs open; falling, curled in a C; for 6 ticks from a bite, the bite; for the
## 15 after, uncurling; climbing back up or crawling, the four-frame crawl (climbing by time, crawling by distance);
## still, the two idle frames, 30 ticks each.
func _rootcrawler_frame(e) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	if e.asleep or (e.act == "" and e.pose == "sleep" and not e.air_on and e.climb <= 0):
		return "rootcrawler_s"
	if e.act == "windup":
		return "rootcrawler_wu"
	if game.frame - e.bite_f < 6:
		return "rootcrawler_b"
	if e.act == "go" and e.move.begins_with("drop"):
		return "rootcrawler_d"
	if e.act == "recover" and e.act_len - e.act_t < 21:
		return "rootcrawler_r"
	if e.climb > 0:
		return "rootcrawler_c%d" % (1 + (t / 6) % 4)
	if (e.leaping or e.air_on) and not e.cling:
		return "rootcrawler_d"
	if absf(e.vx) > 0.1:
		return "rootcrawler_c%d" % (1 + int(e.anim * 0.5) % 4)
	return "rootcrawler" + ("_i2" if (t / 30) % 2 == 1 else "")

## A hand-drawn bird's frame (28 Nov, the user's Greenwing; any bird drawn the same way: `<n>` flying 1, `<n>_f2..4`,
## `_w1..2` wind-up, `_d1..2` dive, `_p1..2` perched, `_s1..2` asleep): asleep, breathing slowly; diving at you, the
## two dive frames; winding up, wings raised then tipping over (half the wind-up each); perched in a tree or standing
## on the ground, its two perched frames; else flying, four wingbeats.
func _bird_frame(e, n: String) -> String:
	var t: int = game.frame + int(e.phase * 977.0)
	# (the timings are each one's own spec's, `BIRD_TICKS`: the Greenwing's art/references/foes/greenwing, the
	# Glowcap Moth's art/references/foes/moth; the wind-up's two frames as shares of the game's wind-up)
	var bt: Dictionary = BIRD_TICKS.get(n, BIRD_TICKS["greenwing"])
	if e.asleep:
		return n + "_s%d" % (1 + (t / int(bt["s"])) % 2)
	if _roosting(e):
		# (hanging from the roof, 30 Nov, the Shard Bat: awake, then dozing for the last 400 ticks of its roost)
		if e.doing_t < 400:
			return n + "_s%d" % (1 + (t / int(bt["s"])) % 2)
		return n + "_p%d" % (1 + (t / int(bt["p"])) % 2)
	if e.move.begins_with("dive") and e.act == "go":
		return n + "_d%d" % (1 + (t / int(bt["d"])) % 2)
	if e.act == "windup":
		return n + ("_w1" if float(e.act_t) > float(e.act_len) * float(bt["w"]) else "_w2")
	if e.pose == "perch" or (e.on_ground and absf(e.vx) < 0.2):
		return n + "_p%d" % (1 + (t / int(bt["p"])) % 2)
	if bt.has("glide") and (e.doing == "circle" or e.doing == "soar"):
		var cyc: int = t % int(bt["glide"])
		var beat := int(float(cyc) / float(bt["f"]))
		if beat < 4:
			return n if beat == 0 else n + "_f%d" % (beat + 1)
		return n + "_g%d" % (1 + (t / int(bt["g"])) % 2) if bt.has("g") else n
	var fl := int(float(game.frame) / float(bt["f"]) + e.phase) % 4
	return n if fl == 0 else n + "_f%d" % (fl + 1)

## hanging at its roost on the roof, still (ecology.gd "roost")
func _roosting(e) -> bool:
	return e.doing == "roost" and e.act == "" and e.goal_p != Vector2.ZERO and e.pos.distance_to(e.goal_p) < 1.0

## a guardian's frame for what it's doing (boss_art.gd names them)
func _boss_frame(e) -> String:
	var id: String = e.type
	if e.type == "c_boar":
		return _boar_frame(e)
	if e.type == "c_viper":
		return _viper_frame(e)
	if e.type == "c_leech":
		return _leech_frame(e)
	if HAND_SPITTERS.has(e.type):
		return _spitter_frame(e, HAND_SPITTERS[e.type])
	if e.type == "boss_marsh":
		return _bogmother_frame(e)
	if e.type == "boss_forest":
		return _brambel_frame(e)
	if HAND_GUARDIANS.has(e.type):
		return _guardian_frame(e, HAND_GUARDIANS[e.type])
	if e.type == "boss_mountain":
		return _skarn_frame(e)
	if e.type == "boss_desert":
		return _wyrm_frame(e)
	if e.d["def"]["body"].has("keeper"):
		return _keeper_frame(e)
	if e.type == "c_rootcrawler":
		return _rootcrawler_frame(e)
	if HAND_GRAZERS.has(e.type):
		return _grazer_frame(e, HAND_GRAZERS[e.type])
	if HAND_CHARGERS.has(e.type):
		return _charger_frame(e, HAND_CHARGERS[e.type])
	if HAND_HOPPERS.has(e.type):
		return _hopper_frame(e, HAND_HOPPERS[e.type])
	if HAND_PUFFERS.has(e.type):
		return _puffer_frame(e, HAND_PUFFERS[e.type])
	if HAND_BIRDS.has(e.type):
		return _bird_frame(e, HAND_BIRDS[e.type])
	if HAND_BURROWERS.has(e.type):
		return _burrower_frame(e, HAND_BURROWERS[e.type])
	var plan: String = e.d["def"]["body"]["plan"]
	if e.asleep and plan != "serpent":
		# (asleep, it shows its sleep, never a move it was in the middle of: user, 22 Nov, birds frozen in
		# their attack until woken)
		if tex.has(id + "_sleep"):
			return id + "_sleep"
		if e.pose != "" and tex.has(id + "_" + e.pose):
			return id + "_" + e.pose
		return id if plan != "bird" else "%s_fly0" % id
	if plan == "bird":
		if e.move.begins_with("dive") and e.act == "go":
			return id + "_dive"
		if e.act == "windup":
			return id + "_wind"
		if e.pose != "" and tex.has(id + "_" + e.pose):
			return id + "_" + e.pose            # (perched in a tree, asleep there)
		return "%s_fly%d" % [id, int(float(game.frame) * 0.16 + e.phase) % 4]
	if plan == "serpent":
		return id + "_head"
	if not e.awake:
		return _beast_idle(e, id, plan)
	if e.act == "windup":
		return id + "_wind"
	# its daily life (ecology.gd): grazing, asleep, croaking, growling at you
	if e.act == "" and e.pose != "" and not e.air_on and tex.has(id + "_" + e.pose):
		return id + "_" + e.pose
	# jumping, or falling more than a step (one frame's on_ground flickers on a curved slope; main.gd keeps
	# `air_on` at least 3 frames once it shows)
	if e.leaping or e.air_on:
		return id + "_air"
	if plan == "toad":
		# a frog sits or hops, it never walks: it crouches before a hop and squashes as it lands
		if (e.crouch_t > 0 or e.land_t > 0) and tex.has(id + "_crouch"):
			return id + "_crouch"
		return id
	if absf(e.vx) > 0.1:
		# (a beast walks in six steps, the others in four)
		if tex.has(id + "_walk5"):
			return "%s_walk%d" % [id, int(e.anim * 0.9) % 6]
		return "%s_walk%d" % [id, int(e.anim * 0.6) % 4]
	return _beast_idle(e, id, plan)

## standing still: a beast breathes slowly and blinks now and then, each in its own time (user, 26 Nov, the art pass)
func _beast_idle(e, id: String, plan: String) -> String:
	if plan != "beast" or absf(e.vx) > 0.1 or not tex.has(id + "_breathe"):
		return id
	var t: int = game.frame + int(e.phase * 977.0)
	if t % 230 < 7:
		return id + "_blink"
	return id + "_breathe" if (t / 45) % 2 == 1 else id

## A creature's, guardian's or warden's frames, grown from parts on a worker thread the first time one is
## in the list of foes: true once they're made. (Grown all at once on the main thread as the planet's
## guardians and wardens were first drawn, the first frame took 750 ms: user, 21 Nov, "a hitch on start up".)
func _boss_art(e) -> bool:
	if _boss_made.has(e.type):
		return true
	var kb: Dictionary = e.d["def"]["body"]
	if kb.has("keeper"):
		# (30 Nov, the user's Fallen Keepers: coloured here in its crypt and accent, a pixel into the ground as every
		# own-outlined sprite)
		var kf: Dictionary = KeeperArt.frames(String(kb["keeper"]), String(kb["crypt"]), Color(String(kb["accent"])))
		for kk in kf:
			_make_tex(e.type + "_" + kk, kf[kk])
			_gaps[e.type + "_" + kk] += 1.0
		tex[e.type + "_spear"] = ImageTexture.create_from_image(KeeperArt.spear(String(kb["crypt"]), Color(String(kb["accent"]))))
		_boss_made[e.type] = true
		return true
	if HAND_DRAWN.has(e.type):
		return true                    # (the user's own frames, in Defs.SPRITES: nothing to grow)
	if not _art_jobs.has(e.type):
		var box := {}
		var typ: String = e.type
		var body: Dictionary = e.d["def"]["body"]
		var tid := WorkerThreadPool.add_task(func():
			var fr: Dictionary = BossArt.frames(typ, body)
			var gp := {}
			var bn := {}
			for fk in fr:
				gp[fk] = _image_gap(fr[fk])
				bn[fk] = _image_bounds(fr[fk])
			box["fr"] = fr
			box["gaps"] = gp
			box["bounds"] = bn)
		_art_jobs[e.type] = [tid, box]
		return false
	var job: Array = _art_jobs[e.type]
	if not WorkerThreadPool.is_task_completed(int(job[0])):
		return false
	WorkerThreadPool.wait_for_task_completion(int(job[0]))
	var bx: Dictionary = job[1]
	var frs: Dictionary = bx.get("fr", {})
	for k in frs:
		tex[k] = ImageTexture.create_from_image(frs[k])
		_gaps[k] = bx["gaps"][k]
		_bounds[k] = bx["bounds"][k]
	_art_jobs.erase(e.type)
	_boss_made[e.type] = true
	return true

## a serpent: its segments along its trail (tail first; a burrower's are hidden in the ground), then
## its head, jaws open while it strikes
func _draw_serpent(e, tint: Color) -> void:
	var white: bool = e.flash > 0
	var burrow: bool = e.d["def"]["go"] == "burrow"
	for k in range(e.trail.size() - 1, -1, -1):
		var p: Vector2 = e.trail[k]
		if burrow:
			var kd: int = Defs.KIND[game.type_at(p)]
			if e.under or kd == Defs.K_SOLID or kd == Defs.K_POWDER:
				continue
		_sprite_mid("%s_seg%d" % [e.type, k], p, false, white, tint)
	if e.under:
		return
	var open: bool = e.act == "windup" or e.act == "go"
	_sprite_mid(e.type + ("_head_open" if open else "_head"), e.pos, e.facing < 0, white, tint, e)

## A burrower under the ground: the ground over it heaves up in a moving mound (its own colour,
## lit on top, a crack of shadow under the lip), so you can always see where it is and where it goes.
## Over the spot it is about to burst from, the mound swells and shudders.
func _draw_mound(e) -> void:
	var up: Vector2 = e.pos.normalized()
	var p: Vector2 = e.pos
	var found := false
	for k in 48:
		if Defs.KIND[game.type_at(p + up)] == Defs.K_EMPTY:
			found = true
			break
		p += up
	if not found:
		return                         # (deep under: nothing shows on the surface)
	var sp: Vector2 = game.world_to_screen(p + up * 0.5)
	if sp.x < -30 or sp.y < -30 or sp.x > game.VW + 30 or sp.y > game.VH + 30:
		return
	var t := float(game.frame)
	var tell: bool = e.act == "windup" and e.move.begins_with("breach")
	var z: float = game.zoom
	var hw: float = (float(e.w) * 0.5 + 3.0) / z
	var hh: float = (2.4 + sin(t * 0.25) * 0.6 + (2.5 if tell else 0.0)) / z
	var jit := Vector2((randf() - 0.5) * 2.0, 0.0) if tell else Vector2.ZERO
	var base: Vector2 = _snap(sp) + jit
	var gt: int = game.type_at(p - up * 1.5)
	var col: Color = Defs.COLOR[gt] if Defs.KIND[gt] != Defs.K_EMPTY else Color(0.86, 0.74, 0.5)
	col = col * _lit(sp)
	col.a = 1.0
	var n := int(ceil(hw))
	for i in range(-n, n + 1):
		var f := float(i) / maxf(hw, 1.0)
		if absf(f) > 1.0:
			continue
		var h := roundf(hh * sqrt(1.0 - f * f))
		if h < 1.0:
			continue
		draw_rect(Rect2(base + Vector2(i, -h), Vector2(1, h)), col)
		draw_rect(Rect2(base + Vector2(i, -h), Vector2(1, 1)), col.lightened(0.25))
	# the crack along its foot
	draw_rect(Rect2(base + Vector2(-n, 0), Vector2(2 * n + 1, 1)), col.darkened(0.45))

## a picture centred on a world point (fliers and serpents, which have no feet to stand on)
func _sprite_mid(key: String, wpos: Vector2, flip: bool, white: bool, tint := Color(1, 1, 1), who: Object = null) -> void:
	if not tex.has(key):
		return
	var t: Texture2D = tex[key]
	var sp: Vector2 = game.world_to_screen(wpos)
	if sp.x < -80 or sp.y < -80 or sp.x > game.VW + 80 or sp.y > game.VH + 80:
		return
	var rot := 0.0 if game.close_view() else wrapf(atan2(game.cam_c.y, game.cam_c.x) - atan2(wpos.y, wpos.x), -PI, PI)
	var sc := Vector2(-1.0 if flip else 1.0, 1.0) / float(game.zoom)
	draw_set_transform(_snap(sp) if game.close_view() else sp, rot, sc)
	var mod := Color(4, 4, 4) if white else _lit(sp) * tint
	if white:
		mod.a = _lit(sp).a
	var ts := t.get_size()
	draw_texture(t, -(ts * 0.5).floor(), mod)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if who != null:
		_note_hit(who, key, wpos, -(ts * 0.5).floor(), flip)

func _lit(sp: Vector2) -> Color:
	if game.pocket.active:
		return Color(1, 0.97, 1.0)          # (the pocket's soft, even light)
	if game.space.active and not game.space.live:
		return Color(1, 1, 1)               # (out in space: full sun, and no light grid to read)
	var c: Color = game.gpu.light_at(game.screen_to_pic(sp))
	# (in the fog over the unseen underground a creature is as hidden as the ground round it)
	var f := 0.04 + 0.96 * c.a
	# (deep in the fog it's gone altogether, not a dark shape against the mist: user, 22 Nov, "I can see
	# enemies under the fog of war")
	var fa := clampf((c.a - 0.12) / 0.35, 0.0, 1.0)
	return Color(clampf(c.r, 0.12, 1.0) * f, clampf(c.g, 0.12, 1.0) * f, clampf(c.b, 0.12, 1.0) * f, fa)

## Where a body's feet are drawn on screen. Sprites hang from the feet, not the centre: a body
## standing on the ground has its feet snapped onto the same cell row as the ground under it,
## so it can't flicker a pixel up and down against the terrain while the camera eases (with
## an odd body height the centre sits right on a half pixel, and rounding it flipped back and
## forth). Returns [drawn position, unsnapped position].
## (27 Nov; user: "the lizards in the desert move up and down a few pixels as the player moves left and right again ...
## make sure this is fixed for all creatures and npc's"): the collision grid is sampled round you at your exact
## place, so as you walk the grid cells under a creature standing still slide by fractions of a cell, and the
## ground row it finds under its feet (and the row it rests on) flips a cell now and then. `_rest` remembers, per
## body, the world column it stands in and the ground it was drawn on: standing in the same column on ground that
## only seems to move by a cell, it stays where it was drawn (the higher of the two: a cell the grid skipped is still
## there); a real step (it walks to another column, falls, climbs) moves it at once.
var _rest := {}          # instance id -> [world column, radius its feet were drawn at, frame]
func _steady_feet(who: Object, feet: Vector2, r: float) -> float:
	if who == null:
		return r
	var id := who.get_instance_id()
	var col := int(floor(fposmod(atan2(feet.y, feet.x), TAU) / TAU * float(Defs.NS)))
	var was: Array = _rest.get(id, [])
	var out := r
	if not was.is_empty() and int(was[0]) == col and int(game.frame) - int(was[2]) <= 2 and absf(r - float(was[1])) <= 1.01:
		out = maxf(r, float(was[1])) if absf(r - float(was[1])) > 0.01 else r
		# (only a cell's flicker, the true ground the higher: if it is truly a cell lower now, its
		# column changes as it moves on, or the physics drops it further and it's let go below)
		if feet.length() < float(was[1]) - 1.6:
			out = r
	_rest[id] = [col, out, int(game.frame)]
	if _rest.size() > 600:
		for k in _rest.keys():
			if int(game.frame) - int(_rest[k][2]) > 120:
				_rest.erase(k)
	return out

func _feet(wpos: Vector2, body_h: float, grounded: bool, body_w := 0.0, who: Object = null) -> Array:
	var up := wpos.normalized()
	if game.pocket.active:
		up = Vector2(0, -1)                  # (the pocket's isle: its up is the screen's)
		grounded = false
	elif game.space.active:
		# (out in space "up" is away from space.centre: the nearest planet, or under a station's floor; and
		# there's no planet's ground to stand the feet on)
		up = (wpos - game.space.centre).normalized()
		grounded = false
	var feet := wpos - up * (body_h * 0.5)
	var raw: Vector2 = game.world_to_screen(feet)
	if grounded:
		# on the top of the very cell it stands on, as the terrain draws it (the body rests on the collision
		# grid, which is laid out round you: its rows sit a fraction of a cell off the world's far out);
		# else to the nearest cell row (rows are whole numbers of radius: R_TOP is a whole number)
		var gt: float = game.ground_top(feet, body_w) if body_w > 0.0 else -1.0
		if gt > 0.0 and absf(gt - feet.length()) < 1.2:
			feet = up * _steady_feet(who, feet, gt)
		else:
			feet = up * _steady_feet(who, feet, roundf(feet.length()))
	elif who != null:
		_rest.erase(who.get_instance_id())
	var sp: Vector2 = game.world_to_screen(feet)
	if game.close_view() or absf(wrapf(atan2(game.cam_c.y, game.cam_c.x) - atan2(wpos.y, wpos.x), -PI, PI)) < 0.02:
		sp = _snap(sp)
	return [sp, raw]

## A point snapped to whole SCREEN pixels (the overlay draws in game pixels, `scale_px` screen pixels each).
## Sprites go here, not to whole game pixels: the ground under them is drawn a screen pixel at a time and
## turns a little as you walk (the view turns to the column you're on), so snapping a standing foe to the
## coarser game-pixel grid made it hop a whole cell up and down against the ground (user, 21 Nov).
func _snap(p: Vector2) -> Vector2:
	var k := float(game.scale_px)
	return (p * k).round() / k

func _sprite(key: String, wpos: Vector2, flip: bool, white: bool, body_h: float, grounded := false, alpha := 1.0, squash := 1.0, tint := Color(1, 1, 1), turn := false, body_w := 0.0, glow := false, who: Object = null, vflip := false) -> void:
	var t: Texture2D = tex[key]
	var sp: Vector2 = _feet(wpos, body_h, grounded, body_w, who)[0]
	if vflip:
		# (29 Nov: upside down on a cave's roof, a Rootcrawler: its feet to the top of its body, against the roof)
		sp = game.world_to_screen(wpos + _up_of(wpos) * (body_h * 0.5 - 1.0))
	# upright in the close view (crisp pixels: turned a few degrees they'd go jagged); turned with the
	# planet's curve in the round map view. `turn`: always turned with the world under it (an open door
	# stands with its house, which leans with the curve: upright it seemed to turn as you walked)
	var rot := 0.0 if game.close_view() else wrapf(atan2(game.cam_c.y, game.cam_c.x) - atan2(wpos.y, wpos.x), -PI, PI)
	if turn and game.close_view() and not game.unrolled() and not game.pocket.active:
		rot = wrapf(game.view_angle() - atan2(wpos.y, wpos.x), -PI, PI)
	var z: float = game.zoom
	var sc := Vector2((-1.0 if flip else 1.0) * (2.0 - squash), squash * (-1.0 if vflip else 1.0)) / z
	draw_set_transform(sp, rot, sc)
	var lc: Color = Color(1, 1, 1) if glow else _lit(game.world_to_screen(wpos))
	var mod := Color(4, 4, 4) if white else (tint if glow else lc * tint)
	mod.a = alpha * lc.a
	# feet (the last opaque row above the outline) rest on the bottom of the body box, wherever they are in
	# the frame: a frame with empty rows under its feet (most of the grown creatures had one or two, a
	# small one four) stood that much over the ground (user, 21 Nov: "look more like their feet are on
	# the ground"); and a walk frame with a leg lifted lowers the body onto the other. (Not a door or chest,
	# `turn`: a door with its bottom burnt off still hangs where it hung.)
	var ts := t.get_size()
	var tl := Vector2(-floorf(ts.x * 0.5), -ts.y + 1.0 + (float(_own_drop.get(key, 0.0)) if turn else _gap_under(key, t)))
	draw_texture(t, tl, mod)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if who != null:
		if vflip:
			_note_hit(who, key, wpos + _up_of(wpos) * (body_h * 0.5 - 1.0), tl, flip, true)
		else:
			_note_hit(who, key, wpos - _up_of(wpos) * (body_h * 0.5), tl, flip)

## how many empty rows a frame has under its lowest opaque row (its feet's outline), cached by key: worked
## out from the Image as each texture is made (`_make_tex`). (Read back from a texture as it was first
## drawn, each one stalled the renderer: arriving on a planet full of new creatures took a 280 ms frame.)
func _gap_under(key: String, t: Texture2D) -> float:
	if not _gaps.has(key):
		_gaps[key] = _image_gap(t.get_image())
	return _gaps[key]

func _make_tex(key: String, img: Image) -> void:
	tex[key] = ImageTexture.create_from_image(img)
	_gaps[key] = _image_gap(img)
	_bounds[key] = _image_bounds(img)

## Hit areas that match the pictures (user, 28 Nov: "can you fix the hit area for all sprites to match the
## sprite"): as a body is drawn, where its picture's pixels are in the world (less their outline, which the hit
## tests' own pixel of slack gives back) is kept on it (`hit_off`, `hit_up`, `hit_half`, `hit_f`), and main
## `hit_box` uses that for what hits it (spells, blasts, a foe's touch, arrows) while it's fresh. Its body box
## (`w`, `h`) is still what it stands, walks and fits through gaps with.
## the rectangle a picture's pixels fill, less a pixel of outline round it (texture pixels)
static func _image_bounds(img: Image) -> Rect2:
	if img == null:
		return Rect2()
	var used: Rect2i = img.get_used_rect()
	if used.size.x <= 0:
		return Rect2()
	return _shrunk(Rect2(used))

static func _shrunk(r: Rect2) -> Rect2:
	var gx := 1.0 if r.size.x > 2.0 else 0.0
	var gy := 1.0 if r.size.y > 2.0 else 0.0
	return Rect2(r.position + Vector2(gx, gy), r.size - Vector2(gx, gy) * 2.0)

## a Defs sprite's: its rows (drawn a pixel in from the texture's edge, the outline round them), or for one with its
## own outline, the rows' rectangle less that outline
static func _rows_bounds(rows: Array, own: bool) -> Rect2:
	var x0 := 1 << 20
	var y0 := 1 << 20
	var x1 := -1
	var y1 := -1
	for ry in rows.size():
		var line: String = rows[ry]
		for rx in line.length():
			if line[rx] != ".":
				x0 = mini(x0, rx)
				x1 = maxi(x1, rx)
				y0 = mini(y0, ry)
				y1 = maxi(y1, ry)
	if x1 < 0:
		return Rect2()
	var r := Rect2(float(x0), float(y0), float(x1 - x0 + 1), float(y1 - y0 + 1))
	return _shrunk(r) if own else Rect2(r.position + Vector2.ONE, r.size)

## which way is up for a body drawn at wpos (as `_feet` stands it)
func _up_of(wpos: Vector2) -> Vector2:
	if game.pocket.active:
		return Vector2(0, -1)
	if game.space.active:
		return (wpos - game.space.centre).normalized()
	return wpos.normalized()

## keep on `who` where picture `key` is drawn this frame: `top_left` is where the texture's corner is drawn, in
## cells across (along its right, before a flip) and down from `anchor` (a world point)
func _note_hit(who: Object, key: String, anchor: Vector2, top_left: Vector2, flip: bool, vflip := false) -> void:
	if who == null or not _bounds.has(key) or not ("hit_f" in who):
		return
	var b: Rect2 = _bounds[key]
	if b.size.x <= 0.0:
		return
	var up := _up_of(anchor)
	var right := Vector2(up.y, -up.x)
	var mid := top_left + b.position + b.size * 0.5
	if flip:
		mid.x = -mid.x
	if vflip:
		mid.y = -mid.y                    # (drawn upside down, hanging from a roof)
	var c := anchor + right * mid.x - up * mid.y
	who.hit_off = c - who.pos
	who.hit_up = up
	who.hit_half = b.size * 0.5
	who.hit_f = game.frame

static func _image_gap(img: Image) -> float:
	if img == null:
		return 0.0
	if img.is_compressed():
		img.decompress()
	var w := img.get_width()
	var hh := img.get_height()
	for yy in range(hh - 1, -1, -1):
		for xx in w:
			if img.get_pixel(xx, yy).a > 0.5:
				return float(hh - 1 - yy)
	return 0.0

## a soft shadow on the ground, in the current transform's pixels: centred at `at` (the feet's middle, on the row
## under them), `half` pixels each way on that row and a little less on the one under it, in whole pixels
func _ground_shadow(at: Vector2, half: float, a: float) -> void:
	var c := Color(0.03, 0.02, 0.07, 0.34 * a)
	draw_rect(Rect2(Vector2(roundf(at.x - half), at.y), Vector2(roundf(half * 2.0), 1.0)), c)
	c.a = 0.2 * a
	draw_rect(Rect2(Vector2(roundf(at.x - half + 2.0), at.y + 1.0), Vector2(roundf(half * 2.0 - 4.0), 1.0)), c)

## A mage: his back layer, the staff mage_rig.gd turns (30 Nov, the user's own frames), his front layer, what he
## carries, the glow of his eyes and the gem, all in the sprite's own pixels and transform.
## The rig keeps moving while he blinks invisible after a hit, so nothing jumps when he reappears.
func _draw_mage(m, aim_w: Vector2, gem: Color, visible_now: bool, place: Array = []) -> void:
	var key := _mage_frame(m)
	if m.rig == null:
		m.rig = MageRig.new()
	var a := atan2(m.pos.y, m.pos.x)
	if game.pocket.active:
		a = -PI * 0.5
	elif game.space.active:
		a = (m.pos - game.space.centre).angle()      # (out in space: upright over the nearest planet)
	var fwd := float(m.facing)
	# the staff points at the cursor (snappier while casting)
	var d: Vector2 = aim_w - m.pos
	var aim := Vector2(d.dot(game.basis_r(a)) * fwd, d.dot(game.basis_d(a))).normalized()
	var casting: bool = game.frame - m.cast_frame < 14 or m.input.cast
	m.rig.update(key, Vector2(m.vx * fwd, m.vy), aim, Vector2.ZERO, casting)
	if not visible_now:
		return
	if not _masks.has(key):
		_masks[key] = MageRig.body_mask(key)
	var t: Texture2D = tex[key]
	var sp: Vector2 = _feet(m.pos, m.h, m.on_ground, m.w, null if m == game.player else m)[0]
	var rot := 0.0 if game.close_view() else wrapf((game.view_angle() if game.space.active else atan2(game.cam_c.y, game.cam_c.x)) - a, -PI, PI)
	# (out in space, zoomed out by hand: true to scale up to 4x, then held there so you can still find him)
	var zs: float = minf(game.zoom, 4.0) if game.space.active else game.zoom
	var sc: Vector2 = Vector2(-1.0 if m.facing < 0 else 1.0, 1.0) / zs
	if not place.is_empty():
		# (seated in the skiff: placed and turned with it)
		sp = place[0]
		rot = place[1]
		sc = Vector2(-1.0 if m.facing < 0 else 1.0, 1.0) * float(place[2])
	draw_set_transform(sp, rot, sc)
	var mod := _lit(game.world_to_screen(m.pos))
	mod.a = 1.0                                  # (a mage is always seen)
	mod = mod.lerp(Color(0.86, 0.88, 0.95), clampf(m.fog, 0.0, 1.0) * 0.55)   # misted over inside a cloud
	var ts := t.get_size()
	# (the user's frames carry their own outline, its lowest row a pixel into the ground as every own-outlined sprite's;
	# a frame can say where his feet are in it, "origin": the zero-g frames, 64 x 48 with him at (24, 40))
	var fo: Array = Defs.MAGE_ANCHORS.get(key, {}).get("origin", [floorf((ts.x - 2.0) * 0.5), ts.y - 2.0])
	var origin := Vector2(-float(fo[0]), -float(fo[1]) + 1.0)
	# (28 Nov, the shading kit: a soft shadow on the ground under his feet, as the reference sheets have)
	if m.on_ground and place.is_empty() and Defs.kit_sprites:
		_ground_shadow(Vector2(0.5, 0.0), 6.0, mod.a)
	# (30 Nov, the user's own frames: his back layer, the staff, his front layer; what he carries over him)
	var gem_c := _gem_now(m, gem)
	var tl := origin - Vector2.ONE
	draw_texture(t, tl, mod)
	MageRig.draw_pixels(self, m.rig.staff_pixels(gem_c), origin, 1.0, mod, {}, false)
	if tex.has(key + "_f"):
		draw_texture(tex[key + "_f"], tl, mod)
	if place.is_empty():
		_note_hit(m, key, m.pos - _up_of(m.pos) * (m.h * 0.5), tl, m.facing < 0)
	m.rig.carry = _carry_of(m)
	var cm: Vector2 = m.rig.carry_mid()
	if cm.is_finite():
		# a faint glow of the staff's light round what's carried (it rests on mana in front of him)
		var glow := HAND_COL
		glow.a = (0.07 + 0.03 * sin(float(game.frame) * 0.1)) * mod.a
		# (two crossed rects, so it's round-cornered and brightest in the middle, not a hard square)
		draw_rect(Rect2(origin + cm - Vector2(3, 4), Vector2(6, 8)), glow)
		draw_rect(Rect2(origin + cm - Vector2(4, 3), Vector2(8, 6)), glow)
	MageRig.draw_pixels(self, m.rig.carry_pixels(), origin, 1.0, mod, _masks[key])
	# (28 Nov; user: "make his eyes black and do the glow with vfx"): his eyes and the staff's jewel glow, drawn
	# over him in whole pixels and not dimmed by the dark round him (they're light of their own): a slow pulse, a
	# flare as he casts; no glow while he blinks or is hurt (the frame has no eyes then)
	var pulse := 0.85 + 0.15 * sin(float(game.frame) * 0.05 + float(m.get_instance_id() % 7))
	var flare := 1.6 if casting else 1.0
	for e in m.rig.eyes():
		_pixel_glow(origin + Vector2(e[0], e[1]) + Vector2(0.5, 0.5), 2.2, EYE_GLOW, 0.34 * pulse * flare, mod.a)
	for e in m.rig.eyes():
		var ec := EYE_COL
		ec.a = mod.a
		draw_rect(Rect2(origin + Vector2(e[0], e[1]), Vector2(1, 1)), ec)
	_pixel_glow(origin + m.rig.crystal(), 3.2, gem_c.lerp(Color.WHITE, 0.2), 0.26 * pulse * flare, mod.a)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

const EYE_GLOW := Color(0.85, 0.5, 1.0)     # (violet, as in the user's hooded reference, 28 Nov)
const EYE_COL := Color("#f4baff")
## a soft glow in whole pixels round c (in the current transform's units): each pixel within r, brightest in the
## middle, falling off smoothly
func _pixel_glow(c: Vector2, r: float, col: Color, a: float, alpha: float) -> void:
	var cf := Vector2(floorf(c.x), floorf(c.y))
	var n := ceili(r)
	for dy in range(-n, n + 1):
		for dx in range(-n, n + 1):
			var p := cf + Vector2(dx, dy)
			var dd := (p + Vector2(0.5, 0.5) - c).length() / r
			if dd >= 1.0:
				continue
			var gc := col
			gc.a = a * pow(1.0 - dd, 1.5) * alpha
			draw_rect(Rect2(p, Vector2(1, 1)), gc)

## (user, 25 Nov: "the staff's gem shows your mana, dimming as it drains and flaring when full"): the crystal's
## colour dims toward dark glass as mana runs low, and flashes white for a moment as it fills up again
var _gem_was := {}       # mage id -> [mana fraction last drawn, frame it last filled]
var stats_gem_flares := 0
func _gem_now(m, gem: Color) -> Color:
	var mf := clampf(m.mana / maxf(1.0, m.max_mana), 0.0, 1.0)
	var id: int = m.get_instance_id()
	var was: Array = _gem_was.get(id, [mf, -1000])
	if mf >= 0.999 and float(was[0]) < 0.999:
		was[1] = game.frame
		stats_gem_flares += 1
	was[0] = mf
	_gem_was[id] = was
	var c := gem.lerp(Color(0.12, 0.1, 0.18), 0.7 * (1.0 - mf) * (1.0 - mf) + 0.15 * (1.0 - mf))
	var since: int = int(game.frame) - int(was[1])
	if since < 24:
		c = c.lerp(Color(1, 1, 1), 0.8 * (1.0 - float(since) / 24.0))
	return c

## The skiff's body -> screen map: turned with its own frame, one body cell to one pixel at the
## view's zoom, like every sprite. (In the close view the terrain's columns are drawn a pixel each,
## and they widen with height, so a map taken straight from the world would stretch the ship as it
## climbs.) Out in space, zoomed out past 4x, it's held at its 4x size, like the mage.
func _skiff_xf(sk) -> Transform2D:
	var p: Vector2 = game.world_to_screen(sk.pos)
	var ex: Vector2 = game.world_to_screen(sk.pos + sk.axis_x()) - p
	var ey: Vector2 = game.world_to_screen(sk.pos + sk.axis_y()) - p
	var zs: float = minf(float(game.zoom), 4.0) if game.space.active else float(game.zoom)
	var xn := ex.normalized()
	var yn := Vector2(-xn.y, xn.x)
	if yn.dot(ey) < 0.0:
		yn = -yn                     # (the same way round as the world's own axes: mirrored when it is)
	# turning round (skiff.gd `sweep_u`): the picture is redrawn column by column behind a line of light,
	# never squeezed; this is the way most of it faces (riders, crates), `_skiff_xf_way` each way
	return Transform2D(xn * (1.0 if sk.sweep_u() >= 0.5 else -1.0) / zs, yn / zs, p)

## the skiff's map facing its new way (way 1) or still its old way (way -1)
func _skiff_xf_way(sk, way: float) -> Transform2D:
	var xf := _skiff_xf(sk)
	var xa := xf.x.normalized() * (1.0 if sk.sweep_u() >= 0.5 else -1.0)
	return Transform2D(xa * way * xf.x.length(), xf.y, xf.origin)

## a picture of the skiff (hull or back) mid-turn: the columns behind the sweep line facing the new way, the rest
## the old (user, 27 Nov: "use the pixel identity"; not a paper flip)
func _draw_swept(sk, tex: Texture2D, col: Color) -> void:
	var u: float = sk.sweep_u()
	var xn := _skiff_xf_way(sk, 1.0)
	if u >= 0.999:
		draw_set_transform_matrix(xn)
		draw_texture(tex, -sk.com, col)
		return
	var s: float = sk.sweep_s()
	var hh := float(sk.h)
	var cn := clampf(round(s + sk.com.x), 0.0, float(sk.w))
	var co := clampf(round(sk.com.x - s), 0.0, float(sk.w))
	if cn > 0.0:
		draw_set_transform_matrix(xn)
		draw_texture_rect_region(tex, Rect2(-sk.com.x, -sk.com.y, cn, hh), Rect2(0, 0, cn, hh), col)
	if co > 0.0:
		draw_set_transform_matrix(_skiff_xf_way(sk, -1.0))
		draw_texture_rect_region(tex, Rect2(-sk.com.x, -sk.com.y, co, hh), Rect2(0, 0, co, hh), col)

## the sweep's line of wisp light over the hull's cells in its column, a dimmer column trailing it
func _draw_sweep_line(sk) -> void:
	var u: float = sk.sweep_u()
	if u >= 0.999 or u <= 0.001:
		return
	var s: float = sk.sweep_s()
	draw_set_transform_matrix(_skiff_xf_way(sk, 1.0))
	var x := floorf(s)
	var fl := 0.75 + 0.25 * sin(float(game.frame) * 1.7)
	for j in sk.sweep_rows():
		var y: float = float(j) - sk.com.y
		draw_rect(Rect2(x, y, 1, 1), Color(0.8, 0.97, 1.0, 0.95 * fl))
		draw_rect(Rect2(x - 1.0, y, 1, 1), Color(0.4, 0.75, 1.0, 0.55 * fl))
		if (j + int(x)) % 3 == 0:
			draw_rect(Rect2(x + 1.0, y, 1, 1), Color(0.55, 0.85, 1.0, 0.35 * fl))
	draw_set_transform_matrix(Transform2D.IDENTITY)

## The skiff, with its riders seated in it (drawn first: the hull hides their legs, the canopy
## is glass), turning and mirroring with it.
## a crate of trade goods (7 x 6 cells): planks, iron corners, a band of the good's colour, stencilled
var _crates := {}
func _crate_tex(gd: String) -> ImageTexture:
	if _crates.has(gd):
		return _crates[gd]
	var im := Image.create(7, 6, false, Image.FORMAT_RGBA8)
	var wood := Color(0.55, 0.38, 0.22)
	var dark := Color(0.3, 0.19, 0.1)
	# (a courier job's sealed crate: gold bands)
	var col: Color = Defs.GOODS[gd]["col"] if Defs.GOODS.has(gd) else Color(0.95, 0.78, 0.3)
	for y in 6:
		for x in 7:
			var c := wood.darkened(0.12) if y % 2 == 1 else wood
			if x == 0 or y == 0 or x == 6 or y == 5:
				c = dark
			if y == 2 or y == 3:
				c = col if (x > 0 and x < 6) else dark
			im.set_pixel(x, y, c)
	for q in [Vector2i(0, 0), Vector2i(6, 0), Vector2i(0, 5), Vector2i(6, 5)]:
		im.set_pixel(q.x, q.y, Color(0.42, 0.44, 0.5))
	im.set_pixel(3, 2, col.lightened(0.45))
	var t := ImageTexture.create_from_image(im)
	_crates[gd] = t
	return t

func _draw_skiff() -> void:
	var sk = game.skiff
	if sk == null:
		return
	if game.space.active and sk.pos.length() < Defs.R_SPACE - 9.5 and sk.pilot() == null:
		return                       # (left on the planet below: not drawn out in space)
	var xf := _skiff_xf(sk)
	var p := xf.origin
	if p.x < -200 or p.y < -200 or p.x > game.VW + 200 or p.y > game.VH + 200:
		return
	var rot := wrapf(xf.y.angle() - PI * 0.5, -PI, PI)
	# the cabin's back (glass, and whatever is built there), then whoever sits in it, then the hull
	_draw_swept(sk, sk.back_texture(), Color(_lit(p), 1.0))
	draw_set_transform_matrix(xf)
	# the hold's crates (trade goods), stacked away from the helm
	var cargo_ids := []
	var cargo: Dictionary = game.items.get("cargo", {})
	var gkeys: Array = cargo.keys()
	gkeys.sort()
	for gd in gkeys:
		for cn in int(cargo.get(gd, 0)):
			cargo_ids.append(gd)
	if not cargo_ids.is_empty():
		var slots: Array = sk.crate_slots(cargo_ids.size())
		for ck in slots.size():
			var at: Vector2i = slots[ck]
			draw_texture(_crate_tex(String(cargo_ids[ck])), Vector2(at) - sk.com, Color(_lit(p), 1.0))
	draw_set_transform_matrix(Transform2D.IDENTITY)
	# (seated riders aren't drawn: they're inside the ship; user, 25 Nov, "when you enter the ship i want the player
	# model to go away so it looks like your inside the ship". Up and about on the deck (X), you're seen.)
	# whoever's up and about on its deck (behind the hull too: it's their floor and walls)
	for m2 in game.players:
		if m2.aboard != sk or not m2.deck or m2.dead:
			continue
		var feet2: Vector2 = xf * (m2.deck_b + Vector2(0.0, float(m2.h) * 0.5) - sk.com)
		var gem2: Color = Defs.SPELLS[game.known[game.sel]]["color"] if m2 == game.player else Color("#46e6f0")
		var aim2: Vector2 = game.screen_to_world(get_viewport().get_mouse_position() / game.scale_px) if m2 == game.player else m2.input.aim
		_draw_mage(m2, aim2, gem2, true, [feet2, rot, xf.y.length()])
	_draw_swept(sk, sk.texture(), Color(_lit(p), 1.0))
	draw_set_transform_matrix(Transform2D.IDENTITY)
	_draw_sweep_line(sk)
	# (the pocket is below decks now: aboard and parked, a word on how to go down)
	if game.player.aboard == sk and not game.player.deck and game.items.has("skiff") and game.shipyard.parked():
		_bubble(sk.pos - game.view_up() * 30.0, "[G] Go below to the pocket", 0.9, "door", Speech.PROMPT)

## Out in space (space.gd draws the stars, the sun and the planets): just you, your wisp, the
## light streaming from the staff, and the reticle.
func _draw_in_space() -> void:
	for p in game.parts:
		_px(p["pos"], p["col"])
	var aim: Vector2 = game.screen_to_world(get_viewport().get_mouse_position() / game.scale_px)
	if game.player.aboard == null:
		_draw_mage(game.player, aim, Defs.SPELLS[game.known[game.sel]]["color"], true)
	_draw_skiff()
	_draw_build_preview()                 # (building in the skiff's cabin out here)
	_draw_popups()                        # (what you mined: user, 27 Nov, "i dont see the little indicators of what i harvested")
	if game.ui.mouse_over_ui():
		return
	var m: Vector2 = (get_viewport().get_mouse_position() / game.scale_px).floor()
	var rc := Color(0.7, 0.9, 1.0, 0.7)
	for k in range(2, 5):
		draw_rect(Rect2(m + Vector2(k, 0), Vector2.ONE), rc)
		draw_rect(Rect2(m - Vector2(k, 0), Vector2.ONE), rc)
		draw_rect(Rect2(m + Vector2(0, k), Vector2.ONE), rc)
		draw_rect(Rect2(m - Vector2(0, k), Vector2.ONE), rc)

## inside the ship's pocket dimension (pocket.gd draws the nebula and the isle under this): you, the sparks,
## what you're building, the cursor
func _draw_in_pocket() -> void:
	if game.pocket.place == "isle":
		_draw_stations()             # (workshops set down in the pocket)
	for p in game.parts:
		_px(p["pos"], p["col"])
	var aim: Vector2 = game.screen_to_world(get_viewport().get_mouse_position() / game.scale_px)
	_draw_mage(game.player, aim, Defs.SPELLS[game.known[game.sel]]["color"], true)
	_draw_build_preview()
	_draw_forge()
	_draw_hand()
	_draw_popups()               # (what you took away: user, 27 Nov, "the indicators of what was picked up also dont show up")
	_draw_f_target()
	if game.wisp_say_t > 0 and game.wisp_say != "":
		_bubble(game.player.pos - game.basis_d(game.view_angle()) * 16.0, game.wisp_say, clampf(float(game.wisp_say_t) / 30.0, 0.0, 1.0), "wisp", Speech.WISP, 1.0)
	if game.ui.mouse_over_ui():
		return
	var m: Vector2 = (get_viewport().get_mouse_position() / game.scale_px).floor()
	var rc := Color(0.85, 0.75, 1.0, 0.7)
	for k in range(2, 5):
		draw_rect(Rect2(m + Vector2(k, 0), Vector2.ONE), rc)
		draw_rect(Rect2(m - Vector2(k, 0), Vector2.ONE), rc)
		draw_rect(Rect2(m + Vector2(0, k), Vector2.ONE), rc)
		draw_rect(Rect2(m - Vector2(0, k), Vector2.ONE), rc)

func _px(wpos: Vector2, col: Color) -> void:
	var sp: Vector2 = game.world_to_screen(wpos)
	draw_rect(Rect2(sp.floor(), Vector2.ONE), col)

func _draw() -> void:
	if game == null or game.state == "title" or game.state == "loading" or game.state == "error" or game.state == "map":
		return                       # (the map draws its own markers: map_view.gd)
	var t_draw := Time.get_ticks_usec()
	_draw_all()
	if not game.space.active and not game.pocket.active:
		_draw_sky()
	game.prof_add("drawing sprites", Time.get_ticks_usec() - t_draw)

## a speech bubble over someone's head: a rounded box with a little tail, the words wrapped to a width
## a speech bubble over a world point (speech.gd: it pops in, types out and speaks at `pitch`; style
## Speech.SPEECH, WISP or PROMPT; `key` says who's speaking, so it's remembered from frame to frame)
func _bubble(wpos: Vector2, text: String, alpha: float, key := "", style := 0, pitch := 1.0) -> void:
	var head: Vector2 = game.world_to_screen(wpos - _down_at(wpos) * 13.0)
	game.speech.draw(self, head, text, alpha, key, style, wpos, pitch)

## down at a world point: toward the planet's centre (the pocket's down is the screen's)
func _down_at(wpos: Vector2) -> Vector2:
	if game.pocket.active:
		return Vector2(0, 1)
	return game.basis_d(atan2(wpos.y, wpos.x))

## the sky events' own pictures (main `sky_fx`, `sky_wisps`): shooting stars, lightning bolts, rockets,
## will-o'-wisps, and a tint over the whole view (a sandstorm's haze, an eruption's glow)
func _draw_sky() -> void:
	var z: float = game.zoom
	for fx in game.sky_fx:
		match String(fx["kind"]):
			"streak":
				var a: Vector2 = game.world_to_screen(fx["pos"])
				var b: Vector2 = game.world_to_screen((fx["pos"] as Vector2) - (fx["vel"] as Vector2) * 3.0)
				var c: Color = fx["col"]
				var fl := clampf(float(fx["life"]) / 10.0, 0.0, 1.0)
				draw_line(b, a, Color(c.r, c.g, c.b, 0.25 * fl), 2.0)
				draw_line(b.lerp(a, 0.5), a, Color(c.r, c.g, c.b, 0.9 * fl), 1.0)
			"bolt":
				var spts := PackedVector2Array()
				for q in fx["pts"]:
					spts.append(game.world_to_screen(q))
				var la := float(fx["life"]) / 9.0
				draw_polyline(spts, Color(0.55, 0.7, 1.0, 0.35 * la), 3.0)
				draw_polyline(spts, Color(1.0, 1.0, 1.0, 0.95 * la), 1.0)
			"rocket":
				var rp: Vector2 = game.world_to_screen(fx["pos"])
				draw_rect(Rect2(rp.floor(), Vector2.ONE), Color(1.0, 0.92, 0.7))
	for w in game.sky_wisps:
		var wp: Vector2 = game.world_to_screen(w["pos"])
		var pul := 0.75 + 0.25 * sin(float(w["ph"]) * 3.0)
		draw_circle(wp, 3.5 / maxf(z, 0.5), Color(0.45, 0.8, 1.0, 0.18 * pul))
		draw_circle(wp, 1.8 / maxf(z, 0.5), Color(0.7, 0.92, 1.0, 0.5 * pul))
		draw_rect(Rect2(wp.floor(), Vector2.ONE), Color(1.0, 1.0, 1.0, 0.95))
	var t: Color = game.sky_tint
	if t.a > 0.003:
		draw_rect(Rect2(0, 0, game.VW, game.VH), t)

## (a part of the drawing timed for the profiler: its time since `t0`, and now)
func _part(nm: String, t0: int) -> int:
	var t1 := Time.get_ticks_usec()
	game.prof_add(nm, t1 - t0)
	return t1

func _draw_all() -> void:
	var z: float = game.zoom
	if game.pocket.active:
		_draw_in_pocket()
		return
	if game.space.active and not game.space.live:
		_draw_in_space()
		return
	# the villagers (towns.gd), behind the chests so a chest in front of one is never hidden
	var tq := Time.get_ticks_usec()
	# open doors, swung out of their houses (before the villagers: they walk past in front of them)
	for d in game.doors:
		if not d["open"]:
			continue
		var dp: Vector2 = d["pos"]
		var dsp: Vector2 = game.world_to_screen(dp)
		if dsp.x < -40 or dsp.y < -40 or dsp.x > game.VW + 40 or dsp.y > game.VH + 40:
			continue
		# a door swings away from whoever opened it; the panel stands face-on beside the doorway,
		# hinged at its edge
		var swing := float(d.get("swing", d["side"]))
		var dkey := "door_open_%d" % int(d["h"])
		if not tex.has(dkey):
			tex[dkey] = ImageTexture.create_from_image(_door_open_image(int(d["h"])))
		var dc: Array = d.get("cells", [])
		if dc.has(-1):
			# a damaged door: its own picture, with the holes (made once per state of damage)
			dkey = "door_open_%d_%d" % [int(d["h"]), hash(dc)]
			if not tex.has(dkey):
				if _door_keys.size() > 64:
					tex.erase(_door_keys.pop_front())
				_door_keys.append(dkey)
				tex[dkey] = ImageTexture.create_from_image(_door_open_image(int(d["h"]), dc, int(d["w"])))
		_sprite(dkey, game.door_panel_pos(d), swing < 0.0, false, float(d["h"]), true, 1.0, 1.0, Color(1, 1, 1), true)
	tq = _part("draw: doors", tq)
	_draw_folk()
	tq = _part("draw: folk", tq)
	# treasure chests (whole objects)
	for c in game.chests:
		var csp: Vector2 = game.world_to_screen(c.pos)
		if csp.x < -20 or csp.y < -20 or csp.x > game.VW + 20 or csp.y > game.VH + 20:
			continue
		# an opened chest stands open for a moment, then glows, shrinks and fades into sparkles
		var ch_a := 1.0
		var ch_sq := 1.0
		if c.open_t > 50:
			var ch_f := clampf(float(c.open_t - 50) / 60.0, 0.0, 1.0)   # CHEST_VANISH (110) - 50
			ch_a = 1.0 - ch_f * ch_f
			ch_sq = 1.0 - ch_f * 0.7
		# (its lid lifting over its first 16 frames open: the user's chest, 28 Nov)
		var ckey := "chest"
		if c.opened:
			ckey = ["chest_o1", "chest_o2", "chest_o3", "chest_open"][clampi(c.open_t / 4, 0, 3)]
		_sprite(ckey, c.pos, false, c.open_t > 50 and (c.open_t / 4) % 2 == 0, c.h, true, ch_a, ch_sq, Color(1, 1, 1), true)
	tq = _part("draw: chests", tq)
	_draw_stations()
	tq = _part("draw: workshops", tq)
	# foes
	# pieces breaking off: felled trees and fragments of buildings, turned as they tumble
	if game.chunks != null:
		for c in game.chunks.list:
			game.chunks.textures(c)
			if c.tex_f == null:
				continue
			var csp: Vector2 = game.world_to_screen(c.pos)
			var ref: float = atan2(c.pos.y, c.pos.x) if game.unrolled() else game.view_angle()
			draw_set_transform(csp, game.chunks.screen_angle(c, ref), Vector2.ONE / float(game.zoom))
			var cm := _lit(csp)
			draw_texture(c.tex_b, c.img_origin, cm)
			draw_texture(c.tex_f, c.img_origin, cm)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	tq = _part("draw: chunks", tq)
	# what the villagers are saying (they're drawn before the chests: `_draw_folk`); the bubbles
	# themselves go on after the mages, so a mage standing by never hides the words
	var bubbles := []
	for v2 in game.towns.folk:
		if v2.fade > 0:
			continue
		if v2.say_t > 0 and v2.say != "":
			bubbles.append([v2.pos, v2.say, clampf(float(v2.say_t) / 30.0, 0.0, 1.0), "f%d" % v2.fseed, Speech.SPEECH, Speech.pitch_of(v2.fseed)])
		elif v2.keeper and (v2.pos as Vector2).distance_to(game.player.pos) < 60.0:
			bubbles.append([v2.pos, "%s · %s  [F]" % [v2.name, Defs.SHOPS[v2.role]["title"]], 0.85, "k%d" % v2.fseed, Speech.PROMPT, 1.0])
		else:
			_folk_mark(v2)

	_draw_carcasses()
	_draw_dying()
	_draw_wisplights()
	# a deep ocean world's mystery: the pillars' glyphs, and what F would do in reach
	if game.mystery != null and not game.mystery.data().is_empty():
		_draw_mystery()
		var mp: String = game.mystery.prompt()
		if mp != "":
			var nr: Dictionary = game.mystery.near
			var md: Dictionary = game.mystery.data()
			var at: Vector2 = game.player.pos
			match String(nr["kind"]):
				"stone": at = md["stones"][int(nr["i"])]["pos"]
				"pillar": at = md["pillars"][int(nr["i"])]["pos"]
				"vault": at = md["vault"]
			bubbles.append([at - game.basis_d(atan2(at.y, at.x)) * 6.0, mp, 0.85, "mystery", Speech.PROMPT, 1.0])
	# the places to discover: a sanctum's braziers (places.gd), and what F would do in reach
	if game.places != null and not game.places.list().is_empty():
		_draw_places()
		var plp: String = game.places.prompt()
		if plp != "":
			var bpos = game.places.near_pos()
			if bpos != null:
				bubbles.append([bpos - game.basis_d(atan2(bpos.y, bpos.x)) * 10.0, plp, 0.85, "place", Speech.PROMPT, 1.0])
	tq = _part("draw: words, carcasses", tq)
	# (a foe winding up an attack glows hot and flickers: the tell; a leaper crouches)
	var vr := Rect2(-120.0, -120.0, float(game.VW) + 240.0, float(game.VH) + 240.0)
	for e in game.enemies:
		# (off the screen, nothing to draw: foes come in 160+ cells away and wait there, so most of the
		# list often is; a serpent's tail can reach in from further off)
		var reach: float = 120.0 + (float(e.trail.size()) * 3.0 if e.d.has("def") else 0.0)
		if not vr.grow(reach - 120.0).has_point(game.world_to_screen(e.pos)):
			continue
		var tl: float = FoeAI.tell(e)
		var tint := Color(1, 1, 1).lerp(Color(2.2, 0.75, 0.5), tl)
		if e.d.has("echo"):
			# (a black hole's echo of a guardian: washed violet, flickering like something not quite there)
			tint = tint * Color(0.72, 0.55, 1.15, 0.72 + 0.12 * sin(float(game.frame) * 0.21 + e.phase * 9.0))
		# (the slime and the mimic wind up in their own frames now, not by squashing the picture)
		var sq := 1.0
		if e.d.has("def"):
			# a guardian or creature: its frames grown from parts (on a worker thread) the first time it's
			# in the list; until they're ready it isn't drawn
			if not _boss_art(e):
				continue
			var plan: String = e.d["def"]["body"]["plan"]
			if e.type == "boss_desert" and HAND_DRAWN.has(e.type):
				_draw_wyrm(e, tint)
				continue
			if plan == "serpent" and not e.d["def"]["body"].get("whole", false):
				if e.under:
					_draw_mound(e)
				_draw_serpent(e, tint)
				continue
			if e.under and HAND_BURROWERS.has(e.type):
				# (a hand-drawn burrower, the Sand Viper: under the sand only its mound shows, and its head as it
				# rises to breach or sinks back in, the picture's bottom row on the surface)
				_draw_mound(e)
				var pk := _burrow_peek(e, HAND_BURROWERS[e.type])
				if pk != "":
					var top := _mound_top(e)
					if top.is_finite():
						_sprite(pk, top + top.normalized() * (float(e.h) * 0.5 + 0.5), e.facing < 0, e.flash > 0, e.h, true, 1.0, 1.0, tint, false, e.w)
				continue
			if plan == "bird" and e.on_ground and not e.under:
				# (standing on the ground: feet on it, as the walkers)
				_sprite(_boss_frame(e), e.pos, e.facing < 0, e.flash > 0, e.h, true, 1.0, 1.0, tint, false, e.w, false, e)
				_eco_marks(e)
				continue
			if plan == "bird":
				var bk: String = _boss_frame(e)
				var bp: Vector2 = e.pos
				if HAND_HANGERS.has(e.type) and _roosting(e) and tex.has(bk):
					# (hanging: the picture's top row on the roof, which is h/2 + 1 over it: ecology `find_ceiling`)
					bp += e.pos.normalized() * (float(e.h) * 0.5 + 1.0 - floorf(tex[bk].get_size().y * 0.5))
				_sprite_mid(bk, bp, e.facing < 0, e.flash > 0, tint, e)
				_eco_marks(e)
				continue
		if e.type == "bat" and e.pose == "hang":
			# (hanging from the roof, 30 Nov, the user's redrawn bat: its picture's top row, its grip, on the roof,
			# which is h/2 + 1 over it: main `_bat_roost`, ecology `find_ceiling`)
			var hk: String = _foe_frame(e)
			_sprite_mid(hk, e.pos + e.pos.normalized() * (float(e.h) * 0.5 + 1.0 - floorf(tex[hk].get_size().y * 0.5)), e.facing < 0, e.flash > 0, tint, e)
			_eco_marks(e)
			continue
		_sprite(_foe_frame(e), e.pos, e.facing < 0, e.flash > 0, e.h, e.on_ground or e.off_t <= 3, 1.0, sq, tint, false, e.w, false, e, e.cling)
		if e.type == "imp":
			_imp_blink_out(e, tint)
		_eco_marks(e)
	_draw_golem_fall()
	tq = _part("draw: foes", tq)
	# projectiles
	for pr in game.projs:
		if pr["type"] == "arrow":
			# a skeleton's arrow: the user's own (28 Nov, "here is an arrow"), 14 cells long, bone shaft, red
			# fletching, grey head, turned along its flight; behind it the faint spectral green wake that keeps
			# it visible in the dark (user, 21 Nov: hard to see)
			var av: Vector2 = pr["vel"]
			var ap: Vector2 = pr["pos"]
			var dn := av.normalized()
			for k in 6:
				var q: Vector2 = game.world_to_screen(ap - dn * float(14 + k * 2)).floor()
				draw_rect(Rect2(q, Vector2.ONE), Color(0.45, 1.0, 0.5, 0.32 * (1.0 - float(k) / 6.0)))
			var asp: Vector2 = game.world_to_screen(ap)
			var ad: Vector2 = game.world_to_screen(ap + dn) - asp
			var lc: Color = _lit(asp)
			lc = Color(maxf(lc.r, 0.6), maxf(lc.g, 0.6), maxf(lc.b, 0.6))
			var at: Texture2D = tex["arrow"]
			draw_set_transform(asp, atan2(ad.y, ad.x), Vector2.ONE / float(game.zoom))
			# (its head at the arrow's point: the texture's last column, past a 1-pixel border)
			draw_texture(at, Vector2(-(at.get_width() - 1.0), -at.get_height() * 0.5), lc)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			continue
		if Defs.PROJ.has(pr["type"]) and Defs.PROJ[pr["type"]].has("spr") and pr["owner"] != "player":
			# (30 Nov, Brambelthorn's rose bolt and thorn darts: the user's own pictures, turned along their flight,
			# a bolt's two frames taking turns)
			# (30 Nov, the foes' shots, the user's own: balls upright tumbling in their own frames, shards and the
			# Sentinel's spear turned along their flight, the spear in its thrower's colours)
			var sl: Array = Defs.PROJ[pr["type"]]["spr"]
			var skey: String = sl[(game.frame / int(Defs.PROJ[pr["type"]].get("tick", 6))) % sl.size()]
			if pr.has("skin") and tex.has(String(pr["skin"]) + "_spear"):
				skey = String(pr["skin"]) + "_spear"
			var pv: Vector2 = pr["vel"]
			var pp: Vector2 = pr["pos"]
			var ps: Vector2 = game.world_to_screen(pp)
			var pd2: Vector2 = game.world_to_screen(pp + pv.normalized()) - ps
			var pt: Texture2D = tex[skey]
			var plc: Color = _lit(ps)
			plc = Color(maxf(plc.r, 0.75), maxf(plc.g, 0.75), maxf(plc.b, 0.75))
			var turn: bool = bool(Defs.PROJ[pr["type"]].get("turn", true))
			draw_set_transform(ps.floor() if not turn else ps, atan2(pd2.y, pd2.x) if turn else 0.0, Vector2.ONE / float(game.zoom))
			draw_texture(pt, -(pt.get_size() * 0.5).floor(), plc)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			continue
		if Defs.SPELL_FX.has(pr["type"]):
			continue                  # (vfx.gd draws the spells, with their glow)
		var c: Color = Defs.SPELLS[pr["type"]]["color"] if Defs.SPELLS.has(pr["type"]) else Color(1, 0.35, 0.12)
		var sp: Vector2 = game.world_to_screen(pr["pos"])
		var big := 1 if pr["type"] == "fireball" or pr["type"] == "quake" else 0
		draw_rect(Rect2(sp.floor() - Vector2(big, big), Vector2(1 + 2 * big, 1 + 2 * big)), c)
		draw_rect(Rect2(sp.floor(), Vector2.ONE), Color(1, 1, 0.9))
	# build mode: what would go where, in its own colours (red where it doesn't fit)
	_draw_build_preview()
	tq = _part("draw: projectiles, preview", tq)
	# the mages, with their simulated hats, beards, scarves and staves
	for m in game.players:
		if m != game.player and not m.dead and m.aboard == null:
			_draw_mage(m, m.input.aim, Color("#46e6f0"), true)
	if game.player.aboard == null:
		# (dead, he's still drawn: his death animation plays until the death screen; _mage_frame)
		var blink: bool = game.iframes > 0 and (game.iframes / 4) % 2 == 0 and not game.dead
		var aim: Vector2 = game.screen_to_world(get_viewport().get_mouse_position() / game.scale_px)
		_draw_mage(game.player, aim, Defs.SPELLS[game.known[game.sel]]["color"], not blink)
	bubbles.append_array(game.test_bubbles)
	if game.cutscene != null and game.cutscene.active:
		bubbles.append_array(game.cutscene.bubbles())       # (a scene's words: cutscene.gd)
	for bb in bubbles:
		_bubble(bb[0], bb[1], bb[2], bb[3], bb[4], bb[5])
	tq = _part("draw: mages", tq)
	# the skiff (over its riders: the hull hides their legs, the canopy is glass)
	_draw_skiff()
	tq = _part("draw: skiff", tq)
	# wisp companion (30 Nov, the user's own: a little blue spirit flame, four frames of 110 ms)
	var ws: Vector2 = game.world_to_screen(game.wisp)
	var wf := ws.floor()
	var wtx: Texture2D = tex["wisp%d" % (1 + (game.frame / 7) % 4)]
	draw_set_transform(wf, 0.0, Vector2.ONE / float(game.zoom))
	draw_texture(wtx, -(wtx.get_size() * 0.5).floor())
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if game.wisp_ward_t <= 0 and game.player.items.has("wisp_ward"):
		# (the Wisp Ward ready: a faint ring round the wisp)
		var wr := 3.0 + 0.5 * sin(float(game.frame) * 0.08)
		for k in 12:
			var wa := float(k) / 12.0 * TAU
			draw_rect(Rect2((ws + Vector2(cos(wa), sin(wa)) * wr).floor(), Vector2.ONE), Color(0.7, 0.92, 1.0, 0.35))
	if game.cutscene != null and game.cutscene.active:
		pass                        # (a scene's own words only: cutscene.gd)
	elif game.quest != null and game.quest.say_t > 0 and game.quest.say_text != "":
		_bubble(game.wisp + _down_at(game.wisp) * 9.0, game.quest.say_text, clampf(float(game.quest.say_t) / 30.0, 0.0, 1.0), "wisp", Speech.WISP, 1.0)
	elif game.wisp_say_t > 0 and game.wisp_say != "":
		_bubble(game.wisp + _down_at(game.wisp) * 9.0, game.wisp_say, clampf(float(game.wisp_say_t) / 30.0, 0.0, 1.0), "wisp", Speech.WISP, 1.0)
	_draw_forge()
	_draw_hand()
	_draw_pages()
	_draw_popups()
	_draw_f_target()
	_draw_breath()
	# particles (the light read where each is in the picture: near enough, the light is soft)
	var pxf: Transform2D = game.screen_xf()
	var paff: bool = game.screen_xf_ok()
	var pm := Vector2(game.gpu.PMX, game.gpu.PMY)
	# (its place on screen worked out once, and the light read in line from the frame's floats, as gpu `light_at`
	# does; 1 Dec, performance)
	var gv = game.gpu
	var lfa: PackedFloat32Array = gv.light_f
	var lw: int = gv.LW
	var lh: int = gv.LH
	var lsz := float(gv.LS)
	var lok := lfa.size() >= lw * lh * 4
	for p in game.parts:
		var c2: Color = p["col"]
		var psp: Vector2 = pxf * p["pos"] if paff else game.world_to_screen(p["pos"])
		if not p["self"]:
			var lc: Color
			if lok:
				var pic := psp + pm
				var lk := (clampi(int(pic.y / lsz), 0, lh - 1) * lw + clampi(int(pic.x / lsz), 0, lw - 1)) * 4
				lc = Color(minf(sqrt(maxf(lfa[lk], 0.0) + 0.008), 1.3), minf(sqrt(maxf(lfa[lk + 1], 0.0) + 0.008), 1.3),
					minf(sqrt(maxf(lfa[lk + 2], 0.0) + 0.008), 1.3), clampf(lfa[lk + 3], 0.0, 1.0))
			else:
				lc = gv.light_at(psp + pm)
			var lf := 0.04 + 0.96 * lc.a
			c2 = c2 * Color(clampf(lc.r, 0.12, 1.0) * lf, clampf(lc.g, 0.12, 1.0) * lf, clampf(lc.b, 0.12, 1.0) * lf)
		draw_rect(Rect2(psp.floor(), Vector2.ONE), c2)
	tq = _part("draw: particles", tq)
	# reticle + reach circle (the normal pointer takes over above menus)
	if game.ui.mouse_over_ui():
		return
	var m: Vector2 = (get_viewport().get_mouse_position() / game.scale_px).floor()
	var rc := Color(1, 1, 1, 0.7)
	for k in range(2, 5):
		draw_rect(Rect2(m + Vector2(k, 0), Vector2.ONE), rc)
		draw_rect(Rect2(m - Vector2(k, 0), Vector2.ONE), rc)
		draw_rect(Rect2(m + Vector2(0, k), Vector2.ONE), rc)
		draw_rect(Rect2(m - Vector2(0, k), Vector2.ONE), rc)
	var rmb := Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
	if game.state == "play" and (rmb or game.known[game.sel] == "conjure"):
		var aim2: Vector2 = game.screen_to_world(get_viewport().get_mouse_position() / game.scale_px)
		var rp: Vector2 = game.world_to_screen(game._reach(game.player, aim2))
		var r: float = ((game.dig_r * (0.8 if Input.is_key_pressed(KEY_SHIFT) else 1.0)) if rmb else 2.6) / z
		var col := Color(0.55, 1.0, 0.67, 0.55) if rmb else Color(1.0, 0.94, 0.63, 0.55)
		if rmb and Input.is_key_pressed(KEY_SHIFT):
			col = Color(1.0, 0.6, 0.3, 0.6)   # deconstructing background tiles
		for a in 24:
			var t := a / 24.0 * TAU
			draw_rect(Rect2((rp + Vector2(cos(t), sin(t)) * (r + 0.5)).round(), Vector2.ONE), col)

## over a villager: the asker's mark (towns.gd `mark_of`: a gold "!" for a request, a "?" for one under
## way, gold when it's done), or a sleeper's drifting "z"s. (The overlay draws in game pixels, `scale_px` screen
## pixels each, so text is drawn through a 1/px transform at its screen size.)
func _folk_mark(v) -> void:
	var mk: String = game.towns.mark_of(v)
	var a := atan2(v.pos.y, v.pos.x)
	var f: Font = PixelFont.make()
	var fb: Font = PixelFont.make(true)
	var px: float = float(game.scale_px)
	var u: int = game.ui.U
	if mk != "":
		var bob := sin(float(game.frame) * 0.08) * 1.2
		var hp: Vector2 = game.world_to_screen(v.pos - game.basis_d(a) * (13.0 + bob))
		var ch := "!" if mk == "offer" else "?"
		var col := Color(0.62, 0.62, 0.68) if mk == "wait" else Color(1.0, 0.82, 0.25)
		var fs := PixelFont.SIZE * 2 * u
		var sz := fb.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
		draw_set_transform(hp.round(), 0.0, Vector2.ONE / px)
		var at := Vector2(-roundf(sz.x * 0.5 / u) * u, 0.0)
		for o in [Vector2(-2, 0), Vector2(2, 0), Vector2(0, -2), Vector2(0, 2)]:
			draw_string(fb, at + o * u, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.1, 0.06, 0.02))
		draw_string(fb, at, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	elif not v.asleep and v.fade == 0 and (v.pos as Vector2).distance_to(game.player.pos) < 45.0 and game.towns.knows(v):
		# someone you've met: their name over their head
		var np: Vector2 = game.world_to_screen(v.pos - game.basis_d(a) * 11.5)
		var nfs := PixelFont.SIZE * u
		var nsz := f.get_string_size(v.name, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs)
		draw_set_transform(np.round(), 0.0, Vector2.ONE / px)
		var nat := Vector2(-roundf(nsz.x * 0.5 / u) * u, 0.0)
		for o in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
			draw_string(f, nat + o * u, v.name, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs, Color(0.08, 0.05, 0.03, 0.8))
		draw_string(f, nat, v.name, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs, Color(0.98, 0.93, 0.8, 0.9))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	elif v.asleep:
		for k in 3:
			var ph := fposmod(float(game.frame) * 0.01 + float(k) / 3.0, 1.0)
			var zb: Vector2 = v.lie_head if v.lying else v.pos
			var zp: Vector2 = game.world_to_screen(zb - game.basis_d(a) * ((3.0 if v.lying else 9.0) + ph * 9.0) + game.basis_r(a) * (1.0 + ph * 4.0))
			draw_set_transform(zp.round(), 0.0, Vector2.ONE / px)
			draw_string(fb, Vector2.ZERO, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, PixelFont.SIZE * u * (1 if ph < 0.5 else 2), Color(0.85, 0.9, 1.0, sin(ph * PI) * 0.8))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## a villager asleep: the figure turned a quarter (still whole pixels) with its head toward the pillow, on
## a bedroll if there's no bed for them, the blanket pulled up to the chin
## (`flat`: the user's villagers are drawn lying down already, their head to the right: laid on the blanket as they are,
## turned to face the way their head lies, and their own blanket kept; 28 Nov)
func _lying(v, t: Texture2D, flat := false) -> void:
	var c: Vector2 = _snap(game.world_to_screen(v.pos))
	var hs: Vector2 = game.world_to_screen(v.lie_head)
	var head_right: bool = hs.x > c.x
	var z: float = game.zoom
	var mod := _lit(c)
	mod.a = game.towns.alpha_of(v)
	var ts := t.get_size()
	# (lying along their own floor, which leans with the curve as you walk away from them, like the standing
	# folk: towns, 26 Nov)
	var wr := 0.0
	if game.close_view() and not game.unrolled():
		wr = wrapf(game.view_angle() - atan2(v.pos.y, v.pos.x), -PI, PI)
	if v.bedroll:
		# a rolled-out blanket under them, in a colour from their seed
		var bc := Color.from_hsv(fposmod(float(v.fseed % 97) / 97.0, 1.0), 0.45, 0.55) * mod
		bc.a = mod.a
		draw_set_transform(c, wr, Vector2.ONE / z)
		# (its underside on the floor: they lie 4.5 cells over the floor's top, towns.gd `_settle_sleeper`)
		draw_rect(Rect2(-ts.y * 0.5 - 1.0, 1.5, ts.y + 2.0, 3.0), bc)
		draw_rect(Rect2(-ts.y * 0.5 - 1.0, 3.5, ts.y + 2.0, 1.0), bc.darkened(0.35))
	if flat:
		# (the figure lies along the picture's bottom rows: its underside 4.5 cells under where they lie, on the blanket)
		draw_set_transform(c, wr, Vector2(1.0 if head_right else -1.0, 1.0) / z)
		draw_texture(t, Vector2(-floorf(ts.x * 0.5), 4.5 - ts.y), mod)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		return
	draw_set_transform(c, wr + (PI * 0.5 if head_right else -PI * 0.5), Vector2.ONE / z)
	draw_texture(t, -(ts * 0.5).floor(), mod)
	# a quilt over the body from the shoulders down (just the body's width), its own colour, edged and
	# folded back at the top, with a stripe
	var bl := Color.from_hsv(fposmod(float(v.fseed % 89) / 89.0 + 0.3, 1.0), 0.55, 0.78) * mod
	bl.a = mod.a
	var ed := bl.darkened(0.45)
	var qx := -4.0
	var qy := -floorf(ts.y * 0.5) + 8.0
	var qh := ts.y - 9.0
	draw_rect(Rect2(qx - 1.0, qy, 10.0, qh + 1.0), ed)
	draw_rect(Rect2(qx, qy, 8.0, qh), bl)
	draw_rect(Rect2(qx, qy, 8.0, 2.0), bl.lightened(0.35))
	draw_rect(Rect2(qx, qy + floorf(qh * 0.55), 8.0, 1.0), bl.darkened(0.2))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## the villagers (towns.gd): walking, standing, or asleep lying down
func _draw_folk() -> void:
	for v in game.towns.folk:
		var vsp: Vector2 = game.world_to_screen(v.pos)
		if vsp.x < -30 or vsp.y < -40 or vsp.x > game.VW + 30 or vsp.y > game.VH + 40:
			continue
		var fk := "folk_%d" % v.fseed
		if not tex.has(fk + "_stand"):
			var fr: Dictionary = FolkArt.frames(v.fseed, v.role)
			for fn in fr:
				_make_tex(fk + "_" + fn, fr[fn])
		if v.lying:
			_lying(v, tex[fk + "_sleep"], FolkArt.sleeps_flat(v.fseed, v.role))
			continue
		# (turned with the world under them, like the open doors: upright on screen they leaned with your up as
		# you moved; user, 26 Nov: "villagers rotate with the player up and down direction instead of the world")
		_sprite(fk + "_" + _folk_frame(v), v.pos, v.facing < 0, false, v.h, v.on_ground, game.towns.alpha_of(v), 1.0, Color(1, 1, 1), true, v.w, false, v)

## Which of a villager's frames (folk_art.gd POSES) to show (user, 26 Nov: "villagers are still basic
## animations"): running from a foe with both arms up; a four-step walk; talking to you (a hand out, then at
## the chest); a keeper waving as you come up; the smith hammering at the anvil by day, the blow landing with
## towns.gd's sparks; otherwise standing, breathing slowly and blinking now and then.
func _folk_frame(v) -> String:
	if v.role == "guard" and v.swing_t > 0:
		# (the user's attack, 28 Nov: drawn back, thrust or cut as the blow lands, held, recovering; towns.gd `_guard`)
		var st: int = v.swing_t
		return "attack0" if st < 10 else ("attack1" if st < 15 else ("attack2" if st < 20 else "attack3"))
	var ph: int = game.frame + v.fseed % 97
	var spd := absf(v.vx)
	if spd > 0.08:
		var step := int(v.anim * 2.0) % 4
		return ("flee%d" if spd > 1.0 else "walk%d") % step
	var near: bool = v.pos.distance_to(game.player.pos) < 60.0 and not game.player.dead
	if near and not v.near_you and v.keeper:
		v.greet_t = 70
	v.near_you = near
	# (the talk, the wave, the blink and the breath at the user's times, art/references/villagers/animation_spec.json:
	# talking 180 then 220 ms, waving 220 each, a blink 100, standing twice and breathing once, 650 ms each)
	if v.say_t > 0 or v.talk_t > 0:
		return "talk0" if ph % 24 < 11 else "talk1"
	if v.greet_t > 0:
		v.greet_t -= 1
		return "wave%d" % ((v.greet_t / 13) % 2)
	if v.keeper and v.role == "smithy" and v.pos.distance_to(game.player.pos) < 320.0:
		var hk: float = game.towns.hour_at(v.pos)
		if hk > 8.0 and hk < 18.0:
			# (towns.gd throws the sparks when game.frame % 45 == fseed % 45: the hammer comes down then)
			var k := posmod(game.frame - v.fseed % 45, 45)
			return "work1" if k < 10 else ("work0" if k > 24 else "stand")
	if ph % 230 < 6:
		return "blink"
	return "breathe" if (ph / 39) % 3 == 2 else "stand"

## The workshop stations (workshops.gd): the body, lit by the world; a lit one's fire over it, unlit and
## flickering (two frames), as bright as it is hot; a Still's jar coloured by what it's steeping.
## the material a station is working (the most of what's loaded, not counting what only feeds the fire), or 0
func _working_mat(st) -> int:
	var best := 0
	var bn := 0
	for k in st.store:
		if int(st.store[k]) > bn:
			bn = int(st.store[k])
			best = int(k)
	return best

## (user, 25 Nov: "finished goods stacking on a tray beside it, taken with F"): a little plank tray at the
## station's side with what it made on it: bars and lumps of a material as little ingots in its colour,
## draughts as tiny stoppered bottles, gear as a gold glint. Up to eight shown.
func _draw_tray(st) -> void:
	if not game.workshops.has_out(st):
		return
	var z: float = game.zoom
	var side := float(st.facing)
	var base: Vector2 = game.workshops._world(st, Vector2(side * (st.w * 0.5 + 3.0), st.h * 0.5))
	var sp: Vector2 = game.world_to_screen(base)
	var rot := 0.0 if game.close_view() else wrapf(atan2(game.cam_c.y, game.cam_c.x) - atan2(base.y, base.x), -PI, PI)
	if game.close_view() and not game.unrolled() and not game.pocket.active:
		rot = wrapf(game.view_angle() - atan2(base.y, base.x), -PI, PI)
	var lc: Color = _lit(sp)
	var lit := Color(lc.r, lc.g, lc.b, 1.0)
	draw_set_transform(sp.floor(), rot, Vector2.ONE / z)
	# the tray: a plank on two little legs
	draw_rect(Rect2(-4, -4, 9, 1), Color(0.55, 0.38, 0.22) * lit)
	draw_rect(Rect2(-4, -3, 9, 1), Color(0.33, 0.21, 0.12) * lit)
	draw_rect(Rect2(-3, -2, 1, 2), Color(0.3, 0.19, 0.1) * lit)
	draw_rect(Rect2(3, -2, 1, 2), Color(0.3, 0.19, 0.1) * lit)
	var shown := 0
	for key in st.out:
		var n := int(st.out[key])
		var k := String(key)
		var col := Color(1.0, 0.85, 0.4)
		var bottle := false
		if k.begins_with("m"):
			col = Defs.COLOR[int(k.substr(1))]
		elif k == "potion":
			col = Color(0.9, 0.25, 0.3)
			bottle = true
		elif Defs.DRAUGHTS.has(k):
			col = Defs.DRAUGHTS[k]["col"]
			bottle = true
		for q in n:
			if shown >= 8:
				break
			var cx := -4 + (shown % 4) * 2 + (1 if bottle else 0)
			var row := shown / 4
			if bottle:
				draw_rect(Rect2(cx, -7 - row * 3, 1, 2), col * lit)
				draw_rect(Rect2(cx, -8 - row * 3, 1, 1), Color(0.5, 0.35, 0.2) * lit)
			else:
				draw_rect(Rect2(cx, -5 - row * 2, 2, 1), col * lit)
				draw_rect(Rect2(cx, -5 - row * 2, 1, 1), col.lightened(0.35) * lit)
			shown += 1
	# a glint now and then, so it catches the eye
	if (int(game.frame) / 8) % 12 == 0:
		draw_rect(Rect2(-3, -6 - ((shown - 1) / 4) * 2, 1, 1), Color(1, 1, 0.9, 0.9))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _draw_stations() -> void:
	for st in game.workshops.here_list():
		var ssp: Vector2 = game.world_to_screen(st.pos)
		if ssp.x < -30 or ssp.y < -30 or ssp.x > game.VW + 30 or ssp.y > game.VH + 30:
			continue
		var key: String = "st_" + st.kind
		if not tex.has(key):
			var fr: Dictionary = WorkshopArt.frames(st.kind)
			_make_tex(key, fr["body"])
			_make_tex(key + "_fire0", fr["fire0"])
			_make_tex(key + "_fire1", fr["fire1"])
			if fr["fill"] != null:
				_make_tex(key + "_fill", fr["fill"])
				# (user, 25 Nov: "the still's jar filling"): the jar's liquid at four levels, from the bottom up
				var fimg: Image = fr["fill"]
				var fy0 := fimg.get_height()
				var fy1 := -1
				for fy in fimg.get_height():
					for fx in fimg.get_width():
						if fimg.get_pixel(fx, fy).a > 0.05:
							fy0 = mini(fy0, fy)
							fy1 = maxi(fy1, fy)
				for lv in range(1, 5):
					var li: Image = fimg.duplicate()
					var cut := fy1 + 1 - int(ceilf(float(fy1 + 1 - fy0) * float(lv) / 4.0))
					for fy2 in cut:
						for fx2 in li.get_width():
							li.set_pixel(fx2, fy2, Color(0, 0, 0, 0))
					_make_tex(key + "_fill%d" % lv, li)
			# (user, 25 Nov: "ore glowing in the kiln's mouth"): a glowing lump where its fire burns lowest
			var fimg2: Image = fr["fire0"]
			var ore := Image.create(fimg2.get_width(), fimg2.get_height(), false, Image.FORMAT_RGBA8)
			ore.fill(Color(0, 0, 0, 0))
			var by := -1
			var bx0 := 0
			var bx1 := 0
			for fy3 in range(fimg2.get_height() - 1, -1, -1):
				for fx3 in fimg2.get_width():
					if fimg2.get_pixel(fx3, fy3).a > 0.3:
						if by < 0:
							by = fy3
							bx0 = fx3
						bx1 = fx3
				if by >= 0:
					break
			if by >= 0:
				var cx := (bx0 + bx1) / 2
				for ox in range(-1, 2):
					for oy in range(0, 2):
						var px2 := cx + ox
						var py2 := by - oy
						if px2 >= 0 and px2 < ore.get_width() and py2 >= 0:
							ore.set_pixel(px2, py2, Color(1, 1, 1, 1.0 if oy == 0 or ox == 0 else 0.7))
			_make_tex(key + "_ore", ore)
		var fl: bool = st.facing < 0
		_sprite(key, st.pos, fl, false, st.h, true, 1.0, 1.0, Color(1, 1, 1), true)
		var wmat := _working_mat(st)
		var fill_col := Color(0, 0, 0, 0)
		if st.kind == "still":
			var pr: Dictionary = Defs.process_by_id(st.cur)
			var it := String(pr.get("item", ""))
			if Defs.DRAUGHTS.has(it):
				fill_col = Defs.DRAUGHTS[it]["col"]
			elif it == "potion":
				fill_col = Color(0.9, 0.25, 0.3)
			elif int(st.store.get(Defs.WATER, 0)) > 0:
				fill_col = Color(0.35, 0.55, 0.95)
			if fill_col.a > 0.0 and tex.has(key + "_fill1"):
				# (the jar fills as the batch is worked: a little water in it to start)
				var pr2: Dictionary = Defs.process_by_id(st.cur)
				var lv2 := 1
				if not pr2.is_empty():
					lv2 = clampi(1 + int(4.0 * st.prog / maxf(1.0, float(pr2["ticks"]))), 1, 4)
				_sprite(key + "_fill%d" % lv2, st.pos, fl, false, st.h, true, 0.85, 1.0, fill_col * (0.7 + 0.5 * st.heat), true, 0.0, st.heat > 0.3)
		# what it's working glows in its mouth, hotter as it heats, and tints the flame toward its own colour
		var fire_tint := Color(1.3, 1.2, 1.1)
		if wmat > 0 and st.kind != "still":
			var mc: Color = Defs.COLOR[wmat]
			var hot := mc.lerp(Color(1.0, 0.6, 0.25), 0.55 * st.heat)
			_sprite(key + "_ore", st.pos, fl, false, st.h, true, 1.0, 1.0, hot * (0.8 + 0.9 * st.heat), true, 0.0, st.heat > 0.15)
			fire_tint = fire_tint.lerp(Color(mc.r * 1.4, mc.g * 1.4, mc.b * 1.4), 0.3)
		if st.heat > 0.02:
			var fk := "%s_fire%d" % [key, (int(game.frame) / 6 + int(absf(st.pos.x))) % 2]
			var fa: float = clampf(st.heat * 1.3, 0.2, 1.0) if st.lit else st.heat
			_sprite(fk, st.pos, fl, false, st.h, true, fa, 1.0, fire_tint, true, 0.0, true)
		_draw_tray(st)

