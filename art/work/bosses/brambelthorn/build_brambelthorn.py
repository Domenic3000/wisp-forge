# Brambelthorn, the forest's guardian (30 Nov; the user's own sheets, art/references/bosses/brambelthorn_sheet; user:
# "we should re-do the brambelthorn the same way as all the other creatures"): normal and enraged forms, each 352 x 1104,
# four columns of 88 x 92 frames, right-facing, their own outline, origin (44, 92), emitted as Defs.SPRITES entries
# brambel... (normal) and brambelr... (enraged, below half health): (idle 1), _i2, _w1..4, _wu, _c1..4, _rb1..2 (root
# burst: the plunge, held planted), _sl1..3 (slam: crouch, airborne, the smash), _ro1..2 (roar), _rc1..3 (rose
# cannon: charging, the shot, the recoil), _ps1..3 (petal storm: raised, spun, flung), _ts1..2 (thorn spit: drawn
# back, the spit), _r, _s; every frame "gap": 0. And the effects: fx_rosebolt1..2 (10 x 10), fx_thorndart (7 x 3,
# pointing right), fx_petal (3 x 3). overlay `_brambel_frame`.
from PIL import Image
R = '/home/claude/wisp-forge/art/references/bosses/brambelthorn_sheet/'
ROWS = [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu'], ['_c1', '_c2', '_c3', '_c4'], ['_rb1', '_rb2'],
        ['_sl1', '_sl2', '_sl3'], ['_ro1', '_ro2'], ['_rc1', '_rc2', '_rc3'], ['_ps1', '_ps2', '_ps3'], ['_ts1', '_ts2'], ['_r'], ['_s']]
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
def entries(im, cells, comment):
    cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
    assert len(cols) <= len(L)
    ch = {c: L[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    out = '\t# %s\n' % comment
    for key, (x0, y0, w, h) in cells:
        fr = im.crop((x0, y0, x0 + w, y0 + h))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(w)) for y in range(h)]
        assert any(p != '.' for r2 in rows for p in r2), key
        out += '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
    return out
txt = ''
for form, base, what in [('normal', 'brambel', 'normal'), ('enraged', 'brambelr', 'enraged, below half health')]:
    im = Image.open(R + form + '/sheet.png').convert('RGBA')
    assert im.size == (352, 1104)
    cells = [(base + suf, (c * 88, r * 92, 88, 92)) for r, sufs in enumerate(ROWS) for c, suf in enumerate(sufs)]
    txt += entries(im, cells, "Brambelthorn, the forest's guardian, the user's own (30 Nov: 88 x 92, %s; overlay `_brambel_frame`)" % what)
txt += entries(Image.open(R + 'effects/rose_bolt/sheet.png').convert('RGBA'), [('fx_rosebolt1', (0, 0, 10, 10)), ('fx_rosebolt2', (10, 0, 10, 10))],
               "his rose cannon's bolt, the user's own (30 Nov; Defs.PROJ \"rosebolt\")")
txt += entries(Image.open(R + 'effects/thorn_dart/sheet.png').convert('RGBA'), [('fx_thorndart', (0, 0, 7, 3))], "his thorn dart (PROJ \"thorndart\")")
txt += entries(Image.open(R + 'effects/petal/sheet.png').convert('RGBA'), [('fx_petal', (0, 0, 3, 3))], "a petal of his petal storm")
open('/home/claude/wisp-forge/art/work/bosses/brambelthorn/brambelthorn_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
