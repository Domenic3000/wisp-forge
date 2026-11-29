# The Thornback Boar's frames (28 Nov; user: "here is the thornback boar", their own 22 x 17 sheet, right-facing,
# with its own outline): idle (rest, breathe), a 4-frame walk, a 6-frame charge (brace, drive, gather, drive,
# gather, settle), asleep (2, breathing) and grazing (4, rooting: the user's second sheet, 28 Nov), emitted as Defs.SPRITES entries (boar, boar_breathe, boar_walk1..4, boar_c1..6).
from PIL import Image
im = Image.open('/home/claude/wisp-forge/art/references/foes/boar_strip2.png').convert('RGBA')
names = [['boar', 'boar_breathe'], ['boar_walk1', 'boar_walk2', 'boar_walk3', 'boar_walk4'],
         ['boar_c1', 'boar_c2', 'boar_c3', 'boar_c4', 'boar_c5', 'boar_c6'],
         ['boar_s1', 'boar_s2'], ['boar_g1', 'boar_g2', 'boar_g3', 'boar_g4']]
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0},
              key=lambda c: sum(c))
ch = {c: 'abcdefghijklmnop'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
out = []
for r, row in enumerate(names):
    for c, n in enumerate(row):
        fr = im.crop((c * 22, r * 17, c * 22 + 22, r * 17 + 17))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(22)) for y in range(17)]
        out.append('\t"%s": {"own_outline": true, "rows": [\n' % n + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal)
open('/home/claude/wisp-forge/art/work/foes/boar/boar_sprites.txt', 'w').write(''.join(out))
