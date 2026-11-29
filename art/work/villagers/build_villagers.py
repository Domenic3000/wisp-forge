# The villagers' frames (28 Nov; the user's own family: six roles, 19 x 21 frames, right-facing, their own outline),
# read from the palette-ID atlases (art/references/villagers/indexed: the red channel is the palette slot, 1..24) and
# written as game/scripts/folk_sprites.gd: role -> pose -> rows, each pixel a letter for its slot ("." empty, "a" slot 1
# ...). folk_art.gd colours them per person from the user's palette families (palette_schema.json), by the person's seed.
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/villagers/'
ROLES = ['townsfolk', 'shopkeeper', 'smith', 'farmer', 'trader', 'outpost']
ROWS = [('stand', 1), ('breathe', 1), ('blink', 1), ('sleep', 1), ('walk', 4), ('talk', 2), ('wave', 2), ('work', 2), ('flee', 4), ('jab', 1)]
def name(p, n, i):
    return p if n == 1 else '%s%d' % (p, i)
out = ['## The villagers\' pictures, the user\'s own (28 Nov): six roles, each pose as rows of palette slots (a letter per',
       '## pixel: "." empty, "a" slot 1 the outline ... see palette_schema.json). Made by art/work/villagers/build_villagers.py',
       '## from the user\'s palette-ID atlases; folk_art.gd colours them per person. Do not edit by hand.',
       'extends RefCounted', '', 'const ROLES := {']
for role in ROLES:
    im = Image.open(R + 'indexed/%s_palette_ids_76x210.png' % role).convert('RGBA')
    out.append('\t"%s": {' % role)
    for r, (p, n) in enumerate(ROWS):
        for i in range(n):
            rows = []
            for y in range(21):
                s = ''
                for x in range(19):
                    px = im.getpixel((i * 19 + x, r * 21 + y))
                    s += '.' if px[3] == 0 else chr(ord('a') + px[0] - 1)
                rows.append(s)
            out.append('\t\t"%s": %s,' % (name(p, n, i), json.dumps(rows)))
    out.append('\t},')
out.append('}')
sch = json.load(open(R + 'palette_schema.json'))
out.append('')
out.append('## the user\'s palette families (palette_schema.json): each group\'s choices, [shadow, base, light]')
out.append('const FAMILIES := {')
for g in sch['group_order']:
    out.append('\t"%s": %s,' % (g, json.dumps([[f['shadow'], f['base'], f['light']] for f in sch['families'][g]])))
out.append('}')
out.append('const GROUP_ORDER := %s' % json.dumps(sch['group_order']))
out.append('const FIXED := %s' % json.dumps(sch['fixed_colors']))
out.append('const SLOTS := %s' % json.dumps([sch['id_to_slot'][str(k)] for k in range(1, 25)]))
open('/home/claude/wisp-forge/game/scripts/folk_sprites.gd', 'w').write('\n'.join(out) + '\n')
print('ok', len(out))
