# The early foes redrawn (30 Nov; the user's own sheets in the row-per-state layout, right-facing, their own outline,
# art/references/foes/dungeon/<creature>/sheet.png; user: "are there any ealier enemies that we did in the beggining
# that could use a re-work to the new sprite configuration"), four columns a row, emitted as Defs.SPRITES entries that
# replace the 28 Nov ones (every frame "gap": 0, its bottom row the feet, or the roof grip for a hanging bat):
# - Cave Bat 18 x 12 (overlay `_bat_frame`): bat (fly 1), bat_f2..4, bat_w1..2, bat_d1..2, bat_p1..2 (hanging awake),
#   bat_s1..2 (hanging asleep)
# - Slime 16 x 12 (`_slime_frame`): slime (idle 1), slime_i2, slime_c (crouch), slime_h1..2 (hop rising, falling),
#   slime_l (landing), slime_wu1..2, slime_s1..2 (asleep)
# - Skeleton swordsman, 40 x 36 cells (`_skeleton_frame`): skeleton (idle 1), _i2, _w1..4, _wu1..2, _sl1..2, _r
# - Skeleton archer, 40 x 32 cells (`_archer_frame`): archer (idle 1), _i2, _w1..4, _d1..3, archer_shot, archer_r
# The skeletons' cells are wider than them (the sword out in front): each canvas is cropped round its feet (the
# sheet's origin column, 13 and 16), as the game centres a sprite on its body, the same crop for every frame so it
# doesn't jump between them.
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foes/dungeon/'
SHEETS = [
    ('bat', 'Cave Bat', 'cave_bat', 18, 12, 9, '_bat_frame',
     [['', '_f2', '_f3', '_f4'], ['_w1', '_w2'], ['_d1', '_d2'], ['_p1', '_p2'], ['_s1', '_s2']]),
    ('slime', 'Slime', 'slime', 16, 12, 8, '_slime_frame',
     [['', '_i2'], ['_c'], ['_h1', '_h2'], ['_l'], ['_wu1', '_wu2'], ['_s1', '_s2']]),
    ('skeleton', 'skeleton swordsman', 'skeleton_swordsman', 40, 36, 13, '_skeleton_frame',
     [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_wu1', '_wu2'], ['_sl1', '_sl2'], ['_r']]),
    ('archer', 'skeleton archer', 'skeleton_archer', 40, 32, 16, '_archer_frame',
     [['', '_i2'], ['_w1', '_w2', '_w3', '_w4'], ['_d1', '_d2', '_d3'], ['_shot'], ['_r']]),
]
L = 'abcdefghijklmnopqrstuvwxyz'
txt = ''
for key, name, folder, w, h, ox, pick, rows_of in SHEETS:
    im = Image.open(R + folder + '/sheet.png').convert('RGBA')
    assert im.size == (4 * w, len(rows_of) * h), (key, im.size)
    frames = {}
    for r, sufs in enumerate(rows_of):
        for c, suf in enumerate(sufs):
            frames[suf] = im.crop((c * w, r * h, c * w + w, r * h + h))
    xs = [x for f in frames.values() for x in range(w) for y in range(h) if f.getpixel((x, y))[3] > 0]
    ys = [y for f in frames.values() for x in range(w) for y in range(h) if f.getpixel((x, y))[3] > 0]
    hw = max(ox - min(xs), max(xs) + 1 - ox)
    x0, x1, y0 = ox - hw, ox + hw, min(ys)
    cols = sorted({f.getpixel((x, y))[:3] for f in frames.values() for x in range(w) for y in range(h) if f.getpixel((x, y))[3] > 0}, key=sum)
    assert len(cols) <= 26, (key, len(cols))
    ch = {c: L[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    txt += '\t# the %s, the user\'s own redrawn (30 Nov: %d x %d cells, cropped to %d x %d round its feet; overlay `%s`)\n' % (name, w, h, x1 - x0, h - y0, pick)
    for r, sufs in enumerate(rows_of):
        for suf in sufs:
            f = frames[suf]
            px = lambda x, y: f.getpixel((x, y)) if 0 <= x < w and 0 <= y < h else (0, 0, 0, 0)
            rows = [''.join(ch[px(x, y)[:3]] if px(x, y)[3] > 0 else '.' for x in range(x0, x1)) for y in range(y0, h)]
            assert any(p != '.' for r2 in rows for p in r2), (key, suf)
            txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (key, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/dungeon/dungeon_sprites.txt', 'w').write(txt)
print(txt.count('"rows"'), 'frames')
