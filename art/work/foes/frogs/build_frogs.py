# The frogs' and toads' frames (29 Nov; the user's own four sheets, right-facing, their own outline,
# art/references/foes/frogs): the Reed Frog and the Ember Frog 8 x 7, the Bog Toad and the Stone Toad 12 x 12, each two
# columns by six rows: idle 2, croak 2, crouch 1, hop 2 (rising, falling), mouth open 1, asleep 1. Emitted as
# Defs.SPRITES entries <id> (idle 1), <id>_i2, <id>_k1..2 (croak), <id>_c (crouch), <id>_h1..2, <id>_m, <id>_s, every
# frame "gap": 0 (the cell's bottom row is the ground). overlay `_hopper_frame`.
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foes/frogs/'
SHEETS = [('reedfrog', 'Reed Frog', 'reedfrog_sheet_16x42.png', 8, 7), ('redfrog', 'Ember Frog', 'emberfrog_sheet_16x42.png', 8, 7),
          ('bogtoad', 'Bog Toad', 'bogtoad_sheet_24x72.png', 12, 12), ('stonetoad', 'Stone Toad', 'stonetoad_sheet_24x72.png', 12, 12)]
ROWS = [['', '_i2'], ['_k1', '_k2'], ['_c'], ['_h1', '_h2'], ['_m'], ['_s']]
txt = ''
for key, name, fn, w, h in SHEETS:
    im = Image.open(R + fn).convert('RGBA')
    cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
    ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    txt += '\t# the %s, the user\'s own (29 Nov: %d x %d; overlay `_hopper_frame`)\n' % (name, w, h)
    for r, sufs in enumerate(ROWS):
        for c, suf in enumerate(sufs):
            fr = im.crop((c * w, r * h, c * w + w, r * h + h))
            rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(w)) for y in range(h)]
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (key, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/frogs/frog_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
