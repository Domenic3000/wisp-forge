# The new slime into defs.gd (28 Nov; user: "yes ok i like that slime you can replace the old one"): its rest
# pose, 7 frames squashing as it lands (slime_s1..7) and 7 stretching as it jumps (slime_j1..7), all on one
# canvas so its feet stay put. (wrap.py makes the frames: the user's look, the template's motion.)
import sys; sys.path.insert(0, '/home/claude/codixel-work/foes/slime2')
from wrap import all_frames
from PIL import Image
import numpy as np
fr = all_frames()
SPR = {}
for row, i, im in fr:
    if row == 'squash':
        SPR['slime' if i == 0 else 'slime_s%d' % i] = im
    elif i > 0:
        SPR['slime_j%d' % i] = im
boxes = [im.getbbox() for im in SPR.values()]
box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
for k in SPR: SPR[k] = SPR[k].crop(box)
ORDER = ['slime'] + ['slime_s%d' % i for i in range(1, 8)] + ['slime_j%d' % i for i in range(1, 8)]
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-+=[]{};:,<>?/|~'
allc = [im.getpixel((x, y))[:3] for im in SPR.values() for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))[3]]
q = Image.new('RGB', (len(allc), 1)); q.putdata(allc)
qq = q.quantize(20, method=Image.Quantize.MEDIANCUT).convert('RGB')
m = dict(zip(allc, qq.getdata()))
cols = sorted(set(m.values()), key=sum); ch = {c: CH[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
def entry(k):
    im = SPR[k]
    rows = [''.join(ch[m[im.getpixel((x, y))[:3]]] if im.getpixel((x, y))[3] else '.' for x in range(im.width)) for y in range(im.height)]
    return '\t"%s": {"rows": [\n' % k + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % pal
if __name__ == '__main__':
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    # the old slime's two frames out, the new ones in their place
    a = s.index('\t"slime": {"rows": [')
    b = s.index('}},', s.index('\t"slime2": {"rows": [')) + 3
    s = s[:a] + '\n'.join(entry(k) for k in ORDER) + s[b:]
    open(P, 'w').write(s)
    print('ok', SPR['slime'].size, len(cols), 'colours')
