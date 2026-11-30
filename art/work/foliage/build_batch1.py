# Foliage batch 1 (29 Nov; the user's "forest_foliage_batch_1", art/references/foliage): the 17 still plants as
# foliage.gd PLANTS entries for the starting forest (set "forest"), every colour from the batch's shared palette.
# Writes art/work/foliage/batch1_plants.txt; paste it into foliage.gd's PLANTS (its weights and flags are set here).
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foliage/'
pal = [e for e in json.load(open(R + 'palette.json'))['entries'] if e['id'] > 0]
letter = {tuple(e['rgba'][:3]): 'abcdefghijklmnopqrstuvwxyz'[e['id'] - 1] for e in pal}
hexof = {letter[tuple(e['rgba'][:3])]: e['hex'] for e in pal}
# how often each grows, and which hold still ("still": no sway) or are wood ("wood": a stump's, a log's)
PLAN = {
    'grass_01': (4, ''), 'grass_02': (4, ''), 'grass_03': (3, ''), 'grass_04': (3, ''),
    'fern_01': (2, ''), 'fern_02': (2, ''),
    'bush_small': (2, ''), 'bush_medium': (1.5, ''), 'bush_large': (0.8, ''),
    'wildflower_white': (1, ''), 'wildflower_blue': (1, ''), 'wildflower_coral': (1, ''), 'wildflower_purple': (1, ''),
    'mushroom_01': (0.8, 'still'), 'mushroom_02': (0.8, 'still'),
    'stump': (0.4, 'wood'), 'fallen_log': (0.3, 'wood'),
}
out = ''
for pid, (wt, flag) in PLAN.items():
    im = Image.open(R + 'stills/%s.png' % pid).convert('RGBA')
    rows = [''.join(letter[im.getpixel((x, y))[:3]] if im.getpixel((x, y))[3] > 0 else '.' for x in range(im.width)) for y in range(im.height)]
    used = sorted({c for r in rows for c in r if c != '.'})
    extra = ', "still": true' if flag in ('still', 'wood') else ''
    extra += ', "wood": true' if flag == 'wood' else ''
    out += '\t{"id": "%s", "set": "forest", "weight": %s%s, "pal": {%s}, "rows": [\n' % (pid, wt, extra, ', '.join('"%s": "%s"' % (c, hexof[c]) for c in used))
    out += ''.join('\t\t"%s",\n' % r for r in rows) + '\t]},\n'
open('/home/claude/wisp-forge/art/work/foliage/batch1_plants.txt', 'w').write(out)
print(len(PLAN), 'plants')

# the three animated plants (all four frames the same size and root): how each plays in the game (render.comp
# `folAnimPx`): "day" opens with the daylight, "brush" lets its seeds go as the mage comes by, "loop" pulses
ANIM = {'daybloom': (0.7, 'day', 15), 'dandelion': (0.7, 'brush', 30), 'glow_bellflower': (0.6, 'loop', 24)}
assets = {a['id']: a for a in json.load(open(R + 'assets.json'))['assets']}
out2 = ''
for pid, (wt, kind, ticks) in ANIM.items():
    frames = []
    for f in range(4):
        im = Image.open(R + 'animations/%s/%s_%02d.png' % (pid, pid, f + 1)).convert('RGBA')
        frames.append([''.join(letter[im.getpixel((x, y))[:3]] if im.getpixel((x, y))[3] > 0 else '.' for x in range(im.width)) for y in range(im.height)])
    used = sorted({c for fr in frames for r in fr for c in r if c != '.'})
    root = assets[pid]['ground_anchor_pixel'][0]
    out2 += '\t{"id": "%s", "set": "forest", "weight": %s, "anim": "%s", "ticks": %d, "root": %d, "pal": {%s}, "frames": [\n' % (pid, wt, kind, ticks, root, ', '.join('"%s": "%s"' % (c, hexof[c]) for c in used))
    for fr in frames:
        out2 += '\t\t[\n' + ''.join('\t\t\t"%s",\n' % r for r in fr) + '\t\t],\n'
    out2 += '\t]},\n'
open('/home/claude/wisp-forge/art/work/foliage/batch1_plants.txt', 'a').write(out2)
print(len(ANIM), 'animated')
