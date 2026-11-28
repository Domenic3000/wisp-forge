# The user's bat (28 Nov, "here is a bat."): their own pixel art at its true size, three frames on one sheet:
# wings up (bat1), wings down (bat2), and hanging asleep (bat_hang). Kept pixel for pixel, its own dark outline
# included, so it's marked to skip the outline the game draws round other sprites (it would double it and
# swallow the wings' thin fingers).
from PIL import Image
import numpy as np
A = np.array(Image.open('/home/claude/codixel-work/foes/bat2/sheet.png').convert('RGBA'))
FR = {'bat1': A[:, 0:22], 'bat2': A[:, 22:44], 'bat_hang': A[:, 49:59]}
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
cols = sorted({tuple(int(v) for v in c[:3]) for F in FR.values() for c in F.reshape(-1, 4) if c[3] >= 128}, key=sum)
ch = {c: CH[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
def entry(k):
    F = FR[k]
    rows = [''.join(ch[tuple(int(v) for v in F[y, x, :3])] if F[y, x, 3] >= 128 else '.' for x in range(F.shape[1])) for y in range(F.shape[0])]
    return '\t"%s": {"own_outline": true, "rows": [\n' % k + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % pal
if __name__ == '__main__':
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    a = s.index('\t"bat1": {"rows": [')
    b = s.index('}},', s.index('\t"bat2": {"rows": [')) + 3
    s = s[:a] + '\n'.join(entry(k) for k in ('bat1', 'bat2', 'bat_hang')) + s[b:]
    open(P, 'w').write(s)
    print('ok', {k: F.shape[:2][::-1] for k, F in FR.items()}, len(cols))
