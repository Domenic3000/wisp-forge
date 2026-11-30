# One of the user's guardian sheets (30 Nov) to Defs.SPRITES entries: python3 build_guardian_sheet.py <sheet.png> <name>
# <frame w> <frame h> <comment> <rows as "suffix,suffix|suffix,...">. Four columns a row (fewer used where a row has
# fewer frames), right-facing, the user's own outline, every frame "gap": 0. Writes <name>_sprites.txt beside this.
import sys
from PIL import Image
sheet, name, W, H, comment, rows_s = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
ROWS = [[('' if s == '-' else s) for s in r.split(',')] for r in rows_s.split('|')]
im = Image.open(sheet).convert('RGBA')
assert im.size[1] == len(ROWS) * H and im.size[0] >= max(len(r) for r in ROWS) * W, (im.size, len(ROWS))
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
cols = sorted({im.getpixel((x, y))[:3] for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] > 0}, key=sum)
ch = {c: L[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = '\t# %s\n' % comment
for r, sufs in enumerate(ROWS):
    for c, suf in enumerate(sufs):
        fr = im.crop((c * W, r * H, c * W + W, r * H + H))
        rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(W)) for y in range(H)]
        assert any(p != '.' for r2 in rows for p in r2), (name, suf)
        txt += '\t"%s%s": {"own_outline": true, "gap": 0, "rows": [\n' % (name, suf) + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/bosses/%s_sprites.txt' % name, 'w').write(txt)
print(name, len(cols), 'colours', txt.count('"rows"'), 'frames')
