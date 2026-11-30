# The villagers' and guards' frames at 23 x 24 (30 Nov; the user's second size, after the doors went to 28 and the
# mage's redesign: "give me the new table for the villagers"): six roles and a guard with two loadouts, right-facing,
# their own outline, soles on the bottom row, read from the palette-ID atlases (art/references/villagers/23x24/indexed,
# art/references/guards/23x24/indexed: the red channel is the palette slot, 1..24) and written as
# game/scripts/folk_sprites.gd: role -> pose -> rows, each pixel a letter for its slot ("." empty, "a" slot 1 ...).
# A guard's four attack frames (31 wide, the 8 extra columns on the right for the weapon) get 8 empty columns on the
# left too, so they're centred on the same feet as the rest (39 wide). folk_art.gd colours them per person from the
# user's palette families (palette_schema.json), by the person's seed. (The 19 x 21 set: build_villagers.py.)
# python3 build_villagers24.py
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/'
V, G = R + 'villagers/23x24/', R + 'guards/23x24/'
W, H = 23, 24
ROLES = ['townsfolk', 'shopkeeper', 'smith', 'farmer', 'trader', 'outpost']
ROWS = [('stand', 1), ('breathe', 1), ('blink', 1), ('sleep', 1), ('walk', 4), ('talk', 2), ('wave', 2), ('work', 2), ('flee', 4), ('jab', 1)]
GUARDS = {'guard_spear': 'spear_shield', 'guard_sword': 'sword_shield'}


def name(p, n, i):
    return p if n == 1 else '%s%d' % (p, i)


def rows_of(im):
    out = []
    for y in range(im.height):
        s = ''
        for x in range(im.width):
            px = im.getpixel((x, y))
            assert px[3] in (0, 255) and (px[3] == 0 or 1 <= px[0] <= 24), px
            s += '.' if px[3] == 0 else chr(ord('a') + px[0] - 1)
        out.append(s)
    return out


def cell(im, r, i, w=W):
    return im.crop((i * w, r * H, i * w + w, r * H + H))


def poses(im):
    out = []
    for r, (p, n) in enumerate(ROWS):
        for i in range(n):
            rows = rows_of(cell(im, r, i))
            assert any(c != '.' for s in rows for c in s), (p, i)
            out.append('\t\t"%s": %s,' % (name(p, n, i), json.dumps(rows)))
    return out


out = ['## The villagers\' and guards\' pictures, the user\'s own (23 x 24 since 30 Nov; 19 x 21 on 28 Nov): six roles and two',
       '## guard loadouts, each pose as rows of palette slots (a letter per pixel: "." empty, "a" slot 1 the outline ... see',
       '## palette_schema.json). Made by art/work/villagers/build_villagers24.py from the user\'s atlases; folk_art.gd colours',
       '## them per person. A guard\'s "attack0".."attack3" are 39 wide (the user\'s 31, padded on the left to keep the feet',
       '## centred), the rest 23. Do not edit by hand.',
       'extends RefCounted', '', 'const ROLES := {']
for role in ROLES:
    im = Image.open(V + 'indexed/%s_palette_ids_92x240.png' % role).convert('RGBA')
    assert im.size == (92, 240), im.size
    out.append('\t"%s": {' % role)
    out += poses(im)
    out.append('\t},')
for key, lo in GUARDS.items():
    im = Image.open(G + 'indexed/%s_palette_ids_92x240.png' % lo).convert('RGBA')
    at = Image.open(G + 'indexed/%s_attack_palette_ids_124x24.png' % lo).convert('RGBA')
    assert im.size == (92, 240) and at.size == (124, 24), (im.size, at.size)
    out.append('\t"%s": {' % key)
    out += poses(im)
    for i in range(4):
        rows = ['........' + s for s in rows_of(at.crop((i * 31, 0, i * 31 + 31, 24)))]
        out.append('\t\t"attack%d": %s,' % (i, json.dumps(rows)))
    out.append('\t},')
out.append('}')
sch = json.load(open(V + 'palette_schema.json'))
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
