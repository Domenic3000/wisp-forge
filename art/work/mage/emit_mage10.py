# Writes the mage's frames and anchors (mage10.py) into defs.gd, in place of the old ones.
import sys, json
sys.path.insert(0, '/home/claude/tools/art')
import mage10 as mage9
P = '/home/claude/wisp-forge/game/scripts/defs.gd'
L = open(P).read().split('\n')
a = L.index('\t"mage": {"rows": [')
b = L.index('\t"slime": {"rows": [')
pal = ', '.join('"%s": "%s"' % (k, v) for k, v in mage9.PAL.items())
out = []
for n, rows in mage9.FRAMES.items():
    out.append('\t"%s": {"rows": [' % n)
    out += ['\t\t\t"%s",' % r for r in rows]
    out.append('\t\t],')
    out.append('\t\t"pal": {%s}},' % pal)
L = L[:a] + out + L[b:]
a = L.index('const MAGE_ANCHORS := {')
b = a + 1
while L[b] != '}':
    b += 1
an = ['\t"%s": %s,' % (n, json.dumps(v).replace('"hat"', '"hat"')) for n, v in mage9.ANCHORS.items()]
L = L[:a + 1] + an + L[b:]
open(P, 'w').write('\n'.join(L))
print('ok', len(mage9.FRAMES))
