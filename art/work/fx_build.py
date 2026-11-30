# Foes' shots and the wisp, the user's own (30 Nov, "Wisp_Forge_Projectiles_and_Wisp"): each frame to a Defs.SPRITES
# entry ("fx_<name><n>", "wisp<n>"), own-outlined; the Sentinel's spear's palette-ID rows (its crypt colours are
# keeper_art.gd's) appended to keeper_sprites.gd as SPEAR. python3 fx_build.py -> fx_sprites.txt
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/'
A = json.load(open(R + 'fx/animations.json'))
L = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
names = {'venom_glob': 'fx_venom', 'mud_ball': 'fx_mud', 'ice_shard': 'fx_ice', 'rock': 'fx_rock', 'sand_ball': 'fx_sand', 'spore': 'fx_spore', 'wisp': 'wisp'}
txt = '\t# Foes\' shots and the wisp, the user\'s own (30 Nov; art/work/fx_build.py)\n'
for k, a in A.items():
    for i in range(a['frames']):
        im = Image.open(R + 'fx/frames/%s_%d.png' % (k, i + 1)).convert('RGBA')
        assert list(im.size) == a['size']
        cols = sorted({p[:3] for p in im.getdata() if p[3]}, key=sum)
        assert all(p[3] in (0, 255) for p in im.getdata()), k
        ch = {c: L[j] for j, c in enumerate(cols)}
        rows = [''.join(ch[im.getpixel((x, y))[:3]] if im.getpixel((x, y))[3] else '.' for x in range(im.width)) for y in range(im.height)]
        key = names[k] + ('' if a['frames'] == 1 else str(i + 1))
        pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
        txt += '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % r for r in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/fx_sprites.txt', 'w').write(txt)
im = Image.open(R + 'wardens/spear/palette_ids.png').convert('RGBA')
rows = [''.join('.' if im.getpixel((x, y))[3] == 0 else chr(96 + im.getpixel((x, y))[0]) for x in range(im.width)) for y in range(im.height)]
ks = open('/home/claude/wisp-forge/game/scripts/keeper_sprites.gd').read()
if 'const SPEAR' not in ks:
    ks += '## the Sentinel\'s thrown spear (30 Nov, the user\'s own: 16 x 5, its head to the right), in the same slots\nconst SPEAR := %s\n' % json.dumps(rows)
    open('/home/claude/wisp-forge/game/scripts/keeper_sprites.gd', 'w').write(ks)
print(txt.count('"rows"'), 'sprites;', rows)
