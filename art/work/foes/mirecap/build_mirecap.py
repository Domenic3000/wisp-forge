# The Mirecap Grove's creatures (30 Nov; the user's own sheets, right-facing, their own outline,
# art/references/foes/mirecap): the Spore Puff, 12 x 12, four columns by six rows: idle 2, walk 4, wind-up 2 (swelling),
# burst 2 (its spores flying), recover 1 (deflated), asleep 2: Defs.SPRITES sporepuff (idle 1), sporepuff_i2, _w1..4,
# _wu1..2, _b1..2, _r, _s1..2 (overlay `_puffer_frame`); and the Mycelite, 10 x 12, the frogs' rows (idle 2, croak 2,
# crouch, hop 2 rising and falling, mouth open, asleep): mycelite, mycelite_i2, _k1..2, _c, _h1..2, _m, _s (overlay
# `_hopper_frame`). Every frame "gap": 0 (the cell's bottom row is the ground).
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foes/mirecap/'
SHEETS = [('sporepuff', 'Spore Puff', 'spore_puff_sheet_48x72.png', 12, 12, '_puffer_frame',
           [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu1', '_wu2'], ['_b1', '_b2'], ['_r'], ['_s1', '_s2']]),
          ('mycelite', 'Mycelite', 'mycelite_sheet_20x72.png', 10, 12, '_hopper_frame',
           [['', '_i2'], ['_k1', '_k2'], ['_c'], ['_h1', '_h2'], ['_m'], ['_s']])]
txt = ''
for key, name, fn, w, h, pick, rows_of in SHEETS:
    im = Image.open(R + fn).convert('RGBA')
    cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
    ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    txt += '\t# the %s, the user\'s own (30 Nov: %d x %d; overlay `%s`)\n' % (name, w, h, pick)
    for r, sufs in enumerate(rows_of):
        for c, suf in enumerate(sufs):
            fr = im.crop((c * w, r * h, c * w + w, r * h + h))
            rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(w)) for y in range(h)]
            assert suf.startswith('_h') or any(p != '.' for p in rows[-1]), (key, suf)
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (key, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/mirecap/mirecap_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
