"""Village guards on the same native grid as the villager family.

Draw semantic palette IDs, then apply one seeded palette to all poses.
Weapon endpoints are derived from a fixed grip and geometry in every pose.
"""
from pathlib import Path
from math import cos, sin, radians
from PIL import Image, ImageDraw, ImageFont
import villager_base as base

W, H = 19, 21
BODY_RECT = (2, 0, 15, 21)
LOADOUTS = ('spear_shield', 'sword_shield')
SEEDS = {name: 7731 for name in LOADOUTS}
FAMILY_ORDER = base.FAMILY_ORDER
PALETTE_FAMILIES = base.PALETTE_FAMILIES
FIXED_COLORS = base.FIXED_COLORS
PALETTE_IDS = base.PALETTE_IDS
palette_selection = base.palette_selection
make_palette = base.make_palette
recolor = base.recolor
WEAPON_GEOMETRY = {
    'spear_shield': {'grip_to_tip': 9, 'grip_to_butt': 9},
    'sword_shield': {'grip_to_tip': 8, 'grip_to_butt': 2},
}
ANIMATIONS = [('stand', 1), ('breathe', 1), ('blink', 1), ('sleep', 1),
              ('walk', 4), ('talk', 2), ('wave', 2), ('work', 2),
              ('flee', 4), ('jab', 1), ('attack', 4)]


def weapon_point(grip, angle, along, across=0):
    a = radians(angle)
    return (round(grip[0] + along*cos(a) - across*sin(a)),
            round(grip[1] + along*sin(a) + across*cos(a)))


def _pose(animation, phase, loadout):
    p = base._pose(animation, phase, 'shopkeeper' if animation == 'work' else 'townsfolk')
    p.update(far_elbow=(9, 10), far_hand=(12, 11),
             near_elbow=(13, 11), near_hand=(16, 10), angle=-90,
             stowed=False, shield_stowed=False)
    if loadout == 'sword_shield':
        p.update(near_hand=(15, 12), angle=-80)
    if animation == 'breathe':
        p.update(far_elbow=(9, 11), far_hand=(12, 12), near_elbow=(13, 12))
    elif animation == 'walk':
        p.update(near_elbow=(13, 11 + phase % 2),
                 near_hand=(15, 10 + phase % 2),
                 far_elbow=(9, 10 + phase % 2),
                 far_hand=(12, 11 + phase % 2), angle=-86)
        if loadout == 'sword_shield':
            p.update(near_hand=(15, 12 + phase % 2), angle=-80 + (phase % 2)*4)
    elif animation == 'talk':
        p.update(dy=1 if phase == 0 else 0, mouth=phase == 1, near_hand=(15, 10),
                 far_hand=(12, 11 + phase), angle=-90 if phase == 0 else -84)
        if loadout == 'sword_shield':
            p.update(near_hand=(15, 12), angle=-80 if phase == 0 else -72)
    elif animation == 'wave':
        p.update(stowed=True, near_elbow=(14, 7),
                 near_hand=(14, 3) if phase == 0 else (16, 4))
    elif animation == 'work':
        p.update(stowed=True, shield_stowed=True, far_hand=(11, 12),
                 near_elbow=(12, 11), near_hand=(14, 12), mouth=phase == 1)
    elif animation == 'flee':
        p.update(near_elbow=(14, 11 + phase % 2),
                 near_hand=(16, 10 + phase % 2),
                 far_elbow=(9, 11 + phase % 2), far_hand=(11, 12 + phase % 2),
                 angle=-84)
        if loadout == 'sword_shield':
            p.update(near_elbow=(14, 11 + phase % 2),
                     near_hand=(16, 11 + phase % 2), angle=-90 + (phase % 2)*6)
    elif animation == 'jab':
        # A quick shield jab preserves the original civilian row as a utility pose.
        p.update(near_elbow=(8, 10), near_hand=(4, 10), angle=-90,
                 far_elbow=(12, 10), far_hand=(16, 10), mouth=True)
    elif animation == 'attack':
        common = [
            dict(dx=-1, dy=0, near_knee=(9, 17), near_foot=(11, 20),
                 far_knee=(6, 17), far_foot=(5, 20), far_elbow=(8, 10), far_hand=(11, 11)),
            dict(dx=0, dy=1, near_knee=(12, 16), near_foot=(14, 20),
                 far_knee=(6, 17), far_foot=(4, 20), far_elbow=(9, 11), far_hand=(12, 11)),
            dict(dx=0, dy=1, near_knee=(12, 17), near_foot=(14, 20),
                 far_knee=(7, 17), far_foot=(5, 20), far_elbow=(9, 12), far_hand=(12, 12)),
            dict(dx=0, dy=0, near_knee=(10, 17), near_foot=(12, 20),
                 far_knee=(7, 17), far_foot=(6, 20), far_elbow=(9, 10), far_hand=(12, 11)),
        ][phase]
        p.update(common, mouth=phase in (1, 2))
        if loadout == 'spear_shield':
            p.update([
                dict(near_elbow=(10, 10), near_hand=(9, 11), angle=-45),
                dict(near_elbow=(11, 11), near_hand=(9, 12), angle=0),
                dict(near_elbow=(11, 12), near_hand=(9, 13), angle=0),
                dict(near_elbow=(12, 10), near_hand=(11, 10), angle=-60),
            ][phase])
        else:
            p.update([
                dict(near_elbow=(12, 10), near_hand=(14, 10), angle=-90),
                dict(near_elbow=(11, 10), near_hand=(10, 10), angle=0),
                dict(near_elbow=(12, 10), near_hand=(11, 11), angle=35),
                dict(near_elbow=(13, 10), near_hand=(14, 11), angle=-60),
            ][phase])
    return p


def render_indexed(animation='stand', phase=0, loadout='spear_shield', padding=0):
    if loadout not in LOADOUTS:
        raise ValueError(f'Unknown loadout: {loadout}')
    valid = dict(ANIMATIONS)
    if animation not in valid or not 0 <= phase < valid[animation]:
        raise ValueError(f'Unknown pose: {animation} {phase}')
    im = Image.new('RGBA', (W + 2*padding, H + 2*padding))
    d = ImageDraw.Draw(im)
    p = _pose(animation, phase, loadout)
    dx, dy = p['dx'], p['dy']
    def color(key): return (PALETTE_IDS[key], 0, 0, 255)
    def poly(points, key, edge=None):
        d.polygon([(x+padding, y+padding) for x,y in points], fill=color(key),
                  outline=color(edge) if edge else None)
    def line(points, key, width=1):
        d.line([(x+padding, y+padding) for x,y in points], fill=color(key), width=width)
    def dot(x, y, key): d.point((x+padding,y+padding), fill=color(key))
    def rect(box, key):
        x0,y0,x1,y1=box
        d.rectangle((x0+padding,y0+padding,x1+padding,y1+padding), fill=color(key))
    def body(points): return [(x+dx,y+dy) for x,y in points]

    def connected_line(a, b, key):
        """One-pixel staircase with edge-sharing pixels along a diagonal."""
        count=max(abs(b[0]-a[0]),abs(b[1]-a[1]))
        prev=a
        dot(*prev,key)
        for i in range(1,count+1):
            pos=(round(a[0]+(b[0]-a[0])*i/count),round(a[1]+(b[1]-a[1])*i/count))
            if pos[0] != prev[0] and pos[1] != prev[1]:
                dot(pos[0],prev[1],key)
            dot(*pos,key)
            prev=pos

    def hand(pos):
        x,y=pos
        poly([(x-1,y-1),(x,y-1),(x+1,y),(x+1,y+1),(x-1,y+1)],'skin','outline')
        dot(x,y,'skin_light')

    def arm(shoulder, elbow, wrist, near=True):
        line([shoulder,elbow,wrist],'outline',3)
        line([shoulder,elbow],'shirt' if near else 'shirt_shadow',2)
        line([elbow,wrist],'skin' if near else 'skin_shadow')
        hand(wrist)

    def foot(pos, near=True):
        x,y=pos
        poly([(x-1,y-2),(x+1,y-2),(x+1,y-1),(x+2,y-1),(x+2,y),(x-2,y),(x-2,y-1)],
             'leather' if near else 'leather_shadow','outline')
        line([(x,y-1),(x+1,y-1)],'leather_light' if near else 'leather')

    def leg(hip,knee,heel,near):
        line([hip,knee,(heel[0],heel[1]-2)],'outline',4)
        line([hip,knee,(heel[0],heel[1]-2)],'pants' if near else 'pants_shadow',2)
        if near: line([hip,knee],'pants_light')
        foot(heel,near)

    def weapon(grip, angle):
        q=lambda a,b=0: weapon_point(grip,angle,a,b)
        if loadout == 'spear_shield':
            # An18px weapon, with9px on each side of the fixed grip.
            # A one-pixel wooden shaft is readable at this native size.
            connected_line(q(-9),q(6),'leather_light')
            dot(*q(-9),'leather_shadow')
            poly([q(9),q(6,-1),q(5),q(6,1)],'metal','outline')
            connected_line(q(6),q(8),'metal_light')
        else:
            # Fixed8px grip-to-tip blade and2px pommel-to-grip distance.
            line([q(-2),q(1)],'leather_light')
            dot(*q(-2),'metal_shadow')
            poly([q(8),q(5,-1),q(2,-1),q(2,1),q(5,1)],'metal','outline')
            line([q(2),q(7)],'metal_light')
            line([q(1,-2),q(1,2)],'metal_shadow')
            dot(*q(1),'metal')

    def shield(center, sleeping=False):
        x,y=center
        def s(a,b):
            return (x-b,y+a) if sleeping else (x+a,y+b)
        poly([s(-2,-3),s(2,-3),s(2,2),s(0,4),s(-2,2)],'metal_shadow','outline')
        poly([s(-1,-2),s(1,-2),s(1,1),s(0,2),s(-1,1)],'accessory')
        line([s(-1,-2),s(1,-2)],'metal_light')
        line([s(-1,-1),s(-1,1)],'accessory_light')
        dot(*s(0,0),'metal')

    def head():
        poly(body([(7,1),(10,0),(12,1),(12,3),(13,4),(12,5),(12,6),
                   (10,7),(8,6),(7,4)]),'skin','outline')
        poly(body([(9,2),(11,2),(11,3),(12,4),(11,5),(10,6),(9,5)]),'skin_light')
        poly(body([(6,2),(7,0),(10,0),(12,1),(11,2),(9,2),(8,4),(7,5),(6,4)]),'hair','outline')
        line(body([(7,3),(7,4),(8,5)]),'hair_shadow')
        dot(6+dx,3+dy,'hair')
        dot(8+dx,4+dy,'skin')
        dot(11+dx,3+dy,'eye' if p['eyes'] else 'skin_shadow')
        if not p['eyes']: line(body([(10,3),(11,3)]),'skin_shadow')
        dot(12+dx,4+dy,'skin')
        dot(11+dx,5+dy,'outline' if p['mouth'] else 'mouth')
        # Cap replaces the villager hair pixels; it never adds sprite height.
        poly(body([(6,1),(7,0),(11,0),(12,1),(12,2),(6,2)]),'metal_shadow','outline')
        line(body([(7,1),(11,1)]),'metal')
        line(body([(8,1),(9,1)]),'metal_light')
        line(body([(6,2),(12,2)]),'metal_shadow')
        dot(7+dx,2+dy,'metal')

    if animation == 'sleep':
        # Gear rests beside the same lying villager silhouette.
        weapon((9,19 if loadout=='spear_shield' else 18),0)
        sleeper=base.render_indexed('sleep',0,'townsfolk',padding)
        im.alpha_composite(sleeper)
        poly([(11,14),(12,13),(15,13),(16,14),(15,15),(12,15)],'metal_shadow','outline')
        line([(12,14),(15,14)],'metal')
        dot(13,14,'metal_light')
        shield((7,18),sleeping=True)
        line([(10,17),(11,18),(13,18)],'outline',3)
        line([(10,17),(11,18),(13,18)],'skin')
        dot(13,18,'skin_light')
        return im

    if p['stowed']:
        weapon((9,9),-120) if loadout=='spear_shield' else weapon((4,13),-90)
    far_shoulder=(6+dx,8+dy); near_shoulder=(11+dx,8+dy)
    far_hip=(7+dx,13+dy); near_hip=(10+dx,13+dy)
    leg(far_hip,p['far_knee'],p['far_foot'],False)
    arm(far_shoulder,p['far_elbow'],p['far_hand'],False)
    if p['shield_stowed']:
        shield((4,11))
    # Neck, same tunic silhouette, and modest metal protection.
    line(body([(9,6),(9,8)]),'outline',3)
    line(body([(9,6),(9,8)]),'skin')
    poly(body([(6,7),(8,7),(9,8),(10,7),(12,8),(12,12),
               (11,14),(6,14),(5,12),(5,8)]),'shirt','outline')
    poly(body([(7,8),(8,8),(9,9),(10,8),(11,9),(11,12),(7,12)]),'shirt')
    line(body([(7,8),(7,10),(8,11)]),'shirt_light')
    line(body([(10,9),(10,11),(11,12)]),'shirt_shadow')
    leg(near_hip,p['near_knee'],p['near_foot'],True)
    line(body([(6,13),(11,13)]),'leather_shadow',2)
    dot(10+dx,13+dy,'metal')
    line(body([(6,7),(8,7)]),'metal')
    dot(7+dx,7+dy,'metal_light')
    line(body([(8,8),(9,9),(10,8)]),'metal_shadow')
    line(body([(8,9),(8,10),(9,11),(10,10)]),'metal')
    dot(9+dx,10+dy,'metal_light')
    if p['stowed']:
        line(body([(6,8),(8,10),(11,12)]),'leather_shadow')
    # The far forearm reaches forward around the body. Its shield covers the
    # tunic, while the near weapon arm remains visibly in front of the shield.
    if not p['shield_stowed']:
        shield(p['far_hand'])
    head()
    arm(near_shoulder,p['near_elbow'],p['near_hand'],True)
    line([(near_shoulder[0]-1,near_shoulder[1]),(near_shoulder[0]+1,near_shoulder[1])],'metal')
    dot(near_shoulder[0],near_shoulder[1],'metal_light')
    if not p['stowed']:
        weapon(p['near_hand'],p['angle'])
        hand(p['near_hand'])
    if animation == 'work':
        # Guard checks a patrol ledger with weapons strapped out of the way.
        if phase == 0:
            rect((14,10,18,14),'outline');rect((15,11,17,13),'accessory')
            line([(16,11),(16,13)],'metal_light')
        else:
            poly([(11,11),(14,10),(15,11),(17,10),(18,11),(18,14),(15,14),(12,14)],'outline')
            rect((12,11,14,13),'metal_light')
            rect((16,11,17,13),'accessory_light')
            line([(15,11),(15,14)],'leather')
        hand((14,13))
    return im


def render(animation='stand', phase=0, loadout='spear_shield', seed=None, padding=0):
    if seed is None: seed=SEEDS[loadout]
    return recolor(render_indexed(animation,phase,loadout,padding),make_palette(seed))


if __name__=='__main__':
    root=Path(__file__).resolve().parent
    poses=[('stand',0),('walk',0),('wave',1),('work',1),('flee',2),('jab',0),
           ('attack',0),('attack',1),('attack',2),('attack',3),('sleep',0)]
    s=10;cw=W*s;ch=H*s
    panel=Image.new('RGB',(6*(cw+16)+24,4*(ch+48)+24),'#25232c')
    pd=ImageDraw.Draw(panel)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
    for li,loadout in enumerate(LOADOUTS):
        for i,(anim,phase) in enumerate(poses):
            col=i%6;row=li*2+i//6
            x=12+col*(cw+16);y=12+row*(ch+48)
            pd.rectangle((x,y,x+cw-1,y+ch-1),fill='#3c3745')
            large=render(anim,phase,loadout).resize((cw,ch),Image.Resampling.NEAREST)
            panel.paste(large,(x,y),large)
            pd.text((x,y+ch+6),f'{loadout} {anim} {phase+1}',font=font,fill='#e8dcc5')
    panel.save(root/'guard_draft_review.png')
    print(root/'guard_draft_review.png')
