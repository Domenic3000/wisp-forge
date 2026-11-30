# The Mire Leech's frames (30 Nov; the user's own 56 x 70 sheet of 14 x 10 frames, right-facing, its own outline,
# art/references/foes/leech): idle 2, crawl 4 (inchworm), swim 4 (a body wave), wind-up 2 (rearing, then its sucker
# opening), lunge 2 (full stretch, then latched), recover 1, asleep 1. Emitted as Defs.SPRITES entries leech (idle 1),
# leech_i2, _c1..4, _sw1..4, _wu1..2, _l1..2, _r, _s, every frame "gap": 0. overlay `_leech_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/leech/mire_leech_sheet_56x70.png').convert('RGBA')
ROWS = [['', '_i2'], ['_c1', '_c2', '_c3', '_c4'], ['_sw1', '_sw2', '_sw3', '_sw4'], ['_wu1', '_wu2'], ['_l1', '_l2'], ['_r'], ['_s']]
W, H = 14, 10
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Mire Leech, the user\'s own (30 Nov: 14 x 10; overlay `_leech_frame`)\n'
for r, sufs in enumerate(ROWS):
    for c, suf in enumerate(sufs):
        fr = im.crop((c * W, r * H, c * W + W, r * H + H))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(W)) for y in range(H)]
        txt += '\t"leech%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/leech/leech_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
