# A preview of the mage's movements (28 Nov): walking forward with his arm swinging, walking backwards, a jump
# and landing, swimming, a glance back; the cloak driven by the same spring as mage_rig.gd's
import sys; sys.path.insert(0, '/home/claude/tools/art')
import m10_show as M
from PIL import Image
seq = []
cs = cv = 0.0; cst = 0.0; prev = 0.0; t = 0
def push(name, vx, lean=0.0, dy=0, water=False, label=''):
    global cs, cv, cst, prev, t
    acc = vx - prev; prev = vx
    ts = max(-2, min(6, vx * 1.6 + acc * 2.0))
    cv += (ts - cs) * 0.12 - cv * 0.22; cs += cv
    cst += (max(0, min(1.2, max(cs, 0) * 0.22)) - cst) * 0.15
    t += 2
    f = M.render(name, lean, t=t, cs=cs, cst=cst)
    bg = Image.new('RGBA', (60, 40), (38, 33, 44, 255))
    if water:
        for y in range(4, 40):
            for x in range(60): bg.putpixel((x, y), (40, 70, 110, 255) if (x + y + t // 3) % 7 else (60, 96, 140, 255))
    else:
        for x in range(60):
            bg.putpixel((x, 37), (120, 92, 66, 255)); bg.putpixel((x, 38), (72, 50, 40, 255)); bg.putpixel((x, 39), (72, 50, 40, 255))
    bg.alpha_composite(f, (14, 6 + dy))
    seq.append(bg.resize((60 * 6, 40 * 6), Image.NEAREST))
W = ['mage_walk%d' % i for i in range(1, 7)]
for k in range(6): push('mage', 0)
for k in range(24): push(W[(k // 2) % 6], 1.5, -0.15)                 # forward
for k in range(8): push('mage', 0)
for k in range(24): push(W[5 - (k // 2) % 6], -1.5, 0.1)              # backwards (facing the cursor)
for k in range(6): push('mage', 0)
for k, dy in enumerate([0, -3, -6, -8, -9, -8, -6, -3, 0]): push('mage_jump' if k < 4 else 'mage_fall', 0, 0, dy)
for k in range(6): push('mage_land', 0)
for k in range(6): push('mage', 0)
for k in range(20): push('mage_swim%d' % ((k // 5) % 2 + 1), 0.4, 0, -2, True)
for k in range(6): push('mage', 0)
for k in range(14): push('mage_look', 0)
for k in range(6): push('mage', 0)
for k in range(16): push('mage_dig%d' % ((k // 4) % 2 + 1), 0, 0.9)
for k in range(6): push('mage', 0)
sa = 0.0
for k in range(50):
    n = 'mage_die1' if k < 8 else 'mage_die2' if k < 16 else 'mage_die3' if k < 26 else 'mage_die4'
    sa += ((0.0 if k < 8 else 1.45) - sa) * 0.25
    push(n, 0, sa)
seq[0].save('/mnt/user-data/outputs/mage_moves.gif', save_all=True, append_images=seq[1:], duration=80, loop=0)
print(len(seq))
