# The savanna's and the desert's creatures (30 Nov; the user's own sheets, right-facing, their own outline,
# art/references/foes/savanna_desert), four columns a row, emitted as Defs.SPRITES entries (every frame "gap": 0):
# - Dust Hyena 26 x 16 and Desert Jackal 20 x 13, the Frost Wolf's rows (overlay `_charger_frame`): hyena / jackal
#   (idle 1), _i2, _w1..4 (trot), _wu, _c1..4 (gallop), _r, _s
# - Vulture 26 x 18 (the user's corrected sheet, 30 Nov: "The vulture animations didn't look right so here is the
#   corrected one"; the first is vulture_sheet_104x108_first.png), the Crag Hawk's rows (`_bird_frame`): vulture (fly 1), _f2..4, _w1..2, _d1..2, _p1..2 (perched),
#   _s1..2, _g1..2 (glide)
# - Sand Viper 22 x 12 (`_burrower_frame`): sandviper (idle 1), _i2, _c1..4 (sidewind), _bu1..2 (half buried: 1 the
#   higher, 2 the lower; forward sinks, backward rises), _b1..2 (the breach; 2 spits the sand), _r, _s
# - Dune Skink 12 x 6, the Meadow Hare's rows (`_grazer_frame`): skink (idle 1), _i2, _h1..4 (run), _g1..2 (basking),
#   _a, _r1..2
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foes/savanna_desert/'
DOG = [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu'], ['_c1', '_c2', '_c3', '_c4'], ['_r'], ['_s']]
SHEETS = [
    ('hyena', 'Dust Hyena', 'dust_hyena_sheet_104x96.png', 26, 16, '_charger_frame', DOG),
    ('jackal', 'Desert Jackal', 'desert_jackal_sheet_80x78.png', 20, 13, '_charger_frame', DOG),
    ('vulture', 'Vulture', 'vulture_sheet_104x108.png', 26, 18, '_bird_frame',
     [['', '_f2', '_f3', '_f4'], ['_w1', '_w2'], ['_d1', '_d2'], ['_p1', '_p2'], ['_s1', '_s2'], ['_g1', '_g2']]),
    ('sandviper', 'Sand Viper', 'sand_viper_sheet_88x72.png', 22, 12, '_burrower_frame',
     [['', '_i2'], ['_c1', '_c2', '_c3', '_c4'], ['_bu1', '_bu2'], ['_b1', '_b2'], ['_r'], ['_s']]),
    ('skink', 'Dune Skink', 'dune_skink_sheet_48x30.png', 12, 6, '_grazer_frame',
     [['', '_i2'], ['_h1', '_h2', '_h3', '_h4'], ['_g1', '_g2'], ['_a'], ['_r1', '_r2']]),
]
L = 'abcdefghijklmnopqrstuvwxyz'
txt = ''
for key, name, fn, w, h, pick, rows_of in SHEETS:
    im = Image.open(R + fn).convert('RGBA')
    assert im.size == (4 * w, len(rows_of) * h), (key, im.size)
    cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
    ch = {c: L[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    txt += '\t# the %s, the user\'s own (30 Nov: %d x %d; overlay `%s`)\n' % (name, w, h, pick)
    for r, sufs in enumerate(rows_of):
        for c, suf in enumerate(sufs):
            fr = im.crop((c * w, r * h, c * w + w, r * h + h))
            rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(w)) for y in range(h)]
            assert any(p != '.' for r2 in rows for p in r2), (key, suf)
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (key, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/savanna_desert/savanna_desert_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
