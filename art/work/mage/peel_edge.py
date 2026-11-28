# The mage's doubled edge (28 Nov; user: "a few extra black pixels around the edge where there is more than one
# black pixel on the edge"): his frames carry his reference's own near-black edge, and the game draws its own
# outline round every sprite, so where his edge pixel was near black the outline was two pixels thick. The
# near-black pixels on his outer edge are taken out of the frames; the game's outline then takes their place, one
# pixel thick, exactly where his edge was. (Done in the frames, not in the outline drawing: his hat tip and cloak
# hide their own outline wherever his body's outline is, and that has to be where it really is drawn.)
import re
P = '/home/claude/wisp-forge/game/scripts/defs.gd'
s = open(P).read()
sp = s.index('const SPRITES := {')
def lum(h):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return (0.3 * r + 0.59 * g + 0.11 * b) / 255
total = 0
for m in list(re.finditer(r'\n\t"(mage[a-z0-9_]*)": \{"rows": \[\n(.*?)\t\t\],\n\t\t"pal": \{(.*?)\}\}', s[sp:], re.S)):
    key, rb, pb = m.groups()
    rows = re.findall(r'"([^"]*)"', rb)
    pal = dict(re.findall(r'"(.)": "(#[0-9a-f]{6})"', pb))
    H, W = len(rows), len(rows[0])
    g = [list(r) for r in rows]
    op = lambda x, y: 0 <= x < W and 0 <= y < H and g[y][x] != '.'
    out = [(x, y) for y in range(H) for x in range(W)
           if op(x, y) and lum(pal[g[y][x]]) < 0.075 and any(not op(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in out: g[y][x] = '.'
    total += len(out)
    new_rows = ''.join('\t\t\t"%s",\n' % ''.join(r) for r in g)
    a = sp + m.start(2); b = sp + m.end(2)
    s = s[:a] + new_rows + s[b:]
    sp = s.index('const SPRITES := {')
open(P, 'w').write(s)
print('took out', total, 'near-black edge pixels')
