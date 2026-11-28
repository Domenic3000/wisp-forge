# The user's chest and mimic (28 Nov, "chest and mimic"): their own pixel art at its true size. The chest is 12 x 9,
# the size of the chest's box, with 5 frames of its lid opening on a 12 x 12 canvas (chest, chest_o1..3,
# chest_open). The mimic sheet has rows of 15 x 12 cells: sitting shut and peeking its teeth (mimic, mimic_peek),
# a lunge (teeth bared mimic_w1/w2, mouth wide and tongue out mimic_leap/leap2, shut again) and a chomping hop
# (mimic_c1/c2, mimic_hop/hop2). Kept pixel for pixel with their own outline; the mimic's canvas is centred on its
# body (its tongue reaches out in front).
from PIL import Image
import numpy as np
D = '/home/claude/codixel-work/foes/chest2/'
S = np.array(Image.open(D + 'strip.png').convert('RGBA'))
M = np.array(Image.open(D + 'mimic.png').convert('RGBA'))
CHEST = {k: S[:, c * 12:(c + 1) * 12] for k, c in [('chest', 0), ('chest_o1', 1), ('chest_o2', 2), ('chest_o3', 3), ('chest_open', 4)]}
def mcell(r, c):
    F = M[r * 12:(r + 1) * 12, c * 15:(c + 1) * 15]
    out = np.zeros((12, 18, 4), np.uint8)      # body (columns 0..11) in the middle, room for the tongue
    out[:, 3:18] = F
    return out
MIMIC = {k: mcell(r, c) for k, r, c in [('mimic', 0, 0), ('mimic_peek', 0, 1), ('mimic_w1', 1, 1), ('mimic_w2', 1, 2),
         ('mimic_leap', 1, 3), ('mimic_leap2', 1, 4), ('mimic_c1', 2, 1), ('mimic_c2', 2, 2), ('mimic_hop', 2, 3),
         ('mimic_hop2', 2, 4)]}
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
def entries(FR):
    cols = sorted({tuple(int(v) for v in c[:3]) for F in FR.values() for c in F.reshape(-1, 4) if c[3] >= 128}, key=sum)
    assert len(cols) <= len(CH)
    ch = {c: CH[i] for i, c in enumerate(cols)}
    pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
    out = []
    for k, F in FR.items():
        rows = [''.join(ch[tuple(int(v) for v in F[y, x, :3])] if F[y, x, 3] >= 128 else '.' for x in range(F.shape[1])) for y in range(F.shape[0])]
        out.append('\t"%s": {"own_outline": true, "rows": [\n' % k + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % pal)
    return '\n'.join(out)
def replace(s, first, last, body):
    a = s.index('\t"%s": {' % first, s.index('const SPRITES := {'))
    b = s.index('}},', s.index('\t"%s": {' % last, a)) + 3
    return s[:a] + body + s[b:]
if __name__ == '__main__':
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    s = replace(s, 'chest', 'chest_open', entries(CHEST))
    s = replace(s, 'mimic', 'mimic2', entries(MIMIC))
    open(P, 'w').write(s)
    print('ok')
