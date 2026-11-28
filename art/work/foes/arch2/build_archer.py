# The user's skeleton archer and its arrow (28 Nov, "here is a skeleton archer just use the right facing frame,
# and here is an arrow"): their own pixel art at its true size. The sheet has rows of 40 x 32 cells, the first
# three facing left, the last three facing right: idle (2), walk (4), and shooting (3 drawing the bow with the
# arrow nocked, then 1 after it's loosed). The right-facing frames go in (mirrored to face left), kept pixel for
# pixel with their own outline, on one canvas centred on the feet (column 18.5, as the swordsman's), each saying
# where its feet are ("gap"). The arrow (14 x 3) becomes the "arrow" sprite the projectile is drawn with.
from PIL import Image
import numpy as np
A = np.array(Image.open('/home/claude/codixel-work/foes/arch2/sheet.png').convert('RGBA'))
CW, CHH, R0 = 40, 32, 3
NAMES = [('archer', 0, 0), ('archer_i2', 0, 1), ('archer_w1', 1, 0), ('archer_w2', 1, 1), ('archer_w3', 1, 2),
         ('archer_w4', 1, 3), ('archer_d1', 2, 0), ('archer_d2', 2, 1), ('archer_d3', 2, 2), ('archer_shot', 2, 3)]
def cell(r, c): return A[(R0 + r) * CHH:(R0 + r + 1) * CHH, c * CW:(c + 1) * CW]
FR = {n: cell(r, c) for n, r, c in NAMES}
op = lambda F: F[:, :, 3] >= 128
xs = [x for F in FR.values() for x in np.where(op(F).any(axis=0))[0]]
ys = [y for F in FR.values() for y in np.where(op(F).any(axis=1))[0]]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
FEET, FEET_ROW = 18.5, 27
h = max(FEET - x0, x1 - FEET)
x0, x1 = int(FEET - h), int(FEET + h)
def cols(F, a, b):
    out = np.zeros((F.shape[0], b - a + 1, 4), np.uint8)
    for x in range(a, b + 1):
        if 0 <= x < F.shape[1]: out[:, x - a] = F[:, x]
    return out
for n in FR: FR[n] = cols(FR[n], x0, x1)[y0:y1 + 1]
ARROW = np.array(Image.open('/home/claude/codixel-work/foes/arch2/arrow.png').convert('RGBA'))
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
def entry(k, F, gap=None):
    cols_ = sorted({tuple(int(v) for v in c[:3]) for c in F.reshape(-1, 4) if c[3] >= 128}, key=sum)
    return cols_
allc = sorted({tuple(int(v) for v in c[:3]) for F in FR.values() for c in F.reshape(-1, 4) if c[3] >= 128}, key=sum)
assert len(allc) <= len(CH)
ch = {c: CH[i] for i, c in enumerate(allc)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in allc)
def text(k, F, chmap, pal_s, extra):
    rows = [''.join(chmap[tuple(int(v) for v in F[y, x, :3])] if F[y, x, 3] >= 128 else '.' for x in range(F.shape[1])) for y in range(F.shape[0])]
    return '\t"%s": {"own_outline": true%s, "rows": [\n' % (k, extra) + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % pal_s
ac = sorted({tuple(int(v) for v in c[:3]) for c in ARROW.reshape(-1, 4) if c[3] >= 128}, key=sum)
ach = {c: CH[i] for i, c in enumerate(ac)}
apal = ', '.join('"%s": "#%02x%02x%02x"' % (ach[c], *c) for c in ac)
if __name__ == '__main__':
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    a = s.index('\t"archer": {')
    b = s.index('}},', s.index('\t"archer_draw": {')) + 3
    body = '\n'.join(text(n, FR[n], ch, pal, ', "gap": %d' % (y1 - FEET_ROW)) for n, r, c in NAMES)
    body += '\n' + text('arrow', ARROW, ach, apal, '')
    s = s[:a] + body + s[b:]
    open(P, 'w').write(s)
    print('ok', FR['archer'].shape[1::-1], len(allc), 'colours, gap', y1 - FEET_ROW)
