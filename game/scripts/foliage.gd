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

## (placeholder plants until the user's batch 1 art: drawn by Claude, 29 Nov, only so the system can be built and
## tested; the user's own replace them)
const PLANTS := [
	{"id": "ph_tuft_a", "set": "forest", "weight": 3, "pal": {"g": "#3f8a35", "h": "#5aa843", "d": "#2c6528"}, "rows": [
		"..h..h.",
		"h.g.hg.",
		"g.gdg.h",
		".dgdgg.",
	]},
	{"id": "ph_tuft_b", "set": "forest", "weight": 3, "pal": {"g": "#3f8a35", "h": "#5aa843", "d": "#2c6528"}, "rows": [
		"...h...",
		".h.g..h",
		".g.gh.g",
		"hgdgg.g",
		"dgdgdgd",
	]},
	{"id": "ph_tuft_tall", "set": "forest", "weight": 2, "pal": {"g": "#3f8a35", "h": "#5aa843", "d": "#2c6528"}, "rows": [
		"....h..",
		"..h.g..",
		"..g.g.h",
		"h.g.gdg",
		"g.gdg.g",
		".dgdgg.",
		"..dgd..",
	]},
	{"id": "ph_flower_red", "set": "forest", "weight": 1, "pal": {"r": "#d8443a", "y": "#f2c94c", "g": "#3f8a35", "d": "#2c6528"}, "rows": [
		".r.",
		"ryr",
		".r.",
		".g.",
		"dg.",
		".gd",
	]},
	{"id": "ph_flower_white", "set": "forest", "weight": 1, "pal": {"w": "#ece9e0", "y": "#f2c94c", "g": "#3f8a35", "d": "#2c6528"}, "rows": [
		"w.w",
		".y.",
		"w.w",
		".g.",
		".gd",
	]},
	{"id": "ph_bush", "set": "forest", "weight": 2, "pal": {"g": "#3f8a35", "h": "#5aa843", "d": "#2c6528", "k": "#1f4a1e"}, "rows": [
		"...hhgh...",
		"..hgghgg..",
		".hggdgghg.",
		"hggdggdgdg",
		"gdgkdgkdgd",
		".dkdkdkdk.",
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
## pixel's place in FOL_PX << 16), FOL_PX (four palette indices a word, row by row from the top), and the sets:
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
	var px := []
	for p in PLANTS:
		var rows: Array = p["rows"]
		var h := rows.size()
		var w := String(rows[0]).length()
		dims.append(str(w | (h << 8) | (px.size() << 16)) + "u")
		for y in h:
			var r: String = rows[y]
			for x in w:
				var ch := r.substr(x, 1)
				px.append(0 if ch == "." or not p["pal"].has(ch) else _index_of(String(p["pal"][ch]), pal))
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
