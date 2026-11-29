# The Frost Wolf's frames (29 Nov; the user's own 116 x 96 sheet of 29 x 16 frames, right-facing, its own outline,
# art/references/foes/wolf): the Cave Crawler's rows, idle 2, walk (a trot) 4, wind-up 1, charge (a gallop) 4,
# recover 1, sleep 1. Emitted as Defs.SPRITES entries frostwolf (idle 1), _i2, _w1..4, _wu, _c1..4, _r, _s, every frame
# "gap": 0 (the cell's bottom row is the ground; the third gallop frame is drawn in the air). overlay `_charger_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/wolf/frost_wolf_sheet_116x96.png').convert('RGBA')
ROWS = [(['', '_i2'], 0), (['_w1', '_w2', '_w3', '_w4'], 1), (['_wu'], 2), (['_c1', '_c2', '_c3', '_c4'], 3), (['_r'], 4), (['_s'], 5)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Frost Wolf, the user\'s own (29 Nov: 29 x 16; overlay `_charger_frame`)\n'
for sufs, r in ROWS:
    for c, suf in enumerate(sufs):
        fr = im.crop((c * 29, r * 16, c * 29 + 29, r * 16 + 16))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(29)) for y in range(16)]
        txt += '\t"frostwolf%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/wolf/wolf_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
