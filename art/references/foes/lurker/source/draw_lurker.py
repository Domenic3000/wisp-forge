"""Moss Lurker: fourteen authored 25x14 native pixel poses.

The creature is a hunched heavy quadruped with three attached back spikes,
a short tail, closed sleeping eyes, and shaded feet. Geometry is drawn on
the native grid without downsampling, antialiasing, particles, or glow halos.
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W, H = 25, 14
MARGIN = 16
ANIMATIONS = {'idle':2,'walk':4,'wind_up':1,'charge':4,'recover':1,'sleep':1,'leap':1}
SLOTS = {'outline':1,'shadow':2,'body':3,'belly':4,'moss':5,'eye':6,'spike':7}
PALETTE = {'outline':'#182116','shadow':'#2b361f','body':'#3e4a2a',
           'belly':'#87945a','moss':'#7ad84a','eye':'#d8ed72','spike':'#9aa26a'}

BODY = [(4,8),(5,6),(7,4),(10,3),(14,3),(17,4),(19,6),(20,8),(19,10),(7,10),(4,9)]
TAIL = [(1,8),(2,8),(4,7),(6,7),(7,9),(5,10),(3,10),(2,9)]
TAIL_STIR = [(1,7),(2,7),(3,8),(5,7),(7,8),(7,9),(5,10),(3,10),(2,9),(1,8)]
BELLY = [(10,7),(17,7),(20,9),(18,10),(10,10),(9,9)]
MOSS = [ [(5,6),(6,5),(8,5),(8,6),(6,6),(6,7)],
         [(10,4),(12,4),(12,5),(11,5)],
         [(6,8),(8,8),(9,9),(7,9)],
         [(14,5),(16,5),(17,6),(15,6)] ]
HIPS = {'near_hind':(8,8),'far_hind':(11,8),'near_fore':(18,8),'far_fore':(17,8)}
WALK_FEET = [
    {'near_hind':(9,13),'far_hind':(10,13),'near_fore':(20,12),'far_fore':(19,13)},
    {'near_hind':(7,13),'far_hind':(12,12),'near_fore':(22,13),'far_fore':(17,13)},
    {'near_hind':(5,13),'far_hind':(14,13),'near_fore':(20,13),'far_fore':(19,12)},
    {'near_hind':(7,12),'far_hind':(12,13),'near_fore':(18,13),'far_fore':(21,13)},
]
CHARGE_FEET = [
    {'near_hind':(8,13),'far_hind':(12,13),'near_fore':(20,12),'far_fore':(19,13)},
    {'near_hind':(5,13),'far_hind':(11,12),'near_fore':(22,13),'far_fore':(17,13)},
    {'near_hind':(6,12),'far_hind':(14,13),'near_fore':(20,13),'far_fore':(19,12)},
    {'near_hind':(10,13),'far_hind':(13,13),'near_fore':(18,13),'far_fore':(21,13)},
]

def shift(points, dx=0, dy=0):
    return [(x+dx,y+dy) for x,y in points]

def pose_data(animation, phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0 <= phase < ANIMATIONS[animation]:
        raise ValueError(f'Unknown Moss Lurker pose: {animation!r}/{phase!r}')
    d = {
        'body':BODY, 'tail':TAIL, 'belly':BELLY, 'moss':MOSS,
        'head':(17,5), 'head_height':5,
        'spikes':[(8,1,5),(12,0,4),(16,2,5)],
        'hips':dict(HIPS), 'knees':{},
        'feet':{'near_hind':(6,13),'far_hind':(11,13),'near_fore':(20,13),'far_fore':(17,13)},
        'closed_eye':False,
    }
    if animation == 'idle' and phase == 1:
        d['tail'] = TAIL_STIR
        d['belly'] = [(10,7),(17,7),(20,9),(18,10),(9,10),(9,8)]
        d['moss'] = [MOSS[0],shift(MOSS[1],1,0),MOSS[2],shift(MOSS[3],0,1)]
    elif animation == 'walk':
        d['feet'] = WALK_FEET[phase]
        if phase in (1,3):
            for key in ('body','tail','belly'): d[key] = shift(d[key],dy=1)
            d['moss'] = [shift(p,dy=1) for p in d['moss']]
            d['head'] = (17,6)
            d['spikes'] = [(x,tip+1,base+1) for x,tip,base in d['spikes']]
            d['hips'] = {key:(x,y+1) for key,(x,y) in d['hips'].items()}
    elif animation == 'wind_up':
        d.update(
            body=[(4,9),(5,6),(6,4),(9,3),(12,3),(15,4),(17,6),(18,8),(16,10),(7,11),(4,10)],
            tail=[(1,10),(3,9),(5,8),(7,9),(6,11),(3,11)],
            belly=[(11,6),(16,6),(18,8),(15,10),(10,10),(10,8)],
            head=(15,3),spikes=[(7,1,5),(11,0,3),(15,2,5)],
            moss=[shift(MOSS[0],-1,0),[(9,4),(11,4),(11,5),(9,5)],
                  [(5,8),(7,7),(8,8),(8,9),(6,9)],[(13,5),(14,4),(15,5),(15,6)]],
            hips={'near_hind':(8,8),'far_hind':(11,8),'near_fore':(16,6),'far_fore':(15,7)},
            knees={'near_fore':(17,9),'far_fore':(16,9)},
            feet={'near_hind':(6,13),'far_hind':(11,13),'near_fore':(19,11),'far_fore':(17,11)},
        )
    elif animation == 'charge':
        d.update(
            body=[(3,9),(4,7),(7,5),(11,4),(15,4),(18,5),(21,7),(21,9),(19,11),(7,11),(4,10)],
            tail=[(0,10),(3,9),(6,8),(8,10),(6,11),(2,11)],
            belly=[(10,8),(18,8),(21,10),(18,11),(9,11),(8,10)],
            head=(17,7),head_height=4,spikes=[(8,3,6),(12,1,5),(16,3,6)],
            moss=[shift(MOSS[0],0,1),shift(MOSS[1],0,1),shift(MOSS[2],0,1),shift(MOSS[3],1,1)],
            hips={'near_hind':(8,9),'far_hind':(11,9),'near_fore':(18,9),'far_fore':(17,9)},
            feet=CHARGE_FEET[phase],
        )
    elif animation == 'recover':
        d.update(
            body=[(4,9),(5,6),(8,4),(11,3),(15,4),(18,5),(20,8),(19,11),(7,11),(4,10)],
            tail=[(1,10),(3,9),(5,8),(7,10),(6,11),(3,11)],
            head=(16,5),spikes=[(8,2,5),(12,1,4),(16,3,6)],
            belly=[(10,8),(17,7),(20,9),(18,11),(10,11),(9,10)],
            moss=[MOSS[0],shift(MOSS[1],0,1),MOSS[3]],
            feet={'near_hind':(7,13),'far_hind':(11,13),'near_fore':(22,13),'far_fore':(17,13)},
        )
    elif animation == 'sleep':
        d.update(
            body=[(3,10),(4,8),(7,6),(11,6),(15,6),(19,8),(22,10),(21,13),(5,13),(3,12)],
            tail=[(3,10),(5,9),(7,10),(9,12),(8,13),(3,13),(2,12)],
            belly=[(12,11),(19,10),(22,12),(20,13),(13,13)],
            head=(15,8),head_height=5,
            spikes=[(8,4,7),(12,3,7),(16,5,8)],
            moss=[[(5,8),(6,7),(9,7),(9,8),(7,8),(7,9)],
                  [(10,8),(12,7),(14,8),(13,9),(11,9)],
                  [(5,11),(6,10),(8,10),(9,11),(7,12),(5,12)],
                  [(16,8),(17,7),(19,8),(19,9),(17,9)]],
            hips={},knees={},feet={},closed_eye=True,
        )
    elif animation == 'leap':
        d.update(
            body=[(5,7),(6,5),(9,3),(14,3),(18,5),(20,7),(21,9),(18,11),(9,11),(5,9)],
            tail=[(2,7),(4,7),(6,6),(8,8),(6,9),(3,9)],
            belly=[(10,7),(17,7),(20,9),(17,11),(10,11),(8,9)],
            head=(16,5),spikes=[(8,1,5),(12,0,4),(16,2,5)],
            moss=[shift(MOSS[0],1,0),MOSS[1],MOSS[3]],
            hips={'near_hind':(9,7),'far_hind':(11,8),'near_fore':(18,8),'far_fore':(17,8)},
            knees={'near_hind':(7,9),'far_hind':(10,9),'near_fore':(20,9),'far_fore':(18,9)},
            feet={'near_hind':(10,11),'far_hind':(12,10),'near_fore':(18,11),'far_fore':(16,10)},
        )
    hx,hy = d['head']
    d['eye_pixels'] = [] if d['closed_eye'] else [(hx+4,hy+2),(hx+5,hy+2)]
    d['closed_eye_pixels'] = [(hx+4,hy+2),(hx+5,hy+2)] if d['closed_eye'] else []
    return d

def raster_path(points):
    result=[]
    for p,q in zip(points,points[1:]):
        count=max(abs(q[0]-p[0]),abs(q[1]-p[1]),1)
        for step in range(count+1):
            point=(round(p[0]+(q[0]-p[0])*step/count),round(p[1]+(q[1]-p[1])*step/count))
            if result and point != result[-1] and point[0]!=result[-1][0] and point[1]!=result[-1][1]:
                result.append((point[0],result[-1][1]))
            if not result or point!=result[-1]: result.append(point)
    return result

def _render_work(animation, phase):
    data=pose_data(animation,phase)
    size=(W+2*MARGIN,H+2*MARGIN)
    body=Image.new('L',size,0)
    draw=ImageDraw.Draw(body)
    pts=lambda points: [(x+MARGIN,y+MARGIN) for x,y in points]
    def polygon(points,slot): draw.polygon(pts(points),fill=SLOTS[slot])
    def safe_pixel(x,y,slot):
        if body.getpixel((x+MARGIN,y+MARGIN)):
            body.putpixel((x+MARGIN,y+MARGIN),SLOTS[slot])
    def safe_polygon(points,slot):
        overlay=Image.new('L',size,0)
        ImageDraw.Draw(overlay).polygon(pts(points),fill=1)
        for y in range(size[1]):
            for x in range(size[0]):
                if overlay.getpixel((x,y)) and body.getpixel((x,y)):
                    body.putpixel((x,y),SLOTS[slot])
    polygon(data['tail'],'shadow')
    for x,y in raster_path([(3,9),(5,9),(6,8)]): safe_pixel(x,y,'body')
    polygon(data['body'],'body')
    for x,tip,base in data['spikes']:
        polygon([(x-2,base),(x,tip),(x+2,base)],'body')
    safe_polygon(data['belly'],'belly')
    hx,hy=data['head']; hh=data['head_height']
    polygon([(hx,hy),(hx+4,hy),(hx+5,hy+1),(hx+7,hy+1),
             (hx+7,hy+hh-1),(hx+5,hy+hh),(hx+1,hy+hh),(hx-1,hy+3)],'body')
    for x in (hx+2,hx+3,hx+4): safe_pixel(x,hy+hh-1,'belly')
    source=body.copy()
    src,dst=source.load(),body.load()
    for y in range(1,size[1]-1):
        for x in range(1,size[0]-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']
    for patch in data['moss']: safe_polygon(patch,'moss')
    if animation != 'sleep':
        for x,y in ((hx+1,hy+1),(hx+2,hy+1)): safe_pixel(x,y,'moss')
    for x,tip,base in data['spikes']:
        for y in range(tip,base): safe_pixel(x,y,'spike')
        # Widen the two lowest rows while preserving the one-pixel tip.
        # The 1/2/3-pixel taper stays attached to the back in every pose.
        if base-tip>=3: safe_pixel(x+1,base-2,'spike')
        for xx in (x-1,x+1): safe_pixel(xx,base-1,'spike')
    for x,y in data['eye_pixels']: safe_pixel(x,y,'eye')
    for x,y in data['closed_eye_pixels']: safe_pixel(x,y,'shadow')
    if animation != 'sleep':
        for x in (hx+4,hx+5,hx+6): safe_pixel(x,hy+hh-1,'outline')
    else:
        # Subdued internal shading folds the tail into a single mossy rock.
        for x,y in raster_path([(4,11),(6,12),(10,12)]): safe_pixel(x,y,'shadow')

    def leg_layer(key):
        near=key.startswith('near')
        hip=data['hips'][key]; fx,fy=data['feet'][key]
        if key in data['knees']:
            knee=data['knees'][key]
        else:
            hx0,hy0=hip
            ex=hx0-1 if key.endswith('hind') else hx0+1
            knee=(ex,min(fy-1,max(hy0+1,11)))
        center=raster_path([hip,knee,(fx,fy-1)])
        im=Image.new('L',size,0); out=ImageDraw.Draw(im)
        for x,y in center:
            if near: out.point((x-1+MARGIN,y+MARGIN),fill=SLOTS['outline'])
            out.point((x+MARGIN,y+MARGIN),fill=SLOTS['body' if near else 'shadow'])
            if near: out.point((x+1+MARGIN,y+MARGIN),fill=SLOTS['body'])
        for x,y,slot in ((fx,fy-1,'body'),(fx,fy,'body'),(fx+1,fy,'belly')):
            out.point((x+MARGIN,y+MARGIN),fill=SLOTS[slot])
        if near: out.point((fx+2+MARGIN,fy+MARGIN),fill=SLOTS['outline'])
        return im

    mask=lambda im: im.point(lambda value:255 if value else 0)
    combined=Image.new('L',size,0)
    for key in ('far_hind','far_fore'):
        if key in data['feet']:
            layer=leg_layer(key);combined.paste(layer,(0,0),mask(layer))
    combined.paste(body,(0,0),mask(body))
    for key in ('far_hind','far_fore'):
        if key not in data['feet']: continue
        fx,fy=data['feet'][key]
        if all(body.getpixel((x+MARGIN,fy+MARGIN)) for x in (fx,fx+1)): continue
        for x,y,slot in ((fx,fy-1,'body'),(fx,fy,'body'),(fx+1,fy,'belly')):
            combined.putpixel((x+MARGIN,y+MARGIN),SLOTS[slot])
    for key in ('near_hind','near_fore'):
        if key not in data['feet']: continue
        layer=leg_layer(key); lp,bp=layer.load(),body.load()
        foot_y=data['feet'][key][1]+MARGIN
        for y in range(size[1]):
            for x in range(size[0]):
                if lp[x,y]==SLOTS['outline'] and bp[x,y] and y<foot_y:
                    lp[x,y]=SLOTS['shadow']
        combined.paste(layer,(0,0),mask(layer))
    return combined

def render_indexed(animation,phase=0,padding=0):
    if type(padding) is not int or not 0<=padding<=MARGIN:
        raise ValueError(f'Padding must be an integer from 0 to {MARGIN}')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))

def render(animation,phase=0,padding=0):
    ids=render_indexed(animation,phase,padding)
    colors=[(0,0,0,0)]+[(*ImageColor.getrgb(PALETTE[name]),255) for name in SLOTS]
    values=ids.get_flattened_data() if hasattr(ids,'get_flattened_data') else ids.getdata()
    im=Image.new('RGBA',ids.size);im.putdata([colors[index] for index in values])
    return im

def make_review(path):
    scale,cw,ch=13,350,225
    image=Image.new('RGB',(4*cw+20,4*ch+70),'#242c27')
    draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    draw.text((16,14),'MOSS LURKER / 25 x 14 NATIVE',font=title,fill='#dce6c6')
    draw.text((16,45),'14 poses / three spikes / short tail / attached shaded paws',font=font,fill='#aab69a')
    poses=[(a,i) for a,n in ANIMATIONS.items() for i in range(n)]
    for index,(a,i) in enumerate(poses):
        x=10+(index%4)*cw; y=80+(index//4)*ch
        draw.rectangle((x,y,x+W*scale-1,y+H*scale-1),fill='#566157')
        sprite=render(a,i).resize((W*scale,H*scale),Image.Resampling.NEAREST)
        image.paste(sprite,(x,y),sprite)
        draw.text((x,y+H*scale+8),f'{a} {i+1}',font=font,fill='#dce6c6')
    image.save(path)

if __name__=='__main__':
    make_review(Path(__file__).with_name('lurker_draft_review.png'))
