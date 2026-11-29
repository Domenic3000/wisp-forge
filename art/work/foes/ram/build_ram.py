# The Rock Ram's frames (29 Nov; the user's own 104 x 160 sheet of 26 x 20 frames, right-facing, its own outline,
# art/references/foes/ram): idle 2, walk 4, graze 2, wind-up 2, charge 4, slam 2 (rearing, then the crash), recover 1,
# rest 2. Emitted as Defs.SPRITES entries ram (idle 1), ram_i2, _w1..4, _g1..2, _wu, _wu2, _c1..4, _sl1..2, _r, _s,
# _s2, every frame "gap": 0 (all of them stand on the cell's bottom row). overlay `_charger_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/ram/rock_ram_sheet_104x160.png').convert('RGBA')
ROWS = [(['', '_i2'], 0), (['_w1', '_w2', '_w3', '_w4'], 1), (['_g1', '_g2'], 2), (['_wu', '_wu2'], 3),
        (['_c1', '_c2', '_c3', '_c4'], 4), (['_sl1', '_sl2'], 5), (['_r'], 6), (['_s', '_s2'], 7)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Rock Ram, the user\'s own (29 Nov: 26 x 20; overlay `_charger_frame`)\n'
for sufs, r in ROWS:
    for c, suf in enumerate(sufs):
        fr = im.crop((c * 26, r * 20, c * 26 + 26, r * 20 + 20))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(26)) for y in range(20)]
        txt += '\t"ram%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/ram/ram_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
