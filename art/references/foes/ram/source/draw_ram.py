"""Rock Ram: nineteen authored, right-facing 26x20 native pixel poses.

The 26x20 revision redraws registration, legs and every action for the full
brief. Horn pixels translate intact; no scaled concept pixels or effects are
baked into the native sprites. Game timing lives in animation_spec.json.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W, H, MARGIN = 26, 20, 20
ANIMATIONS = {'idle':2,'walk':4,'graze':2,'wind_up':2,'charge':4,'slam':2,'recover':1,'sleep':2}
SLOTS = {'outline':1,'coat':2,'light':3,'shadow':4,'belly':5,'horn':6,'horn_light':7,'eye':8}
PALETTE = {'outline':'#2a2622','coat':'#8a8478','light':'#b3ad9f','shadow':'#655f55',
           'belly':'#d8d0c0','horn':'#5a5248','horn_light':'#8e8270','eye':'#ffb03a'}
BODY_REFERENCE_ANCHOR = (13,10)


def shifted(points, dx=0, dy=0):
    return [(x+dx,y+dy) for x,y in points]


def path_pixels(points):
    """Four-connected line with integer-translation-invariant rounding."""
    if len(points)<2:return list(points)
    result=[]
    for a,b in zip(points,points[1:]):
        steps=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1)
        for t in range(steps+1):
            p=(a[0]+round((b[0]-a[0])*t/steps),a[1]+round((b[1]-a[1])*t/steps))
            if result and p!=result[-1] and p[0]!=result[-1][0] and p[1]!=result[-1][1]:
                result.append((p[0],result[-1][1]))
            if not result or p!=result[-1]:result.append(p)
    return result


# A connected native curl, reused without interpolation or texture changes.
# Slot 8 is reserved exclusively for the awake amber eye.
HORN_PIXELS = (
    '..1111...',
    '.1677761.',
    '167666761',
    '176116761',
    '176116761',
    '17617761.',
    '.166661..',
    '..1771...',
    '...11....',
)


def standard_head(dx=0,dy=0,sleeping=False):
    return {
        'neck':shifted([(16,6),(18,5),(21,6),(23,8),(22,12),(18,14),(16,11)],dx,dy),
        'head':shifted([(19,5),(22,5),(24,6),(24,8),(25,9),(25,11),(23,12),(20,11),(18,9)],dx,dy),
        'muzzle':shifted([(23,9),(25,9),(25,11),(23,11),(22,10)],dx,dy),
        'cheek':shifted([(20,9),(21,10),(22,11),(21,12),(19,11)],dx,dy),
        'eye_pixels':[] if sleeping else shifted([(23,7)],dx,dy),
        'closed_eye_pixels':shifted([(23,8),(24,8)],dx,dy) if sleeping else [],
        'nose_pixels':shifted([(25,9),(25,10)],dx,dy),
        'mouth_pixels':[],
        'horn_origin':(14+dx,1+dy),
    }


def grazing_head(phase):
    return {
        'neck':[(16,8),(19,9),(21,12),(21,16),(18,16),(16,13)],
        'head':[(18,11),(21,10),(23,11),(24,13),(24,15),(23,17),(23,19),(20,19),(20,17),(18,15),(17,13)],
        'muzzle':[(20,16),(23,16),(23,19),(20,19)],
        'cheek':[(21,14),(22,14),(22,16),(20,16),(20,15)],
        'eye_pixels':[(23,14)],'closed_eye_pixels':[],
        'nose_pixels':[(21,19),(22,19)],
        'mouth_pixels':[(22,17)] if phase==0 else [(21,18),(22,18)],
        'horn_origin':(14,7),
    }


# Each planted hoof travels rearward; the return is lifted. Slow walk keeps
# a diagonal support pair, while the low charge uses a wider/heavier stride.
WALK_FEET = [
    {'near_hind':(7,19),'far_hind':(10,18),'near_fore':(21,18),'far_fore':(19,19)},
    {'near_hind':(5,19),'far_hind':(11,19),'near_fore':(23,19),'far_fore':(17,19)},
    {'near_hind':(3,19),'far_hind':(10,19),'near_fore':(21,19),'far_fore':(15,19)},
    {'near_hind':(5,18),'far_hind':(9,19),'near_fore':(19,19),'far_fore':(17,18)},
]
CHARGE_FEET = [
    {'near_hind':(8,19),'far_hind':(6,19),'near_fore':(18,19),'far_fore':(16,18)},
    {'near_hind':(4,19),'far_hind':(9,18),'near_fore':(21,18),'far_fore':(18,18)},
    {'near_hind':(3,18),'far_hind':(10,19),'near_fore':(23,19),'far_fore':(19,19)},
    {'near_hind':(7,18),'far_hind':(8,19),'near_fore':(20,19),'far_fore':(16,19)},
]


def crouched_body():
    return {
        'body':[(3,10),(4,8),(7,7),(12,7),(16,8),(19,10),(20,13),(18,16),(7,16),(4,14)],
        'tail':[(1,10),(3,9),(5,10),(5,12),(3,12),(1,11)],
        'belly':[(8,13),(13,12),(18,13),(18,15),(14,16),(8,15)],
        'wool_light':[[(5,10),(7,9),(10,9),(11,10),(8,10)],[(12,10),(14,10),(16,12),(15,13)],[(5,12),(7,11),(7,13)]],
        'wool_shadow':[[(4,11),(5,11),(6,14),(8,15),(6,15)],[(11,11),(12,12),(12,14),(11,14)]],
        'hips':{'near_hind':(7,13),'far_hind':(10,13),'near_fore':(18,13),'far_fore':(16,13)},
    }


def pose_data(animation,phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown Rock Ram pose: {animation!r}/{phase!r}')
    data={
        'body':[(3,9),(4,7),(6,6),(8,5),(12,5),(14,6),(17,6),(19,8),(19,12),(17,15),(7,15),(4,13),(3,11)],
        'tail':[(1,9),(3,8),(5,9),(5,11),(3,12),(1,11)],
        'belly':[(8,12),(12,12),(15,11),(18,12),(17,14),(14,15),(8,14),(6,13)],
        'wool_light':[[(5,8),(7,7),(10,7),(11,8),(8,8),(6,9)],[(12,8),(15,7),(16,8),(15,10),(14,9)],
                      [(5,11),(6,10),(7,11),(6,12)],[(15,12),(17,11),(17,13),(16,14)]],
        'wool_shadow':[[(4,10),(5,10),(5,13),(7,14),(6,14),(4,12)],[(10,10),(11,10),(12,12),(11,13),(10,12)]],
        'hips':{'near_hind':(7,12),'far_hind':(10,12),'near_fore':(18,11),'far_fore':(16,12)},
        'knees':{},
        'feet':{'near_hind':(5,19),'far_hind':(10,19),'near_fore':(20,19),'far_fore':(16,19)},
        'grounded':True,'airborne':False,'sleeping':False,'rearing':False,
        'horn_ground_contact':False,
    }
    data.update(standard_head())
    if animation=='idle' and phase==1:
        data['belly']=[(8,12),(12,11),(15,11),(18,12),(17,14),(14,15),(8,14),(6,13)]
        data['body']=[(3,9),(4,7),(6,6),(8,4),(12,4),(14,5),(17,6),(19,8),(19,12),(17,15),(7,15),(4,13),(3,11)]
        data['wool_light'][0]=shifted(data['wool_light'][0],dy=-1)
        data['wool_light'][1]=shifted(data['wool_light'][1],dy=-1)
    elif animation=='walk':
        data['feet']=WALK_FEET[phase]
        if phase in (1,3):
            for key in ('body','tail','belly'):data[key]=shifted(data[key],dy=1)
            for key in ('wool_light','wool_shadow'):data[key]=[shifted(p,dy=1) for p in data[key]]
            data.update(standard_head(dy=1))
            data['hips']={k:(x,y+1) for k,(x,y) in data['hips'].items()}
    elif animation=='graze':
        data.update(grazing_head(phase))
        data['feet']={'near_hind':(5,19),'far_hind':(10,19),'near_fore':(17,19),'far_fore':(14,19)}
        data['hips']['near_fore']=(17,11);data['hips']['far_fore']=(15,12)
    elif animation=='wind_up':
        data.update(crouched_body());data.update(standard_head(dy=4))
        data['neck']=[(16,9),(19,10),(22,12),(22,16),(18,17),(16,14)]
        data['feet']={'near_hind':(5,19),'far_hind':(10,19),'near_fore':(24,17) if phase==0 else (21,19),'far_fore':(17,19)}
        data['knees']={'near_fore':(21,15) if phase==0 else (21,16),'far_fore':(17,16)}
    elif animation=='charge':
        data.update(crouched_body());data.update(standard_head(dy=4))
        data['neck']=[(16,9),(19,10),(22,12),(22,16),(18,17),(16,14)]
        data['feet']=CHARGE_FEET[phase]
        data['tail']=[(0,10),(2,9),(4,10),(5,12),(3,12),(1,11)]
    elif animation=='slam' and phase==0:
        data.update(standard_head(dx=-1,dy=-1))
        data.update(
            body=[(4,13),(5,10),(7,8),(10,6),(13,5),(16,5),(18,7),(18,10),(16,12),(12,15),(9,17),(6,16),(4,15)],
            tail=[(2,13),(4,12),(6,13),(6,15),(4,16),(2,15)],
            belly=[(11,8),(14,8),(16,10),(14,12),(10,15),(8,15),(9,12)],
            wool_light=[[(6,11),(8,9),(10,8),(11,9),(8,11)],[(11,6),(14,6),(15,7),(13,8)],[(6,14),(8,13),(9,14)]],
            wool_shadow=[[(5,12),(6,13),(7,15),(7,16),(5,15)],[(10,10),(11,10),(12,12),(10,13)]],
            neck=[(13,6),(16,4),(19,4),(21,7),(19,11),(15,12),(13,9)],
            hips={'near_hind':(8,14),'far_hind':(10,14),'near_fore':(16,8),'far_fore':(14,9)},
            knees={'near_hind':(6,16),'far_hind':(9,16),'near_fore':(19,12),'far_fore':(16,11)},
            feet={'near_hind':(5,19),'far_hind':(10,19),'near_fore':(21,15),'far_fore':(17,13)},
            rearing=True,
        )
    elif animation=='slam':
        data.update(crouched_body())
        data.update(
            body=[(3,11),(4,9),(8,8),(13,8),(17,10),(20,13),(20,16),(17,17),(7,17),(4,15)],
            belly=[(7,14),(12,13),(17,14),(19,16),(16,17),(8,16)],
            wool_light=[[(5,11),(8,10),(11,10),(12,11),(8,11)],[(13,11),(16,11),(18,13),(16,13)]],
            wool_shadow=[[(4,13),(5,13),(6,15),(8,16),(6,16)],[(10,12),(11,13),(12,15),(11,15)]],
            neck=[(16,10),(19,11),(22,13),(23,16),(21,19),(17,18),(16,15)],
            head=[(19,11),(22,12),(24,14),(25,15),(25,18),(23,19),(21,18),(19,16)],
            muzzle=[(23,17),(25,17),(25,18),(23,19),(22,18)],
            cheek=[(22,14),(24,15),(24,17),(22,17)],
            eye_pixels=[(24,16)],closed_eye_pixels=[],nose_pixels=[(25,18)],mouth_pixels=[],
            horn_origin=(14,11),horn_ground_contact=True,
            hips={'near_hind':(7,14),'far_hind':(10,14),'near_fore':(19,14),'far_fore':(16,14)},
            knees={'near_hind':(5,16),'far_hind':(9,16),'near_fore':(21,16),'far_fore':(18,17)},
            feet={'near_hind':(4,19),'far_hind':(9,19),'near_fore':(24,19),'far_fore':(20,19)},
        )
    elif animation=='recover':
        data.update(standard_head(dy=2))
        data['neck']=[(16,8),(19,7),(22,10),(23,13),(21,16),(17,15)]
        data['feet']={'near_hind':(6,19),'far_hind':(11,19),'near_fore':(23,19),'far_fore':(17,19)}
        data['knees']={'near_fore':(20,15),'far_fore':(17,16)}
    elif animation=='sleep':
        data.update(standard_head(dy=5,sleeping=True))
        data.update(
            body=[(2,15),(3,12),(6,10),(10,9),(14,10),(17,12),(19,15),(19,18),(16,19),(6,19),(3,18)],
            tail=[(1,14),(3,13),(5,14),(5,16),(3,17),(1,16)],
            belly=[(9,16),(13,15),(18,16),(18,18),(15,19),(8,18)],
            wool_light=[[(4,14),(6,12),(9,11),(11,12),(8,13),(6,14)],[(12,13),(15,13),(17,15),(15,16)]],
            wool_shadow=[[(4,16),(6,17),(8,17),(8,18),(5,18)],[(11,14),(12,15),(11,17),(10,16)]],
            hips={'near_hind':(7,15),'far_hind':(10,16),'near_fore':(17,15),'far_fore':(15,16)},
            knees={'near_hind':(5,17),'far_hind':(9,17),'near_fore':(19,17),'far_fore':(16,17)},
            feet={'near_hind':(7,19),'far_hind':(10,18),'near_fore':(19,19),'far_fore':(16,18)},
            neck=[(16,12),(19,11),(22,13),(23,16),(21,19),(17,19),(15,16)],sleeping=True,
        )
        if phase==1:
            data['body']=[(x,y-1 if y<=15 else y) for x,y in data['body']]
            data['belly']=[(x,y-1 if y<=16 else y) for x,y in data['belly']]
            data['wool_light']=[shifted(p,dy=-1) for p in data['wool_light']]
            data['wool_shadow']=[shifted(p,dy=-1) for p in data['wool_shadow']]
    return data


def outline(layer):
    source=layer.copy();src,dst=source.load(),layer.load()
    for y in range(1,layer.height-1):
        for x in range(1,layer.width-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']


def _render_work(animation,phase):
    data=pose_data(animation,phase);size=(W+2*MARGIN,H+2*MARGIN)
    pts=lambda points:shifted(points,MARGIN,MARGIN)
    mask=lambda im:im.point(lambda v:255 if v else 0)
    def shape(polygons,color='coat'):
        im=Image.new('L',size,0);draw=ImageDraw.Draw(im)
        for polygon in polygons:draw.polygon(pts(polygon),fill=SLOTS[color])
        outline(im);return im
    def clipped_patch(im,points,color):
        paint=Image.new('L',size,0);ImageDraw.Draw(paint).polygon(pts(points),fill=255)
        for y in range(size[1]):
            for x in range(size[0]):
                if paint.getpixel((x,y)) and im.getpixel((x,y)) not in (0,SLOTS['outline']):im.putpixel((x,y),SLOTS[color])
    body=shape([data['tail'],data['body'],data['neck']])
    clipped_patch(body,data['belly'],'belly')
    for patch in data['wool_shadow']:clipped_patch(body,patch,'shadow')
    for patch in data['wool_light']:clipped_patch(body,patch,'light')
    head=shape([data['head']])
    clipped_patch(head,data['muzzle'],'belly');clipped_patch(head,data['cheek'],'light')
    for field,color in (('eye_pixels','eye'),('closed_eye_pixels','outline'),('nose_pixels','outline'),('mouth_pixels','outline')):
        for x,y in data[field]:
            if head.getpixel((x+MARGIN,y+MARGIN)):head.putpixel((x+MARGIN,y+MARGIN),SLOTS[color])
    def leg(key):
        near=key.startswith('near');hip=data['hips'][key];fx,fy=data['feet'][key]
        knee=data['knees'].get(key,(hip[0]-1 if key.endswith('hind') else hip[0]+1,min(fy-3,hip[1]+3)))
        layer=Image.new('L',size,0);draw=ImageDraw.Draw(layer)
        for x,y in path_pixels([hip,knee,(fx,fy-2)]):
            draw.rectangle((x-1+MARGIN,y+MARGIN,x+1+MARGIN,y+MARGIN),fill=SLOTS['coat' if near else 'shadow'])
            if near:draw.point((x+MARGIN,y+MARGIN),fill=SLOTS['light'])
        draw.rectangle((fx-1+MARGIN,fy-1+MARGIN,fx+1+MARGIN,fy+MARGIN),fill=SLOTS['outline'])
        draw.point((fx+MARGIN,fy+MARGIN),fill=SLOTS['shadow'])
        return layer
    result=Image.new('L',size,0)
    for key in ('far_hind','far_fore'):
        layer=leg(key);result.paste(layer,(0,0),mask(layer))
    result.paste(body,(0,0),mask(body))
    for key in ('near_hind','near_fore'):
        layer=leg(key);result.paste(layer,(0,0),mask(layer))
    result.paste(head,(0,0),mask(head))
    horn=Image.new('L',size,0);hx,hy=data['horn_origin']
    for y,row in enumerate(HORN_PIXELS):
        for x,value in enumerate(row):
            if value!='.':horn.putpixel((x+hx+MARGIN,y+hy+MARGIN),int(value))
    result.paste(horn,(0,0),mask(horn))
    return result


def render_indexed(animation,phase=0,padding=0):
    if type(padding) is not int or not 0<=padding<=MARGIN:raise ValueError(f'Padding must be between 0 and {MARGIN}')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))


def render(animation,phase=0,padding=0):
    ids=render_indexed(animation,phase,padding)
    colors={0:(0,0,0,0),**{i:(*ImageColor.getrgb(PALETTE[n]),255) for n,i in SLOTS.items()}}
    values=ids.get_flattened_data() if hasattr(ids,'get_flattened_data') else ids.getdata()
    result=Image.new('RGBA',ids.size);result.putdata([colors[v] for v in values]);return result


def make_review(path):
    scale,cw,ch=12,335,280;rows=(sum(ANIMATIONS.values())+3)//4
    im=Image.new('RGB',(4*cw+20,rows*ch+80),'#282720');draw=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25)
    draw.text((16,16),'ROCK RAM / 26 x 20 NATIVE',font=title,fill='#eee8da')
    draw.text((16,49),'19 poses / exact eight colors / graze, paw, rear and horn slam',font=font,fill='#e8b368')
    for index,(a,p) in enumerate((a,p) for a,n in ANIMATIONS.items() for p in range(n)):
        x=10+(index%4)*cw;y=80+(index//4)*ch
        draw.rectangle((x,y,x+W*scale-1,y+H*scale-1),fill='#464741')
        sprite=render(a,p).resize((W*scale,H*scale),Image.Resampling.NEAREST);im.paste(sprite,(x,y),sprite)
        draw.text((x,y+H*scale+9),f'{a}_{p+1:02}',font=font,fill='#eee8da')
    im.save(path)


if __name__=='__main__':make_review(Path(__file__).with_name('ram_draft_review.png'))
