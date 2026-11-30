# The title screen, the user's own (30 Nov, "Wisp_Forge_Title"): their 720 x 180 panorama layers, four tree frames,
# the planet's clouds drifting (5 offsets, -2..2, each clipped to the planet inset by 2 as their spec says), the mage's
# 17 title poses composed here (back, the staff turned to each pose's angle at its grip, front: their draw order) on
# 80 x 64 cells, the wordmark and the stars, all written into game/scripts/title_art.gd as base64 PNGs and tables
# (the game imports no image files). python3 build_title.py
import base64, io, json, math
from PIL import Image
R = '/home/claude/wisp-forge/art/references/title/'
S = json.load(open(R + 'scene.json'))
M = json.load(open(R + 'mage/mage.json'))
ST = json.load(open(R + 'stars.json'))
def b64(im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()
def load(p):
    im = Image.open(R + p).convert('RGBA')
    return im
pan = S['panorama']['layers']
layers = {k: load(v) for k, v in pan.items()}
for k, im in layers.items():
    assert im.size == (720, 180), (k, im.size)
trees = [load(p) for p in S['panorama']['trees']]
# planet clouds, drifting: clipped to the planet's alpha eroded by 2
planet = layers['planet']
pa = planet.split()[3].load()
W, H = 720, 180
mask = Image.new('L', (W, H), 0)
mk = mask.load()
for y in range(H):
    for x in range(W):
        ok = pa[x, y] > 0
        if ok:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < W and 0 <= yy < H) or pa[xx, yy] == 0:
                    ok = False
                    break
        mk[x, y] = 255 if ok else 0
pclouds = []
for off in range(-2, 3):
    sh = Image.new('RGBA', (W, H))
    sh.paste(layers['planet_clouds'], (off, 0))
    out = Image.new('RGBA', (W, H))
    out.paste(sh, (0, 0), Image.composite(sh.split()[3], Image.new('L', (W, H), 0), mask))
    pclouds.append(out)
del layers['planet_clouds']
# the mage: 17 frames composed on 80 x 64 cells, the 48 x 32 body cell at (16, 24), feet at (40, 56)
back, front = load('mage/back.png'), load('mage/front.png')
staff = load('mage/staff.png')
piv = M['staff']['pivot_center']
EYE = (0xED, 0xB4, 0xFF)
frames = []
meta = []
order = ['waking', 'channelling', 'gust', 'glance', 'starting']
rows = {}
for an in order:
    rows[an] = []
    for f in M['animations'][an]['frames']:
        x, y, w, h = f['rect']
        cell = Image.new('RGBA', (80, 64))
        cell.alpha_composite(back.crop((x, y, x + w, y + h)), (16, 24))
        a = math.radians(f['staff_degrees'])
        c, s = math.cos(a), math.sin(a)
        gx, gy = f['grip_center'][0] + 16, f['grip_center'][1] + 24
        sl = Image.new('RGBA', (80, 64))
        for yy in range(64):
            for xx in range(80):
                rx, ry = xx + 0.5 - gx, yy + 0.5 - gy
                sx, sy = math.floor(c * rx + s * ry + piv[0]), math.floor(-s * rx + c * ry + piv[1])
                if 0 <= sx < 7 and 0 <= sy < 32:
                    p = staff.getpixel((sx, sy))
                    if p[3]:
                        sl.putpixel((xx, yy), p)
        cell.alpha_composite(sl)
        cell.alpha_composite(front.crop((x, y, x + w, y + h)), (16, 24))
        eyes = [[xx, yy] for yy in range(64) for xx in range(80) if cell.getpixel((xx, yy))[3] and cell.getpixel((xx, yy))[:3] == EYE]
        g = f['gem_center_body']
        rows[an].append(len(frames))
        frames.append(cell)
        meta.append({'ms': f['duration_ms'] if f['duration_ms'] is not None else 0, 'gem': [round(g[0] + 16, 2), round(g[1] + 24, 2)], 'eyes': eyes,
                     'cue': f.get('cue', '')})
atlas = Image.new('RGBA', (80 * len(frames), 64))
for i, fr in enumerate(frames):
    atlas.alpha_composite(fr, (i * 80, 0))
logo = load('optional/wisp_forge.png')
assert logo.size == (180, 28)
stars = []
for s_ in ST['stars']:
    stars.append([s_['x'], s_['y'], s_['color'], s_['shape'] != 'point'])
out = ['extends RefCounted', '## The title screen\'s art, the user\'s own (30 Nov; made by art/work/title/build_title.py from',
       '## art/references/title/, their "Wisp_Forge_Title" pack): the panorama\'s layers (720 x 180; their 384 x 180 scene sits at',
       '## x 168 in it), four tree frames, the planet\'s clouds at five drifts (-2..2, clipped to the planet), the mage\'s 17',
       '## title poses composed (80 x 64 cells in a row: his body\'s cell at (16, 24), feet at (40, 56)), the wordmark and',
       '## the stars. title_scene.gd draws it. Do not edit by hand.', '']
out.append('const PAN_X := 168')
out.append('const FEET := Vector2(%d, %d)              # the mage\'s feet in the scene (the 384-wide canvas)' % tuple(M['feet_canvas']))
out.append('const MAGE_CELL := Vector2(80, 64)')
out.append('const MAGE_ORIGIN := Vector2(40, 56)       # feet in a cell')
out.append('const LOGO_AT := Vector2(%d, %d)' % tuple(S['logo_origin']))
out.append('const MOON := Vector2(%d, %d)' % tuple(S['moon_center']))
out.append('const MATTE := Color("#14142d")')
out.append('const ORDER := %s' % json.dumps(['sky', 'stars_moon', 'planet', 'cloud_far', 'cloud_near', 'cliff']))
out.append('const ROWS := %s' % json.dumps(rows))
out.append('const FRAMES := %s' % json.dumps(meta))
out.append('const STARS := %s' % json.dumps(stars))
out.append('const LAYERS := {')
for k, im in layers.items():
    out.append('\t"%s": "%s",' % (k, b64(im)))
out.append('}')
out.append('const TREES := [%s]' % ', '.join('"%s"' % b64(t) for t in trees))
out.append('const PLANET_CLOUDS := [%s]' % ', '.join('"%s"' % b64(p) for p in pclouds))
out.append('const MAGE := "%s"' % b64(atlas))
out.append('const LOGO := "%s"' % b64(logo))
out.append('')
out.append('static func image(b64: String) -> Image:')
out.append('\tvar img := Image.new()')
out.append('\timg.load_png_from_buffer(Marshalls.base64_to_raw(b64))')
out.append('\treturn img')
open('/home/claude/wisp-forge/game/scripts/title_art.gd', 'w').write('\n'.join(out) + '\n')
print('frames', len(frames), 'rows', rows, 'bytes', sum(len(l) for l in out))
print([m['eyes'] for m in meta][:3], [m['cue'] for m in meta])
