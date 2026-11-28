# The user's skeleton swordsman (28 Nov, "skeleton sword guy"): their own pixel art at its true size, a sheet of
# 40 x 36 cells, three rows facing left (idle 2, walk 4, attack 3) and the same three facing right, each side drawn
# on its own (the face, cape and sword hand on the right sides), so both are kept: the right-facing frames as
# skeleton..., the left-facing as skeleton..._l (overlay.gd draws a foe's _l frame unflipped when it faces left).
# Kept pixel for pixel with its own dark outline ("own_outline"). All frames share one canvas, and the left
# ones' canvas is the right ones' mirrored (the sheet's left cells sit one column over from a true mirror), so
# turning round doesn't make it jump.
from PIL import Image
import numpy as np
A = np.array(Image.open('/home/claude/codixel-work/foes/skel2/sheet.png').convert('RGBA'))
CW, CHH = 40, 36
def cell(r, c): return A[r * CHH:(r + 1) * CHH, c * CW:(c + 1) * CW]
NAMES = [('skeleton', 0, 0), ('skeleton_i2', 0, 1), ('skeleton_w1', 1, 0), ('skeleton_w2', 1, 1), ('skeleton_w3', 1, 2),
         ('skeleton_w4', 1, 3), ('skeleton_a1', 2, 0), ('skeleton_a2', 2, 1), ('skeleton_a3', 2, 2)]
R = {n: cell(r + 3, c) for n, r, c in NAMES}
L = {n + '_l': cell(r, c) for n, r, c in NAMES}
op = lambda F: F[:, :, 3] >= 128
xs = [x for F in R.values() for x in np.where(op(F).any(axis=0))[0]]
ys = [y for F in list(R.values()) + list(L.values()) for y in np.where(op(F).any(axis=1))[0]]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
# the canvas centred on its feet (column 18.5 of a right-facing cell), not on the sword out in front: the game
# centres a sprite on its body
FEET = 18.5
FEET_ROW = 31
h = max(FEET - x0, x1 - FEET)
x0, x1 = int(FEET - h), int(FEET + h)
lx0, lx1 = 38 - x1, 38 - x0
def cols(F, a, b):
    out = np.zeros((F.shape[0], b - a + 1, 4), np.uint8)
    for x in range(a, b + 1):
        if 0 <= x < F.shape[1]: out[:, x - a] = F[:, x]
    return out
for n in R: R[n] = cols(R[n], x0, x1)[y0:y1 + 1]
for n in L: L[n] = cols(L[n], lx0, lx1)[y0:y1 + 1]
# (nothing of a left frame may fall outside its canvas)
for n, F in L.items():
    full = cell(*[(r, c) for nm, r, c in NAMES if nm + '_l' == n][0])
    assert op(full).sum() == op(F).sum(), n
FR = dict(R); FR.update(L)
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
cols = sorted({tuple(int(v) for v in c[:3]) for F in FR.values() for c in F.reshape(-1, 4) if c[3] >= 128}, key=sum)
assert len(cols) <= len(CH), len(cols)
ch = {c: CH[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
# (only the right-facing frames go in: facing left they're mirrored, as every foe is, for consistency; user,
# 28 Nov: "maybe we just use mirrored for consistency purposes")
ORDER = [n for n, r, c in NAMES]
def entry(k):
    F = FR[k]
    rows = [''.join(ch[tuple(int(v) for v in F[y, x, :3])] if F[y, x, 3] >= 128 else '.' for x in range(F.shape[1])) for y in range(F.shape[0])]
    # (every frame stands on its feet, row 31 of a cell: the sword tip hanging below them in the follow-through
    # and the second idle frame mustn't set where it stands, or it hops up as it swings)
    return '\t"%s": {"own_outline": true, "gap": %d, "rows": [\n' % (k, y1 - FEET_ROW) + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % pal
if __name__ == '__main__':
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    a = s.index('\t"skeleton": {"own_outline"')
    last = '\t"skeleton_a3_l": {' if '\t"skeleton_a3_l": {' in s else '\t"skeleton_a3": {'
    b = s.index('}},', s.index(last)) + 3
    s = s[:a] + '\n'.join(entry(k) for k in ORDER) + s[b:]
    open(P, 'w').write(s)
    print('ok', R['skeleton'].shape[1::-1], len(cols), 'colours', (x0, x1, y0, y1))
