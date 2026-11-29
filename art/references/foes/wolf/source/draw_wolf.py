"""Frost Wolf — thirteen native 29x16 right-facing poses.

Four articulated legs keep their own roots. Diagonal pairs share a trot phase;
the gallop has separate gathered, push-off, suspended and landing poses. Far
legs are shaded behind the body, with the light near pair in front. Tail
geometry and shading are authored together for every pose.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W,H=29,16
MARGIN=18
ANIMATIONS={'idle':2,'walk':4,'wind_up':1,'charge':4,'recover':1,'sleep':1}
SLOTS={'outline':1,'fur':2,'belly':3,'ice':4,'eye':5,'shadow':6,'deep':7,'mid':8}
PALETTE={'outline':'#4a5a6a','fur':'#c8d4de','belly':'#eef4f8','ice':'#8fe8ff',
         'eye':'#5cf0ff','shadow':'#8b9eaf','deep':'#2d4354','mid':'#adbcc9'}
BODY_REFERENCE_ANCHOR=(15,8)

BODY=[(8,6),(11,5),(17,5),(19,4),(20,5),(21,5),(22,7),(22,9),
      (20,11),(17,11),(14,10),(10,11),(8,10),(7,8)]
TAIL=[(9,6),(6,6),(4,8),(2,10),(0,12),(1,14),(3,13),(6,11),(9,9)]
TAIL_SWAY=[(9,6),(6,6),(4,7),(2,8),(0,9),(0,10),(2,12),(5,11),(7,10),(9,9)]
STAND_LEGS={
    'far_hind':[(12,9),(14,11),(13,13),(14,15)],
    'far_fore':[(22,8),(23,11),(23,13),(24,15)],
    'near_hind':[(10,9),(12,11),(10,13),(10,15)],
    'near_fore':[(20,8),(19,11),(20,13),(20,15)],
}

def shift(points,dx=0,dy=0):return [(x+dx,y+dy) for x,y in points]
def patch(points,color):return {'points':points,'color':color}

def head_data(kind='stand',dx=0,dy=0):
    if kind=='low':
        data={
          'head':[(19,8),(20,6),(22,5),(24,6),(25,8),(28,8),(28,10),(26,11),(23,11),(22,12),(20,11)],
          'ears':[[(20,7),(19,4),(22,6)],[(23,7),(23,4),(25,7)]],
          'head_patches':[patch([(23,9),(27,9),(27,10),(24,10),(22,11),(21,9)],'belly'),
                          patch([(20,7),(22,6),(23,7),(21,8)],'ice')],
          'ear_shadows':[(20,6),(23,6)],'eye_pixels':[(24,8)],'closed_eye_pixels':[],
          'socket_pixels':[(23,8),(24,9)],'nose_pixels':[(28,8),(28,9)],
          'mouth':[(25,10),(27,10)],
        }
    elif kind=='sleep':
        data={
          'head':[(18,11),(19,10),(22,10),(23,11),(26,11),(26,13),(23,14),(20,14),(18,13)],
          'ears':[[(19,11),(19,8),(21,10)],[(22,11),(22,9),(24,11)]],
          'head_patches':[patch([(21,12),(25,12),(24,13),(21,13)],'belly')],
          'ear_shadows':[(19,10),(22,10)],'eye_pixels':[],'closed_eye_pixels':[(22,11),(23,11)],
          'socket_pixels':[],'nose_pixels':[(26,12)],'mouth':[(24,13),(25,13)],
        }
    else:
        data={
          'head':[(19,6),(20,4),(21,3),(24,3),(25,5),(28,5),(28,7),(26,8),(23,8),(21,10),(19,9)],
          'ears':[[(20,4),(20,1),(22,3)],[(23,4),(24,1),(25,4)]],
          'head_patches':[patch([(23,6),(27,6),(27,7),(24,7),(21,9),(20,8)],'belly'),
                          patch([(20,5),(21,4),(22,4),(21,6)],'ice')],
          'ear_shadows':[(20,3),(24,3)],'eye_pixels':[(24,4)],'closed_eye_pixels':[],
          'socket_pixels':[(23,4),(24,5)],'nose_pixels':[(28,5),(28,6)],'mouth':[(25,7),(27,7)],
        }
    for key in ('head','ear_shadows','eye_pixels','closed_eye_pixels','socket_pixels','nose_pixels','mouth'):
        data[key]=shift(data[key],dx,dy)
    data['ears']=[shift(p,dx,dy) for p in data['ears']]
    data['head_patches']=[patch(shift(p['points'],dx,dy),p['color']) for p in data['head_patches']]
    return data

def trot_leg(key,phase,rise):
    base=STAND_LEGS[key];hx,hy=base[0];stage=phase if key in ('near_fore','far_hind') else (phase+2)%4
    dx,fy=[(2,15),(0,15),(-2,15),(1,12)][stage]
    fx=hx+dx
    if key.endswith('hind'):
        if stage==3:return [(hx,hy+rise),(hx+2,11+rise),(hx,12+rise),(fx,fy)]
        return [(hx,hy+rise),(hx+2,11+rise),(fx if dx<0 else fx-1,13),(fx,fy)]
    if stage==3:return [(hx,hy+rise),(hx-1,10+rise),(hx,11),(fx,fy)]
    return [(hx,hy+rise),(hx-1,11+rise),(fx,13),(fx,fy)]

def pose_data(animation,phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown wolf pose {animation!r}/{phase!r}')
    data={
      'body':BODY,'tail':TAIL,'tail_highlight':[(2,11),(4,10),(7,8)],'tail_front':False,
      'body_patches':[patch([(9,7),(11,6),(16,6),(18,7),(16,8),(11,8)],'mid'),
                      patch([(10,6),(13,6),(16,6),(15,7),(12,7)],'ice'),
                      patch([(10,9),(15,9),(18,8),(21,8),(21,10),(18,10),(15,10),(11,10)],'belly')],
      'legs':{k:list(v) for k,v in STAND_LEGS.items()},'airborne':False,'grounded':True,
    }
    data.update(head_data())
    if animation=='idle' and phase==1:
        data['tail']=TAIL_SWAY;data['tail_highlight']=[(1,10),(4,10),(7,8)]
        data['ears'][1]=[(23,4),(23,0),(25,4)]
    elif animation=='walk':
        rise=-1 if phase in (1,3) else 0
        data['body']=shift(BODY,dy=rise)
        data['body_patches']=[patch(shift(p['points'],dy=rise),p['color']) for p in data['body_patches']]
        data['tail']=shift(TAIL_SWAY if phase in (1,2) else TAIL,dy=rise)
        data['tail_highlight']=shift([(2,10),(4,10),(7,8)] if phase in (1,2) else [(2,11),(4,10),(7,8)],dy=rise)
        data['legs']={k:trot_leg(k,phase,rise) for k in STAND_LEGS}
        data.update(head_data(dy=rise))
    elif animation=='wind_up':
        data.update(
          body=[(8,8),(11,7),(17,7),(20,8),(22,10),(21,12),(18,12),(15,11),(10,12),(8,11),(7,9)],
          tail=[(9,8),(6,8),(3,7),(0,7),(1,10),(4,11),(8,11),(10,10)],
          tail_highlight=[(2,8),(5,9),(7,9)],
          body_patches=[patch([(9,8),(14,8),(17,8),(17,9),(12,9)],'ice'),
                        patch([(11,10),(17,10),(20,10),(20,11),(16,11),(12,11)],'belly')],
          legs={
            'far_hind':[(12,11),(14,12),(12,14),(12,15)],
            'far_fore':[(21,10),(23,12),(24,14),(25,15)],
            'near_hind':[(10,11),(12,12),(9,14),(8,15)],
            'near_fore':[(19,10),(20,12),(21,14),(21,15)],
          },
        );data.update(head_data('low'))
    elif animation=='charge':
        if phase==0:
            data.update(
              body=[(8,8),(10,7),(16,6),(19,7),(21,9),(21,11),(18,12),(15,11),(11,12),(8,11),(7,9)],
              tail=[(9,8),(6,8),(3,9),(1,10),(0,12),(2,13),(5,12),(8,11),(10,10)],
              tail_highlight=[(2,11),(5,10),(7,9)],
              body_patches=[patch([(9,8),(12,7),(16,7),(17,8),(12,9)],'ice'),
                            patch([(11,10),(17,9),(20,9),(20,10),(17,11),(12,11)],'belly')],
              legs={
                'far_hind':[(12,10),(14,11),(12,13),(14,15)],
                'far_fore':[(21,10),(20,12),(19,13),(19,14)],
                'near_hind':[(10,10),(12,11),(10,13),(12,15)],
                'near_fore':[(19,10),(18,12),(17,13),(17,14)],
              },
            );data.update(head_data('low',dy=-1))
        elif phase==1:
            data['body']=shift(BODY,dy=-1)
            data['body_patches']=[patch(shift(p['points'],dy=-1),p['color']) for p in data['body_patches']]
            data.update(
              tail=[(9,5),(6,4),(2,4),(0,6),(2,9),(6,9),(9,8)],
              tail_highlight=[(2,6),(5,6),(7,6)],
              legs={
                'far_hind':[(12,8),(12,10),(9,12),(8,14)],
                'far_fore':[(22,7),(23,9),(25,10),(26,11)],
                'near_hind':[(10,8),(10,10),(7,12),(5,15)],
                'near_fore':[(20,7),(21,10),(23,11),(24,12)],
              },
            );data.update(head_data('low',dy=-3))
        elif phase==2:
            data['body']=shift(BODY,dy=-2)
            data['body_patches']=[patch(shift(p['points'],dy=-2),p['color']) for p in data['body_patches']]
            data.update(
              tail=[(9,4),(6,3),(3,2),(0,3),(1,6),(5,8),(9,7)],
              tail_highlight=[(2,4),(4,5),(7,5)],airborne=True,grounded=False,
              legs={
                'far_hind':[(12,7),(10,8),(7,10),(6,11)],
                'far_fore':[(22,7),(23,8),(25,9),(26,10)],
                'near_hind':[(10,7),(8,9),(5,10),(3,12)],
                'near_fore':[(20,7),(22,9),(25,10),(27,12)],
              },
            );data.update(head_data('low',dy=-3))
        else:
            data['body']=shift(BODY,dy=-1)
            data['body_patches']=[patch(shift(p['points'],dy=-1),p['color']) for p in data['body_patches']]
            data.update(
              tail=[(9,5),(7,6),(4,7),(1,8),(0,9),(2,12),(5,11),(9,8)],
              tail_highlight=[(2,9),(5,8),(7,7)],
              legs={
                'far_hind':[(12,8),(15,10),(14,12),(16,13)],
                'far_fore':[(22,7),(24,10),(25,12),(25,15)],
                'near_hind':[(10,8),(13,10),(12,12),(14,13)],
                'near_fore':[(20,7),(22,10),(23,12),(23,15)],
              },
            );data.update(head_data('low',dy=-2))
    elif animation=='recover':
        data.update(
          body=[(8,7),(11,5),(16,5),(19,6),(21,8),(20,11),(16,11),(12,10),(9,11),(7,9)],
          tail=[(9,7),(6,6),(4,4),(1,4),(0,5),(2,8),(5,10),(9,10)],
          tail_highlight=[(2,5),(4,6),(7,8)],
          legs={
            'far_hind':[(12,9),(14,11),(13,13),(14,15)],
            'far_fore':[(21,8),(22,11),(26,13),(27,15)],
            'near_hind':[(10,9),(12,11),(10,13),(10,15)],
            'near_fore':[(19,9),(21,11),(24,13),(25,15)],
          },
        );data.update(head_data(dx=-1))
    elif animation=='sleep':
        data.update(
          body=[(6,11),(8,9),(11,7),(15,7),(18,8),(20,10),(21,13),(18,15),(9,15),(6,13)],
          tail=[(8,9),(5,9),(3,11),(3,13),(5,15),(18,15),(22,14),(25,12),(26,11),(24,11),
                (22,13),(19,13),(9,13),(7,12),(7,11)],
          tail_highlight=[(5,11),(4,12),(6,14),(8,14)],tail_extra=[(24,12),(25,12)],tail_front=True,
          body_patches=[patch([(9,9),(12,8),(15,8),(17,9),(14,10)],'ice'),
                        patch([(8,12),(13,11),(19,12),(19,14),(10,14)],'belly')],
          legs={
            'far_hind':[(10,12),(11,13),(13,14)],
            'far_fore':[(19,12),(20,13),(21,14)],
            'near_hind':[(9,12),(10,13),(12,14)],
            'near_fore':[(18,12),(18,13),(20,14)],
          },
        );data.update(head_data('sleep'))
    return data

def line_points(points):
    result=[]
    for a,b in zip(points,points[1:]):
        count=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1)
        for step in range(count+1):
            p=(round(a[0]+(b[0]-a[0])*step/count),round(a[1]+(b[1]-a[1])*step/count))
            if result and p!=result[-1] and p[0]!=result[-1][0] and p[1]!=result[-1][1]:
                result.append((p[0],result[-1][1]))
            if not result or p!=result[-1]:result.append(p)
    return result

def _outline(image):
    source=image.copy();src,dst=source.load(),image.load()
    for y in range(1,image.height-1):
        for x in range(1,image.width-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']

def _render_work(animation,phase):
    data=pose_data(animation,phase);size=(W+2*MARGIN,H+2*MARGIN)
    pts=lambda p:[(x+MARGIN,y+MARGIN) for x,y in p]
    mask=lambda im:im.point(lambda v:255 if v else 0)
    def clipped_patch(image,points,color):
        paint=Image.new('L',size,0);ImageDraw.Draw(paint).polygon(pts(points),fill=1)
        for y in range(size[1]):
            for x in range(size[0]):
                if paint.getpixel((x,y)) and image.getpixel((x,y)):
                    image.putpixel((x,y),SLOTS[color])
    def pixel_on(image,x,y,color):
        if image.getpixel((x+MARGIN,y+MARGIN)):
            image.putpixel((x+MARGIN,y+MARGIN),SLOTS[color])

    tail=Image.new('L',size,0);ImageDraw.Draw(tail).polygon(pts(data['tail']),fill=SLOTS['fur'])
    for x,y in line_points(data['tail_highlight']):pixel_on(tail,x,y,'ice')
    for x,y in data.get('tail_extra',[]):pixel_on(tail,x,y,'ice')
    _outline(tail)
    body=Image.new('L',size,0);bd=ImageDraw.Draw(body)
    for shape in [data['body'],data['head'],*data['ears']]:bd.polygon(pts(shape),fill=SLOTS['fur'])
    for spec in data['body_patches']+data['head_patches']:clipped_patch(body,spec['points'],spec['color'])
    _outline(body)
    for x,y in data['ear_shadows']:pixel_on(body,x,y,'shadow')
    for x,y in data['socket_pixels']+data['nose_pixels']+line_points(data['mouth']):pixel_on(body,x,y,'deep')
    for x,y in data['eye_pixels']:pixel_on(body,x,y,'eye')
    for x,y in data['closed_eye_pixels']:pixel_on(body,x,y,'outline')

    def leg_layer(key):
        near=key.startswith('near');path=data['legs'][key];layer=Image.new('L',size,0)
        centers=line_points(path);draw=ImageDraw.Draw(layer)
        if near:
            for x,y in centers:layer.putpixel((x-1+MARGIN,y+MARGIN),SLOTS['outline'])
        for x,y in centers:layer.putpixel((x+MARGIN,y+MARGIN),SLOTS['fur' if near else 'shadow'])
        # A wolf paw has two colored pixels and a continuous colored ankle.
        x,y=path[-1]
        layer.putpixel((x+MARGIN,y+MARGIN),SLOTS['fur' if near else 'shadow'])
        layer.putpixel((x+1+MARGIN,y+MARGIN),SLOTS['belly' if near else 'mid'])
        if near:
            lp,bp=layer.load(),body.load()
            for yy in range(size[1]):
                for xx in range(size[0]):
                    if lp[xx,yy]==SLOTS['outline'] and bp[xx,yy] and yy<y+MARGIN:
                        lp[xx,yy]=SLOTS['shadow']
            if animation=='walk':
                # Keep a far paw's colored toe when only a near-leg outline
                # brushes it; actual foreground fur still occludes naturally.
                for far_key in ('far_hind','far_fore'):
                    fx,fy=data['legs'][far_key][-1]
                    for px in (fx,fx+1):
                        if lp[px+MARGIN,fy+MARGIN]==SLOTS['outline']:
                            lp[px+MARGIN,fy+MARGIN]=0
        return layer
    combined=Image.new('L',size,0)
    for key in ('far_hind','far_fore'):
        leg=leg_layer(key);combined.paste(leg,(0,0),mask(leg))
    if not data['tail_front']:combined.paste(tail,(0,0),mask(tail))
    combined.paste(body,(0,0),mask(body))
    for key in ('near_hind','near_fore'):
        leg=leg_layer(key);combined.paste(leg,(0,0),mask(leg))
    if data['tail_front']:
        # A soft fur edge separates the curled tail from the body underneath.
        # The outer silhouette retains its slate outline.
        tp,bp=tail.load(),body.load()
        for y in range(size[1]):
            for x in range(size[0]):
                if tp[x,y]==SLOTS['outline'] and bp[x,y]:tp[x,y]=SLOTS['shadow']
        combined.paste(tail,(0,0),mask(tail))
    return combined

def render_indexed(animation,phase=0,padding=0):
    if type(padding) is not int or not 0<=padding<=MARGIN:raise ValueError('Invalid padding')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))

def render(animation,phase=0,padding=0):
    ids=render_indexed(animation,phase,padding)
    table=[(0,0,0,0)]+[(*ImageColor.getrgb(PALETTE[key]),255) for key in SLOTS]
    values=ids.get_flattened_data() if hasattr(ids,'get_flattened_data') else ids.getdata()
    image=Image.new('RGBA',ids.size);image.putdata([table[i] for i in values]);return image

def make_review(path):
    scale,cw,ch=12,374,240
    image=Image.new('RGB',(cw*4+20,ch*4+80),'#202931');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25)
    draw.text((16,15),'FROST WOLF / 29 x 16 NATIVE',font=title,fill='#eef4f8')
    draw.text((16,48),'13 poses / diagonal trot / full gallop / curled sleep',font=font,fill='#a9c4d5')
    order=[('idle',0),('idle',1),('wind_up',0),('recover',0),
           *[('walk',i) for i in range(4)],*[('charge',i) for i in range(4)],('sleep',0)]
    for index,(state,phase) in enumerate(order):
        x=10+index%4*cw;y=80+index//4*ch
        draw.rectangle((x,y,x+W*scale-1,y+H*scale-1),fill='#40515e')
        sprite=render(state,phase).resize((W*scale,H*scale),Image.Resampling.NEAREST)
        image.paste(sprite,(x,y),sprite)
        draw.text((x,y+H*scale+10),f'{state} {phase+1}',font=font,fill='#eef4f8')
    image.save(path)

if __name__=='__main__':make_review(Path(__file__).with_name('wolf_draft_review.png'))
