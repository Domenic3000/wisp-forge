## Cutscenes (28 Nov; user: "maybe we can start working in cutscenes and a story ... some kind of story and build up
## with a big bad to drive the player through the game"; chose both kinds, short and skippable). A scene is a list of
## steps, played while the world waits (main state "scene"):
##   {"panel": name, "text": caption}           an illustrated panel (story_art.gd) over black, its caption typed out
##   {"say": who, "text": words, "at": pos}     in the world, letterboxed: a speech bubble over the speaker ("wisp",
##                                              "you", or a world point "at"), the camera easing to "cam" (or the
##                                              speaker); style "ember" for the keepers and Vulkhar
##   {"wait": frames, "cam": pos}               a held shot
## Any click, Space, Enter or F finishes the words or goes on; Esc skips the whole scene. A step also goes on by
## itself once its words have been up long enough to read. story.gd says what plays when.
extends CanvasLayer

const PixelFont := preload("res://scripts/pixel_font.gd")
const StoryArt := preload("res://scripts/story_art.gd")
const Speech := preload("res://scripts/speech.gd")

var game
var view: Control
var steps: Array = []
var at := 0
var t := 0
var active := false
var name_now := ""
var bars := 0.0               # the letterbox, 0..1
var shown := 0.0              # a panel's caption: letters typed
var on_done = null            # a Callable, or null
var _tex := {}                # panel name -> ImageTexture
var _cam0 := Vector2.ZERO
var _was_hud := true
var stats := {"played": [], "skipped": 0, "steps": 0}

func _init(g) -> void:
	game = g
	layer = 40
	view = Control.new()
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	view.draw.connect(_draw_view)
	add_child(view)
	visible = false

## start a scene (another already playing is ended first, its on_done run)
func play(scene_name: String, list: Array, done = null) -> void:
	if active:
		_finish()
	if list.is_empty():
		if done != null:
			(done as Callable).call()
		return
	steps = list
	name_now = scene_name
	at = 0
	t = 0
	shown = 0.0
	bars = 0.0
	on_done = done
	active = true
	visible = true
	_cam0 = game.cam_c
	stats["played"].append(scene_name)
	if game.state != "scene":
		game.state = "scene"
	_was_hud = game.ui.hud.visible
	game.ui.hud.visible = false
	_begin_step()

func step() -> Dictionary:
	return steps[at] if active and at < steps.size() else {}

func is_panel() -> bool:
	return step().has("panel")

func _begin_step() -> void:
	t = 0
	shown = 0.0
	stats["steps"] += 1
	var s := step()
	if s.has("panel") and not _tex.has(String(s["panel"])):
		_tex[String(s["panel"])] = ImageTexture.create_from_image(StoryArt.panel(String(s["panel"])))
	if s.has("say"):
		game.audio.play("ui_click", null, 0.25)

## where a speaker is in the world
func _speaker_pos(s: Dictionary) -> Vector2:
	if s.has("at"):
		return s["at"]
	match String(s.get("say", "")):
		"wisp": return game.wisp
		"you": return game.player.pos
	return game.player.pos

func _text_len(s: Dictionary) -> int:
	return String(s.get("text", "")).length()

## is this step's text all out?
func _typed(s: Dictionary) -> bool:
	if s.has("panel"):
		return shown >= float(_text_len(s))
	if s.has("say"):
		return not game.speech.typing(_key())
	return true

func _key() -> String:
	return "scene:%s:%d" % [name_now, at]

## how long a step stays up once its words are out (frames): long enough to read them
func _hold(s: Dictionary) -> int:
	if s.has("wait"):
		return int(s["wait"])
	return 90 + int(float(_text_len(s)) * 2.4)

## every frame while a scene plays (main _process, state "scene")
func tick() -> void:
	if not active:
		return
	t += 1
	var s := step()
	bars = minf(1.0, bars + 0.08)
	if s.has("panel"):
		if t > 18:
			shown = minf(float(_text_len(s)), shown + 0.9)
	else:
		# the camera eases to the shot: the speaker, or the step's own "cam"
		var target: Vector2 = s.get("cam", _speaker_pos(s) if s.has("say") else game.cam_c)
		game.cam_c = game.cam_c.lerp(target, 0.07)
		# the wisp drifts to beside you while it speaks
		if String(s.get("say", "")) == "wisp" and not s.has("at"):
			var want: Vector2 = game.player.pos + game.basis_r(atan2(game.player.pos.y, game.player.pos.x)) * 14.0 - game.basis_d(atan2(game.player.pos.y, game.player.pos.x)) * 18.0
			game.wisp = game.wisp.lerp(want, 0.06)
	if _typed(s):
		if t > _hold(s) + (0 if s.has("wait") else 30):
			_next()
	view.queue_redraw()

func _next() -> void:
	at += 1
	if at >= steps.size():
		_finish()
		return
	_begin_step()

func _finish() -> void:
	active = false
	visible = false
	steps = []
	game.ui.hud.visible = _was_hud
	if game.state == "scene":
		game.state = "play"
	var done = on_done
	on_done = null
	if done != null:
		(done as Callable).call()

## the bubbles to draw in the world now (overlay.gd): [world point, text, alpha, key, style, pitch]
func bubbles() -> Array:
	var s := step()
	if not s.has("say"):
		return []
	var style: int = Speech.WISP if String(s["say"]) == "wisp" else (Speech.EMBER if String(s.get("style", "")) == "ember" else Speech.SPEECH)
	var p := _speaker_pos(s)
	var lift: float = float(s.get("lift", 0.0))
	return [[p - game.basis_d(atan2(p.y, p.x)) * lift, String(s["text"]), 1.0, _key(), style, float(s.get("pitch", 1.0))]]

## a click, Space, Enter or F: the words all at once, or on; Esc: the whole scene skipped
func key(k: int) -> void:
	if not active:
		return
	if k == KEY_ESCAPE:
		stats["skipped"] += 1
		_finish()
		return
	if k == KEY_SPACE or k == KEY_ENTER or k == KEY_KP_ENTER or game.key_is(k, "interact") or game.key_is(k, "jump"):
		advance()

func advance() -> void:
	if not active:
		return
	var s := step()
	if not _typed(s):
		if s.has("panel"):
			shown = float(_text_len(s))
		elif game.speech.st.has(_key()):
			game.speech.st[_key()]["shown"] = float(_text_len(s))
		return
	_next()

# ---------------------------------------------------------------- drawing ---
## (28 Nov; user: "in the cutscene at the beggining the text goes off the screen at the bottom though. it should not
## go off the screen for any resolution"): the panel's layout is worked out from the screen each frame: the caption
## wrapped to the width first, its type made smaller until it takes at most a third of the height, then the picture
## as big as fits in what's left (whole pixels when it's at least its own size), all of it between the margins.
func _draw_view() -> void:
	if not active:
		return
	var vs: Vector2 = view.get_viewport_rect().size
	var f: Font = PixelFont.make()
	var s := step()
	var u0: int = maxi(1, int(game.ui.U))
	if s.has("panel"):
		view.draw_rect(Rect2(Vector2.ZERO, vs), Color(0.0, 0.0, 0.0))
		var lay := _layout(vs, f)
		var a := clampf(float(t) / 18.0, 0.0, 1.0)
		var tex: Texture2D = _tex.get(String(s["panel"]))
		var pr: Rect2 = lay["pic"]
		if tex != null and pr.size.x > 0.0:
			view.draw_texture_rect(tex, pr, false, Color(1, 1, 1, a))
			var fw := maxf(1.0, floorf(float(lay["k"])))
			view.draw_rect(Rect2(pr.position - Vector2(fw, fw), pr.size + Vector2(fw, fw) * 2.0), Color(0.55, 0.6, 0.85, 0.5 * a), false, fw)
		_caption(f, int(lay["fs"]), lay["lines"], int(shown), vs.x * 0.5, float(lay["top"]), float(lay["line_h"]), a)
	else:
		var bh := roundf(vs.y * 0.11 * bars)
		view.draw_rect(Rect2(0, 0, vs.x, bh), Color(0, 0, 0))
		view.draw_rect(Rect2(0, vs.y - bh, vs.x, bh), Color(0, 0, 0))
	var hint := "%s: next    Esc: skip" % game.key_label("interact")
	var hfs := PixelFont.SIZE * u0
	var hs := f.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, hfs)
	view.draw_string(f, Vector2(vs.x - hs.x - 10.0 * float(u0), vs.y - 8.0 * float(u0)), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, hfs, Color(0.6, 0.62, 0.75, 0.7))

## a panel's layout on a screen of size vs: {lines, fs, line_h, top (the caption's), bottom (where it ends), pic
## (the picture's rect, empty if there's no room), k (its scale)}
func _layout(vs: Vector2, f: Font, text := "") -> Dictionary:
	var full := text if text != "" else String(step().get("text", ""))
	var u0: int = maxi(1, int(game.ui.U))
	var maxw := vs.x * 0.8
	# the caption's type: a size up from the HUD's where there's room, smaller until it fits
	var cu := u0 + 1
	var lines := _wrap(f, full, PixelFont.SIZE * cu, maxw)
	while cu > 1 and (float(lines.size()) * float(PixelFont.SIZE * cu) * 1.5 > vs.y * 0.32 or _widest(f, lines, PixelFont.SIZE * cu) > vs.x * 0.94):
		cu -= 1
		lines = _wrap(f, full, PixelFont.SIZE * cu, maxw)
	var fs := PixelFont.SIZE * cu
	var line_h := float(fs) * 1.5
	var cap_h := float(lines.size()) * line_h
	var margin := maxf(6.0, vs.y * 0.035)
	var bottom := vs.y - float(PixelFont.SIZE * u0) - margin * 1.5       # (above the hint's line)
	var avail := bottom - cap_h - margin * 3.0
	var pic := Rect2()
	var k := 0.0
	if avail > 20.0:
		k = minf(vs.x * 0.86 / float(StoryArt.W), avail / float(StoryArt.H))
		if k >= 1.0:
			k = floorf(k)
		var sz := Vector2(StoryArt.W, StoryArt.H) * k
		pic = Rect2(Vector2(roundf((vs.x - sz.x) * 0.5), roundf(margin + maxf(0.0, (avail - sz.y) * 0.5))), sz)
	var top := minf((pic.end.y if pic.size.x > 0.0 else margin) + margin * 1.5, bottom - cap_h - margin * 0.5)
	top = maxf(top, margin)
	var widest := 0.0
	for ln in lines:
		widest = maxf(widest, f.get_string_size(String(ln), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
	return {"lines": lines, "fs": fs, "line_h": line_h, "top": top, "bottom": top + cap_h, "pic": pic, "k": k, "wide": widest,
		"floor": vs.y - float(PixelFont.SIZE * u0) - margin * 1.5}

## the words of `text` in lines no wider than `maxw` (a word too long for a line on its own gets one to itself)
func _wrap(f: Font, text: String, fs: int, maxw: float) -> Array:
	var lines := []
	var cur := ""
	for word in text.split(" "):
		var tryl: String = word if cur == "" else cur + " " + word
		if f.get_string_size(tryl, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > maxw and cur != "":
			lines.append(cur)
			cur = word
		else:
			cur = tryl
	if cur != "":
		lines.append(cur)
	return lines

func _widest(f: Font, lines: Array, fs: int) -> float:
	var w := 0.0
	for ln in lines:
		w = maxf(w, f.get_string_size(String(ln), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
	return w

## a caption laid out in `lines` (from the whole text, so they don't jump as it types), centred on `cx`, its first
## line's top at `top`; only the first `n` letters shown
func _caption(f: Font, fs: int, lines: Array, n: int, cx: float, top: float, line_h: float, a: float) -> void:
	var left := n
	var y := top
	for ln in lines:
		var line: String = ln
		var part: String = line.substr(0, maxi(0, left))
		left -= line.length() + 1
		var w := f.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var x := roundf(cx - w * 0.5)
		view.draw_string(f, Vector2(x + 1, y + fs + 1), part, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0, 0, 0, a))
		view.draw_string(f, Vector2(x, y + fs), part, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.86, 0.9, 1.0, a))
		y += line_h
		if left <= 0:
			break

## where the panel's caption ends on screen, and the screen's height (for the test)
func caption_bottom() -> float:
	if not step().has("panel"):
		return 0.0
	return float(_layout(view.get_viewport_rect().size, PixelFont.make())["bottom"])
