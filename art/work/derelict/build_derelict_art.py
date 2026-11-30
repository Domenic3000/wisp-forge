# From the user's derelict pack (30 Nov, "Derelict_Spaceships_1"; art only, nothing about the stations' cells or
# behaviour): (1) the aliens' looks: the Hull Mite (the skitter), the Ribbon Eel and the Vacuum Jelly (drifters, by
# id), the Hollow EVA (the brute), the Siphon Matron (the Broodmother): their sheets as base64 PNGs, every action's
# frame rectangles and timings, their pivots, written to game/scripts/alien_art.gd; (2) the mage in zero gravity
# (drift 4, thrust 3, brake 2, cast 2; 64 x 48 cells, origin (24, 40)): back and front layers as Defs sprites
# "mage_zg_<action><n>" and "_f", their MAGE_ANCHORS lines (grip, angle, eyes, origin), to mage_zg_defs.txt and
# mage_zg_anchors.txt. python3 build_derelict_art.py
import base64, io, json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/derelict/'
def b64(im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()
KINDS = {'hull_mite': 'aliens/hull_mite.json', 'ribbon_eel': 'aliens/ribbon_eel.json', 'vacuum_jelly': 'aliens/vacuum_jelly.json',
         'hollow_eva': 'enemies/hollow_eva.json', 'siphon_matron': 'bosses/siphon_matron.json'}
out = ['extends RefCounted', '## The derelict stations\' aliens as the user drew them (30 Nov; art/work/derelict/build_derelict_art.py from',
       '## art/references/derelict/): each sheet (base64 PNG), every action\'s frames ([x, y, w, h, ms]) and the sheet\'s pivot',
       '## (feet for walkers, the middle for floaters). alien.gd picks the frame; the aliens\' bodies and behaviour are as',
       '## before. Do not edit by hand.', '']
sheets, anims, pivots = {}, {}, {}
for k, jf in KINDS.items():
    d = json.load(open(R + jf))
    im = Image.open(R + d['sheet']).convert('RGBA')
    sheets[k] = b64(im)
    anims[k] = {a: [f['rect'] + [f.get('duration_ms') or 150] for f in v['frames']] for a, v in d['animations'].items()}
    pivots[k] = d['pivot']
out.append('const PIVOT := %s' % json.dumps(pivots))
out.append('const ANIMS := %s' % json.dumps(anims))
out.append('const SHEETS := {')
for k, s in sheets.items():
    out.append('\t"%s": "%s",' % (k, s))
out.append('}')
out.append('')
out.append('static func image(k: String) -> Image:')
out.append('\tvar img := Image.new()')
out.append('\timg.load_png_from_buffer(Marshalls.base64_to_raw(SHEETS[k]))')
out.append('\treturn img')
open('/home/claude/wisp-forge/game/scripts/alien_art.gd', 'w').write('\n'.join(out) + '\n')
print('aliens', {k: {a: len(v) for a, v in anims[k].items()} for k in anims})
# the mage in zero gravity
M = json.load(open(R + 'mage_zero_g.json'))
back = Image.open(R + 'mage_zero_g/back.png').convert('RGBA')
front = Image.open(R + 'mage_zero_g/front.png').convert('RGBA')
EYE = (0xED, 0xB4, 0xFF)
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
cols = sorted({p[:3] for im in (back, front) for p in im.getdata() if p[3]}, key=sum)
assert len(cols) <= len(L)
ch = {c: L[i] for i, c in enumerate(cols)}
pal = '{' + ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols) + '}'
def rows(im):
    return [''.join(ch[im.getpixel((x, y))[:3]] if im.getpixel((x, y))[3] else '.' for x in range(im.width)) for y in range(im.height)]
def entry(key, im):
    return '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % r for r in rows(im)) + '\t\t],\n\t\t"pal": %s},\n' % pal
spr = '\t# The mage in zero gravity, the user\'s own (30 Nov, from the derelict pack: 64 x 48, origin (24, 40); build_derelict_art.py)\n'
anc = []
for act, v in M['animations'].items():
    for i, f in enumerate(v['frames']):
        x, y, w, h = f['rect']
        key = 'mage_zg_%s%d' % (act, i + 1)
        b, fr = back.crop((x, y, x + w, y + h)), front.crop((x, y, x + w, y + h))
        spr += entry(key, b) + entry(key + '_f', fr)
        full = b.copy(); full.alpha_composite(fr)
        eyes = [[xx, yy] for yy in range(h) for xx in range(w) if full.getpixel((xx, yy))[3] and full.getpixel((xx, yy))[:3] == EYE]
        g = f['grip_center']
        anc.append('\t"%s": {"grip": [%s, %s], "deg": %s, "eyes": %s, "origin": [24, 40]},' % (key, g[0], g[1], f['staff_degrees'], json.dumps(eyes)))
open('/home/claude/wisp-forge/art/work/derelict/mage_zg_defs.txt', 'w').write(spr)
open('/home/claude/wisp-forge/art/work/derelict/mage_zg_anchors.txt', 'w').write('\n'.join(anc) + '\n')
print('zero-g', len(anc), 'frames', len(cols), 'colours'); print('\n'.join(anc))
