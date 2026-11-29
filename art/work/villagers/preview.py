# Before/after sheets of the villagers' and guards' frames (folk_draw.py), coloured by a person's seed the way the game
# does (the user's palette schema), for looking at a fix. python3 preview.py out.png [villagers|guards]
import json, sys
sys.path.insert(0, '/home/claude/wisp-forge/art/work/villagers')
import folk_draw as F
from PIL import Image, ImageColor

SCH = json.load(open('/home/claude/wisp-forge/art/references/villagers/palette_schema.json'))


def palette(seed):
    s = seed & 0xffffffff or 0x6D2B79F5
    cols = dict(SCH['fixed_colors'])
    for g in SCH['group_order']:
        s ^= (s << 13) & 0xffffffff
        s ^= s >> 17
        s ^= (s << 5) & 0xffffffff
        s &= 0xffffffff
        fam = SCH['families'][g][s % len(SCH['families'][g])]
        cols[g + '_shadow'], cols[g], cols[g + '_light'] = fam['shadow'], fam['base'], fam['light']
    return {F.IDS[k]: ImageColor.getrgb(v) + (255,) for k, v in cols.items()}


def colour(im, seed):
    pal = palette(seed)
    out = Image.new('RGBA', im.size)
    out.putdata([pal[p[0]] if p[3] else (0, 0, 0, 0) for p in im.get_flattened_data()])
    return out


def sheet(rows, scale=6, bg=(70, 66, 80, 255)):
    # rows: lists of images; each laid out in a 27-wide cell, feet aligned
    cw, ch = 29, 23
    n = max(len(r) for r in rows)
    out = Image.new('RGBA', (n * cw, len(rows) * ch), bg)
    for j, r in enumerate(rows):
        for i, im in enumerate(r):
            if im is None:
                continue
            x = i * cw + (cw - im.width) // 2
            out.paste(im, (x, j * ch + 1), im)
    return out.resize((out.width * scale, out.height * scale), Image.NEAREST)


if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'villagers'
    poses = [('stand', 0), ('breathe', 0), ('walk', 0), ('walk', 1), ('walk', 2), ('walk', 3), ('talk', 1), ('wave', 1), ('work', 0), ('work', 1), ('flee', 0), ('flee', 2), ('jab', 0)]
    rows = []
    if what == 'villagers':
        for k, role in enumerate(F.ROLES):
            for fix in (False, True):
                rows.append([colour(F.villager(a, ph, role, fix), 1101 + k * 1101) for a, ph in poses])
    else:
        gp = poses + [('attack', 0), ('attack', 1), ('attack', 2), ('attack', 3)]
        for lo in F.LOADOUTS:
            for fix in (False, True):
                rows.append([colour(F.guard(a, ph, lo, fix), 7731) for a, ph in gp])
    sheet(rows).save(sys.argv[1])
