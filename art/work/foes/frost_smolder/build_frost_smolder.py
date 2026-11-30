# The Frostvein Grottos' and the Smoldering Vaults' creatures (30 Nov; the user's own sheets, right-facing, their own
# outline, art/references/foes/frost_smolder/<creature>/sheet.png), four columns a row, emitted as Defs.SPRITES entries
# (every frame "gap": 0):
# - Rime Crawler 26 x 11, the Cave Crawler's rows (overlay `_charger_frame`): icecrawler (idle 1), _i2, _w1..4, _wu,
#   _c1..4, _r, _s
# - Rime Bat 18 x 12, the Shard Bat's rows (`_bird_frame`, hanging from the roof): rimebat (fly 1), _f2..4, _w1..2,
#   _d1..2, _p1..2 (hanging), _s1..2 (asleep hanging)
# - Cinder Slug 16 x 10 (`_spitter_frame`): cinderslug (idle 1), _i2, _c1..4 (crawl), _wu1..2, _sp, _r, _s
# - Ash Beetle 24 x 13, the Rock Ram's rows (`_charger_frame` with its slam): ashbeetle (idle 1), _i2, _w1..4, _wu,
#   _wu2, _c1..4, _sl1 (rearing), _sl2 (the crash), _r, _s
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foes/frost_smolder/'
SHEETS = [
    ('icecrawler', 'Rime Crawler', 'rime_crawler', 26, 11, '_charger_frame',
     [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu'], ['_c1', '_c2', '_c3', '_c4'], ['_r'], ['_s']]),
    ('rimebat', 'Rime Bat', 'rime_bat', 18, 12, '_bird_frame',
     [['', '_f2', '_f3', '_f4'], ['_w1', '_w2'], ['_d1', '_d2'], ['_p1', '_p2'], ['_s1', '_s2']]),
    ('cinderslug', 'Cinder Slug', 'cinder_slug', 16, 10, '_spitter_frame',
     [['', '_i2'], ['_c1', '_c2', '_c3', '_c4'], ['_wu1', '_wu2'], ['_sp'], ['_r'], ['_s']]),
    ('ashbeetle', 'Ash Beetle', 'ash_beetle', 24, 13, '_charger_frame',
     [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu', '_wu2'], ['_c1', '_c2', '_c3', '_c4'], ['_sl1', '_sl2'], ['_r'], ['_s']]),
]
L = 'abcdefghijklmnopqrstuvwxyz'
txt = ''
for key, name, folder, w, h, pick, rows_of in SHEETS:
    im = Image.open(R + folder + '/sheet.png').convert('RGBA')
    assert im.size == (4 * w, len(rows_of) * h), (key, im.size)
    cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
    assert len(cols) <= 26, (key, len(cols))
    ch = {c: L[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    txt += '\t# the %s, the user\'s own (30 Nov: %d x %d; overlay `%s`)\n' % (name, w, h, pick)
    for r, sufs in enumerate(rows_of):
        for c, suf in enumerate(sufs):
            fr = im.crop((c * w, r * h, c * w + w, r * h + h))
            rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(w)) for y in range(h)]
            assert any(p != '.' for r2 in rows for p in r2), (key, suf)
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (key, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/frost_smolder/frost_smolder_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
