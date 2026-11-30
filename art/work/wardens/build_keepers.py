# The crypt wardens, the user's Fallen Keepers (30 Nov): three builds (the Knight, the Sentinel, the Seer), 48 x 48,
# read from their palette-ID atlases (the red channel is the slot, 1..17) and written as game/scripts/keeper_sprites.gd:
# build -> "<action><n>" -> rows of slot letters ("." empty, "a" slot 1 ...), with the crypts' colours and the accent rule
# (keeper_art.gd colours them per warden). python3 build_keepers.py
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/wardens/'
K = json.load(open(R + 'keepers.json'))
S = json.load(open(R + 'palette_schema.json'))
out = ['## The crypt wardens\' pictures, the user\'s Fallen Keepers (30 Nov): each build\'s poses as rows of palette slots (a',
       '## letter per pixel: "." empty, "a" slot 1 the outline ... "q" slot 17 the accent\'s light), 48 x 48, facing right,',
       '## feet on the bottom row. Made by art/work/wardens/build_keepers.py from art/references/wardens/. Do not edit by hand.',
       'extends RefCounted', '', 'const BUILDS := {']
counts = {}
for b, bd in K['builds'].items():
    im = Image.open(R + bd['id_atlas']).convert('RGBA')
    out.append('\t"%s": {' % b)
    n = 0
    for act in bd['row_order']:
        a = bd['animations'][act]
        for i, f in enumerate(a['frames']):
            x, y, w, h = f['rect']
            assert (w, h) == (48, 48)
            rows = []
            for yy in range(y, y + h):
                s = ''
                for xx in range(x, x + w):
                    p = im.getpixel((xx, yy))
                    assert p[3] in (0, 255) and (p[3] == 0 or 1 <= p[0] <= 17), p
                    s += '.' if p[3] == 0 else chr(ord('a') + p[0] - 1)
                rows.append(s)
            assert any(c != '.' for r in rows for c in r), (b, act, i)
            out.append('\t\t"%s%d": %s,' % (act, i + 1, json.dumps(rows)))
            n += 1
    out.append('\t},')
    counts[b] = n
out.append('}')
slots = [S['id_to_slot'][str(k)] for k in range(1, 18)]
out.append('const SLOTS := %s' % json.dumps(slots))
out.append('## each crypt\'s colours, slot by slot (the accent slots are replaced by the biome\'s accent)')
out.append('const CRYPTS := {')
for c, cd in S['crypts'].items():
    out.append('\t"%s": %s,' % (c, json.dumps([cd['colors'][s] for s in slots])))
out.append('}')
open('/home/claude/wisp-forge/game/scripts/keeper_sprites.gd', 'w').write('\n'.join(out) + '\n')
print(counts)
