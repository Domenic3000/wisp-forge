# The Glade Deer's frames (29 Nov; the user's own 96 x 174 sheet of 24 x 29 frames, right-facing, its own outline,
# art/references/foes/deer): rows idle 2, walk 4, run 4, graze 2, alert 1, rest 2. Emitted as Defs.SPRITES entries deer
# (idle 1), deer_i2, deer_w1..4 (walk), deer_h1..4 (the run), deer_g1..2, deer_a, deer_r1..2, every frame "gap": 0 (the
# cell's bottom row is the ground: the third run frame is drawn in the air). overlay `_grazer_frame`.
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/deer/deer_sheet_96x174.png').convert('RGBA')
ROWS = [(['', '_i2'], 0), (['_w1', '_w2', '_w3', '_w4'], 1), (['_h1', '_h2', '_h3', '_h4'], 2), (['_g1', '_g2'], 3), (['_a'], 4), (['_r1', '_r2'], 5)]
# (29 Nov, user: "theres one fram when the tail goes up where the tail is a litte mesed up") the second idle frame's
# raised tail floated apart from the rump, with a stray outline pixel behind it and the rump's back edge ragged: its
# rump (rows 14-18, columns 0-6) is the first frame's, the tail tip pointing back taken off, and the raised tail stands
# straight up out of the top of the rump. Kept as deer_sheet_96x174_fixed.png too.
FIX_I2 = {14: '..ObO..', 15: '..OOOOO', 16: '..Obbmw', 17: '..Obbbb', 18: '..OOmbb'}
KEY = {'O': (58, 36, 20), 'b': (160, 104, 58), 'w': (232, 208, 168), 'm': (122, 90, 58)}
for y, row in FIX_I2.items():
    for x, ch_ in enumerate(row):
        im.putpixel((24 + x, y), (0, 0, 0, 0) if ch_ == '.' else KEY[ch_] + (255,))
im.save('/home/claude/wisp-forge/art/references/foes/deer/deer_sheet_96x174_fixed.png')
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: 'abcdefghijklmnopqrstuvwxyz'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# the Glade Deer, the user\'s own (29 Nov: 24 x 29; overlay `_grazer_frame`)\n'
for sufs, r in ROWS:
    for c, suf in enumerate(sufs):
        fr = im.crop((c * 24, r * 29, c * 24 + 24, r * 29 + 29))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(24)) for y in range(29)]
        txt += '\t"deer%s": {"own_outline": true, "gap": 0, "rows": [\n' % suf + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/deer/deer_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
