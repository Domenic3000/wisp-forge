# Foliage batch 2 (29 Nov; the user's "thornvine_mirecap_foliage", art/references/foliage/thornvine_mirecap): the
# undergrowth of the two biomes either side of the starting forest, Thornvine Jungle (set "jungle", flora 7) and
# Mirecap Grove (set "grove", flora 9), as foliage.gd PLANTS entries. Weights, flags, triggers and glow are set here
# (the spec, docs/generation.md "Drawn foliage"). Writes art/work/foliage/batch2_plants.txt to paste into PLANTS.
import json
from PIL import Image
R = '/home/claude/wisp-forge/art/references/foliage/thornvine_mirecap/'
OUT = '/home/claude/wisp-forge/art/work/foliage/batch2_plants.txt'
CH = 'abcdefghijklmnopqrstuvwxyzABCDEF'
pal = [e for e in json.load(open(R + 'palette.json'))['entries'] if e['id'] > 0]
letter = {tuple(e['rgba'][:3]): CH[e['id'] - 1] for e in pal}
hexof = {CH[e['id'] - 1]: e['hex'] for e in pal}
hexid = {e['id']: e['hex'] for e in pal}
assets = {a['id']: a for a in json.load(open(R + 'foliage.json'))['assets']}

# id: (set, weight, behaviour: '' sways, 'still', 'wood'; glowing palette ids)
STILL = {
    'jungle_grass_short': ('jungle', 4, '', []), 'jungle_grass_tall': ('jungle', 4, '', []),
    'jungle_grass_droop': ('jungle', 3, '', []), 'elephant_ear': ('jungle', 2, '', []),
    'jungle_fern': ('jungle', 2, '', []), 'thorn_bramble': ('jungle', 1.5, '', []),
    'creeping_vine': ('jungle', 2, '', []), 'fireblossom': ('jungle', 1, '', []),
    'violet_orchid': ('jungle', 1, '', []), 'pitcher_plant': ('jungle', 1, 'still', []),
    'buttress_root': ('jungle', 0.5, 'wood', []), 'vine_stump': ('jungle', 0.5, 'wood', []),
    'purple_moss_small': ('grove', 4, '', []), 'purple_moss_tall': ('grove', 4, '', []),
    'moss_mound': ('grove', 3, '', []), 'veil_fern': ('grove', 2, '', []),
    'spore_stalks': ('grove', 2, '', []), 'teal_tendrils': ('grove', 1, '', [30, 31]),
    'red_mushrooms': ('grove', 2, 'still', []), 'cream_mushrooms': ('grove', 1.5, 'still', []),
    'inkcap': ('grove', 1, 'still', []), 'puffballs': ('grove', 1.5, 'still', []),
    'rotten_stub': ('grove', 0.5, 'wood', []), 'moss_log': ('grove', 0.5, 'wood', []),
}
# id: (set, weight, trigger (render.comp `folAnimPx`), ticks a frame for "loop", glowing palette ids)
# (30 Nov: the user's spore_puff drawing is the Puffcap in the game, so it doesn't share the Spore Puff creature's
# name; user: "Ok yea make the plant puffcap")
SRC = {'puffcap': 'spore_puff'}
ANIM = {
    'snapjaw': ('jungle', 0.6, 'near', 24, []), 'shyleaf': ('jungle', 0.7, 'near', 24, []),
    'rainlily': ('jungle', 0.7, 'rain', 24, []),
    'puffcap': ('grove', 0.6, 'brush', 30, []), 'lantern_cap': ('grove', 0.7, 'loop', 24, [30, 31, 10]),
    'moonbloom': ('grove', 0.7, 'night', 24, [28, 10, 5]),
}

def rows_of(path):
    im = Image.open(R + path).convert('RGBA')
    return [''.join(letter[im.getpixel((x, y))[:3]] if im.getpixel((x, y))[3] > 0 else '.' for x in range(im.width)) for y in range(im.height)]

def head(pid, st, wt, used, extra, glow):
    g = ', "glow": [%s]' % ', '.join('"%s"' % hexid[k] for k in glow) if glow else ''
    return '\t{"id": "%s", "set": "%s", "weight": %s%s%s, "pal": {%s}, ' % (pid, st, wt, extra, g, ', '.join('"%s": "%s"' % (c, hexof[c]) for c in used))

out = ''
for pid, (st, wt, flag, glow) in STILL.items():
    rows = rows_of('native/%s.png' % pid)
    assert len(rows) <= 16 and len(rows[0]) <= 30, pid
    used = sorted({c for r in rows for c in r if c != '.'}, key=CH.index)
    extra = ', "still": true' if flag in ('still', 'wood') else ''
    extra += ', "wood": true' if flag == 'wood' else ''
    out += head(pid, st, wt, used, extra, glow) + '"rows": [\n' + ''.join('\t\t"%s",\n' % r for r in rows) + '\t]},\n'
for pid, (st, wt, kind, ticks, glow) in ANIM.items():
    frames = [rows_of('animations/%s/%03d.png' % (SRC.get(pid, pid), f + 1)) for f in range(4)]
    assert all(len(fr) == len(frames[0]) and len(fr[0]) == len(frames[0][0]) for fr in frames), pid
    assert len(frames[0]) <= 16 and len(frames[0][0]) <= 16, pid
    used = sorted({c for fr in frames for r in fr for c in r if c != '.'}, key=CH.index)
    root = assets[SRC.get(pid, pid)]['ground_anchor_pixel'][0]
    out += head(pid, st, wt, used, ', "anim": "%s", "ticks": %d, "root": %d' % (kind, ticks, root), glow) + '"frames": [\n'
    for fr in frames:
        out += '\t\t[\n' + ''.join('\t\t\t"%s",\n' % r for r in fr) + '\t\t],\n'
    out += '\t]},\n'
open(OUT, 'w').write(out)
print(len(STILL), 'still,', len(ANIM), 'animated')
