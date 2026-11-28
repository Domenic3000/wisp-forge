# The slime, bat and imp from the user's third set of pictures (28 Nov), read back square for square (read.py),
# with frames made by swinging whole wings and squashing the whole slime (anim3.py). Writes them into defs.gd.
# (The two skeletons wait for new pictures: user, 28 Nov, "do the ones that match for now ill get you other
# images for ones that dont".)
import sys; sys.path.insert(0, '/home/claude/codixel-work/foes/v3')
from anim3 import *
import numpy as np
D = '/home/claude/codixel-work/foes/v3/'
SPR = {}
# the slime: at rest, squashed (taking two plain rows out and doubling two columns by its sides) and stretched
# for a hop (the other way round), so its face keeps every pixel
base = np.array(Image.open(D + 'f_slime.png').convert('RGBA'))
def rows_cols(A, drop_r=(), dup_r=(), drop_c=(), dup_c=()):
    R = []
    for y in range(A.shape[0]):
        if y in drop_r: continue
        R.append(A[y])
        if y in dup_r: R.append(A[y])
    B = np.stack(R); C = []
    for x in range(B.shape[1]):
        if x in drop_c: continue
        C.append(B[:, x])
        if x in dup_c: C.append(B[:, x])
    return Image.fromarray(np.stack(C, axis=1))
sl = [Image.fromarray(base), rows_cols(base, drop_r=(1, 4), dup_c=(3, 16)), rows_cols(base, dup_r=(1, 4), drop_c=(3, 16))]
W = max(i.width for i in sl); H = max(i.height for i in sl)
def standing(im):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.paste(im, ((W - im.width) // 2, H - im.height)); return o
SPR['slime'], SPR['slime2'], SPR['slime3'] = [standing(i) for i in sl]
# the bat: wings up (as drawn), level, and down, the head kept over the near wing; its body up a pixel on the
# down stroke
bat = pad(Image.open(D + 'f_bat.png'), 1, 2, 1, 6)
Lm = lambda x, y: (((y - 2) < 12) & ((x - 1) <= 15)) | (((y - 2) < 17) & ((x - 1) <= 12))
Rm = lambda x, y: ((y - 2) <= 13) & ((x - 1) >= 17)
Hd = lambda x, y: ((x - 1) >= 19) & ((y - 2) >= 14)
def bat_at(a, b):
    return swing(bat, [(Lm, (15, 16), -a, 1.0, 4.0), (Rm, (20, 15), b, 1.0, 4.0)], top=Hd)
SPR['bat1'] = bat; SPR['bat2'] = bat_at(30, 30); SPR['bat3'] = shift(bat_at(55, 45), 0, -1)
# the imp: wings level (as drawn), beating down and raised up; its arms, tail and feet never move
imp = pad(Image.open(D + 'f_imp.png'), 1, 5, 1, 3)
Li = lambda x, y: ((x - 1) <= 13) & ((y - 5) <= 19)
Ri = lambda x, y: ((x - 1) >= 27) & ((y - 5) <= 19)
Below = lambda x, y: (y - 5) >= 20
def imp_at(a):
    return swing(imp, [(Li, (15, 18), -a, 1.0, 3.0), (Ri, (27, 18), a, 1.0, 3.0)], top=Below)
SPR['imp'] = imp; SPR['imp2'] = imp_at(24); SPR['imp3'] = imp_at(-24)
def trim(group):
    # one box for a foe's frames (the union of what they cover), so they stay put relative to each other
    boxes = [SPR[k].getbbox() for k in group]
    box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    for k in group: SPR[k] = SPR[k].crop(box)
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-+=[]{};:,<>?/|~'
def encode(group, n=24):
    # one palette per foe: its near-identical colours (each square's average) merged, at most n
    allc = [c[:3] for k in group for c in SPR[k].getdata() if c[3]]
    q = Image.new('RGB', (len(allc), 1)); q.putdata(allc)
    qq = q.quantize(n, method=Image.Quantize.MEDIANCUT).convert('RGB')
    m = dict(zip(allc, qq.getdata()))
    cols = sorted(set(m.values()), key=sum); ch = {c: CH[i] for i, c in enumerate(cols)}
    out = {}
    for k in group:
        im = SPR[k]
        rows = [''.join(ch[m[im.getpixel((x, y))[:3]]] if im.getpixel((x, y))[3] else '.' for x in range(im.width)) for y in range(im.height)]
        out[k] = (rows, {v: '#%02x%02x%02x' % c for c, v in ch.items()})
    return out
GROUPS = [['slime', 'slime2', 'slime3'], ['bat1', 'bat2', 'bat3'], ['imp', 'imp2', 'imp3']]
FRAMES = {}
for g in GROUPS:
    trim(g); FRAMES.update(encode(g))
if __name__ == '__main__':
    P = '/home/claude/wisp-forge/game/scripts/defs.gd'
    s = open(P).read()
    for k, (rows, pal) in FRAMES.items():
        if ('\t"%s": {"rows": [' % k) not in s:
            # a new frame goes in after its foe's frame before it
            prev = {'slime3': 'slime2', 'bat3': 'bat2', 'imp3': 'imp2'}[k]
            a = s.index('}},', s.index('\t"%s": {"rows": [' % prev)) + 3
            s = s[:a] + '\n\t"%s": {"rows": []}},' % k + s[a:]
        a = s.index('\t"%s": {"rows": [' % k)
        b = s.index('}},', a) + 3
        body = '\t"%s": {"rows": [\n' % k + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},' % ', '.join('"%s": "%s"' % kv for kv in pal.items())
        s = s[:a] + body + s[b:]
    open(P, 'w').write(s)
    print('ok', {k: (len(r[0][0]), len(r[0]), len(r[1])) for k, r in FRAMES.items()})
