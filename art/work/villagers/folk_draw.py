# The villagers' and guards' frames, drawn the way the user's own art package draws them (28 Nov: their villager and
# guard packages, art/references/villagers and art/references/guards, made by their drawing scripts), so the frames can
# be fixed in the drawing rather than pixel by pixel. With fix=False this draws exactly the user's frames (checked
# against their palette-ID atlases); fix=True carries the two fixes the user asked for (28 Nov):
#  - "on all the villagers their torso looks backwards. it looks like ther front arm is on the right when they are
#    walking to the right": the near arm hung from the front edge of the tunic, with the tunic's light on its back
#    edge, so the body read as turned away. The near shoulder now sits in the middle of the tunic (a side view), the far
#    arm hangs behind the body, and the tunic is lit on its front.
#  - "the gaurd attacks need improvement. he looks like he swings the wrong end of the spear": the thrust swung the
#    spear round on a hand behind the body, so the long shaft swept out behind him. Now the spear is drawn back level,
#    tip first, and driven forward through the hand; the sword is raised and cut down in front of him. Attack frames
#    are 27 wide (4 spare columns each side, the same feet) so the weapon can reach out.
# Each frame is an RGBA image whose red channel is the palette slot (the user's palette schema), alpha 0 empty.
from math import cos, sin, radians
from PIL import Image, ImageDraw

W, H = 19, 21
ROLES = ('townsfolk', 'shopkeeper', 'smith', 'farmer', 'trader', 'outpost')
LOADOUTS = ('spear_shield', 'sword_shield')
FAMILY_ORDER = ('skin', 'hair', 'shirt', 'pants', 'accessory', 'leather')
_KEYS = ['outline'] + [k for f in FAMILY_ORDER for k in (f + '_shadow', f, f + '_light')]
_KEYS += ['metal_shadow', 'metal', 'metal_light', 'eye', 'mouth']
IDS = {k: i + 1 for i, k in enumerate(_KEYS)}
WIDE = 4          # (spare columns each side of a guard's attack frames)


class Pen:
    def __init__(self, w=W, h=H, ox=0):
        self.im = Image.new('RGBA', (w, h))
        self.d = ImageDraw.Draw(self.im)
        self.ox = ox

    def _p(self, pts):
        return [(x + self.ox, y) for x, y in pts]

    def poly(self, pts, key, edge=None):
        self.d.polygon(self._p(pts), fill=(IDS[key], 0, 0, 255), outline=(IDS[edge], 0, 0, 255) if edge else None)

    def line(self, pts, key, width=1):
        self.d.line(self._p(pts), fill=(IDS[key], 0, 0, 255), width=width)

    def dot(self, x, y, key):
        self.d.point((x + self.ox, y), fill=(IDS[key], 0, 0, 255))

    def rect(self, box, key):
        x0, y0, x1, y1 = box
        self.d.rectangle((x0 + self.ox, y0, x1 + self.ox, y1), fill=(IDS[key], 0, 0, 255))

    def cline(self, a, b, key):
        # a one-pixel staircase whose pixels share edges along a diagonal
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        prev = a
        self.dot(*prev, key)
        for i in range(1, n + 1):
            q = (round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n))
            if q[0] != prev[0] and q[1] != prev[1]:
                self.dot(q[0], prev[1], key)
            self.dot(*q, key)
            prev = q


# ---------------------------------------------------------------------------------------------------- poses ---
def villager_pose(anim, ph, role, fix):
    p = dict(dx=0, dy=0, near_elbow=(12, 11), near_hand=(12, 14), far_elbow=(5, 11), far_hand=(5, 13),
             near_knee=(10, 17), near_foot=(11, 20), far_knee=(7, 17), far_foot=(7, 20), eyes=True, mouth=False)
    if anim == 'breathe':
        p.update(dy=1, near_elbow=(12, 12), near_hand=(12, 15), far_hand=(5, 14))
    elif anim == 'blink':
        p['eyes'] = False
    elif anim == 'walk':
        p.update([
            dict(near_foot=(14, 20), near_knee=(12, 17), far_foot=(5, 20), far_knee=(6, 17), near_hand=(10, 14), far_hand=(7, 13)),
            dict(dy=1, near_foot=(10, 20), near_knee=(10, 17), far_foot=(8, 18), far_knee=(6, 15), near_hand=(12, 15), far_hand=(5, 14)),
            dict(near_foot=(5, 20), near_knee=(7, 17), far_foot=(13, 20), far_knee=(10, 17), near_hand=(14, 13), far_hand=(4, 14)),
            dict(dy=1, near_foot=(10, 18), near_knee=(12, 15), far_foot=(9, 20), far_knee=(8, 17), near_hand=(13, 14), far_hand=(5, 13)),
        ][ph])
    elif anim == 'talk':
        p.update(mouth=ph == 1)
        p.update(near_elbow=(12, 10), near_hand=(14, 11)) if ph == 0 else p.update(near_elbow=(13, 10), near_hand=(15, 9))
    elif anim == 'wave':
        p.update(near_elbow=(14, 7), near_hand=(14, 3) if ph == 0 else (16, 4))
    elif anim == 'work':
        if role == 'smith':
            p.update(near_elbow=(12, 10), near_hand=(13, 8) if ph == 0 else (15, 12), far_hand=(9, 12), dx=ph)
        elif role == 'farmer':
            p.update(near_elbow=(12, 10), near_hand=(13, 9) if ph == 0 else (14, 13), far_hand=(10, 12), dx=ph)
        elif role == 'shopkeeper':
            p.update(near_elbow=(12, 11), near_hand=(14, 12), far_hand=(11, 12), mouth=ph == 1)
        elif role == 'trader':
            p.update(near_elbow=(12, 10), near_hand=(12, 12) if ph == 0 else (14, 11), far_hand=(8, 12), dx=ph)
        elif role == 'outpost':
            p.update(near_elbow=(12, 10), near_hand=(14, 10) if ph == 0 else (14, 13), far_hand=(10, 12))
        else:
            p.update(near_elbow=(12, 11), near_hand=(14, 14) if ph == 0 else (14, 11),
                     far_hand=(11, 13) if ph == 0 else (11, 10), dy=1 - ph)
    elif anim == 'flee':
        p.update(dx=1, dy=1, mouth=True)
        p.update([
            dict(near_foot=(14, 20), near_knee=(12, 16), far_foot=(4, 20), far_knee=(6, 17), near_elbow=(14, 10), near_hand=(14, 7), far_elbow=(5, 10), far_hand=(3, 12)),
            dict(near_foot=(10, 20), near_knee=(11, 17), far_foot=(6, 17), far_knee=(5, 15), near_elbow=(14, 10), near_hand=(15, 8), far_elbow=(5, 12), far_hand=(4, 14)),
            dict(near_foot=(5, 20), near_knee=(7, 17), far_foot=(14, 20), far_knee=(11, 17), near_elbow=(10, 12), near_hand=(7, 13), far_elbow=(13, 10), far_hand=(15, 8)),
            dict(near_foot=(12, 17), near_knee=(13, 15), far_foot=(9, 20), far_knee=(9, 17), near_elbow=(10, 12), near_hand=(7, 14), far_elbow=(13, 10), far_hand=(15, 9)),
        ][ph])
    elif anim == 'jab':
        p.update(dx=1, dy=1, near_elbow=(14, 10), near_hand=(17, 10), far_hand=(7, 12), near_foot=(14, 20), far_foot=(5, 20))
    if fix:
        _side_arms(p, anim, ph)
    return p


def _side_arms(p, anim, ph):
    # (the fix) arms hung from shoulders in the middle of the body: at rest the near arm hangs straight down the side
    # of the tunic, the far one mostly hidden behind it; walking, they swing against the legs.
    if anim in ('stand', 'blink', 'sleep'):
        p.update(near_elbow=(9, 11), near_hand=(9, 14), far_elbow=(8, 11), far_hand=(8, 13))
    elif anim == 'breathe':
        p.update(near_elbow=(9, 12), near_hand=(9, 15), far_elbow=(8, 12), far_hand=(8, 14))
    elif anim == 'walk':
        # (near foot forward in 0, back in 2: the near arm the other way)
        p.update([
            dict(near_elbow=(8, 11), near_hand=(6, 13), far_elbow=(10, 11), far_hand=(12, 13)),
            dict(near_elbow=(9, 12), near_hand=(9, 15), far_elbow=(8, 12), far_hand=(8, 14)),
            dict(near_elbow=(10, 11), near_hand=(12, 13), far_elbow=(7, 11), far_hand=(5, 13)),
            dict(near_elbow=(9, 12), near_hand=(10, 15), far_elbow=(8, 12), far_hand=(7, 14)),
        ][ph])
    elif anim == 'flee':
        p.update([
            dict(near_elbow=(7, 11), near_hand=(5, 12), far_elbow=(12, 10), far_hand=(13, 7)),
            dict(near_elbow=(8, 12), near_hand=(7, 14), far_elbow=(11, 10), far_hand=(13, 8)),
            dict(near_elbow=(12, 10), near_hand=(14, 7), far_elbow=(6, 11), far_hand=(4, 12)),
            dict(near_elbow=(11, 10), near_hand=(14, 8), far_elbow=(7, 12), far_hand=(5, 13)),
        ][ph])
    elif anim in ('talk', 'wave', 'work', 'jab'):
        # (hands out in front: the far arm tucked behind the body)
        if p['far_hand'][0] <= 6:
            p.update(far_elbow=(8, 11), far_hand=(8, 13))
    # the near arm's elbow, for poses whose hand is out front: a bend at the side, not at the front edge
    if anim in ('talk', 'work', 'jab'):
        hx, hy = p['near_hand']
        p['near_elbow'] = (min(hx, 10), 11 if hy >= 11 else 10)


# ------------------------------------------------------------------------------------------------ villagers ---
def villager(anim='stand', ph=0, role='townsfolk', fix=False):
    pen = Pen()
    p = villager_pose(anim, ph, role, fix)
    dx, dy = p['dx'], p['dy']
    poly, line, dot, rect = pen.poly, pen.line, pen.dot, pen.rect
    def tp(pts): return [(x + dx, y + dy) for x, y in pts]

    def hand(pos, glove=False):
        x, y = pos
        poly([(x - 1, y - 1), (x, y - 1), (x + 1, y), (x + 1, y + 1), (x - 1, y + 1)], 'leather' if glove else 'skin', 'outline')
        dot(x, y, 'leather_light' if glove else 'skin_light')

    def arm(sh, el, wr, near=True):
        if fix and near:
            side_arm(pen, sh, el, wr)
        else:
            line([sh, el, wr], 'outline', 3)
            line([sh, el], 'shirt' if near else 'shirt_shadow', 2)
            line([el, wr], 'skin' if near else 'skin_shadow')
        hand(wr, role == 'smith')

    def foot(pos, near=True):
        x, y = pos
        poly([(x - 1, y - 2), (x + 1, y - 2), (x + 1, y - 1), (x + 2, y - 1), (x + 2, y), (x - 2, y), (x - 2, y - 1)],
             'leather' if near else 'leather_shadow', 'outline')
        line([(x, y - 1), (x + 1, y - 1)], 'leather_light' if near else 'leather')

    def leg(hip, knee, heel, near):
        line([hip, knee, (heel[0], heel[1] - 2)], 'outline', 4)
        line([hip, knee, (heel[0], heel[1] - 2)], 'pants' if near else 'pants_shadow', 2)
        if near:
            line([hip, knee], 'pants_light')
        foot(heel, near)

    def head():
        poly(tp([(7, 1), (10, 0), (12, 1), (12, 3), (13, 4), (12, 5), (12, 6), (10, 7), (8, 6), (7, 4)]), 'skin', 'outline')
        poly(tp([(9, 2), (11, 2), (11, 3), (12, 4), (11, 5), (10, 6), (9, 5)]), 'skin_light')
        poly(tp([(6, 2), (7, 0), (10, 0), (12, 1), (11, 2), (9, 2), (8, 4), (7, 5), (6, 4)]), 'hair', 'outline')
        line(tp([(7, 1), (9, 1), (10, 1)]), 'hair_light')
        line(tp([(7, 3), (7, 4), (8, 5)]), 'hair_shadow')
        dot(8 + dx, 4 + dy, 'skin')
        dot(11 + dx, 3 + dy, 'eye' if p['eyes'] else 'skin_shadow')
        if not p['eyes']:
            line(tp([(10, 3), (11, 3)]), 'skin_shadow')
        dot(12 + dx, 4 + dy, 'skin')
        dot(11 + dx, 5 + dy, 'outline' if p['mouth'] else 'mouth')
        if role == 'smith':
            line(tp([(9, 5), (10, 6), (11, 6)]), 'hair_shadow')
            dot(10 + dx, 6 + dy, 'hair')
        elif role == 'trader':
            poly(tp([(6, 3), (5, 4), (5, 6), (6, 7), (7, 5)]), 'hair', 'outline')
        elif role == 'farmer':
            poly(tp([(6, 0), (10, 0), (12, 1), (12, 2), (5, 2), (5, 1)]), 'accessory', 'outline')
            line(tp([(6, 1), (10, 1)]), 'accessory_light')
            line(tp([(3, 3), (14, 3)]), 'outline')
            line(tp([(4, 2), (13, 2)]), 'accessory')
            dot(11 + dx, 4 + dy, 'eye' if p['eyes'] else 'skin_shadow')
            if not p['eyes']:
                line(tp([(10, 4), (11, 4)]), 'skin_shadow')
        elif role == 'outpost':
            line(tp([(7, 2), (11, 2)]), 'accessory')
            dot(7 + dx, 3 + dy, 'accessory_shadow')

    if anim == 'sleep':
        sleeper(pen, role)
        return pen.im

    near_sh, far_sh = ((8 + dx, 8 + dy), (9 + dx, 8 + dy)) if fix else ((11 + dx, 8 + dy), (6 + dx, 8 + dy))
    far_hip, near_hip = (7 + dx, 13 + dy), (10 + dx, 13 + dy)
    leg(far_hip, p['far_knee'], p['far_foot'], False)
    arm(far_sh, p['far_elbow'], p['far_hand'], False)
    if role == 'trader':
        poly(tp([(3, 7), (5, 6), (7, 7), (7, 12), (5, 13), (3, 12)]), 'leather', 'outline')
        line(tp([(4, 8), (5, 8), (5, 11)]), 'leather_light')
        dot(4 + dx, 10 + dy, 'metal')
    elif role == 'outpost':
        poly(tp([(6, 6), (8, 7), (8, 11), (5, 12), (4, 9)]), 'accessory', 'outline')
    tunic(pen, dx, dy, fix)
    leg(near_hip, p['near_knee'], p['near_foot'], True)
    line(tp([(6, 13), (11, 13)]), 'leather_shadow', 2)
    dot(10 + dx, 13 + dy, 'metal')
    if role in ('smith', 'shopkeeper'):
        mat = 'leather' if role == 'smith' else 'accessory'
        line(tp([(8, 8), (8, 10)]), mat + '_light')
        hem = 16 if role == 'smith' else 14
        poly(tp([(8, 9), (10, 9), (11, hem), (7, hem), (7, 11)]), mat, 'outline')
        line(tp([(10, 10), (10, hem - 1)] if fix else [(8, 10), (8, hem - 1)]), mat + '_light')
    elif role == 'farmer':
        line(tp([(7, 8), (7, 12), (10, 12), (10, 8)]), 'accessory')
        rect((7 + dx, 11 + dy, 10 + dx, 13 + dy), 'accessory_shadow')
        line(tp([(8, 11), (9, 11)]), 'accessory_light')
    elif role == 'trader':
        line(tp([(6, 8), (9, 10), (11, 12)]), 'leather_shadow', 2)
        line(tp([(6, 8), (9, 10), (11, 12)]), 'leather_light')
        rect((10 + dx, 12 + dy, 12 + dx, 14 + dy), 'leather_shadow')
        dot(11 + dx, 13 + dy, 'leather')
    elif role == 'outpost':
        line(tp([(8, 7), (11, 7), (10, 8), (9, 8)]), 'accessory', 2)
        line(tp([(9, 8), (8, 10)]), 'accessory_light')
    head()
    arm(near_sh, p['near_elbow'], p['near_hand'], True)

    if anim == 'work':
        hx, hy = p['near_hand']
        if role == 'smith':
            end = (14, 4) if ph == 0 else (17, 15)
            line([(hx, hy), end], 'outline', 2)
            line([(hx, hy), end], 'leather_light')
            ex, ey = end
            poly([(ex - 2, ey - 1), (min(18, ex + 2), ey - 1), (min(18, ex + 2), ey + 1), (ex - 2, ey + 1)], 'metal', 'outline')
            line([(ex - 1, ey), (min(17, ex + 1), ey)], 'metal_light')
            hand((hx, hy), True)
        elif role == 'farmer':
            end = (16, 15) if ph == 0 else (16, 19)
            line([(hx, hy), end], 'outline', 2)
            line([(hx, hy), end], 'leather_light')
            ex, ey = end
            line([(ex - 1, ey), (18, ey)], 'metal_shadow', 2)
            line([(ex, ey), (18, ey)], 'metal_light')
            hand((hx, hy))
        elif role == 'shopkeeper':
            if ph == 0:
                rect((14, 10, 18, 14), 'outline')
                rect((15, 11, 17, 13), 'accessory')
                line([(16, 11), (16, 13)], 'metal_light')
            else:
                poly([(11, 11), (14, 10), (15, 11), (17, 10), (18, 11), (18, 14), (15, 14), (12, 14)], 'outline')
                poly([(12, 11), (14, 11), (14, 13), (12, 13)], 'metal_light')
                poly([(16, 11), (17, 11), (17, 13), (16, 13)], 'accessory_light')
                line([(15, 11), (15, 14)], 'leather')
            hand((14, 13))
        elif role == 'trader':
            if ph == 0:
                rect((11, 11, 14, 14), 'leather_shadow')
                dot(13, 12, 'metal')
                hand((12, 12))
            else:
                rect((13, 9, 18, 13), 'outline')
                rect((14, 10, 17, 12), 'accessory')
                line([(15, 10), (15, 12)], 'leather_light')
                hand((14, 12))
        elif role == 'outpost':
            end = (16, 7) if ph == 0 else (17, 13)
            line([(hx, hy), end], 'outline', 2)
            line([(hx, hy), end], 'metal')
            dot(end[0], end[1], 'metal_light')
            hand((hx, hy))
        else:
            top = 12 if ph == 0 else 9
            rect((12, top, 18, top + 5), 'outline')
            rect((13, top + 1, 17, top + 4), 'accessory')
            line([(13, top + 1), (17, top + 1)], 'accessory_light')
            line([(15, top + 1), (15, top + 4)], 'leather_shadow')
            hand((13, top + 3))
            hand((17, top + 3))
    return pen.im


def side_arm(pen, sh, el, wr):
    # (the fix) the near arm over the side of the tunic: its sleeve a shade darker than the tunic with a line of
    # outline down its back, so it reads as an arm in front of the body without blacking the tunic out; the forearm
    # outlined as before where it comes out below or in front of the tunic
    pen.line([el, wr], 'outline', 3)
    pen.line([sh, el], 'shirt_shadow', 2)
    pen.line([el, wr], 'skin')


def tunic(pen, dx, dy, fix):
    def tp(pts): return [(x + dx, y + dy) for x, y in pts]
    pen.line(tp([(9, 6), (9, 8)]), 'outline', 3)
    pen.line(tp([(9, 6), (9, 8)]), 'skin')
    pen.poly(tp([(6, 7), (8, 7), (9, 8), (10, 7), (12, 8), (12, 12), (11, 14), (6, 14), (5, 12), (5, 8)]), 'shirt', 'outline')
    pen.poly(tp([(7, 8), (8, 8), (9, 9), (10, 8), (11, 9), (11, 12), (7, 12)]), 'shirt')
    if fix:
        # (lit on the chest, the front; the back in shadow)
        pen.line(tp([(11, 9), (11, 11)]), 'shirt_light')
        pen.line(tp([(6, 9), (6, 11), (7, 12)]), 'shirt_shadow')
    else:
        pen.line(tp([(7, 8), (7, 10), (8, 11)]), 'shirt_light')
        pen.line(tp([(10, 9), (10, 11), (11, 12)]), 'shirt_shadow')


def sleeper(pen, role):
    poly, line, dot, rect = pen.poly, pen.line, pen.dot, pen.rect
    poly([(2, 18), (5, 17), (8, 17), (9, 19), (8, 20), (3, 20), (2, 19)], 'pants', 'outline')
    line([(3, 19), (6, 19)], 'pants_light')
    rect((2, 19, 4, 20), 'leather_shadow')
    dot(3, 19, 'leather')
    poly([(6, 16), (9, 15), (12, 16), (13, 18), (12, 20), (7, 20), (5, 18)], 'shirt', 'outline')
    line([(7, 16), (9, 16), (11, 17)], 'shirt_light')
    if role in ('smith', 'shopkeeper', 'farmer'):
        poly([(8, 17), (11, 17), (12, 19), (9, 19)], 'leather' if role == 'smith' else 'accessory')
    if role in ('trader', 'outpost'):
        poly([(6, 15), (8, 14), (10, 15), (10, 16), (7, 17)], 'leather', 'outline')
    poly([(12, 14), (15, 14), (16, 15), (16, 17), (15, 18), (12, 18), (11, 16)], 'skin', 'outline')
    line([(13, 15), (15, 15)], 'skin_light')
    poly([(11, 15), (12, 13), (15, 13), (16, 14), (13, 14), (12, 16)], 'hair', 'outline')
    line([(12, 14), (14, 14)], 'hair_light')
    line([(14, 16), (15, 16)], 'skin_shadow')
    dot(15, 17, 'mouth')
    line([(9, 17), (11, 18), (13, 18)], 'outline', 3)
    line([(9, 17), (11, 18), (13, 18)], 'skin')
    dot(13, 18, 'skin_light')
    if role == 'farmer':
        line([(10, 14), (16, 14)], 'accessory')


# --------------------------------------------------------------------------------------------------- guards ---
WEAPON = {'spear_shield': (9, 9), 'sword_shield': (8, 2)}   # (grip to tip, grip to butt or pommel)
GUARD_ANIMS = [('stand', 1), ('breathe', 1), ('blink', 1), ('sleep', 1), ('walk', 4), ('talk', 2), ('wave', 2),
               ('work', 2), ('flee', 4), ('jab', 1), ('attack', 4)]


def weapon_point(grip, angle, along, across=0):
    a = radians(angle)
    return (round(grip[0] + along * cos(a) - across * sin(a)), round(grip[1] + along * sin(a) + across * cos(a)))


def guard_pose(anim, ph, lo, fix):
    p = villager_pose(anim, ph, 'shopkeeper' if anim == 'work' else 'townsfolk', False)
    p.update(far_elbow=(9, 10), far_hand=(12, 11), near_elbow=(13, 11), near_hand=(16, 10), angle=-90,
             stowed=False, shield_stowed=False)
    sw = lo == 'sword_shield'
    if sw:
        p.update(near_hand=(15, 12), angle=-80)
    if anim == 'breathe':
        p.update(far_elbow=(9, 11), far_hand=(12, 12), near_elbow=(13, 12))
    elif anim == 'walk':
        p.update(near_elbow=(13, 11 + ph % 2), near_hand=(15, 10 + ph % 2), far_elbow=(9, 10 + ph % 2),
                 far_hand=(12, 11 + ph % 2), angle=-86)
        if sw:
            p.update(near_hand=(15, 12 + ph % 2), angle=-80 + (ph % 2) * 4)
    elif anim == 'talk':
        p.update(dy=1 if ph == 0 else 0, mouth=ph == 1, near_hand=(15, 10), far_hand=(12, 11 + ph),
                 angle=-90 if ph == 0 else -84)
        if sw:
            p.update(near_hand=(15, 12), angle=-80 if ph == 0 else -72)
    elif anim == 'wave':
        p.update(stowed=True, near_elbow=(14, 7), near_hand=(14, 3) if ph == 0 else (16, 4))
    elif anim == 'work':
        p.update(stowed=True, shield_stowed=True, far_hand=(11, 12), near_elbow=(12, 11), near_hand=(14, 12), mouth=ph == 1)
    elif anim == 'flee':
        p.update(near_elbow=(14, 11 + ph % 2), near_hand=(16, 10 + ph % 2), far_elbow=(9, 11 + ph % 2),
                 far_hand=(11, 12 + ph % 2), angle=-84)
        if sw:
            p.update(near_elbow=(14, 11 + ph % 2), near_hand=(16, 11 + ph % 2), angle=-90 + (ph % 2) * 6)
    elif anim == 'jab':
        p.update(near_elbow=(8, 10), near_hand=(4, 10), angle=-90, far_elbow=(12, 10), far_hand=(16, 10), mouth=True)
    elif anim == 'attack' and not fix:
        p.update([
            dict(dx=-1, dy=0, near_knee=(9, 17), near_foot=(11, 20), far_knee=(6, 17), far_foot=(5, 20), far_elbow=(8, 10), far_hand=(11, 11)),
            dict(dx=0, dy=1, near_knee=(12, 16), near_foot=(14, 20), far_knee=(6, 17), far_foot=(4, 20), far_elbow=(9, 11), far_hand=(12, 11)),
            dict(dx=0, dy=1, near_knee=(12, 17), near_foot=(14, 20), far_knee=(7, 17), far_foot=(5, 20), far_elbow=(9, 12), far_hand=(12, 12)),
            dict(dx=0, dy=0, near_knee=(10, 17), near_foot=(12, 20), far_knee=(7, 17), far_foot=(6, 20), far_elbow=(9, 10), far_hand=(12, 11)),
        ][ph], mouth=ph in (1, 2))
        if not sw:
            p.update([dict(near_elbow=(10, 10), near_hand=(9, 11), angle=-45), dict(near_elbow=(11, 11), near_hand=(9, 12), angle=0),
                      dict(near_elbow=(11, 12), near_hand=(9, 13), angle=0), dict(near_elbow=(12, 10), near_hand=(11, 10), angle=-60)][ph])
        else:
            p.update([dict(near_elbow=(12, 10), near_hand=(14, 10), angle=-90), dict(near_elbow=(11, 10), near_hand=(10, 10), angle=0),
                      dict(near_elbow=(12, 10), near_hand=(11, 11), angle=35), dict(near_elbow=(13, 10), near_hand=(14, 11), angle=-60)][ph])
    elif anim == 'attack':
        # (the fix) a step back to draw the weapon, a lunge onto the front foot as it strikes (the hit lands on frame
        # 2), held there, and back to the guard stance. The spear is drawn back level, tip first, and driven straight
        # out through the hand, never swung round it; the sword is raised behind the head and cut down in front.
        p.update([
            dict(dx=-1, dy=0, near_knee=(9, 17), near_foot=(10, 20), far_knee=(6, 17), far_foot=(4, 20), far_elbow=(8, 11), far_hand=(10, 11)),
            dict(dx=1, dy=1, near_knee=(13, 16), near_foot=(15, 20), far_knee=(7, 17), far_foot=(4, 20), far_elbow=(10, 11), far_hand=(11, 12)),
            dict(dx=1, dy=1, near_knee=(13, 16), near_foot=(15, 20), far_knee=(7, 17), far_foot=(4, 20), far_elbow=(10, 11), far_hand=(11, 12)),
            dict(dx=0, dy=0, near_knee=(10, 17), near_foot=(12, 20), far_knee=(7, 17), far_foot=(6, 20), far_elbow=(10, 11), far_hand=(12, 11)),
        ][ph], mouth=ph in (1, 2))
        if not sw:
            p.update([dict(near_elbow=(6, 10), near_hand=(5, 10), angle=-4),
                      dict(near_elbow=(12, 10), near_hand=(15, 10), angle=0),
                      dict(near_elbow=(12, 10), near_hand=(16, 10), angle=0),
                      dict(near_elbow=(11, 11), near_hand=(14, 10), angle=-55)][ph])
        else:
            p.update([dict(near_elbow=(8, 5), near_hand=(7, 3), angle=-150),
                      dict(near_elbow=(12, 9), near_hand=(15, 9), angle=15),
                      dict(near_elbow=(12, 11), near_hand=(14, 13), angle=65),
                      dict(near_elbow=(12, 11), near_hand=(15, 11), angle=-70)][ph])
    if fix and anim != 'attack':
        # (the fix) the near arm from the middle of the body: the elbow at the side, not out at the front edge
        ex, ey = p['near_elbow']
        hx, hy = p['near_hand']
        if anim == 'wave':
            p['near_elbow'] = (11, 7)
        elif anim == 'jab':
            p['near_elbow'] = (7, 10)
            p['near_hand'] = (5, 11)
        else:
            p['near_elbow'] = (min(ex, 11), ey)
        if anim in ('stand', 'breathe', 'walk', 'talk', 'blink') and not sw:
            p['near_hand'] = (min(hx, 15), hy)
    return p


def guard(anim='stand', ph=0, lo='spear_shield', fix=False):
    wide = fix and anim == 'attack'
    pen = Pen(W + 2 * WIDE, H, WIDE) if wide else Pen()
    poly, line, dot, rect = pen.poly, pen.line, pen.dot, pen.rect
    p = guard_pose(anim, ph, lo, fix)
    dx, dy = p['dx'], p['dy']
    def body(pts): return [(x + dx, y + dy) for x, y in pts]

    def hand(pos):
        x, y = pos
        poly([(x - 1, y - 1), (x, y - 1), (x + 1, y), (x + 1, y + 1), (x - 1, y + 1)], 'skin', 'outline')
        dot(x, y, 'skin_light')

    def arm(sh, el, wr, near=True):
        if fix and near:
            side_arm(pen, sh, el, wr)
        else:
            line([sh, el, wr], 'outline', 3)
            line([sh, el], 'shirt' if near else 'shirt_shadow', 2)
            line([el, wr], 'skin' if near else 'skin_shadow')
        hand(wr)

    def foot(pos, near=True):
        x, y = pos
        poly([(x - 1, y - 2), (x + 1, y - 2), (x + 1, y - 1), (x + 2, y - 1), (x + 2, y), (x - 2, y), (x - 2, y - 1)],
             'leather' if near else 'leather_shadow', 'outline')
        line([(x, y - 1), (x + 1, y - 1)], 'leather_light' if near else 'leather')

    def leg(hip, knee, heel, near):
        line([hip, knee, (heel[0], heel[1] - 2)], 'outline', 4)
        line([hip, knee, (heel[0], heel[1] - 2)], 'pants' if near else 'pants_shadow', 2)
        if near:
            line([hip, knee], 'pants_light')
        foot(heel, near)

    def weapon(grip, angle):
        def q(a, b=0): return weapon_point(grip, angle, a, b)
        if lo == 'spear_shield':
            pen.cline(q(-9), q(6), 'leather_light')
            dot(*q(-9), 'leather_shadow')
            poly([q(9), q(6, -1), q(5), q(6, 1)], 'metal', 'outline')
            pen.cline(q(6), q(8), 'metal_light')
        else:
            line([q(-2), q(1)], 'leather_light')
            dot(*q(-2), 'metal_shadow')
            poly([q(8), q(5, -1), q(2, -1), q(2, 1), q(5, 1)], 'metal', 'outline')
            line([q(2), q(7)], 'metal_light')
            line([q(1, -2), q(1, 2)], 'metal_shadow')
            dot(*q(1), 'metal')

    def shield(c, sleeping=False):
        x, y = c
        def s(a, b): return (x - b, y + a) if sleeping else (x + a, y + b)
        poly([s(-2, -3), s(2, -3), s(2, 2), s(0, 4), s(-2, 2)], 'metal_shadow', 'outline')
        poly([s(-1, -2), s(1, -2), s(1, 1), s(0, 2), s(-1, 1)], 'accessory')
        line([s(-1, -2), s(1, -2)], 'metal_light')
        line([s(-1, -1), s(-1, 1)], 'accessory_light')
        dot(*s(0, 0), 'metal')

    def head():
        poly(body([(7, 1), (10, 0), (12, 1), (12, 3), (13, 4), (12, 5), (12, 6), (10, 7), (8, 6), (7, 4)]), 'skin', 'outline')
        poly(body([(9, 2), (11, 2), (11, 3), (12, 4), (11, 5), (10, 6), (9, 5)]), 'skin_light')
        poly(body([(6, 2), (7, 0), (10, 0), (12, 1), (11, 2), (9, 2), (8, 4), (7, 5), (6, 4)]), 'hair', 'outline')
        line(body([(7, 3), (7, 4), (8, 5)]), 'hair_shadow')
        dot(6 + dx, 3 + dy, 'hair')
        dot(8 + dx, 4 + dy, 'skin')
        dot(11 + dx, 3 + dy, 'eye' if p['eyes'] else 'skin_shadow')
        if not p['eyes']:
            line(body([(10, 3), (11, 3)]), 'skin_shadow')
        dot(12 + dx, 4 + dy, 'skin')
        dot(11 + dx, 5 + dy, 'outline' if p['mouth'] else 'mouth')
        poly(body([(6, 1), (7, 0), (11, 0), (12, 1), (12, 2), (6, 2)]), 'metal_shadow', 'outline')
        line(body([(7, 1), (11, 1)]), 'metal')
        line(body([(8, 1), (9, 1)]), 'metal_light')
        line(body([(6, 2), (12, 2)]), 'metal_shadow')
        dot(7 + dx, 2 + dy, 'metal')

    if anim == 'sleep':
        weapon((9, 19 if lo == 'spear_shield' else 18), 0)
        sl = Pen()
        sleeper(sl, 'townsfolk')
        pen.im.alpha_composite(sl.im)
        poly([(11, 14), (12, 13), (15, 13), (16, 14), (15, 15), (12, 15)], 'metal_shadow', 'outline')
        line([(12, 14), (15, 14)], 'metal')
        dot(13, 14, 'metal_light')
        shield((7, 18), sleeping=True)
        line([(10, 17), (11, 18), (13, 18)], 'outline', 3)
        line([(10, 17), (11, 18), (13, 18)], 'skin')
        dot(13, 18, 'skin_light')
        return pen.im

    if p['stowed']:
        weapon((9, 9), -120) if lo == 'spear_shield' else weapon((4, 13), -90)
    near_sh, far_sh = ((8 + dx, 8 + dy), (9 + dx, 8 + dy)) if fix else ((11 + dx, 8 + dy), (6 + dx, 8 + dy))
    far_hip, near_hip = (7 + dx, 13 + dy), (10 + dx, 13 + dy)
    leg(far_hip, p['far_knee'], p['far_foot'], False)
    arm(far_sh, p['far_elbow'], p['far_hand'], False)
    if p['shield_stowed']:
        shield((4, 11))
    tunic(pen, dx, dy, fix)
    leg(near_hip, p['near_knee'], p['near_foot'], True)
    line(body([(6, 13), (11, 13)]), 'leather_shadow', 2)
    dot(10 + dx, 13 + dy, 'metal')
    line(body([(6, 7), (8, 7)]), 'metal')
    dot(7 + dx, 7 + dy, 'metal_light')
    line(body([(8, 8), (9, 9), (10, 8)]), 'metal_shadow')
    line(body([(8, 9), (8, 10), (9, 11), (10, 10)]), 'metal')
    dot(9 + dx, 10 + dy, 'metal_light')
    if p['stowed']:
        line(body([(6, 8), (8, 10), (11, 12)]), 'leather_shadow')
    if not p['shield_stowed']:
        shield(p['far_hand'])
    head()
    if fix and anim == 'attack' and lo == 'spear_shield' and ph == 0:
        # (drawn back, the spear passes behind the body: the shaft first, then the arm over it)
        weapon(p['near_hand'], p['angle'])
    arm(near_sh, p['near_elbow'], p['near_hand'], True)
    line([(near_sh[0] - 1, near_sh[1]), (near_sh[0] + 1, near_sh[1])], 'metal')
    dot(near_sh[0], near_sh[1], 'metal_light')
    if not p['stowed']:
        weapon(p['near_hand'], p['angle'])
        hand(p['near_hand'])
    if anim == 'work':
        if ph == 0:
            rect((14, 10, 18, 14), 'outline')
            rect((15, 11, 17, 13), 'accessory')
            line([(16, 11), (16, 13)], 'metal_light')
        else:
            poly([(11, 11), (14, 10), (15, 11), (17, 10), (18, 11), (18, 14), (15, 14), (12, 14)], 'outline')
            rect((12, 11, 14, 13), 'metal_light')
            rect((16, 11, 17, 13), 'accessory_light')
            line([(15, 11), (15, 14)], 'leather')
        hand((14, 13))
    return pen.im
