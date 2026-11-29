"""Crag Hawk: 12 native 20x15 poses, authored on the game pixel grid.

The brown hawk has a narrow brow, hooked gold beak and barred tail. Its
first flight frame is a broad glide; the attack folds into a compact stoop.
The near wing overlaps the flank. No resampled concept pixels are used.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W,H=20,15
MARGIN=18
ANIMATIONS={'fly':4,'wind_up':2,'dive':2,'perched':2,'sleep':2}
SLOTS={'outline':1,'plumage':2,'belly':3,'gold':4,'eye':5,'shadow':6,'deep':7,'light':8}
PALETTE={'outline':'#2e2018','plumage':'#7a5a3a','belly':'#c8a878','gold':'#e8c040',
         'eye':'#ffea3a','shadow':'#503a29','deep':'#1b1714','light':'#a78354'}
BODY_REFERENCE_ANCHOR=(12,8)

def shifted(points,dx=0,dy=0):return [(x+dx,y+dy) for x,y in points]
def wing(points,markings=(),shade=(),fill='plumage',highlight=()):
    return {'points':points,'markings':list(markings),'shade':list(shade),
            'fill':fill,'highlight':list(highlight)}

def profile_head(dy=0):
    return {
        'head':shifted([(14,3),(17,3),(18,4),(18,7),(16,8),(13,8),(12,6),(13,4)],dy=dy),
        'face':shifted([(14,5),(16,6),(17,6),(16,7),(14,7),(13,6)],dy=dy),
        'beak':shifted([(18,5),(19,6),(19,7),(18,6)],dy=dy),
        'beak_tip':shifted([(19,7)],dy=dy),
        'socket':shifted([(15,5),(16,4),(17,5),(16,6)],dy=dy),
        'eyes':shifted([(16,5)],dy=dy),'closed_eyes':[],
        'crown':shifted([(14,4),(15,4)],dy=dy),
    }

FLY_WINGS=[
    [wing([(12,7),(10,4),(6,2),(3,2),(2,3),(5,5),(9,7)],fill='shadow'),
     wing([(12,7),(9,4),(5,3),(2,3),(0,4),(0,6),(2,7),(3,8),(5,9),(7,10),(10,10),(12,9)],
          [[(3,5),(4,5)],[(6,6),(7,6)],[(9,7),(10,7)]],
          [[(2,6),(3,7)],[(4,7),(5,8)],[(7,8),(9,9)]],highlight=[[(5,4),(7,5),(9,5)]])],
    [wing([(12,7),(11,4),(11,1),(13,0),(14,1),(14,4),(13,7)],fill='shadow'),
     wing([(12,8),(10,4),(8,1),(6,0),(3,0),(2,1),(1,2),(2,4),(4,6),(6,7),(9,9),(12,9)],
          [[(3,2),(4,2)],[(5,3),(6,4)],[(8,5),(8,6)]],
          [[(2,3),(3,4)],[(4,4),(5,5)],[(6,6),(8,7)]],highlight=[[(6,1),(8,3),(9,4)]])],
    [wing([(12,8),(14,9),(15,12),(14,13),(12,11)],fill='shadow'),
     wing([(12,7),(10,7),(8,9),(6,11),(5,13),(6,14),(8,14),(9,13),(10,14),(12,12),(13,9)],
          [[(9,9),(10,9)],[(8,11),(9,11)]],
          [[(6,12),(7,13)],[(9,12),(10,12)]],highlight=[[(11,8),(11,10),(10,11)]])],
    [wing([(12,7),(10,5),(8,4),(7,5),(8,7),(11,8)],fill='shadow'),
     wing([(12,8),(10,6),(7,5),(4,5),(3,6),(3,8),(5,9),(6,11),(8,12),(11,10),(12,9)],
          [[(5,7),(6,7)],[(8,8),(9,8)]],
          [[(5,9),(6,9)],[(8,10),(9,10)]],highlight=[[(8,6),(10,7)]])],
]

def flight_body():
    data={
        'body':[(8,6),(11,5),(14,6),(16,8),(15,10),(13,11),(9,11),(7,9),(7,7)],
        'belly':[(12,7),(14,7),(15,8),(14,10),(11,10),(10,9)],
        'tail':[(8,8),(5,8),(3,9),(2,10),(4,12),(7,11),(9,10)],
        'tail_shade':[(3,10),(5,11)],'tail_bar':[(4,9),(6,10)],
        'legs':[[(12,10),(13,11),(15,11)],[(14,9),(15,10),(17,10)]],
        'leg_tips':[[(15,11),(15,12)],[(17,10),(17,11)]],
        'sleeping':False,
    }
    data.update(profile_head())
    return data

def stoop_head():
    return {
        'head':[(13,6),(16,6),(17,7),(18,9),(17,11),(15,11),(13,9),(12,7)],
        'face':[(14,8),(16,8),(17,9),(16,10),(14,9)],
        'beak':[(17,9),(18,9),(18,10)],'beak_tip':[(18,10)],
        'socket':[(15,7),(16,7),(15,8),(16,9)],'eyes':[(16,8)],
        'closed_eyes':[],'crown':[(13,7),(14,7)],
    }

def pose_data(animation,phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown hawk pose {animation!r}/{phase!r}')
    data=flight_body();data['wings']=FLY_WINGS[phase] if animation=='fly' else []
    if animation=='wind_up' and phase==0:
        data.update(
            body=[(7,5),(10,4),(13,5),(15,7),(15,10),(13,11),(10,9),(8,8)],
            belly=[(11,6),(13,6),(14,8),(14,10),(12,9),(10,7)],
            tail=[(8,6),(5,5),(3,6),(4,8),(7,9),(9,8)],
            tail_shade=[(4,7),(6,8)],tail_bar=[(5,6),(7,7)],
            legs=[[(12,9),(12,11),(14,12),(15,12)],[(14,9),(15,10),(17,11),(18,11)]],
            leg_tips=[[(15,12),(15,13)],[(18,11),(18,12)]],
            wings=[
                wing([(11,7),(9,3),(6,1),(4,1),(5,3),(8,6)],fill='shadow'),
                wing([(12,8),(10,5),(8,3),(5,2),(3,2),(2,3),(3,5),(5,7),(8,9),(11,10)],
                     [[(4,4),(5,4)],[(7,6),(8,6)],[(9,8),(10,8)]],
                     [[(4,6),(5,6)],[(7,7),(8,8)]],highlight=[[(7,4),(9,5)]])],
        )
        data.update(profile_head(dy=1))
    elif animation=='wind_up':
        data.update(stoop_head())
        data.update(
            body=[(8,3),(10,3),(12,5),(14,7),(15,10),(13,11),(10,8),(8,6)],
            belly=[(10,4),(12,6),(13,8),(14,10),(12,9),(10,6)],
            tail=[(8,5),(6,2),(4,2),(4,4),(6,6),(8,7)],
            tail_shade=[(5,3),(7,5)],tail_bar=[(5,4),(6,4)],
            legs=[[(12,10),(13,12),(15,13)],[(14,10),(15,11),(17,12),(18,12)]],
            leg_tips=[[(15,13),(15,14)],[(18,12),(18,13)]],
            wings=[
                wing([(11,6),(9,2),(7,1),(6,2),(8,5)],fill='shadow'),
                wing([(12,8),(11,5),(8,2),(6,1),(5,2),(6,5),(8,8),(11,10)],
                     [[(7,4),(8,5)],[(9,7),(10,7)]],
                     [[(7,6),(8,7)]],highlight=[[(9,4),(10,5)]])],
        )
    elif animation=='dive':
        data.update(stoop_head())
        data.update(
            body=[(8,3),(10,2),(12,4),(14,7),(15,10),(13,11),(10,8),(8,5)],
            belly=[(10,4),(11,5),(13,8),(14,10),(12,9),(10,6)],
            tail=[(8,4),(6,1),(4,0),(4,2),(5,4),(7,5)],
            tail_shade=[(5,2),(6,3)],tail_bar=[(6,2),(7,3)],
            legs=[[(12,10),(12,12),(14,13),(16,13)],[(14,10),(15,11),(17,12),(19,12)]],
            leg_tips=[[(16,13),(16,14)],[(19,12),(19,13)]],
        )
        if phase==0:
            data['wings']=[
                wing([(11,6),(9,2),(7,1),(7,3),(9,6)],fill='shadow'),
                wing([(12,8),(11,5),(8,2),(6,2),(6,4),(8,7),(10,9),(12,9)],
                     [[(8,4),(9,5)],[(10,7),(11,7)]],
                     [[(7,5),(8,6)]],highlight=[[(9,4),(10,5)]])]
        else:
            data['wings']=[
                wing([(11,6),(9,3),(7,2),(7,4),(9,7)],fill='shadow'),
                wing([(12,8),(11,6),(9,4),(7,3),(6,3),(7,5),(8,8),(11,10),(12,9)],
                     [[(8,5),(9,6)],[(10,8),(11,8)]],
                     [[(8,7),(9,8)]],highlight=[[(10,5),(11,6)]])]
    elif animation=='perched':
        data.update(profile_head(dy=-1))
        data.update(
            body=[(9,5),(12,4),(14,5),(16,7),(15,11),(13,13),(9,12),(7,10),(7,7)],
            belly=[(12,6),(14,6),(15,8),(14,11),(12,12),(11,10)],
            tail=[(8,9),(6,10),(4,12),(5,14),(7,14),(9,12),(10,10)],
            tail_shade=[(5,13),(7,13)],tail_bar=[(6,12),(7,12)],
            legs=[[(10,11),(10,14),(12,14)],[(14,10),(14,14),(16,14)]],
            leg_tips=[[(11,14),(12,14)],[(15,14),(16,14)]],
            wings=[
                wing([(9,6),(7,7),(6,10),(7,12),(9,13),(10,8)],fill='shadow'),
                wing([(10,5),(12,6),(13,8),(12,11),(10,13),(8,12),(7,10),(7,7),(8,6)],
                     [[(9,8),(10,8)],[(10,10),(11,10)]],
                     [[(8,10),(9,11)],[(10,12),(11,11)]],highlight=[[(10,6),(11,7)]])],
        )
        if phase==1:
            data.update(
                head=[(12,2),(15,2),(17,3),(17,6),(15,8),(12,7),(11,5),(11,3)],
                face=[(12,4),(15,4),(16,5),(15,7),(13,6),(12,5)],
                beak=[(14,5),(14,7)],beak_tip=[(14,7)],
                socket=[(12,3),(13,3),(15,3),(16,3),(12,5),(16,5)],
                eyes=[(12,4),(16,4)],closed_eyes=[],crown=[(13,3),(14,3)],
            )
    elif animation=='sleep':
        top=6-phase
        data.update(
            body=[(8,top),(11,top),(14,7),(15,9),(14,12),(12,13),(8,13),(6,11),(6,8)],
            belly=[(12,8),(14,9),(13,12),(11,12),(10,10)],
            tail=[(7,10),(5,11),(4,13),(6,14),(8,13),(9,11)],
            tail_shade=[(5,13),(7,13)],tail_bar=[(6,12),(7,12)],
            head=[(12,5),(14,5),(15,6),(15,8),(13,10),(11,9),(10,7)],
            face=[(12,6),(14,6),(14,8),(12,9),(11,8)],
            beak=[(11,8),(10,9),(11,9)],beak_tip=[(10,9)],
            socket=[],eyes=[],closed_eyes=[(12,7),(13,7)],crown=[(12,6),(13,6)],
            legs=[[(9,12),(9,14),(10,14)],[(12,12),(12,14),(14,14)]],
            leg_tips=[[(9,14),(10,14)],[(13,14),(14,14)]],sleeping=True,
            wings=[
                wing([(8,7),(6,8),(5,11),(7,13),(9,12)],fill='shadow'),
                wing([(8,6-phase),(10,6-phase),(12,8),(12,10),(10,13),(8,12),(6,11),(6,8)],
                     [[(7,8-phase),(8,8-phase)],[(9,10),(10,10)]],
                     [[(7,10),(8,11)],[(9,12),(10,11)]],highlight=[[(9,7),(10,8)]])],
        )
    data['eye_pixels']=data['eyes'];data['closed_eye_pixels']=data['closed_eyes']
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
    return result if len(points)>1 else list(points)

def _outline(im):
    source=im.copy();src,dst=source.load(),im.load()
    for y in range(1,im.height-1):
        for x in range(1,im.width-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']

def _render_work(animation,phase):
    data=pose_data(animation,phase);size=(W+2*MARGIN,H+2*MARGIN)
    pts=lambda p:shifted(p,dx=MARGIN,dy=MARGIN)
    def shape(points,fill='plumage',outline=True):
        layer=Image.new('L',size,0);ImageDraw.Draw(layer).polygon(pts(points),fill=SLOTS[fill])
        if outline:_outline(layer)
        return layer
    def line(layer,path,color,clip=False):
        for x,y in raster_path(path):
            p=(x+MARGIN,y+MARGIN)
            if not clip or layer.getpixel(p) not in (0,SLOTS['outline']):layer.putpixel(p,SLOTS[color])
    def patch(layer,points,color):
        painted=shape(points,color,outline=False)
        for y in range(size[1]):
            for x in range(size[0]):
                if painted.getpixel((x,y)) and layer.getpixel((x,y)) not in (0,SLOTS['outline']):
                    layer.putpixel((x,y),SLOTS[color])
    wings=[]
    for spec in data['wings']:
        layer=shape(spec['points'],spec['fill'])
        for path in spec['shade']:line(layer,path,'shadow',clip=True)
        for path in spec['highlight']:line(layer,path,'light',clip=True)
        for path in spec['markings']:line(layer,path,'gold',clip=True)
        wings.append(layer)
    body=shape(data['body']);patch(body,data['belly'],'belly')
    tail=shape(data['tail']);line(tail,data['tail_shade'],'shadow',clip=True)
    line(tail,data['tail_bar'],'gold',clip=True)
    feet=[]
    for index,path in enumerate(data['legs']):
        layer=Image.new('L',size,0);line(layer,path,'light' if index==0 else 'gold')
        line(layer,data['leg_tips'][index],'gold' if index==0 else 'light');feet.append(layer)
    head=shape(data['head']);patch(head,data['face'],'belly');line(head,data['crown'],'light',clip=True)
    for p in pts(data['socket']):head.putpixel(p,SLOTS['deep'])
    for p in pts(data['eyes']):head.putpixel(p,SLOTS['eye'])
    for p in pts(data['closed_eyes']):head.putpixel(p,SLOTS['deep'])
    ImageDraw.Draw(head).polygon(pts(data['beak']),fill=SLOTS['gold'])
    for p in pts(data['beak_tip']):head.putpixel(p,SLOTS['deep'])
    result=Image.new('L',size,0)
    for layer in [wings[0],tail,feet[0],body,feet[1],*wings[1:],head]:
        result.paste(layer,(0,0),layer.point(lambda v:255 if v else 0))
    return result

def render_indexed(animation,phase=0,padding=0):
    if type(padding) is not int or not 0<=padding<=MARGIN:
        raise ValueError(f'Padding must be an integer from 0 to {MARGIN}')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))

def render(animation,phase=0,padding=0):
    ids=render_indexed(animation,phase,padding)
    colors={0:(0,0,0,0),**{index:(*ImageColor.getrgb(PALETTE[name]),255) for name,index in SLOTS.items()}}
    result=Image.new('RGBA',ids.size)
    values=ids.get_flattened_data() if hasattr(ids,'get_flattened_data') else ids.getdata()
    result.putdata([colors[v] for v in values]);return result

def make_review(path):
    image=Image.new('RGB',(1000,700),'#242a32');d=ImageDraw.Draw(image)
    try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    except OSError:font=ImageFont.load_default()
    index=0
    for animation,count in ANIMATIONS.items():
        for phase in range(count):
            x,y=20+(index%4)*245,15+(index//4)*225
            d.text((x,y),f'{animation}_{phase+1:02}',font=font,fill='#e8eef4')
            for gy in range(15):
                for gx in range(20):
                    d.rectangle((x+gx*10,y+30+gy*10,x+gx*10+9,y+30+gy*10+9),
                                fill='#37424e' if (gx//2+gy//2)%2 else '#3d4955')
            large=render(animation,phase).resize((200,150),Image.Resampling.NEAREST)
            image.paste(large,(x,y+30),large)
            small=render(animation,phase).resize((60,45),Image.Resampling.NEAREST)
            image.paste(small,(x+140,y+185),small);index+=1
    image.save(path)

if __name__=='__main__':make_review(Path(__file__).with_name('hawk_draft_review.png'))
