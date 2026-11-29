# Vulkhar's frames (28 Nov; the user's own two sheets, normal and enraged, 40 x 42 a frame, five across, right-facing,
# their own outline): rows asleep 2, waking 4, idle 2, walk 4, leap 3 (crouch, air, landing), throw 2 (wind-up,
# throw), smash 2 (raised, punch), summon 2, death 5. Emitted as Defs.SPRITES entries "golem" (idle 1) and
# golem_s1..2, _k1..4, _i2, _m1..4, _l1..3, _t1..2, _p1..2, _c1..2, _d1..5; the enraged sheet the same with "golemr".
from PIL import Image
R = '/home/claude/wisp-forge/art/references/vulkhar/'
ROWS = [('s', 2), ('k', 4), ('i', 2), ('m', 4), ('l', 3), ('t', 2), ('p', 2), ('c', 2), ('d', 5)]
sheets = {p: Image.open(R + 'vulkhar_sheet_%s.png' % n).convert('RGBA') for p, n in (('golem', 'normal'), ('golemr', 'enraged'))}
cols = sorted({px[:3] for im in sheets.values() for px in im.getdata() if px[3] > 0}, key=sum)
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
ch = {c: CH[i] for i, c in enumerate(cols)}
pal = ', '.join('"%s": "#%02x%02x%02x"' % (ch[c], *c) for c in cols)
txt = ''
for pre, im in sheets.items():
    for r, (code, n) in enumerate(ROWS):
        for c in range(n):
            key = pre if (code, c) == ('i', 0) else '%s_%s%d' % (pre, code, c + 1)
            fr = im.crop((c * 40, r * 42, c * 40 + 40, r * 42 + 42))
            rows = [''.join(ch[fr.getpixel((x, y))[:3]] if fr.getpixel((x, y))[3] > 0 else '.' for x in range(40)) for y in range(42)]
            txt += '\t"%s": {"own_outline": true, "gap": 0, "rows": [\n' % key + ''.join('\t\t\t"%s",\n' % s for s in rows) + '\t\t],\n\t\t"pal": {%s}},\n' % pal
open('/home/claude/wisp-forge/art/work/vulkhar/vulkhar_sprites.txt', 'w').write(txt)
print(len(cols), 'colours', txt.count('"rows"'), 'frames')
