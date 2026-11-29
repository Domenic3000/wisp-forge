"""Cave Crawler: thirteen hand-authored native 30x11 pixel poses.

Each tail is a complete pose-specific shape. Slender limbs are layered by
depth instead of being merged into the body's outline. No blur or VFX is
painted into the transparent native frames.
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W,H=30,11
MARGIN=14
ANIMATIONS={'idle':2,'walk':4,'wind_up':1,'charge':4,'recover':1,'sleep':1}
SLOTS={'outline':1,'scales':2,'belly':3,'mint':4,'dark_scales':5,'spike':6,'dim_mint':7}
PALETTE={'outline':'#1a1a20','scales':'#4a4a52','belly':'#7a7a84',
         'mint':'#7affd0','dark_scales':'#34343c','spike':'#a1a1ad','dim_mint':'#3b806c'}

NORMAL_BODY=[(10,5),(12,4),(21,4),(24,5),(25,6),(24,7),(22,8),(12,8),(10,7)]
CHARGE_BODY=[(9,6),(11,5),(22,5),(25,6),(25,8),(22,9),(11,9),(9,8)]
COILED_BODY=[(11,5),(13,3),(18,3),(21,5),(23,6),(23,8),(19,9),(12,8),(10,7)]
SLEEP_BODY=[(10,5),(12,4),(18,4),(22,5),(24,7),(23,9),(18,10),
            (11,10),(7,9),(6,7),(8,6)]
TAIL_STRAIGHT=[(0,8),(3,7),(6,7),(9,5),(12,4),(14,7),(11,8),(7,9),(3,9)]
TAIL_SWAY=[(0,6),(1,6),(2,7),(5,7),(9,5),(12,4),(14,7),
           (11,8),(7,9),(3,8),(1,7),(0,7)]
TAIL_CHARGE=[(0,8),(4,7),(7,7),(10,6),(12,6),(13,8),(10,9),(5,9),(1,9)]
TAIL_COIL=[(12,5),(10,4),(8,4),(6,5),(5,7),(6,9),(10,9),(12,8)]
TAIL_SLEEP=[(12,6),(9,5),(6,6),(5,8),(7,10),(20,10),(24,9),
            (24,8),(20,9),(11,9),(8,8),(9,7),(12,7)]

# Feet in these tables are the actual last opaque pixel row. Stance
# feet move backward locally; their forward return happens above row ten.
WALK_FEET=[
    {'near_hind':(15,10),'far_hind':(14,10),'near_fore':(24,9),'far_fore':(23,10)},
    {'near_hind':(13,10),'far_hind':(16,9),'near_fore':(26,10),'far_fore':(21,10)},
    {'near_hind':(11,10),'far_hind':(18,10),'near_fore':(24,10),'far_fore':(23,9)},
    {'near_hind':(13,9),'far_hind':(16,10),'near_fore':(22,10),'far_fore':(25,10)},
]
CHARGE_FEET=[
    {'near_hind':(15,10),'far_hind':(16,10),'near_fore':(24,9),'far_fore':(26,10)},
    {'near_hind':(12,10),'far_hind':(14,10),'near_fore':(27,10),'far_fore':(24,10)},
    {'near_hind':(13,9),'far_hind':(16,9),'near_fore':(24,10),'far_fore':(22,10)},
    {'near_hind':(16,10),'far_hind':(18,10),'near_fore':(22,10),'far_fore':(24,9)},
]


def pose_data(animation,phase):
    if animation not in ANIMATIONS or not isinstance(phase,int) or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown crawler pose: {animation!r}, {phase!r}')
    data={
        'body':NORMAL_BODY,'tail':TAIL_STRAIGHT,'tail_hole':None,
        'head':(23,4),'spikes':[(12,2,5),(15,1,4),(18,2,4),(21,2,5)],
        'spots':[(13,5),(17,6),(20,5)],
        'hips':{'near_hind':(13,6),'far_hind':(15,6),'near_fore':(23,6),'far_fore':(24,6)},
        'feet':{'near_hind':(12,10),'far_hind':(17,10),'near_fore':(24,10),'far_fore':(22,10)},
        'closed_eye':False,
    }
    if animation=='idle':
        data['tail']=TAIL_STRAIGHT if phase==0 else TAIL_SWAY
    elif animation=='walk':
        data['feet']=WALK_FEET[phase]
        data['tail']=TAIL_SWAY if phase in (1,2) else TAIL_STRAIGHT
    elif animation=='wind_up':
        data.update(body=COILED_BODY,tail=TAIL_COIL,
                    tail_hole=[(7,6),(8,5),(10,5),(9,6),(8,7),(7,7)],
                    head=(22,5),spikes=[(12,2,5),(15,0,3),(18,1,4),(21,3,6)],
                    spots=[(13,5),(16,4),(19,6)],
                    hips={'near_hind':(13,6),'far_hind':(15,6),'near_fore':(22,7),'far_fore':(23,7)},
                    feet={'near_hind':(13,10),'far_hind':(16,10),'near_fore':(23,10),'far_fore':(21,10)})
    elif animation=='charge':
        data.update(body=CHARGE_BODY,tail=TAIL_CHARGE,head=(23,5),
                    spikes=[(11,3,6),(15,2,5),(19,3,5),(22,3,6)],
                    spots=[(13,6),(17,6),(21,6)],
                    hips={'near_hind':(12,7),'far_hind':(15,7),'near_fore':(24,7),'far_fore':(24,7)},
                    feet=CHARGE_FEET[phase])
    elif animation=='recover':
        data.update(body=NORMAL_BODY,tail=TAIL_CHARGE,head=(22,3),
                    spikes=[(11,3,5),(14,2,4),(17,2,4),(20,3,5)],
                    spots=[(12,6),(16,5),(19,6)],
                    feet={'near_hind':(14,10),'far_hind':(17,10),'near_fore':(27,10),'far_fore':(24,10)})
    elif animation=='sleep':
        data.update(body=SLEEP_BODY,tail=TAIL_SLEEP,head=(21,6),
                    spikes=[(11,3,5),(14,2,4),(17,3,4),(20,4,6)],
                    spots=[(12,6),(16,6),(19,7)],feet={},hips={},closed_eye=True)
    return data


def raster_path(points):
    """One connected integer center line without disks or blur."""
    result=[]
    for p,q in zip(points,points[1:]):
        count=max(abs(q[0]-p[0]),abs(q[1]-p[1]),1)
        for step in range(count+1):
            current=(round(p[0]+(q[0]-p[0])*step/count),round(p[1]+(q[1]-p[1])*step/count))
            if result and current!=result[-1]:
                previous=result[-1]
                if previous[0]!=current[0] and previous[1]!=current[1]:
                    result.append((current[0],previous[1]))
            if not result or current!=result[-1]:result.append(current)
    return result


def _render_work(animation,phase):
    data=pose_data(animation,phase)
    size=(W+2*MARGIN,H+2*MARGIN)
    body=Image.new('L',size,0)
    d=ImageDraw.Draw(body)
    def pts(points): return [(x+MARGIN,y+MARGIN) for x,y in points]
    def polygon(points,color): d.polygon(pts(points),fill=SLOTS[color] if isinstance(color,str) else color)
    def pixel(x,y,color): d.point((x+MARGIN,y+MARGIN),fill=SLOTS[color])
    def safe_pixel(x,y,color):
        # A color detail can recolor an existing shape, never create a loose
        # tail highlight, spot or eye outside the authored silhouette.
        if body.getpixel((x+MARGIN,y+MARGIN)):
            pixel(x,y,color)

    polygon(data['tail'],'dark_scales')
    if data['tail_hole']: polygon(data['tail_hole'],0)
    # Tail color details are clipped to this pose's complete tail shape.
    tail_mask=body.copy()
    for x,y in raster_path([(3,8),(7,8),(11,6)]):
        if tail_mask.getpixel((x+MARGIN,y+MARGIN)):
            pixel(x,y,'scales')

    polygon(data['body'],'scales')
    # All four spikes are part of the back before the exterior outline pass.
    for x,tip,base in data['spikes']:
        polygon([(x-1,base),(x,tip),(x+1,base)],'scales')

    if animation=='wind_up':
        belly=[(12,7),(20,7),(23,7),(22,8),(18,8),(13,8)]
    elif animation=='charge':
        belly=[(11,8),(23,7),(25,8),(23,9),(12,9)]
    elif animation=='sleep':
        belly=[(10,8),(21,8),(23,9),(19,10),(11,10),(8,9)]
    else:
        belly=[(12,7),(23,6),(24,7),(22,8),(12,8)]
    # Color the belly only inside the existing animal, preserving its shape.
    shade=Image.new('L',size,0)
    ImageDraw.Draw(shade).polygon(pts(belly),fill=1)
    for y in range(size[1]):
        for x in range(size[0]):
            if shade.getpixel((x,y)) and body.getpixel((x,y)):
                body.putpixel((x,y),SLOTS['belly'])

    hx,hy=data['head']
    head=[(hx,hy),(hx+3,hy),(hx+5,hy+1),(hx+6,hy+2),
          (hx+6,hy+3),(hx+4,hy+4),(hx,hy+4),(hx-1,hy+2)]
    polygon(head,'scales')
    for x,y in [(hx+2,hy+3),(hx+3,hy+3),(hx+4,hy+3),(hx+5,hy+2)]:
        safe_pixel(x,y,'belly')
    # A shaded tail band around the sleeping body supplies the wrapping cue;
    # it is not an outlined separate ring cutting through the belly.
    if animation=='sleep':
        for x,y in raster_path([(7,7),(7,8),(10,9),(18,9),(22,8)]):
            safe_pixel(x,y,'dark_scales')

    source=body.copy()
    src,dst=source.load(),body.load()
    for y in range(1,size[1]-1):
        for x in range(1,size[0]-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']
    # Thin pale spike cores remain visible even at the exact native height.
    for x,tip,base in data['spikes']:
        for y in range(tip,base): safe_pixel(x,y,'spike')
    glow='dim_mint' if animation=='sleep' else 'mint'
    for x,y in data['spots']: safe_pixel(x,y,glow)
    if data['closed_eye']:
        for x in (hx+3,hx+4): safe_pixel(x,hy+1,glow)
    else:
        safe_pixel(hx+3,hy+1,glow)

    def leg_layer(key):
        near=key.startswith('near')
        hip=data['hips'][key]
        foot=data['feet'][key]
        hx0,hy0=hip
        fx,fy=foot
        if key.endswith('hind'):
            ex=hx0-1 if fx<=hx0+1 else hx0
        else:
            ex=hx0+1 if fx>=hx0 else hx0-1
        ey=8 if hy0<=7 else hy0+1
        center=raster_path([hip,(ex,ey),(fx,fy-1)])
        im=Image.new('L',size,0)
        out=ImageDraw.Draw(im)
        if near:
            for x,y in center:out.point((x-1+MARGIN,y+MARGIN),fill=SLOTS['outline'])
        for x,y in center:out.point((x+MARGIN,y+MARGIN),fill=SLOTS['scales' if near else 'dark_scales'])
        # A colored ankle and two-pixel paw keep a rear foot from reducing
        # to a solitary black dot when its upper leg is behind the belly.
        out.point((fx+MARGIN,fy-1+MARGIN),fill=SLOTS['scales'])
        out.point((fx+MARGIN,fy+MARGIN),fill=SLOTS['scales'])
        out.point((fx+1+MARGIN,fy+MARGIN),fill=SLOTS['belly' if near else 'dark_scales'])
        return im

    mask=lambda im:im.point(lambda v:255 if v else 0)
    combined=Image.new('L',size,0)
    for key in ('far_hind','far_fore'):
        if key in data['feet']:
            layer=leg_layer(key);combined.paste(layer,(0,0),mask(layer))
    combined.paste(body,(0,0),mask(body))
    # Reveal only each far ankle/paw below the torso. The upper far limbs
    # remain behind the body, while their terminal shape stays readable.
    for key in ('far_hind','far_fore'):
        if key not in data['feet']:continue
        fx,fy=data['feet'][key]
        # A lifted far paw fully covered by the torso stays occluded.
        # Only restore a terminal cluster that protrudes beyond the body.
        if all(body.getpixel((x+MARGIN,fy+MARGIN)) for x in (fx,fx+1)):
            continue
        for x,y,color in ((fx,fy-1,'scales'),(fx,fy,'scales'),(fx+1,fy,'dark_scales')):
            combined.putpixel((x+MARGIN,y+MARGIN),SLOTS[color])
    for key in ('near_hind','near_fore'):
        if key not in data['feet']:continue
        layer=leg_layer(key)
        lp,bp=layer.load(),body.load()
        foot_y=data['feet'][key][1]+MARGIN
        for y in range(size[1]):
            for x in range(size[0]):
                if lp[x,y]==SLOTS['outline'] and bp[x,y] and y<foot_y:
                    lp[x,y]=SLOTS['dark_scales']
        combined.paste(layer,(0,0),mask(layer))
    return combined


def render_indexed(animation,phase=0,padding=0):
    if not isinstance(padding,int) or not 0<=padding<=MARGIN:
        raise ValueError(f'padding must be an integer between0 and{MARGIN}')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))


def render(animation,phase=0,padding=0):
    ids=render_indexed(animation,phase,padding)
    colors=[(0,0,0,0)]+[(*ImageColor.getrgb(PALETTE[name]),255) for name in SLOTS]
    values=ids.get_flattened_data() if hasattr(ids,'get_flattened_data') else ids.getdata()
    im=Image.new('RGBA',ids.size)
    im.putdata([colors[i] for i in values])
    return im


def make_review(path):
    scale=8
    cw,ch=260,144
    im=Image.new('RGB',(4*cw+20,6*ch+86),'#25282d')
    d=ImageDraw.Draw(im)
    try:
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
        title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',23)
    except OSError:
        font=ImageFont.load_default();title=font
    d.text((14,12),'CAVE CRAWLER / NATIVE 30 x 11',font=title,fill='#dce7e5')
    d.text((14,43),'13 poses · four back spikes · ground at row 10',font=font,fill='#a6bdb9')
    for row,(a,count) in enumerate(ANIMATIONS.items()):
        for phase in range(count):
            x,y=10+phase*cw,82+row*ch
            d.rectangle((x,y,x+W*scale-1,y+H*scale-1),fill='#555964')
            sprite=render(a,phase).resize((W*scale,H*scale),Image.Resampling.NEAREST)
            im.paste(sprite,(x,y),sprite)
            d.line((x,y+H*scale,x+W*scale-1,y+H*scale),fill='#81938a')
            d.text((x,y+H*scale+10),f'{a} {phase+1}',font=font,fill='#dce7e5')
    im.save(path)


if __name__=='__main__':
    make_review(Path(__file__).parent/'crawler_draft_review.png')
