extends RefCounted
## Drawn foliage (29 Nov; user: "can we do some foliage for the first areas too maybe we can do them in batches with
## animations", then "Both" to real cells that sway plus a few animated sprite plants, starting with the starting areas
## and working deeper). Each plant here is pixel art: gen.comp grows it as background cells of FOLIAGE (Defs), each
## cell keeping its colour (an index into the shared palette) and its height above its plant's foot, so render.comp
## draws it in the art's own colours and sways it in the wind. docs/generation.md "Drawn foliage" has the rest.
##
## A plant: "set" (which ground it grows in, `SETS`), "weight" (how often among its set), "rows" (top to bottom, the
## bottom row stands on the ground; "." is empty) and "pal" (each letter's colour). Every colour of every plant goes
## into one palette of at most 63 (index 0 is empty), shared by all the batches.

## flora type (Defs.BIOMES "flora") -> the set its undergrowth is drawn from, and how thickly it grows (the share of
## 6-cell slots along the ground that hold a plant)
const SETS := {
	1: {"set": "forest", "dens": 0.55},
}

## Batch 1 (29 Nov): the user's "forest_foliage_batch_1" (art/references/foliage; art/work/foliage/build_batch1.py
## writes these). A still plant: "still" holds it still (no sway), "wood" makes it FOLIWOOD (a stump, a log: wood when
## dug or burnt). An animated plant: "frames" (four, the same size), "anim" how it plays (render.comp `folAnimPx`:
## "day" opens with the daylight, "brush" lets its seeds go as the mage comes by and holds the spent head, "loop"
## pulses), "ticks" a frame for "loop", "root" its root's column; it grows as FOLIANIM cells over every pixel any
## frame uses, each cell keeping where in the picture it is, and draws the frame of the moment.
const PLANTS := [
	{"id": "grass_01", "set": "forest", "weight": 4, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"..c..",
		"b.d.c",
		".bcb.",
	]},
	{"id": "grass_02", "set": "forest", "weight": 4, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		".....d.",
		"..c..c.",
		"b.d.dc.",
		".bdccb.",
		"..bcb..",
	]},
	{"id": "grass_03", "set": "forest", "weight": 3, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"....d....",
		".c..c..d.",
		".d..cd.c.",
		"..c.cc.c.",
		"b.cdccdc.",
		".bbcccb..",
		"...bcb...",
	]},
	{"id": "grass_04", "set": "forest", "weight": 3, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"......dd",
		"...dccc.",
		".d.cc.cd",
		".cdccdc.",
		"bbcccb..",
		"..bcb...",
	]},
	{"id": "fern_01", "set": "forest", "weight": 2, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"..dd..dd.",
		".dcb.dc.d",
		"dc.cdc.cb",
		"b..dcd..b",
		"..bcdcb..",
		"...bcb...",
		"....b....",
	]},
	{"id": "fern_02", "set": "forest", "weight": 2, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"......dd.",
		"....dcd..",
		"..ddc....",
		".dc.c.d..",
		".c.dcdd..",
		"bbcbcbccb",
		"....b....",
	]},
	{"id": "bush_small", "set": "forest", "weight": 2, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "e": "#b5cd78"}, "rows": [
		"...ccc...",
		".bcdddcb.",
		"bcdeeddcb",
		"bccddcccb",
		".bbcccb..",
		"...bab...",
	]},
	{"id": "bush_medium", "set": "forest", "weight": 1.5, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "e": "#b5cd78"}, "rows": [
		"....bcc......",
		"..bcdddc.....",
		".bcdeeddcb...",
		"bcddddcccccb.",
		"bccddccddddcb",
		"bbccccdeeddcb",
		".bbccccddccb.",
		"...bbcccb....",
		".....bab.....",
	]},
	{"id": "bush_large", "set": "forest", "weight": 0.8, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "e": "#b5cd78"}, "rows": [
		"......bcc........",
		"....bcdddc.......",
		"..bcddeeddc.bcc..",
		".bcdeeddddcbcddc.",
		"bcddddcccccdeedcb",
		"bccddcccdddddddcb",
		"bbcccccdeedddcccb",
		".bbcccddddcccccb.",
		"..bbcccccccccb...",
		"....bbbcccbbb....",
		".......bab.......",
	]},
	{"id": "wildflower_white", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "i": "#d2ad79", "j": "#f3e8ca"}, "rows": [
		".j.",
		"jij",
		".c.",
		"dcb",
		".b.",
	]},
	{"id": "wildflower_blue", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "m": "#699ed0"}, "rows": [
		"..m..",
		".mjm.",
		"..m..",
		"d.c.d",
		".ccb.",
		"..b..",
	]},
	{"id": "wildflower_coral", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "rows": [
		".lkl.",
		"kljlk",
		".klk.",
		"..c..",
		".dcb.",
		"..cd.",
		"..b..",
	]},
	{"id": "wildflower_purple", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "n": "#73558e", "o": "#b296cd"}, "rows": [
		".oo.",
		"nojn",
		".nn.",
		"..c.",
		"dccd",
		"..b.",
	]},
	{"id": "mushroom_01", "set": "forest", "weight": 0.8, "still": true, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "rows": [
		".ll.",
		"kljl",
		"..j.",
		".ij.",
	]},
	{"id": "mushroom_02", "set": "forest", "weight": 0.8, "still": true, "pal": {"h": "#a67b50", "i": "#d2ad79", "j": "#f3e8ca"}, "rows": [
		".ii.",
		"hihi",
		".jj.",
		"..i.",
	]},
	{"id": "stump", "set": "forest", "weight": 0.4, "still": true, "wood": true, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79"}, "rows": [
		"..hhhh...",
		".hiiiih..",
		"hiihhiihf",
		".fghhgf..",
		".fgfhgf..",
		".fgfhgf..",
		"fg.fgf.gf",
	]},
	{"id": "fallen_log", "set": "forest", "weight": 0.3, "still": true, "wood": true, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79"}, "rows": [
		"...bcdd........",
		"..bccdhhhhhhh..",
		".fghbccggghiih.",
		"fghhggghgghihih",
		"fggfggggfghiiih",
		".ffgggfggg.hhh.",
		"...ffggggff....",
	]},
	{"id": "daybloom", "set": "forest", "weight": 0.7, "anim": "day", "ticks": 15, "root": 4, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "frames": [
		[
			"....a....",
			"...ala...",
			"...kll...",
			"...klk...",
			"...bcb...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
		[
			"....a....",
			"...ala...",
			"..allla..",
			"..aklka..",
			"...bcb...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
		[
			"...ala...",
			"..allla..",
			".alljlla.",
			"..kljlk..",
			"...bcb...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			".al...la.",
			".lljjjll.",
			"..lljll..",
			"...klk...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
	]},
	{"id": "dandelion", "set": "forest", "weight": 0.7, "anim": "brush", "ticks": 30, "root": 6, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "f": "#493b2d", "h": "#a67b50", "i": "#d2ad79", "j": "#f3e8ca"}, "frames": [
		[
			".....iii.....",
			"....ijjji....",
			"...ijjjjji...",
			"...jjijijj...",
			"...ijjijji...",
			"....ijiji....",
			".....ihi.....",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
		[
			".....ii......",
			"....ijjj..jj.",
			"...ijjji..i..",
			"...jjji......",
			"...ijjii.....",
			"....ijih..jj.",
			".....ihi...i.",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
		[
			".......jj....",
			".......i...jj",
			"....ij.....i.",
			"...ijji......",
			"...ijihi.....",
			"....ihi...jj.",
			"......h....i.",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
		[
			".............",
			".............",
			".............",
			".............",
			".....ihi.....",
			".....hfi.....",
			"......h......",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
	]},
	{"id": "glow_bellflower", "set": "forest", "weight": 0.6, "anim": "loop", "ticks": 24, "root": 4, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "j": "#f3e8ca", "m": "#699ed0", "n": "#73558e", "o": "#b296cd"}, "frames": [
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..nmn.",
			"..c..mom.",
			"..c.nmmmn",
			"..c.nomon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..non.",
			"..c..mjm.",
			"..c.nommn",
			"..c.nooon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..non.",
			"..c..mjm.",
			"..c.njmjn",
			"..c.nooon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..nmn.",
			"..c..mom.",
			"..c.nmmjn",
			"..c.nooon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
	]},
]

## the shared palette: [Color] by index (0 empty), and each plant's pixels as palette indices
static func palette() -> Array:
	var pal := [Color(0, 0, 0)]
	var seen := {}
	for p in PLANTS:
		for ch in p["pal"]:
			var hx: String = String(p["pal"][ch]).to_lower()
			if not seen.has(hx):
				seen[hx] = pal.size()
				pal.append(Color.html(hx))
	return pal

static func _index_of(hx: String, pal: Array) -> int:
	var c := Color.html(hx)
	for k in range(1, pal.size()):
		if (pal[k] as Color).is_equal_approx(c):
			return k
	return 0

## GLSL for every shader (Defs.glsl_prefix): FOL_PAL (64 colours), FOL_N plants with FOL_DIM (w | h << 8 | the first
## pixel's place in FOL_PX << 16), FOL_FLAG (1 still, 2 wood, 4 animated, its play << 3 (0 day, 1 brush, 2 loop), its
## root's column << 8, ticks a frame << 16), FOL_ANIM (the animated plants, by their number in a FOLIANIM cell),
## FOL_PX (four palette indices a word, row by row from the top; an animated plant's four frames then their union), and
## the sets:
## FOL_SET_N, FOL_SET_FT (the flora type), FOL_SET_DENS, FOL_SET_A / FOL_SET_B (its plants: from, to in FOL_ITEM),
## FOL_ITEM (plant | its cumulative weight in 1/255ths << 8)
static func glsl() -> String:
	var pal := palette()
	var s := ""
	var pc := []
	for k in 64:
		var c: Color = pal[k] if k < pal.size() else Color(0, 0, 0)
		pc.append("vec3(%.4f, %.4f, %.4f)" % [c.r, c.g, c.b])
	s += "const vec3 FOL_PAL[64] = vec3[64](%s);\n" % ", ".join(pc)
	var dims := []
	var flags := []
	var anims := []
	var px := []
	for pi in PLANTS.size():
		var p: Dictionary = PLANTS[pi]
		var frames: Array = p["frames"] if p.has("frames") else [p["rows"]]
		var h: int = (frames[0] as Array).size()
		var w := String(frames[0][0]).length()
		dims.append(str(w | (h << 8) | (px.size() << 16)) + "u")
		var fl := (1 if p.get("still", false) else 0) | (2 if p.get("wood", false) else 0)
		if p.has("frames"):
			fl |= 4 | ({"day": 0, "brush": 1, "loop": 2}[String(p["anim"])] << 3) | (int(p.get("root", w / 2)) << 8) | (int(p.get("ticks", 24)) << 16)
			anims.append(str(pi))
		flags.append(str(fl) + "u")
		# every frame, row by row from the top; an animated plant's fifth is where any frame has a pixel (its cells)
		var union := []
		union.resize(w * h)
		union.fill(0)
		for fr in frames:
			for y in h:
				var r: String = fr[y]
				for x in w:
					var ch := r.substr(x, 1)
					var v := 0 if ch == "." or not p["pal"].has(ch) else _index_of(String(p["pal"][ch]), pal)
					px.append(v)
					if v != 0:
						union[y * w + x] = v
		if p.has("frames"):
			px.append_array(union)
	var words := []
	for i in range(0, px.size(), 4):
		var v := 0
		for j in 4:
			if i + j < px.size():
				v |= int(px[i + j]) << (8 * j)
		words.append(str(v) + "u")
	if words.is_empty():
		words.append("0u")
	s += "#define FOL_N %d\n" % PLANTS.size()
	s += "const uint FOL_DIM[%d] = uint[%d](%s);\n" % [maxi(dims.size(), 1), maxi(dims.size(), 1), ", ".join(dims) if not dims.is_empty() else "0u"]
	s += "const uint FOL_FLAG[%d] = uint[%d](%s);\n" % [maxi(flags.size(), 1), maxi(flags.size(), 1), ", ".join(flags) if not flags.is_empty() else "0u"]
	s += "#define FOL_ANIM_N %d\n" % anims.size()
	s += "const int FOL_ANIM[%d] = int[%d](%s);\n" % [maxi(anims.size(), 1), maxi(anims.size(), 1), ", ".join(anims) if not anims.is_empty() else "0"]
	s += "const uint FOL_PX[%d] = uint[%d](%s);\n" % [words.size(), words.size(), ", ".join(words)]
	var fts := []
	var dens := []
	var a := []
	var b := []
	var items := []
	for ft in SETS:
		var st: Dictionary = SETS[ft]
		var mine := []
		var total := 0.0
		for i in PLANTS.size():
			if String(PLANTS[i]["set"]) == String(st["set"]):
				mine.append(i)
				total += float(PLANTS[i].get("weight", 1))
		if mine.is_empty():
			continue
		fts.append(str(ft))
		dens.append("%.3f" % float(st["dens"]))
		a.append(str(items.size()))
		var acc := 0.0
		for i in mine:
			acc += float(PLANTS[i].get("weight", 1))
			items.append(str(int(i) | (int(round(acc / total * 255.0)) << 8)) + "u")
		b.append(str(items.size()))
	s += "#define FOL_SET_N %d\n" % fts.size()
	var n := maxi(fts.size(), 1)
	s += "const int FOL_SET_FT[%d] = int[%d](%s);\n" % [n, n, ", ".join(fts) if not fts.is_empty() else "-1"]
	s += "const float FOL_SET_DENS[%d] = float[%d](%s);\n" % [n, n, ", ".join(dens) if not dens.is_empty() else "0.0"]
	s += "const int FOL_SET_A[%d] = int[%d](%s);\n" % [n, n, ", ".join(a) if not a.is_empty() else "0"]
	s += "const int FOL_SET_B[%d] = int[%d](%s);\n" % [n, n, ", ".join(b) if not b.is_empty() else "0"]
	var ni := maxi(items.size(), 1)
	s += "const uint FOL_ITEM[%d] = uint[%d](%s);\n" % [ni, ni, ", ".join(items) if not items.is_empty() else "0u"]
	return s
