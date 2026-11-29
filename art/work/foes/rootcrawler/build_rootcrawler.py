# The Rootcrawler's frames (29 Nov; the user's own 88 x 56 sheet of 22 x 8 frames, right-facing, legs down, its own
# outline, art/references/foes/rootcrawler): rows idle 2, crawl 4, wind-up 1, drop 1, bite 1, recover 1, sleep 1 (its
# glow dimmed). Emitted as Defs.SPRITES entries rootcrawler (idle 1), _i2, _c1..4, _wu, _d, _b, _r, _s, every frame
# "gap": 0 (the cell's bottom row is the ground; on a roof the overlay draws it flipped, legs to the roof).
# overlay `_rootcrawler_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/rootcrawler/rootcrawler_sheet_88x56.png').convert('RGBA')
ROWS = [(['', '_i2'], 0), (['_c1', '_c2', '_c3', '_c4'], 1), (['_wu'], 2), (['_d'], 3), (['_b'], 4), (['_r'], 5), (['_s'], 6)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Rootcrawler, the user\'s own (29 Nov: 22 x 8; overlay `_rootcrawler_frame`)\n'
for sufs, r in ROWS:
    for c, suf in enumerate(sufs):
        fr = im.crop((c * 22, r * 8, c * 22 + 22, r * 8 + 8))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(22)) for y in range(8)]
        txt += '\t"rootcrawler%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/rootcrawler/rootcrawler_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
