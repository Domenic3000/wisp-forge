# The Meadow Hare's frames (29 Nov; the user's own 64 x 60 sheet of 16 x 12 frames, right-facing, its own outline,
# art/references/foes/hare): rows idle 2, hop 4, graze 2, alert 1, rest 2. Emitted as Defs.SPRITES entries hare (idle 1),
# hare_i2, hare_h1..4, hare_g1..2, hare_a, hare_r1..2, every frame "gap": 0 (the cell's bottom row is the ground: the
# third hop frame is drawn in the air). The Snow Hare is the same frames in its own colours (snowhare_*), its fur, belly,
# markings and outline swapped for defs.gd's snowhare body colours (overlay `_grazer_frame`).
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/hare/hare_sheet_64x60.png').convert('RGBA')
ROWS = [(['', '_i2'], 0), (['_h1', '_h2', '_h3', '_h4'], 1), (['_g1', '_g2'], 2), (['_a'], 3), (['_r1', '_r2'], 4)]
# the user's five colours by what they are, and the Snow Hare's for each (defs.gd snowhare body: base, belly, accent, dark)
ROLE = {(42, 32, 24): 'a', (154, 122, 88): 'c', (106, 80, 56): 'b', (232, 220, 200): 'd', (17, 16, 14): 'e'}
PALS = {'hare': {'a': '#2a2018', 'b': '#6a5038', 'c': '#9a7a58', 'd': '#e8dcc8', 'e': '#11100e'},
        'snowhare': {'a': '#4a5460', 'b': '#a8b4c0', 'c': '#e8eef2', 'd': '#ffffff', 'e': '#1a1a1a'}}
txt = ''
for n, pal in PALS.items():
    ps = ', '.join('"%s": "%s"' % kv for kv in sorted(pal.items()))
    txt += '\t# the %s, the user\'s own (29 Nov: 16 x 12%s; overlay `_grazer_frame`)\n' % (
        'Meadow Hare' if n == 'hare' else 'Snow Hare', '' if n == 'hare' else ', the Meadow Hare\'s frames in its colours')
    for sufs, r in ROWS:
        for c, suf in enumerate(sufs):
            fr = im.crop((c * 16, r * 12, c * 16 + 16, r * 12 + 12))
            rows = [''.join(ROLE[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(16)) for y in range(12)]
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (n, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % ps
open('/home/claude/wisp-forge/art/work/foes/hare/hare_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
