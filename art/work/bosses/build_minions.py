# The guardians' summoned creatures, the user's own (30 Nov, "Guardian_Sheets"): each sheet's cells to Defs.SPRITES entries
# under the names its frame family reads (overlay `_hopper_frame`, `_charger_frame`, `_bird_frame`), a cell given several
# names where the family wants a frame the sheet doesn't have (a croak from the idle, a perch from the wingbeat).
# python3 build_minions.py -> minions_sprites.txt
from PIL import Image
R = '/home/claude/wisp-forge/art/references/bosses/guardians2/'
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
# name: (sheet folder, cell w, cell h, {suffix: (row, col)})
SETS = {
	"salthopper": ("salt_hopper", 20, 16, {"": (0, 0), "_i2": (0, 1), "_c": (1, 0), "_h1": (1, 1), "_h2": (1, 2),
		"_k1": (0, 0), "_k2": (0, 1), "_m": (0, 1), "_s": (0, 0)}),
	"mirecroc": ("mire_croc", 40, 16, {"": (0, 0), "_i2": (0, 1), "_w1": (1, 0), "_w2": (1, 1), "_w3": (1, 2), "_w4": (1, 3),
		"_wu": (2, 0), "_c1": (1, 0), "_c2": (1, 1), "_c3": (1, 2), "_c4": (1, 3), "_r": (2, 1), "_l": (2, 1), "_s": (0, 0)}),
	"reefeel": ("reef_eel", 32, 16, {"": (0, 0), "_i2": (0, 1), "_w1": (1, 0), "_w2": (1, 1), "_w3": (1, 2), "_w4": (1, 3),
		"_wu": (2, 0), "_c1": (1, 0), "_c2": (1, 1), "_c3": (1, 2), "_c4": (1, 3), "_r": (2, 1), "_l": (2, 1), "_s": (0, 0)}),
	"kelpserpent": ("kelp_serpent", 32, 16, {"": (0, 0), "_i2": (0, 1), "_w1": (1, 0), "_w2": (1, 1), "_w3": (1, 2), "_w4": (1, 3),
		"_wu": (2, 0), "_c1": (1, 0), "_c2": (1, 1), "_c3": (1, 2), "_c4": (1, 3), "_r": (2, 1), "_l": (2, 1), "_s": (0, 0)}),
	"bumblewing": ("bumblewing", 16, 14, {"": (0, 0), "_f2": (0, 1), "_f3": (0, 2), "_f4": (0, 3), "_w1": (1, 0), "_w2": (1, 0),
		"_d1": (1, 1), "_d2": (1, 1), "_p1": (0, 0), "_p2": (0, 2), "_s1": (0, 0), "_s2": (0, 0)}),
}
txt = ''
for name, (folder, W, H, m) in SETS.items():
	im = Image.open(R + folder + '/sheet.png').convert('RGBA')
	cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
	ch = {c: L[i] for i, c in enumerate(cols)}
	pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
	txt += '\t# %s, the user\'s own (30 Nov, Guardian_Sheets: %d x %d; art/work/bosses/build_minions.py)\n' % (name, W, H)
	for suf, (r, c) in m.items():
		fr = im.crop((c * W, r * H, c * W + W, r * H + H))
		rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(W)) for y in range(H)]
		assert any(p != '.' for r2 in rows for p in r2), (name, suf)
		txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (name, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/bosses/minions_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'sprites')
