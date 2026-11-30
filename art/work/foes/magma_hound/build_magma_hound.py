# The Magma Hound (30 Nov; the user's own 112 x 140 sheet of 28 x 20 frames, right-facing, its own outline,
# art/references/foes/magma_hound): the Frost Wolf's rows and a spit, emitted as Defs.SPRITES entries magmahound
# (idle 1), _i2, _w1..4 (trot), _wu, _c1..4 (gallop), _sp (jaws open, spitting fire), _r, _s; every frame "gap": 0.
# overlay `_charger_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/magma_hound/sheet.png').convert('RGBA')
ROWS = [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu'], ['_c1', '_c2', '_c3', '_c4'], ['_sp'], ['_r'], ['_s']]
W, H = 28, 20
assert im.size == (4 * W, len(ROWS) * H)
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Magma Hound, the user\'s own (30 Nov: 28 x 20; overlay `_charger_frame`)\n'
for r, sufs in enumerate(ROWS):
    for c, suf in enumerate(sufs):
        fr = im.crop((c * W, r * H, c * W + W, r * H + H))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(W)) for y in range(H)]
        txt += '\t"magmahound%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/magma_hound/magma_hound_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
