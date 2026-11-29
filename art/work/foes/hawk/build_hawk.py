# The Crag Hawk's frames (29 Nov; the user's own 80 x 75 sheet of 20 x 15 frames, right-facing, its own outline,
# art/references/foes/hawk): the Greenwing's rows, fly 4 (the first a broad soaring glide), wind-up 2, dive 2,
# perched 2, asleep 2; and the user's two glide frames (crag_hawk_glide_40x15.png, 29 Nov) as craghawk_g1..2.
# Emitted as Defs.SPRITES entries craghawk (fly 1, the glide), craghawk_f2..4, _w1..2, _d1..2,
# _p1..2, _s1..2, every frame "gap": 0. overlay `_bird_frame` with the hawk's timings (`BIRD_TICKS`, "glide").
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/hawk/crag_hawk_sheet_80x75.png').convert('RGBA')
ROWS = [('f', 4), ('w', 2), ('d', 2), ('p', 2), ('s', 2)]
gl = Image.open('/home/claude/wisp-forge/art/references/foes/hawk/crag_hawk_glide_40x15.png').convert('RGBA')
cols = sorted({p.getpixel((x, y))[:3] for p in (im, gl) for x in range(p.width) for y in range(p.height) if p.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Crag Hawk, the user\'s own (29 Nov: 20 x 15; overlay `_bird_frame`)\n'
for r, (code, n) in enumerate(ROWS):
    for c in range(n):
        key = 'craghawk' if (code, c) == ('f', 0) else 'craghawk_%s%d' % (code, c + 1)
        fr = im.crop((c * 20, r * 15, c * 20 + 20, r * 15 + 15))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(20)) for y in range(15)]
        txt += '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
for c in range(2):
    fr = gl.crop((c * 20, 0, c * 20 + 20, 15))
    rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(20)) for y in range(15)]
    txt += '\t"craghawk_g%d": {"own_outline": true, "gap": 0, "rows": [\n' % (c + 1) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/hawk/hawk_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
