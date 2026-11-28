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
# the cape's pixels (relative to its anchor) for the rig
a = L.index('const MAGE_ANCHORS := {')
cape = ', '.join('[%d, %d, "%02x%02x%02x"]' % (x - mage9.CAPE_AT[0], y - mage9.CAPE_AT[1], *c) for (x, y), c in sorted(mage9.CAPE_PX.items()) if y - mage9.CAPE_AT[1] < 4)   # (its last row off: user, 28 Nov)
if 'const MAGE_CAPE := [' in '\n'.join(L):
    i = [k for k, l in enumerate(L) if l.startswith('const MAGE_CAPE := [')][0]
    L[i] = 'const MAGE_CAPE := [%s]' % cape
else:
    L.insert(a, '## the mage\'s cloak, lifted out of his frames so mage_rig.gd can let it flow: [dx, dy, colour] from MAGE_ANCHORS "cape"')
    L.insert(a + 1, 'const MAGE_CAPE := [%s]' % cape)
open(P, 'w').write('\n'.join(L))
print('ok', len(mage9.FRAMES))
