# The Cave Crawler's frames (29 Nov; the user's own 120 x 66 sheet of 30 x 11 frames, right-facing, its own outline,
# art/references/foes/crawler): rows idle 2, walk 4, wind-up 1, charge 4, recover 1, sleep 1 (its eyes dimmed). Emitted
# as Defs.SPRITES entries crawler (idle 1), crawler_i2, crawler_w1..4, crawler_wu, crawler_c1..4, crawler_r, crawler_s,
# every frame "gap": 0 (the cell's bottom row is the ground). overlay `_charger_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/crawler/cave_crawler_sheet_120x66.png').convert('RGBA')
ROWS = [(['', '_i2'], 0), (['_w1', '_w2', '_w3', '_w4'], 1), (['_wu'], 2), (['_c1', '_c2', '_c3', '_c4'], 3), (['_r'], 4), (['_s'], 5)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Cave Crawler, the user\'s own (29 Nov: 30 x 11; overlay `_charger_frame`)\n'
for sufs, r in ROWS:
    for c, suf in enumerate(sufs):
        fr = im.crop((c * 30, r * 11, c * 30 + 30, r * 11 + 11))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(30)) for y in range(11)]
        txt += '\t"crawler%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/crawler/crawler_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
