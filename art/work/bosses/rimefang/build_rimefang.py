# Rimefang, the tundra's guardian (30 Nov; the user's own 288 x 396 sheet of 72 x 44 frames, four columns, right-facing,
# its own outline, origin (36, 44), art/references/bosses/rimefang): emitted as Defs.SPRITES entries rimefang (idle 1),
# _i2, _w1..4, _wu, _c1..4 (the charge), _hw1..2 (the howl calling the ice rain), _sp (the ice spit), _ro (the enraged
# roar), _r, _s; every frame "gap": 0. overlay `_guardian_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/bosses/rimefang/sheet.png').convert('RGBA')
ROWS = [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu'], ['_c1', '_c2', '_c3', '_c4'], ['_hw1', '_hw2'], ['_sp'], ['_ro'], ['_r'], ['_s']]
W, H = 72, 44
assert im.size == (4 * W, len(ROWS) * H)
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: L[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# Rimefang, the tundra\'s guardian, the user\'s own (30 Nov: 72 x 44; overlay `_guardian_frame`)\n'
for r, sufs in enumerate(ROWS):
    for c, suf in enumerate(sufs):
        fr = im.crop((c * W, r * H, c * W + W, r * H + H))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(W)) for y in range(H)]
        txt += '\t"rimefang%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/bosses/rimefang/rimefang_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
