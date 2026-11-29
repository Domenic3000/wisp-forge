# The Snow Owl's frames (29 Nov; the user's own 80 x 75 sheet of 20 x 15 frames, right-facing, its own outline,
# art/references/foes/owl): the Greenwing's rows, fly 4, wind-up 2, dive 2, perched 2, asleep 2 (fluffed up, eyes shut).
# Emitted as Defs.SPRITES entries snowowl (fly 1), snowowl_f2..4, _w1..2, _d1..2, _p1..2, _s1..2, every frame "gap": 0
# (the cell's bottom row is the ground when perched or asleep; in flight the owl's own margin below is kept).
# overlay `_bird_frame` with the owl's timings (`BIRD_TICKS`).
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/owl/snow_owl_sheet_80x75.png').convert('RGBA')
ROWS = [('f', 4), ('w', 2), ('d', 2), ('p', 2), ('s', 2)]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Snow Owl, the user\'s own (29 Nov: 20 x 15; overlay `_bird_frame`)\n'
for r, (code, n) in enumerate(ROWS):
    for c in range(n):
        key = 'snowowl' if (code, c) == ('f', 0) else 'snowowl_%s%d' % (code, c + 1)
        fr = im.crop((c * 20, r * 15, c * 20 + 20, r * 15 + 15))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(20)) for y in range(15)]
        txt += '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/owl/owl_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
