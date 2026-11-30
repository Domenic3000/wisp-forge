# The mage, the user's own 32 x 32 sheets (30 Nov, "Mage_32_Movement_1": the cloak drawn into every frame, the staff
# apart) to Defs entries: each pose as two sprites, "<key>" his back layer (the cloak, the far arm behind the staff)
# and "<key>_f" his front layer (body, near arm, the fingers over the shaft), both own-outlined; "mstaff" the staff
# (7 x 32, grip (3, 21)); MAGE_ANCHORS per pose: the grip's centre, the staff's authored angle (degrees clockwise from
# upright) and his eyes (the eye colour's pixels; none while he blinks or lies dead); MAGE_GEM, the staff's gem mask.
# python3 build_mage32.py  -> mage32_defs.txt (the sprite entries) and mage32_consts.txt (the consts)
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/mage/mage32/'
J = json.load(open(R + 'mage.json'))
BACK = Image.open(R + 'body/back_sheet.png').convert('RGBA')
FRONT = Image.open(R + 'body/front_sheet.png').convert('RGBA')
FULL = Image.open(R + 'body/sheet.png').convert('RGBA')
STAFF = Image.open(R + 'staff/staff.png').convert('RGBA')
EYE = tuple(int(J['palette']['eye_color'][i:i + 2], 16) for i in (1, 3, 5))
NAMES = {'idle': ['mage', 'mage_idle2', 'mage_idle3', 'mage_idle4'], 'blink': ['mage_blink'], 'glance_back': ['mage_look'],
         'walk': ['mage_walk%d' % i for i in range(1, 7)], 'jump': ['mage_jump', 'mage_jump2'], 'fall': ['mage_fall', 'mage_fall2'],
         'float': ['mage_float', 'mage_float2', 'mage_float3', 'mage_float4'], 'land': ['mage_land'], 'cast': ['mage_cast', 'mage_cast2'],
         'hurt': ['mage_hurt'], 'swim': ['mage_swim1', 'mage_swim2'], 'dig': ['mage_dig1', 'mage_dig2'],
         'die': ['mage_die1', 'mage_die2', 'mage_die3', 'mage_die4'], 'cast_up': ['mage_castup'], 'cast_down': ['mage_castdown'],
         'walk_backwards': ['mage_back%d' % i for i in range(1, 7)], 'stop': ['mage_stop1', 'mage_stop2']}
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
cols = set()
for im in (BACK, FRONT, STAFF):
    for p in im.getdata():
        if p[3]:
            assert p[3] == 255, p
            cols.add(p[:3])
cols = sorted(cols, key=sum)
assert len(cols) <= len(L), len(cols)
ch = {c: L[i] for i, c in enumerate(cols)}
pal = '{' + ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols) + '}'
def rows(im):
    return [''.join(ch[im.getpixel((x, y))[:3]] if im.getpixel((x, y))[3] else '.' for x in range(im.width)) for y in range(im.height)]
def entry(key, im):
    return '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % r for r in rows(im)) + '\t\t],\n\t\t"pal": %s},\n' % pal
spr = ['\t# The mage, the user\'s own 32 x 32 frames (30 Nov; art/work/mage/build_mage32.py): "<pose>" his back layer, "<pose>_f"\n'
       '\t# his front layer, the staff ("mstaff") drawn between them by mage_rig.gd. Do not edit by hand.\n']
anch = []
seen = set()
for act, keys in NAMES.items():
    a = J['animations'][act]
    assert len(a['frames']) == len(keys), (act, len(a['frames']))
    for key, fr in zip(keys, a['frames']):
        x, y, w, h = fr['rect']
        assert (w, h) == (32, 32)
        b, f, full = BACK.crop((x, y, x + w, y + h)), FRONT.crop((x, y, x + w, y + h)), FULL.crop((x, y, x + w, y + h))
        spr.append(entry(key, b))
        spr.append(entry(key + '_f', f))
        eyes = [[xx, yy] for yy in range(32) for xx in range(32) if full.getpixel((xx, yy))[3] and full.getpixel((xx, yy))[:3] == EYE]
        g = fr['grip_center']
        anch.append('\t"%s": {"grip": [%s, %s], "deg": %s, "eyes": %s},' % (key, g[0], g[1], fr['preview_staff_degrees'], json.dumps(eyes)))
        seen.add(key)
spr.append(entry('mstaff', STAFF))
st = J['staff']
gem = st['gem_pixels']
consts = ['## the mage, the user\'s own 32 x 32 frames (30 Nov; build_mage32.py): per pose the grip\'s centre (the staff\'s pivot,',
          '## its pixel (3, 21) at centre (3.5, 21.5)), the staff\'s authored angle (degrees clockwise from upright: it holds it',
          '## unless he\'s casting) and his eyes (for their glow)',
          'const MAGE_ANCHORS := {'] + anch + ['}',
          '## the staff\'s gem: [x, y, intensity 0-255] (the spell\'s colour times intensity / 255), its grip and where spells leave it',
          'const MAGE_GEM := %s' % json.dumps(gem),
          'const MAGE_GRIP := Vector2(%s, %s)' % tuple(st['grip_center']),
          'const MAGE_EMIT := Vector2(%s, %s)' % tuple(st['gem_emitter_center'])]
open('/home/claude/wisp-forge/art/work/mage/mage32_defs.txt', 'w').write(''.join(spr))
open('/home/claude/wisp-forge/art/work/mage/mage32_consts.txt', 'w').write('\n'.join(consts) + '\n')
print(len(cols), 'colours', len(seen), 'poses')
for l in anch[:6] + anch[-8:]:
    print(l)
