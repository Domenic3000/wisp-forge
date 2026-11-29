# The guard's attack frames, drawn the way the user's own guard package draws them (28 Nov, their second guard package:
# art/references/guards, made by their draw_guard.py, with the side-profile body they fixed themselves), so the attack
# can be redone in the drawing. With fix=False this draws the user's frames exactly (checked against their palette-ID
# atlas); fix=True is the attack the user asked for (28 Nov: "the gaurd attacks need improvement. he looks like he swings
# the wrong end of the spear or something", and with the new art "if you could fix the attacks for this one same way"):
# the old thrust swung the spear round a hand held behind the body, so the long shaft swept out behind him. Now the
# spear is drawn back level, tip first, and driven straight out through the hand; the sword is raised behind the head
# and cut down in front. Attack frames are 27 wide (WIDE spare columns each side, the feet where they were) so the
# weapon can reach out. Every other pose is read from the user's atlas as drawn (build_villagers.py).
# Each frame is an RGBA image whose red channel is the palette slot (the user's palette schema), alpha 0 empty.
from math import cos, sin, radians
from PIL import Image, ImageDraw

W, H = 19, 21
LOADOUTS = ('spear_shield', 'sword_shield')
FAMILY_ORDER = ('skin', 'hair', 'shirt', 'pants', 'accessory', 'leather')
_KEYS = ['outline'] + [k for f in FAMILY_ORDER for k in (f + '_shadow', f, f + '_light')]
_KEYS += ['metal_shadow', 'metal', 'metal_light', 'eye', 'mouth']
IDS = {k: i + 1 for i, k in enumerate(_KEYS)}
WIDE = 4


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

    def cline(self, a, b, key):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        prev = a
        self.dot(*prev, key)
        for i in range(1, n + 1):
            q = (round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n))
            if q[0] != prev[0] and q[1] != prev[1]:
                self.dot(q[0], prev[1], key)
            self.dot(*q, key)
            prev = q


def weapon_point(grip, angle, along, across=0):
    a = radians(angle)
    return (round(grip[0] + along * cos(a) - across * sin(a)), round(grip[1] + along * sin(a) + across * cos(a)))


def attack_pose(ph, lo, fix):
    # (the user's villager defaults, then their guard's grips; only what an attack frame uses)
    p = dict(dx=0, dy=0, eyes=True, mouth=False, stowed=False, shield_stowed=False)
    sw = lo == 'sword_shield'
    if not fix:
        p.update([
            dict(dx=-1, dy=0, near_knee=(9, 17), near_foot=(11, 20), far_knee=(6, 17), far_foot=(5, 20), far_elbow=(10, 10), far_hand=(11, 11)),
            dict(dx=0, dy=1, near_knee=(12, 16), near_foot=(14, 20), far_knee=(6, 17), far_foot=(4, 20), far_elbow=(11, 10), far_hand=(12, 11)),
            dict(dx=0, dy=1, near_knee=(12, 17), near_foot=(14, 20), far_knee=(7, 17), far_foot=(5, 20), far_elbow=(11, 11), far_hand=(12, 12)),
            dict(dx=0, dy=0, near_knee=(10, 17), near_foot=(12, 20), far_knee=(7, 17), far_foot=(6, 20), far_elbow=(11, 10), far_hand=(12, 11)),
        ][ph], mouth=ph in (1, 2))
        if not sw:
            p.update([dict(near_elbow=(8, 10), near_hand=(9, 11), angle=-45), dict(near_elbow=(8, 11), near_hand=(9, 12), angle=0),
                      dict(near_elbow=(8, 12), near_hand=(9, 13), angle=0), dict(near_elbow=(9, 10), near_hand=(11, 10), angle=-60)][ph])
        else:
            p.update([dict(near_elbow=(11, 10), near_hand=(14, 10), angle=-90), dict(near_elbow=(8, 10), near_hand=(10, 10), angle=0),
                      dict(near_elbow=(9, 11), near_hand=(11, 11), angle=35), dict(near_elbow=(12, 10), near_hand=(14, 11), angle=-60)][ph])
        return p
    # (the fix) a step back to draw the weapon, a lunge onto the front foot as it strikes (the hit lands on frame 2),
    # held there, and back to the guard stance
    p.update([
        dict(dx=-1, dy=0, near_knee=(8, 17), near_foot=(8, 20), far_knee=(10, 17), far_foot=(11, 20), far_elbow=(10, 11), far_hand=(11, 11)),
        dict(dx=1, dy=1, near_knee=(13, 16), near_foot=(14, 20), far_knee=(7, 17), far_foot=(4, 20), far_elbow=(12, 11), far_hand=(12, 12)),
        dict(dx=1, dy=1, near_knee=(13, 16), near_foot=(14, 20), far_knee=(7, 17), far_foot=(4, 20), far_elbow=(12, 11), far_hand=(12, 12)),
        dict(dx=0, dy=0, near_knee=(10, 17), near_foot=(11, 20), far_knee=(8, 17), far_foot=(7, 20), far_elbow=(11, 10), far_hand=(12, 11)),
    ][ph], mouth=ph in (1, 2))
    if not sw:
        p.update([dict(near_elbow=(7, 10), near_hand=(5, 10), angle=-4),
                  dict(near_elbow=(12, 10), near_hand=(15, 10), angle=0),
                  dict(near_elbow=(12, 10), near_hand=(16, 10), angle=0),
                  dict(near_elbow=(11, 11), near_hand=(14, 10), angle=-55)][ph])
    else:
        p.update([dict(near_elbow=(9, 5), near_hand=(8, 3), angle=-150),
                  dict(near_elbow=(12, 9), near_hand=(15, 9), angle=15),
                  dict(near_elbow=(12, 11), near_hand=(14, 13), angle=65),
                  dict(near_elbow=(12, 11), near_hand=(15, 11), angle=-70)][ph])
    return p


def attack(ph, lo='spear_shield', fix=True):
    pen = Pen(W + 2 * WIDE, H, WIDE) if fix else Pen()
    poly, line, dot = pen.poly, pen.line, pen.dot
    p = attack_pose(ph, lo, fix)
    dx, dy = p['dx'], p['dy']
    def body(pts): return [(x + dx, y + dy) for x, y in pts]

    def hand(pos, near=True):
        x, y = pos
        poly([(x - 1, y - 1), (x, y - 1), (x + 1, y), (x + 1, y + 1), (x - 1, y + 1)], 'skin' if near else 'skin_shadow', 'outline')
        dot(x, y, 'skin_light' if near else 'skin')

    def arm(sh, el, wr, near=True):
        line([sh, el, wr], 'outline', 3)
        line([sh, el], 'shirt' if near else 'shirt_shadow', 2)
        line([el, wr], 'skin' if near else 'skin_shadow')
        if near:
            dot(*sh, 'shirt_light')
        hand(wr, near)

    def foot(pos, near=True):
        x, y = pos
        poly([(x - 1, y - 2), (x, y - 2), (x, y - 1), (x + 2, y - 1), (x + 2, y), (x - 1, y)], 'leather' if near else 'leather_shadow', 'outline')
        line([(x, y - 1), (x + 1, y - 1)], 'leather_light' if near else 'leather')

    def leg(hip, knee, heel, near):
        line([hip, knee, (heel[0], heel[1] - 2)], 'outline', 3)
        line([hip, knee, (heel[0], heel[1] - 2)], 'pants' if near else 'pants_shadow', 2 if near else 1)
        if near:
            dot(knee[0], knee[1], 'pants_light')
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

    def shield(c):
        x, y = c
        def s(a, b): return (x + a, y + b)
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

    far_sh, near_sh = (10 + dx, 8 + dy), (9 + dx, 8 + dy)
    far_hip, near_hip = (10 + dx, 13 + dy), (9 + dx, 13 + dy)
    leg(far_hip, p['far_knee'], p['far_foot'], False)
    arm(far_sh, p['far_elbow'], p['far_hand'], False)
    line(body([(10, 6), (10, 8)]), 'outline', 3)
    line(body([(10, 6), (10, 8)]), 'skin')
    poly(body([(8, 7), (10, 7), (12, 8), (12, 11), (11, 13), (11, 14), (7, 14), (7, 10), (7, 8)]), 'shirt', 'outline')
    line(body([(8, 9), (8, 12)]), 'shirt_shadow')
    line(body([(11, 9), (11, 11), (10, 12)]), 'shirt_light')
    line(body([(9, 7), (10, 8), (11, 8)]), 'shirt_shadow')
    leg(near_hip, p['near_knee'], p['near_foot'], True)
    line(body([(7, 13), (11, 13)]), 'leather_shadow')
    dot(11 + dx, 13 + dy, 'metal')
    line(body([(11, 8), (11, 10), (10, 11)]), 'metal_shadow')
    line(body([(11, 9), (11, 10)]), 'metal')
    dot(11 + dx, 8 + dy, 'metal_light')
    shield(p['far_hand'])
    head()
    if fix and lo == 'spear_shield' and ph == 0:
        # (drawn back, the spear passes behind the body: the shaft first, then the arm over it)
        weapon(p['near_hand'], p['angle'])
    arm(near_sh, p['near_elbow'], p['near_hand'], True)
    line([(near_sh[0] - 1, near_sh[1]), (near_sh[0] + 1, near_sh[1])], 'metal')
    dot(near_sh[0], near_sh[1], 'metal_light')
    weapon(p['near_hand'], p['angle'])
    hand(p['near_hand'])
    return pen.im
