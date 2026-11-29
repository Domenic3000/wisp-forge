# The Vine Viper's frames (28 Nov; the user's own 24 x 16 sheet, right-facing, its own outline, art/references/foes/viper):
# rows idle 2, crawl 4, wind-up 2, lunge 1, spit 1, sleep 1, recover 1, swallow 1. Emitted as Defs.SPRITES entries
# viper (idle 1), viper_i2, viper_c1..4, viper_w1..2, viper_l, viper_sp, viper_s, viper_r, viper_sw (overlay `_viper_frame`).
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/viper/vine_viper_sheet_96x128.png').convert('RGBA')
ROWS = [(['viper', 'viper_i2'], 0), (['viper_c1', 'viper_c2', 'viper_c3', 'viper_c4'], 1), (['viper_w1', 'viper_w2'], 2),
        (['viper_l'], 3), (['viper_sp'], 4), (['viper_s'], 5), (['viper_r'], 6), (['viper_sw'], 7)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Vine Viper, the user\'s own (28 Nov: 24 x 16, a ground crawler; overlay `_viper_frame`)\n'
for keys, r in ROWS:
    for c, key in enumerate(keys):
        fr = im.crop((c * 24, r * 16, c * 24 + 24, r * 16 + 16))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(24)) for y in range(16)]
        txt += '\t"%s": {"own_outline": true, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/viper/viper_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
