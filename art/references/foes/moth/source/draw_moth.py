"""Glowcap Moth: twelve native 21x16 poses in Greenwig state order.

Complete wing shapes and their markings are authored per pose. The flight
body, antennae and tucked legs are registered identically through the four
wingbeat frames. All rasterization is at native scale with binary alpha.
The far wing is behind the body; the near wings occlude the abdomen and
thorax consistently through flight, diving, perching and sleep.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W,H=21,16
MARGIN=18
ANIMATIONS={'fly':4,'wind_up':2,'dive':2,'perched':2,'sleep':2}
SLOTS={'outline':1,'body':2,'wing':3,'belly':4,'spot':5,'eye':6,'shadow':7,'dim_glow':8}
PALETTE={'outline':'#0e2422','body':'#2a5a56','wing':'#377c73',
         'belly':'#a0fff0','spot':'#3fffe0','eye':'#d2fff8',
         'shadow':'#183b38','dim_glow':'#4f9587'}
BODY_REFERENCE_ANCHOR=(12,8)

def shifted(points,dx=0,dy=0): return [(x+dx,y+dy) for x,y in points]
def wing(points,spots=(),fill='wing'): return {'points':points,'spots':list(spots),'fill':fill}

FLY_WINGS=[
 [
  wing([(12,8),(14,4),(14,1),(12,0),(10,1),(10,5)],fill='shadow'),
  wing([(11,9),(7,5),(3,4),(1,5),(1,7),(4,9),(8,11)],
       [[(3,6),(4,6),(5,7),(4,8),(3,7)]],fill='body'),
  wing([(12,9),(11,4),(9,1),(5,0),(3,1),(3,4),(5,7),(9,10)],
       [[(5,2),(7,2),(8,3),(7,5),(5,4)],[(8,6),(9,6),(9,7),(8,7)]]),
 ],
 [
  wing([(12,8),(13,5),(15,3),(17,4),(17,6),(14,8)],fill='shadow'),
  wing([(12,9),(8,10),(5,10),(3,12),(4,14),(7,14),(11,12)],
       [[(5,12),(6,11),(7,12),(6,13),(5,13)]],fill='body'),
  wing([(12,8),(9,5),(5,3),(2,3),(0,5),(0,7),(3,9),(8,11),(12,10)],
       [[(3,5),(5,5),(6,6),(5,7),(3,7),(2,6)],[(8,7),(9,7),(9,8),(8,8)]]),
 ],
 [
  wing([(12,8),(14,9),(15,12),(14,14),(12,14),(11,11)],fill='shadow'),
  wing([(10,9),(7,8),(4,9),(3,11),(3,13),(5,14),(8,13),(11,11)],
       [[(4,11),(5,10),(6,11),(6,12),(5,13),(4,12)]],fill='body'),
  wing([(12,8),(10,8),(7,10),(5,12),(5,14),(7,15),(10,15),(12,13),(13,10)],
       [[(8,11),(9,11),(10,12),(10,13),(8,14),(7,13),(7,12)]]),
 ],
 [
  wing([(12,8),(12,5),(13,3),(15,3),(15,6),(14,9)],fill='shadow'),
  wing([(11,9),(8,8),(5,9),(5,11),(7,12),(10,11)],
       [[(6,10),(7,9),(8,10),(8,11),(6,11)]],fill='body'),
  wing([(12,8),(10,5),(7,4),(4,5),(3,7),(4,9),(8,10),(11,10)],
       [[(5,6),(7,5),(8,6),(8,7),(6,8),(5,7)]]),
 ],
]

def flight_body():
    return {
        'abdomen':[(6,8),(8,7),(11,7),(13,8),(13,10),(10,11),(7,10)],
        'thorax':[(11,7),(12,6),(14,6),(15,7),(15,10),(12,11),(11,10)],
        'head':[(15,6),(17,6),(18,7),(18,9),(17,10),(15,10),(14,9),(14,7)],
        'belly':[[(7,9),(10,9),(12,10),(10,11),(8,10)],[(13,9),(14,9),(14,10),(13,10)]],
        'eyes':[(17,7)], 'closed_eyes':[],
        'legs':[[(12,10),(13,11),(12,12)],[(14,10),(14,11),(13,12)],[(15,10),(16,11),(15,12)]],
        'antennae':[[(16,6),(17,5),(17,4),(19,3),(20,3)],[(15,6),(15,4),(14,3),(14,2)]],
        'feathers':[[(17,5),(18,5)],[(14,3),(13,3)]],
    }

def pose_data(animation,phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown moth pose {animation!r}/{phase!r}')
    data=flight_body();data.update(wings=FLY_WINGS[phase] if animation=='fly' else [],sleeping=False)
    if animation=='wind_up' and phase==0:
        for key in ('abdomen','thorax','head','eyes'): data[key]=shifted(data[key],dy=-1)
        for key in ('belly','legs','antennae','feathers'): data[key]=[shifted(p,dy=-1) for p in data[key]]
        data['wings']=[
            wing([(12,7),(13,3),(15,1),(17,2),(17,5),(15,7)],fill='shadow'),
            wing([(11,8),(8,7),(4,8),(2,10),(3,12),(7,13),(10,11)],
                 [[(4,10),(6,9),(7,10),(6,12),(4,11)]],fill='body'),
            wing([(12,8),(10,4),(7,1),(3,1),(0,3),(0,6),(3,8),(8,10)],
                 [[(3,3),(5,3),(6,4),(5,6),(3,5),(2,4)],[(7,6),(8,6),(9,7),(8,8),(7,7)]]),
        ]
    elif animation=='wind_up':
        data.update(
            abdomen=[(6,9),(8,8),(10,7),(12,7),(13,8),(11,10),(8,11)],
            thorax=[(10,7),(12,5),(14,5),(15,6),(14,9),(12,10),(11,9)],
            head=[(14,4),(16,4),(17,5),(17,7),(16,8),(14,8),(13,7),(13,5)],
            belly=[[(8,9),(10,8),(12,8),(11,10),(9,10)]],eyes=[(16,5)],
            legs=[[(12,9),(13,10),(12,11)],[(14,8),(14,10),(13,11)],[(15,8),(16,9),(15,10)]],
            antennae=[[(15,4),(16,3),(17,2),(19,1)],[(14,4),(14,2),(13,1)]],
            feathers=[[(17,2),(18,2)],[(13,1),(12,1)]],
            wings=[
                wing([(11,6),(12,2),(14,0),(16,1),(16,4),(14,7)],fill='shadow'),
                wing([(10,8),(7,7),(4,8),(3,10),(5,12),(8,12),(10,10)],
                     [[(5,9),(6,8),(7,9),(7,10),(5,11)]],fill='body'),
                wing([(11,7),(9,3),(7,0),(4,0),(2,2),(2,5),(5,8),(9,10)],
                     [[(4,2),(6,2),(7,3),(6,5),(4,4)],[(7,6),(8,6),(9,7),(8,8),(7,7)]]),
            ],
        )
    elif animation=='dive':
        data.update(
            abdomen=[(6,4),(8,4),(10,5),(12,7),(12,9),(10,8),(8,7),(6,6)],
            thorax=[(11,7),(13,7),(15,9),(16,11),(14,12),(12,10),(11,9)],
            head=[(15,10),(17,10),(19,12),(19,14),(17,15),(15,14),(14,12)],
            belly=[[(7,6),(9,6),(11,8),(12,9),(10,9),(8,7)],[(12,9),(14,10),(15,12),(14,12),(12,10)]],
            eyes=[(18,12)],
            legs=[[(12,9),(12,11),(11,11)],[(13,10),(13,12),(12,12)],[(14,10),(14,12),(13,12)]],
            antennae=[[(16,10),(15,9),(15,8),(13,6)],[(17,10),(17,8),(16,6)]],
            feathers=[[(14,7),(13,7)],[(16,7),(17,7)]],
        )
        if phase==0:
            data['wings']=[
                wing([(12,8),(10,4),(9,2),(7,1),(6,3),(9,7)],fill='shadow'),
                wing([(12,10),(8,8),(4,7),(1,8),(2,10),(6,11),(10,11)],
                     [[(3,8),(5,8),(6,9),(4,10),(3,9)]],fill='body'),
                wing([(12,9),(10,5),(7,2),(3,1),(1,2),(2,4),(5,7),(9,9)],
                     [[(3,3),(5,3),(7,4),(6,5),(4,5)],[(8,6),(9,6),(9,7),(8,7)]]),
            ]
        else:
            data['wings']=[
                wing([(12,8),(10,5),(9,3),(7,2),(6,4),(9,8)],fill='shadow'),
                wing([(12,10),(9,9),(5,8),(2,9),(3,11),(7,12),(10,11)],
                     [[(4,10),(5,9),(7,10),(6,11),(4,11)]],fill='body'),
                wing([(12,9),(11,6),(8,3),(4,2),(2,2),(1,3),(3,5),(6,8),(10,10)],
                     [[(4,4),(6,4),(8,5),(7,6),(5,6)],[(8,7),(9,7),(10,8),(9,8)]]),
            ]
    elif animation=='perched':
        data.update(
            abdomen=[(6,11),(8,10),(11,10),(14,11),(13,13),(9,14),(6,13)],
            thorax=[(11,10),(13,9),(15,9),(16,11),(15,13),(12,14),(11,12)],
            head=[(15,8),(17,8),(18,9),(18,11),(17,12),(15,12),(14,11),(14,9)],
            belly=[[(7,12),(11,12),(13,13),(10,14),(8,13)],[(14,11),(15,11),(15,12),(14,12)]],
            eyes=[(17,9)],
            legs=[[(12,13),(11,14),(10,15)],[(14,13),(15,14),(15,15)],[(16,12),(17,14),(18,15)]],
            antennae=[[(16,8),(17,6),(18,5),(20,4)],[(15,8),(15,6),(14,5),(13,5)]],
            feathers=[[(18,5),(19,5)],[(14,5),(14,4)]],
            wings=[
                wing([(13,11),(10,8),(6,7),(3,9),(1,12),(3,14),(8,14),(11,13)],fill='shadow'),
                wing([(14,10),(12,6),(9,4),(6,4),(3,6),(2,9),(2,12),(5,13),(9,13),(12,12)],
                     [[(6,7),(7,6),(8,7),(8,8),(6,9),(5,8)],[(10,10),(11,10),(11,11),(10,11)]]),
            ],
        )
        if phase==1:
            data['antennae']=[[(16,8),(17,6),(18,4),(19,4)],[(15,8),(15,6),(14,4),(13,4)]]
            data['feathers']=[[(17,5),(18,5)],[(14,5),(13,5)]]
    elif animation=='sleep':
        data.update(
            abdomen=[(6,12),(8,11),(11,11),(14,12),(13,14),(9,14),(6,13)],
            thorax=[(11,11),(13,10),(15,10),(16,12),(15,14),(12,14),(11,13)],
            head=[(15,10),(17,10),(18,11),(18,13),(17,14),(15,14),(14,12)],
            belly=[[(8,13),(11,12),(13,13),(11,14),(9,14)],[(14,12),(15,12),(15,13),(14,13)]],
            eyes=[],closed_eyes=[(16,11),(17,11)],sleeping=True,
            legs=[[(12,13),(11,14),(10,15)],[(14,13),(15,14),(15,15)],[(16,13),(17,14),(18,15)]],
            antennae=[[(16,10),(17,9),(19,9),(20,10)],[(15,10),(14,9),(13,9)]],feathers=[],
        )
        top=7-phase
        data['wings']=[
            wing([(13,12),(9,10),(4,9),(1,11),(1,13),(4,14),(9,14),(12,13)],fill='shadow'),
            wing([(14,12),(12,9),(9,top),(5,top),(2,8),(1,10),(1,12),(4,14),(10,14),(13,13)],
                 [[(6,top+2),(7,top+1),(8,top+2),(8,top+3),(6,top+4),(5,top+3)],
                  [(10,11),(11,11),(12,12),(11,13),(10,12)]]),
        ]
    data['eye_pixels']=data['eyes']
    data['closed_eye_pixels']=data['closed_eyes']
    return data

def raster_path(points):
    result=[]
    for p,q in zip(points,points[1:]):
        count=max(abs(q[0]-p[0]),abs(q[1]-p[1]),1)
        for step in range(count+1):
            point=(round(p[0]+(q[0]-p[0])*step/count),round(p[1]+(q[1]-p[1])*step/count))
            if result and point!=result[-1] and point[0]!=result[-1][0] and point[1]!=result[-1][1]:
                result.append((point[0],result[-1][1]))
            if not result or point!=result[-1]:result.append(point)
    return result

def _outline(im):
    source=im.copy();src,dst=source.load(),im.load()
    for y in range(1,im.height-1):
        for x in range(1,im.width-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']

def _render_work(animation,phase):
    data=pose_data(animation,phase);size=(W+2*MARGIN,H+2*MARGIN)
    points=lambda p:[(x+MARGIN,y+MARGIN) for x,y in p]
    mask=lambda im:im.point(lambda v:255 if v else 0)
    colored=Image.new('L',size,0);unspotted=Image.new('L',size,0)
    glow='dim_glow' if data['sleeping'] else 'spot'
    wing_layers=[]
    for spec in data['wings']:
        layer=Image.new('L',size,0)
        ImageDraw.Draw(layer).polygon(points(spec['points']),fill=SLOTS[spec['fill']])
        _outline(layer)
        clean_layer=layer.copy()
        for spot in spec['spots']:
            paint=Image.new('L',size,0);ImageDraw.Draw(paint).polygon(points(spot),fill=1)
            for y in range(size[1]):
                for x in range(size[0]):
                    if paint.getpixel((x,y)) and layer.getpixel((x,y)) not in (0,SLOTS['outline']):
                        layer.putpixel((x,y),SLOTS[glow])
        wing_layers.append((layer,clean_layer))

    body=Image.new('L',size,0);bd=ImageDraw.Draw(body)
    for key in ('abdomen','thorax','head'):bd.polygon(points(data[key]),fill=SLOTS['body'])
    _outline(body)
    belly='dim_glow' if data['sleeping'] else 'belly'
    for patch in data['belly']:
        paint=Image.new('L',size,0);ImageDraw.Draw(paint).polygon(points(patch),fill=1)
        for y in range(size[1]):
            for x in range(size[0]):
                if paint.getpixel((x,y)) and body.getpixel((x,y)):
                    body.putpixel((x,y),SLOTS[belly])
    for x,y in data['eyes']:
        if body.getpixel((x+MARGIN,y+MARGIN)): body.putpixel((x+MARGIN,y+MARGIN),SLOTS['eye'])
    for x,y in data['closed_eyes']:
        if body.getpixel((x+MARGIN,y+MARGIN)): body.putpixel((x+MARGIN,y+MARGIN),SLOTS['shadow'])

    appendages=Image.new('L',size,0)
    for path in data['legs']:
        for x,y in raster_path(path): appendages.putpixel((x+MARGIN,y+MARGIN),SLOTS['body'])
        x,y=path[-1]
        appendages.putpixel((x+1+MARGIN,y+MARGIN),SLOTS['wing'])
    for path in data['antennae']+data['feathers']:
        for x,y in raster_path(path):appendages.putpixel((x+MARGIN,y+MARGIN),SLOTS['body'])
    # The dark far wing is behind the insect. The near hindwing and
    # forewing pass IN FRONT of the thorax/abdomen, including the glowing
    # belly and tucked leg roots. Both color passes use identical depth.
    for destination,channel in ((colored,0),(unspotted,1)):
        far_wing=wing_layers[0][channel]
        destination.paste(far_wing,(0,0),mask(far_wing))
        destination.paste(appendages,(0,0),mask(appendages))
        destination.paste(body,(0,0),mask(body))
        for pair in wing_layers[1:]:
            near_wing=pair[channel]
            destination.paste(near_wing,(0,0),mask(near_wing))

    # A wing spot partly hidden by another wing must not leave a neon chip.
    # Remove only tiny visible fragments; intact markings remain authored.
    if not data['sleeping']:
        dots={(x,y) for y in range(size[1]) for x in range(size[0]) if colored.getpixel((x,y))==SLOTS['spot']}
        while dots:
            queue=[dots.pop()];component=[]
            while queue:
                x,y=queue.pop();component.append((x,y))
                for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if p in dots:dots.remove(p);queue.append(p)
            if len(component)<3:
                for p in component:colored.putpixel(p,unspotted.getpixel(p))
    return colored

def render_indexed(animation,phase=0,padding=0):
    if type(padding) is not int or not 0<=padding<=MARGIN:
        raise ValueError(f'Padding must be an integer from0 to{MARGIN}')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))

def render(animation,phase=0,padding=0):
    ids=render_indexed(animation,phase,padding)
    table=[(0,0,0,0)]+[(*ImageColor.getrgb(PALETTE[name]),255) for name in SLOTS]
    values=ids.get_flattened_data() if hasattr(ids,'get_flattened_data') else ids.getdata()
    image=Image.new('RGBA',ids.size);image.putdata([table[i] for i in values])
    return image

def make_review(path):
    scale,cw,ch=16,360,302
    image=Image.new('RGB',(cw*4+20,ch*3+80),'#202c2d');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25)
    draw.text((16,16),'GLOWCAP MOTH / 21 x 16 NATIVE',font=title,fill='#dcf7f0')
    draw.text((16,48),'12 poses / side profile / complete wingbeat / dimmed closed-eye sleep',font=font,fill='#a5c3be')
    poses=[(a,i) for a,n in ANIMATIONS.items() for i in range(n)]
    for index,(a,i) in enumerate(poses):
        x=10+(index%4)*cw;y=80+(index//4)*ch
        draw.rectangle((x,y,x+W*scale-1,y+H*scale-1),fill='#455d5d')
        sprite=render(a,i).resize((W*scale,H*scale),Image.Resampling.NEAREST)
        image.paste(sprite,(x,y),sprite)
        draw.text((x,y+H*scale+10),f'{a} {i+1}',font=font,fill='#dcf7f0')
    image.save(path)

if __name__=='__main__':
    make_review(Path(__file__).with_name('moth_draft_review.png'))
