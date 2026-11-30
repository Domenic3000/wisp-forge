# The Bog Mother, the marsh's guardian (30 Nov; the user's own 192 x 336 sheet of 64 x 48 frames, three columns,
# right-facing, its own outline, art/references/bosses/bog_mother; user: "we should do the gaurdians next"): emitted as
# Defs.SPRITES entries bogmother (idle 1), _i2, _h1..3 (the hop: crouched, rising, falling), _sl1 (reared up on her
# hind feet), _sl2 (spread wide on the impact), _sp1..2 (the spit: drawing in, mouth open), _su1..2 (calling: throat
# sac swelling, full), _r, _s; every frame "gap": 0. overlay `_bogmother_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/bosses/bog_mother/sheet.png').convert('RGBA')
ROWS = [['', '_i2'], ['_h1', '_h2', '_h3'], ['_sl1', '_sl2'], ['_sp1', '_sp2'], ['_su1', '_su2'], ['_r'], ['_s']]
W, H = 64, 48
assert im.size == (3 * W, len(ROWS) * H)
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
assert len(cols) <= 26, len(cols)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Bog Mother, the marsh\'s guardian, the user\'s own (30 Nov: 64 x 48; overlay `_bogmother_frame`)\n'
for r, sufs in enumerate(ROWS):
    for c, suf in enumerate(sufs):
        fr = im.crop((c * W, r * H, c * W + W, r * H + H))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(W)) for y in range(H)]
        txt += '\t"bogmother%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/bosses/bog_mother/bog_mother_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
