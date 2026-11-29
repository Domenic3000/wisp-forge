# The imp's frames (28 Nov; the user's own: imp_flap.gif, imp_cast.gif, imp_blink_out.gif in art/references/foes/imp,
# 16 px a pixel on a 24 x 23 canvas, right-facing, its own outline). Cropped together to the box every frame fits
# (16 x 15) so they stay lined up as drawn, and emitted as Defs.SPRITES entries:
#   imp, imp_f1..3   the flap (4)
#   imp_rest         the wings folded (the cast's first and last frame)
#   imp_c1..6        the cast: hands together, the flame gathering, raised, high, thrown, following through
#   imp_b1..3        blinking out: a flash, a fireball, an ember (played backwards as it appears again)
from PIL import Image, ImageSequence
R = '/home/claude/wisp-forge/art/references/foes/imp/'
BG = (48, 39, 52)
X0, Y0, X1, Y1 = 4, 4, 19, 18
def frames(n):
    out = []
    for f in ImageSequence.Iterator(Image.open(R + n + '.gif')):
        f = f.convert('RGB'); P = f.load()
        out.append([[P[x * 16 + 8, y * 16 + 8] for x in range(X0, X1 + 1)] for y in range(Y0, Y1 + 1)])
    return out
fl, ca, bl = frames('imp_flap'), frames('imp_cast'), frames('imp_blink_out')
named = [('imp', fl[0]), ('imp_f1', fl[1]), ('imp_f2', fl[2]), ('imp_f3', fl[3]), ('imp_rest', ca[0])]
named += [('imp_c%d' % k, ca[k]) for k in range(1, 7)] + [('imp_b%d' % k, bl[k]) for k in range(1, 4)]
cols = sorted({c for _, g in named for row in g for c in row if c != BG}, key=sum)
ch = {c: 'abcdefgh'[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = ''
for n, g in named:
    rows = [''.join('.' if c == BG else ch[c] for c in row) for row in g]
    txt += '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % n + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/foes/imp/imp_sprites.txt', 'w').write(txt)
print(len(named), 'frames,', len(cols), 'colours')
