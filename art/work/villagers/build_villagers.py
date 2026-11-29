# The villagers' and guards' frames (28 Nov; the user's own family: six roles and a guard with two loadouts, 19 x 21
# frames, right-facing, their own outline; their second packages, with the side-profile bodies they fixed themselves),
# read from the palette-ID atlases (art/references/villagers/indexed, art/references/guards/indexed: the red channel is
# the palette slot, 1..24) and written as game/scripts/folk_sprites.gd: role -> pose -> rows, each pixel a letter for its
# slot ("." empty, "a" slot 1 ...). A guard's four attack frames are guard_draw.py's (the user's drawing with the attack
# redone, 27 wide); everything else is as the user drew it. folk_art.gd colours them per person from the user's palette
# families (palette_schema.json), by the person's seed.
# python3 build_villagers.py [--check]   (--check: guard_draw.py with its fix off draws the user's attack frames exactly)
import json, sys
sys.path.insert(0, '/home/claude/wisp-forge/art/work/villagers')
import guard_draw as G
from PIL import Image
R = '/home/claude/wisp-forge/art/references/'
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
            s += '.' if px[3] == 0 else chr(ord('a') + px[0] - 1)
        out.append(s)
    return out


def cell(im, r, i):
    return im.crop((i * 19, r * 21, i * 19 + 19, r * 21 + 21))


if '--check' in sys.argv:
    bad = 0
    for lo in G.LOADOUTS:
        im = Image.open(R + 'guards/indexed/%s_palette_ids_76x231.png' % lo).convert('RGBA')
        for i in range(4):
            if rows_of(cell(im, 10, i)) != rows_of(G.attack(i, lo, False)):
                bad += 1
                print('differs', lo, i)
    print('check:', 'the drawing matches the user\'s attack frames' if bad == 0 else '%d frames differ' % bad)
    sys.exit(1 if bad else 0)

out = ['## The villagers\' and guards\' pictures, the user\'s own (28 Nov): six roles and two guard loadouts, each pose as rows of',
       '## palette slots (a letter per pixel: "." empty, "a" slot 1 the outline ... see palette_schema.json). Made by',
       '## art/work/villagers/build_villagers.py from the user\'s atlases (a guard\'s attack redone: guard_draw.py);',
       '## folk_art.gd colours them per person. A guard\'s "attack0".."attack3" are 27 wide, the rest 19. Do not edit by hand.',
       'extends RefCounted', '', 'const ROLES := {']
for role in ROLES:
    im = Image.open(R + 'villagers/indexed/%s_palette_ids_76x210.png' % role).convert('RGBA')
    out.append('\t"%s": {' % role)
    for r, (p, n) in enumerate(ROWS):
        for i in range(n):
            out.append('\t\t"%s": %s,' % (name(p, n, i), json.dumps(rows_of(cell(im, r, i)))))
    out.append('\t},')
for key, lo in GUARDS.items():
    im = Image.open(R + 'guards/indexed/%s_palette_ids_76x231.png' % lo).convert('RGBA')
    out.append('\t"%s": {' % key)
    for r, (p, n) in enumerate(ROWS):
        for i in range(n):
            out.append('\t\t"%s": %s,' % (name(p, n, i), json.dumps(rows_of(cell(im, r, i)))))
    for i in range(4):
        out.append('\t\t"attack%d": %s,' % (i, json.dumps(rows_of(G.attack(i, lo, True)))))
    out.append('\t},')
out.append('}')
sch = json.load(open(R + 'villagers/palette_schema.json'))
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
