# The Greenwing's frames (28 Nov; the user's own 18 x 13 sheet, right-facing, its own outline): rows fly 4, wind-up 2
# (wings up, tipping into the dive), dive 2, perched 2, asleep 2. Emitted as Defs.SPRITES entries greenwing (fly 1),
# greenwing_f2..4, _w1..2, _d1..2, _p1..2, _s1..2 (overlay `_bird_frame`).
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/greenwing/greenwing_strip.png').convert('RGBA')
ROWS = [('f', 4), ('w', 2), ('d', 2), ('p', 2), ('s', 2)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = ''
for r, (code, n) in enumerate(ROWS):
    for c in range(n):
        key = 'greenwing' if (code, c) == ('f', 0) else 'greenwing_%s%d' % (code, c + 1)
        fr = im.crop((c * 18, r * 13, c * 18 + 18, r * 13 + 13))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(18)) for y in range(13)]
        txt += '\t"%s": {"own_outline": true, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/greenwing/greenwing_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
