# Helpers for looking at the villagers' and guards' frames: colour a palette-ID frame by a person's seed the way the
# game does (the user's palette schema), and lay frames out in a sheet, feet aligned.
import json, sys
sys.path.insert(0, '/home/claude/wisp-forge/art/work/villagers')
import guard_draw as F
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
