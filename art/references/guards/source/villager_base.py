"""Villager family: 15x21 body region in an exact 19x21 animation canvas.

Draw semantic palette IDs first. One seeded palette colors every pose of a
person, so colors never change while walking, talking or using a tool.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageColor

W, H = 19, 21
BODY_RECT = (2, 0, 15, 21)
ROLES = ('townsfolk', 'shopkeeper', 'smith', 'farmer', 'trader', 'outpost')
SEEDS = dict(zip(ROLES, (1101, 2202, 3303, 4404, 5505, 6606)))
FAMILY_ORDER = ('skin', 'hair', 'shirt', 'pants', 'accessory', 'leather')

def ramp(name, shadow, base, light):
    return dict(name=name, shadow=shadow, base=base, light=light)

PALETTE_FAMILIES = {
    'skin': [
        ramp('light warm', '#aa7560', '#dfac86', '#f4cfaa'),
        ramp('rosy', '#a36457', '#d7957c', '#edb79a'),
        ramp('golden tan', '#926041', '#c68d60', '#e4b483'),
        ramp('olive brown', '#754e3b', '#a57654', '#c49a70'),
        ramp('warm brown', '#6a3f31', '#9a6246', '#c18b61'),
        ramp('deep brown', '#49302b', '#744c3d', '#9d7154'),
    ],
    'hair': [
        ramp('black', '#211d27', '#38323c', '#5b535f'),
        ramp('dark brown', '#35282b', '#5e3d32', '#8d6241'),
        ramp('brown', '#49302c', '#805336', '#b7834c'),
        ramp('auburn', '#602f2b', '#a65335', '#d0834e'),
        ramp('blond', '#8a6945', '#c4a66b', '#e5cf94'),
        ramp('grey', '#57525d', '#8c8790', '#bbb5be'),
        ramp('white', '#8d8791', '#cdc8c4', '#eee6d9'),
        ramp('chestnut', '#4d292c', '#7e4540', '#b77755'),
    ],
    'shirt': [
        ramp('blue', '#30475f', '#4e789b', '#82a8bd'),
        ramp('sage', '#3c5343', '#668465', '#99b58a'),
        ramp('burgundy', '#633541', '#9c5966', '#c78b93'),
        ramp('violet', '#4f3b61', '#7a658d', '#ae94bb'),
        ramp('teal', '#2e5157', '#4a8182', '#7ab5ad'),
        ramp('rust', '#764337', '#b16b47', '#d89b65'),
        ramp('linen', '#80735c', '#b6a98a', '#ddd4b6'),
        ramp('indigo', '#333951', '#535d85', '#8991b2'),
    ],
    'pants': [
        ramp('brown', '#382a2e', '#65503f', '#8a7355'),
        ramp('slate', '#2c2939', '#4e4d60', '#76768a'),
        ramp('navy', '#252b3c', '#3b4a63', '#61758c'),
        ramp('olive', '#34342b', '#575b40', '#7e835c'),
        ramp('umber', '#422a2d', '#724736', '#9b6b4b'),
        ramp('charcoal', '#252331', '#41404d', '#676371'),
    ],
    'accessory': [
        ramp('canvas', '#8a7357', '#bcaa84', '#e0d1a7'),
        ramp('moss', '#4c5738', '#829059', '#b1bf7a'),
        ramp('brick', '#6c3a39', '#a86352', '#d79a75'),
        ramp('slate blue', '#3b4c64', '#647f9d', '#98b4c7'),
        ramp('plum', '#53394d', '#855c78', '#b58aa0'),
        ramp('ochre', '#85633c', '#bc9256', '#e1bd7c'),
    ],
    'leather': [
        ramp('dark leather', '#30252b', '#594032', '#876043'),
        ramp('warm leather', '#482a29', '#805039', '#ac7850'),
        ramp('worn leather', '#514033', '#8a7050', '#b39a70'),
    ],
}
FIXED_COLORS = {
    'outline': '#28202d', 'eye': '#251d29', 'mouth': '#734b43',
    'metal_shadow': '#565467', 'metal': '#9699a6', 'metal_light': '#e0ddd5',
}
_KEYS = ['outline'] + [key for family in FAMILY_ORDER
                            for key in (family + '_shadow', family, family + '_light')]
_KEYS += ['metal_shadow', 'metal', 'metal_light', 'eye', 'mouth']
PALETTE_IDS = {key: i + 1 for i, key in enumerate(_KEYS)}


def palette_selection(seed):
    state = int(seed) & 0xffffffff
    if state == 0:
        state = 0x6D2B79F5
    result = {}
    for name in FAMILY_ORDER:
        state ^= (state << 13) & 0xffffffff
        state ^= state >> 17
        state ^= (state << 5) & 0xffffffff
        state &= 0xffffffff
        result[name] = state % len(PALETTE_FAMILIES[name])
    return result


def make_palette(seed):
    colors = dict(FIXED_COLORS)
    for family, index in palette_selection(seed).items():
        selected = PALETTE_FAMILIES[family][index]
        colors[family + '_shadow'] = selected['shadow']
        colors[family] = selected['base']
        colors[family + '_light'] = selected['light']
    return colors


def _pose(animation, phase, role):
    # The two shoulders and hips overlap in a true right-facing profile.
    # Near limbs cross the visible side; far upper limbs hide behind the chest.
    p = dict(dx=0, dy=0, near_elbow=(9, 11), near_hand=(10, 14),
             far_elbow=(11, 11), far_hand=(12, 13),
             near_knee=(10, 17), near_foot=(10, 20),
             far_knee=(8, 17), far_foot=(8, 20), eyes=True, mouth=False)
    if animation == 'breathe':
        p.update(dy=1, near_elbow=(9, 12), near_hand=(10, 15),
                 far_elbow=(11, 12), far_hand=(12, 14))
    elif animation == 'blink':
        p['eyes'] = False
    elif animation == 'walk':
        p.update([
            dict(near_foot=(14, 20), near_knee=(12, 17), far_foot=(5, 20), far_knee=(6, 17),
                 near_elbow=(8, 11), near_hand=(7, 14),
                 far_elbow=(12, 10), far_hand=(13, 12)),
            dict(dy=1, near_foot=(10, 20), near_knee=(10, 17), far_foot=(8, 18), far_knee=(6, 15),
                 near_elbow=(9, 12), near_hand=(9, 15),
                 far_elbow=(12, 11), far_hand=(12, 14)),
            dict(near_foot=(5, 20), near_knee=(7, 17), far_foot=(13, 20), far_knee=(10, 17),
                 near_elbow=(11, 11), near_hand=(13, 12),
                 far_elbow=(8, 11), far_hand=(6, 13)),
            dict(dy=1, near_foot=(10, 18), near_knee=(12, 15), far_foot=(9, 20), far_knee=(8, 17),
                 near_elbow=(10, 12), near_hand=(11, 14),
                 far_elbow=(9, 11), far_hand=(8, 14)),
        ][phase])
    elif animation == 'talk':
        p.update(mouth=phase == 1)
        if phase == 0:
            p.update(near_elbow=(10, 11), near_hand=(13, 11))
        else:
            p.update(near_elbow=(11, 11), near_hand=(14, 9))
    elif animation == 'wave':
        # Keep the raised forearm outside the nose rather than across the face.
        p.update(near_elbow=(14, 7), near_hand=(15, 3) if phase == 0 else (16, 4))
    elif animation == 'work':
        if role == 'smith':
            p.update(near_elbow=(11, 10), near_hand=(13, 8) if phase == 0 else (15, 12),
                     far_elbow=(12, 10), far_hand=(12, 12), dx=phase)
        elif role == 'farmer':
            p.update(near_elbow=(11, 10), near_hand=(13, 9) if phase == 0 else (14, 13),
                     far_elbow=(12, 11), far_hand=(13, 12), dx=phase)
        elif role == 'shopkeeper':
            p.update(near_elbow=(12, 11), near_hand=(14, 12), far_hand=(11, 12), mouth=phase == 1)
        elif role == 'trader':
            p.update(near_elbow=(10, 11), near_hand=(12, 12) if phase == 0 else (14, 11),
                     far_elbow=(11, 11), far_hand=(12, 13), dx=phase)
        elif role == 'outpost':
            p.update(near_elbow=(11, 10), near_hand=(14, 10) if phase == 0 else (14, 13),
                     far_elbow=(11, 11), far_hand=(12, 13))
        else:
            p.update(near_elbow=(12, 11), near_hand=(14, 14) if phase == 0 else (14, 11),
                     far_hand=(11, 13) if phase == 0 else (11, 10), dy=1-phase)
    elif animation == 'flee':
        p.update(dx=1, dy=1, mouth=True)
        p.update([
            dict(near_foot=(14, 20), near_knee=(12, 16), far_foot=(4, 20), far_knee=(6, 17),
                 near_elbow=(8, 11), near_hand=(6, 13),
                 far_elbow=(13, 10), far_hand=(15, 8)),
            dict(near_foot=(10, 20), near_knee=(11, 17), far_foot=(6, 17), far_knee=(5, 15),
                 near_elbow=(9, 12), near_hand=(7, 14),
                 far_elbow=(13, 10), far_hand=(14, 8)),
            dict(near_foot=(5, 20), near_knee=(7, 17), far_foot=(14, 20), far_knee=(11, 17),
                 near_elbow=(13, 10), near_hand=(15, 8),
                 far_elbow=(8, 11), far_hand=(6, 13)),
            dict(near_foot=(12, 17), near_knee=(13, 15), far_foot=(9, 20), far_knee=(9, 17),
                 near_elbow=(12, 11), near_hand=(13, 10),
                 far_elbow=(9, 12), far_hand=(8, 14)),
        ][phase])
    elif animation == 'jab':
        p.update(dx=1, dy=1, near_elbow=(14, 10), near_hand=(17, 10),
                 far_elbow=(10, 11), far_hand=(9, 13),
                 near_foot=(14, 20), far_foot=(5, 20))
    return p


def render_indexed(animation='stand', phase=0, role='townsfolk', padding=0):
    if role not in ROLES:
        raise ValueError(f'Unknown role: {role}')
    im = Image.new('RGBA', (W + 2 * padding, H + 2 * padding))
    d = ImageDraw.Draw(im)
    p = _pose(animation, phase, role)
    dx, dy = p['dx'], p['dy']
    def color(key): return (PALETTE_IDS[key], 0, 0, 255)
    def poly(points, key, edge=None):
        d.polygon([(x + padding, y + padding) for x, y in points],
                  fill=color(key), outline=color(edge) if edge else None)
    def line(points, key, width=1):
        d.line([(x + padding, y + padding) for x, y in points], fill=color(key), width=width)
    def dot(x, y, key): d.point((x + padding, y + padding), fill=color(key))
    def rect(box, key):
        x0,y0,x1,y1=box; d.rectangle((x0+padding,y0+padding,x1+padding,y1+padding),fill=color(key))
    def torso_points(points): return [(x+dx,y+dy) for x,y in points]

    def hand(pos, glove=False, near=True):
        x,y=pos
        poly([(x-1,y-1),(x,y-1),(x+1,y),(x+1,y+1),(x-1,y+1)],
             ('leather' if near else 'leather_shadow') if glove else
             ('skin' if near else 'skin_shadow'),'outline')
        dot(x,y,('leather_light' if near else 'leather') if glove else
                 ('skin_light' if near else 'skin'))

    def arm(shoulder, elbow, wrist, near=True):
        line([shoulder,elbow,wrist],'outline',3)
        line([shoulder,elbow],'shirt' if near else 'shirt_shadow',2)
        line([elbow,wrist],'skin' if near else 'skin_shadow')
        if near: dot(*shoulder,'shirt_light')
        hand(wrist,role=='smith',near)

    def foot(pos, near=True):
        x,y=pos
        # A short heel and a longer right-pointing toe agree with the face.
        poly([(x-1,y-2),(x,y-2),(x,y-1),(x+2,y-1),(x+2,y),(x-1,y)],
             'leather' if near else 'leather_shadow','outline')
        line([(x,y-1),(x+1,y-1)],'leather_light' if near else 'leather')

    def leg(hip,knee,heel,near):
        line([hip,knee,(heel[0],heel[1]-2)],'outline',3)
        line([hip,knee,(heel[0],heel[1]-2)],'pants' if near else 'pants_shadow',2 if near else 1)
        if near:dot(knee[0],knee[1],'pants_light')
        foot(heel,near)

    def head():
        # Side-profile face: one eye and a small nose; hair occupies the top rows.
        poly(torso_points([(7,1),(10,0),(12,1),(12,3),(13,4),(12,5),(12,6),
                           (10,7),(8,6),(7,4)]),'skin','outline')
        poly(torso_points([(9,2),(11,2),(11,3),(12,4),(11,5),(10,6),(9,5)]),'skin_light')
        poly(torso_points([(6,2),(7,0),(10,0),(12,1),(11,2),(9,2),(8,4),(7,5),(6,4)]),'hair','outline')
        line(torso_points([(7,1),(9,1),(10,1)]),'hair_light')
        line(torso_points([(7,3),(7,4),(8,5)]),'hair_shadow')
        dot(8+dx,4+dy,'skin')
        dot(11+dx,3+dy,'eye' if p['eyes'] else 'skin_shadow')
        if not p['eyes']:line(torso_points([(10,3),(11,3)]),'skin_shadow')
        dot(12+dx,4+dy,'skin')
        dot(11+dx,5+dy,'outline' if p['mouth'] else 'mouth')
        if role == 'smith':
            line(torso_points([(9,5),(10,6),(11,6)]),'hair_shadow')
            dot(10+dx,6+dy,'hair')
        elif role == 'trader':
            poly(torso_points([(6,3),(5,4),(5,6),(6,7),(7,5)]),'hair','outline')
        elif role == 'farmer':
            # Hat replaces the existing top hair space rather than adding height.
            poly(torso_points([(6,0),(10,0),(12,1),(12,2),(5,2),(5,1)]),'accessory','outline')
            line(torso_points([(6,1),(10,1)]),'accessory_light')
            line(torso_points([(3,3),(14,3)]),'outline')
            line(torso_points([(4,2),(13,2)]),'accessory')
            dot(11+dx,4+dy,'eye' if p['eyes'] else 'skin_shadow')
            if not p['eyes']:line(torso_points([(10,4),(11,4)]),'skin_shadow')
        elif role == 'outpost':
            line(torso_points([(7,2),(11,2)]),'accessory')
            dot(7+dx,3+dy,'accessory_shadow')

    if animation == 'sleep':
        # Lying on the side; no bed or surface is baked into the actor sprite.
        poly([(2,18),(5,17),(8,17),(9,19),(8,20),(3,20),(2,19)],'pants','outline')
        line([(3,19),(6,19)],'pants_light')
        rect((2,19,4,20),'leather_shadow');dot(3,19,'leather')
        poly([(6,16),(9,15),(12,16),(13,18),(12,20),(7,20),(5,18)],'shirt','outline')
        line([(7,16),(9,16),(11,17)],'shirt_light')
        if role in ('smith','shopkeeper','farmer'):
            poly([(8,17),(11,17),(12,19),(9,19)],'leather' if role=='smith' else 'accessory')
        if role in ('trader','outpost'):
            poly([(6,15),(8,14),(10,15),(10,16),(7,17)],'leather','outline')
        poly([(12,14),(15,14),(16,15),(16,17),(15,18),(12,18),(11,16)],'skin','outline')
        line([(13,15),(15,15)],'skin_light')
        poly([(11,15),(12,13),(15,13),(16,14),(13,14),(12,16)],'hair','outline')
        line([(12,14),(14,14)],'hair_light')
        line([(14,16),(15,16)],'skin_shadow')
        dot(15,17,'mouth')
        line([(9,17),(11,18),(13,18)],'outline',3)
        line([(9,17),(11,18),(13,18)],'skin')
        dot(13,18,'skin_light')
        if role=='farmer':
            line([(10,14),(16,14)],'accessory')
        return im

    near_shoulder=(9+dx,8+dy);far_shoulder=(10+dx,8+dy)
    far_hip=(10+dx,13+dy);near_hip=(9+dx,13+dy)
    leg(far_hip,p['far_knee'],p['far_foot'],False)
    arm(far_shoulder,p['far_elbow'],p['far_hand'],False)
    if role=='trader':
        poly(torso_points([(3,7),(5,6),(7,7),(7,12),(5,13),(3,12)]),'leather','outline')
        line(torso_points([(4,8),(5,8),(5,11)]),'leather_light')
        dot(4+dx,10+dy,'metal')
    elif role=='outpost':
        poly(torso_points([(6,6),(8,7),(8,11),(5,12),(4,9)]),'accessory','outline')
    # A side-on chest projects right of the shoulder, with a narrow waist.
    # No paired shoulders or frontal U/V-shaped chest shading.
    line(torso_points([(10,6),(10,8)]),'outline',3)
    line(torso_points([(10,6),(10,8)]),'skin')
    poly(torso_points([(8,7),(10,7),(12,8),(12,11),(11,13),(11,14),
                       (7,14),(7,10),(7,8)]),'shirt','outline')
    line(torso_points([(8,9),(8,12)]),'shirt_shadow')
    line(torso_points([(11,9),(11,11),(10,12)]),'shirt_light')
    line(torso_points([(9,7),(10,8),(11,8)]),'shirt_shadow')
    leg(near_hip,p['near_knee'],p['near_foot'],True)
    line(torso_points([(7,13),(11,13)]),'leather_shadow')
    dot(11+dx,13+dy,'metal')
    if role in ('smith','shopkeeper'):
        material='leather' if role=='smith' else 'accessory'
        line(torso_points([(10,8),(10,10)]),material+'_light')
        hem = 16 if role == 'smith' else 14
        poly(torso_points([(10,9),(12,9),(12,hem-1),(11,hem),(9,hem),(9,11)]),material,'outline')
        line(torso_points([(11,10),(11,hem-1)]),material+'_light')
    elif role=='farmer':
        line(torso_points([(10,8),(10,11)]),'accessory')
        poly(torso_points([(10,10),(12,10),(11,14),(9,14),(9,12)]),'accessory_shadow')
        line(torso_points([(10,11),(11,11),(11,12)]),'accessory_light')
    elif role=='trader':
        line(torso_points([(8,8),(10,10),(11,12)]),'leather_shadow',2)
        line(torso_points([(8,8),(10,10),(11,12)]),'leather_light')
        rect((11+dx,12+dy,13+dx,14+dy),'leather_shadow')
        dot(12+dx,13+dy,'leather')
    elif role=='outpost':
        line(torso_points([(9,7),(11,7),(11,8)]),'accessory',2)
        line(torso_points([(11,8),(11,10)]),'accessory_light')
    head()
    arm(near_shoulder,p['near_elbow'],p['near_hand'],True)

    if animation == 'work':
        hx,hy=p['near_hand']
        if role=='smith':
            end=(14,4) if phase==0 else (17,15)
            line([(hx,hy),end],'outline',2)
            line([(hx,hy),end],'leather_light')
            ex,ey=end
            poly([(ex-2,ey-1),(min(18,ex+2),ey-1),(min(18,ex+2),ey+1),(ex-2,ey+1)],'metal','outline')
            line([(ex-1,ey),(min(17,ex+1),ey)],'metal_light')
            hand((hx,hy),True)
        elif role=='farmer':
            end=(16,15) if phase==0 else (16,19)
            line([(hx,hy),end],'outline',2)
            line([(hx,hy),end],'leather_light')
            ex,ey=end
            line([(ex-1,ey),(18,ey)],'metal_shadow',2)
            line([(ex,ey),(18,ey)],'metal_light')
            hand((hx,hy))
        elif role=='shopkeeper':
            if phase==0:
                rect((14,10,18,14),'outline');rect((15,11,17,13),'accessory')
                line([(16,11),(16,13)],'metal_light')
            else:
                poly([(11,11),(14,10),(15,11),(17,10),(18,11),(18,14),(15,14),(12,14)],'outline')
                poly([(12,11),(14,11),(14,13),(12,13)],'metal_light')
                poly([(16,11),(17,11),(17,13),(16,13)],'accessory_light')
                line([(15,11),(15,14)],'leather')
            hand((14,13))
        elif role=='trader':
            if phase==0:
                rect((11,11,14,14),'leather_shadow');dot(13,12,'metal');hand((12,12))
            else:
                rect((13,9,18,13),'outline');rect((14,10,17,12),'accessory')
                line([(15,10),(15,12)],'leather_light');hand((14,12))
        elif role=='outpost':
            end=(16,7) if phase==0 else (17,13)
            line([(hx,hy),end],'outline',2);line([(hx,hy),end],'metal')
            dot(end[0],end[1],'metal_light');hand((hx,hy))
        else:
            top=12 if phase==0 else 9
            rect((12,top,18,top+5),'outline');rect((13,top+1,17,top+4),'accessory')
            line([(13,top+1),(17,top+1)],'accessory_light')
            line([(15,top+1),(15,top+4)],'leather_shadow')
            hand((13,top+3));hand((17,top+3))
    return im


def recolor(indexed, palette):
    lookup={PALETTE_IDS[key]:(*ImageColor.getrgb(value),255) for key,value in palette.items()}
    lookup[0]=(0,0,0,0)
    out=Image.new('RGBA',indexed.size)
    pixels = indexed.get_flattened_data() if hasattr(indexed, 'get_flattened_data') else indexed.getdata()
    out.putdata([lookup[pixel[0]] if pixel[3] else (0,0,0,0) for pixel in pixels])
    return out


def render(animation='stand',phase=0,role='townsfolk',seed=None,padding=0):
    if seed is None:seed=SEEDS[role]
    return recolor(render_indexed(animation,phase,role,padding),make_palette(seed))


if __name__=='__main__':
    root=Path(__file__).resolve().parent
    anims=[('stand',0),('walk',0),('wave',1),('work',0),('work',1),('flee',0),('sleep',0)]
    s=10;cw=W*s;ch=H*s
    panel=Image.new('RGB',(len(anims)*(cw+12)+24,len(ROLES)*(ch+45)+16),'#282530')
    pd=ImageDraw.Draw(panel);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
    for row,role in enumerate(ROLES):
        for col,(anim,phase) in enumerate(anims):
            x,y=12+col*(cw+12),12+row*(ch+45)
            pd.rectangle((x,y,x+cw-1,y+ch-1),fill='#3e3745')
            big=render(anim,phase,role).resize((cw,ch),Image.Resampling.NEAREST)
            panel.paste(big,(x,y),big)
            pd.text((x,y+ch+8),f'{role} {anim} {phase+1}',font=font,fill='#eadbc7')
    panel.save(root/'villager_draft_review.png')
    print(root/'villager_draft_review.png')
