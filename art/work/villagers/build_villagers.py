# The villagers' and guards' frames (28 Nov; the user's own family: six roles and a guard with two loadouts, 19 x 21
# frames, right-facing, their own outline), drawn by folk_draw.py (a port of the user's drawing scripts, with the fixes
# they asked for: the torso no longer turned backwards, and the guard's attacks redone) and written as
# game/scripts/folk_sprites.gd: role -> pose -> rows, each pixel a letter for its palette slot ("." empty, "a" slot 1
# ...). folk_art.gd colours them per person from the user's palette families (palette_schema.json), by the person's
# seed. A guard's attack frames are 27 wide (4 spare columns each side; the feet in the same place).
# python3 build_villagers.py [--check]   (--check: folk_draw.py with its fixes off draws the user's atlases exactly)
import json, sys
sys.path.insert(0, '/home/claude/wisp-forge/art/work/villagers')
import folk_draw as F
from PIL import Image
R = '/home/claude/wisp-forge/art/references/'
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


def check():
    bad = 0
    for role in F.ROLES:
        im = Image.open(R + 'villagers/indexed/%s_palette_ids_76x210.png' % role).convert('RGBA')
        for r, (p, n) in enumerate(ROWS):
            for i in range(n):
                if rows_of(im.crop((i * 19, r * 21, i * 19 + 19, r * 21 + 21))) != rows_of(F.villager(p, i, role, False)):
                    bad += 1
                    print('differs', role, p, i)
    for lo in F.LOADOUTS:
        im = Image.open(R + 'guards/indexed/%s_palette_ids_76x231.png' % lo).convert('RGBA')
        for r, (p, n) in enumerate(F.GUARD_ANIMS):
            for i in range(n):
                if rows_of(im.crop((i * 19, r * 21, i * 19 + 19, r * 21 + 21))) != rows_of(F.guard(p, i, lo, False)):
                    bad += 1
                    print('differs', lo, p, i)
    print('check:', 'the drawing matches the user\'s atlases' if bad == 0 else '%d frames differ' % bad)
    return bad == 0


if '--check' in sys.argv:
    sys.exit(0 if check() else 1)
out = ['## The villagers\' and guards\' pictures, the user\'s own (28 Nov): six roles and two guard loadouts, each pose as rows of',
       '## palette slots (a letter per pixel: "." empty, "a" slot 1 the outline ... see palette_schema.json). Made by',
       '## art/work/villagers/build_villagers.py (folk_draw.py, with the torso and guard-attack fixes); folk_art.gd colours',
       '## them per person. A guard\'s "attack0".."attack3" are 27 wide, the rest 19. Do not edit by hand.',
       'extends RefCounted', '', 'const ROLES := {']
for role in F.ROLES:
    out.append('\t"%s": {' % role)
    for p, n in ROWS:
        for i in range(n):
            out.append('\t\t"%s": %s,' % (name(p, n, i), json.dumps(rows_of(F.villager(p, i, role, True)))))
    out.append('\t},')
for key, lo in GUARDS.items():
    out.append('\t"%s": {' % key)
    for p, n in F.GUARD_ANIMS:
        for i in range(n):
            out.append('\t\t"%s": %s,' % (name(p, n, i), json.dumps(rows_of(F.guard(p, i, lo, True)))))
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
