# Prism Hollows' and the deeper caves' creatures (30 Nov; the user's own sheets, right-facing, their own outline,
# art/references/foes/prism_deep), four columns a row, emitted as Defs.SPRITES entries (every frame "gap": 0):
# - Prism Beetle 22 x 13, the Cave Crawler's rows (overlay `_charger_frame`): prismbeetle (idle 1), _i2, _w1..4, _wu,
#   _c1..4, _r, _s
# - Shard Bat 18 x 12, the birds' rows (`_bird_frame`): shardbat (fly 1), _f2..4, _w1..2, _d1..2, _p1..2 (hanging upside
#   down from the roof by its top row), _s1..2 (asleep hanging)
# - Glow Worm 10 x 12 (`_glowworm_frame`): glowworm (dangling 1), _i2, _c1..4 (crawling on the roof), _wu1..2, _sp (the
#   spit), _r, _s (curled). Drawn hanging from the roof (its top row on it), so its frames are turned upside down here:
#   a creature clinging to a roof is drawn turned over (main `_cling_move`, overlay `_sprite` vflip), which turns them
#   back as the user drew them.
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foes/prism_deep/'
SHEETS = [
    ('prismbeetle', 'Prism Beetle', 'prism_beetle_sheet_88x78.png', 22, 13, '_charger_frame', False,
     [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu'], ['_c1', '_c2', '_c3', '_c4'], ['_r'], ['_s']]),
    ('shardbat', 'Shard Bat', 'shard_bat_sheet_72x60.png', 18, 12, '_bird_frame', False,
     [['', '_f2', '_f3', '_f4'], ['_w1', '_w2'], ['_d1', '_d2'], ['_p1', '_p2'], ['_s1', '_s2']]),
    ('glowworm', 'Glow Worm', 'glow_worm_sheet_40x72.png', 10, 12, '_glowworm_frame', True,
     [['', '_i2'], ['_c1', '_c2', '_c3', '_c4'], ['_wu1', '_wu2'], ['_sp'], ['_r'], ['_s']]),
]
L = 'abcdefghijklmnopqrstuvwxyz'
txt = ''
for key, name, fn, w, h, pick, flip, rows_of in SHEETS:
    im = Image.open(R + fn).convert('RGBA')
    assert im.size == (4 * w, len(rows_of) * h), (key, im.size)
    cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
    ch = {c: L[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    txt += '\t# the %s, the user\'s own (30 Nov: %d x %d%s; overlay `%s`)\n' % (name, w, h, ', turned over for the roof' if flip else '', pick)
    for r, sufs in enumerate(rows_of):
        for c, suf in enumerate(sufs):
            fr = im.crop((c * w, r * h, c * w + w, r * h + h))
            if flip:
                fr = fr.transpose(Image.FLIP_TOP_BOTTOM)
            rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(w)) for y in range(h)]
            assert any(p != '.' for r2 in rows for p in r2), (key, suf)
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (key, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/prism_deep/prism_deep_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
