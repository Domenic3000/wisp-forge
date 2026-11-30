extends RefCounted
## A crypt warden's frames (30 Nov, the user's Fallen Keepers, keeper_sprites.gd): its build's poses coloured in its
## crypt's palette (bone, shade, rot or ember), the accent slots (eyes, runes, weapon edges) in the biome's accent by
## the user's rule (shadow 0.54 of it, light 0.45 of it plus 0.55 of white). Image per "<action><n>".

const SPR := preload("res://scripts/keeper_sprites.gd")

static func palette(crypt: String, accent: Color) -> Array:
	var cols := []
	for h in SPR.CRYPTS.get(crypt, SPR.CRYPTS["bone"]):
		cols.append(Color.html(String(h)))
	var c8 := [accent.r8, accent.g8, accent.b8]
	var sh := Color8(int(floorf(0.54 * c8[0] + 0.5)), int(floorf(0.54 * c8[1] + 0.5)), int(floorf(0.54 * c8[2] + 0.5)))
	var li := Color8(int(floorf(0.45 * c8[0] + 140.25 + 0.5)), int(floorf(0.45 * c8[1] + 140.25 + 0.5)), int(floorf(0.45 * c8[2] + 140.25 + 0.5)))
	cols[14] = sh
	cols[15] = Color8(c8[0], c8[1], c8[2])
	cols[16] = li
	return cols

## the Sentinel's thrown spear in a crypt's colours and accent (the user's own, 16 x 5, its head to the right)
static func spear(crypt: String, accent: Color) -> Image:
	var pal := palette(crypt, accent)
	var rows: Array = SPR.SPEAR
	var img := Image.create(String(rows[0]).length() + 2, rows.size() + 2, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in rows.size():
		var line: String = rows[y]
		for x in line.length():
			var ch := line.unicode_at(x)
			if ch != 46:
				img.set_pixel(x + 1, y + 1, pal[ch - 97])
	return img

static func frames(build: String, crypt: String, accent: Color) -> Dictionary:
	var pal := palette(crypt, accent)
	var poses: Dictionary = SPR.BUILDS[build]
	var out := {}
	for pk in poses:
		var rows: Array = poses[pk]
		var img := Image.create(String(rows[0]).length(), rows.size(), false, Image.FORMAT_RGBA8)
		img.fill(Color(0, 0, 0, 0))
		for y in rows.size():
			var line: String = rows[y]
			for x in line.length():
				var ch := line.unicode_at(x)
				if ch != 46:                       # (".")
					img.set_pixel(x, y, pal[ch - 97])
		out[pk] = img
	return out
