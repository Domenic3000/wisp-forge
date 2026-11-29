"""Snow Owl: twelve hand-authored native 20x15 poses.

Indexed geometry is drawn directly at game resolution. The far wing sits
behind the owl; the near wing overlaps the flank and belly. Only the head
is drawn after the near wing, so the shoulder never gets pasted behind
the whole body. No generated concept pixels are resized into this art.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W, H = 20, 15
MARGIN = 18
ANIMATIONS = {'fly':4, 'wind_up':2, 'dive':2, 'perched':2, 'sleep':2}
SLOTS = {'outline':1, 'plumage':2, 'belly':3, 'gold':4, 'eye':5,
         'shadow':6, 'deep':7, 'gold_shadow':8}
PALETTE = {'outline':'#6a7a8a', 'plumage':'#e8eef4', 'belly':'#ffffff',
           'gold':'#e8b03a', 'eye':'#ffd23a', 'shadow':'#b4c2ce',
           'deep':'#354754', 'gold_shadow':'#ad812d'}
BODY_REFERENCE_ANCHOR = (12,8)

def shifted(points, dx=0, dy=0):
    return [(x+dx, y+dy) for x,y in points]

def wing(points, markings=(), shade=(), fill='plumage'):
    return {'points':points, 'markings':list(markings), 'shade':list(shade), 'fill':fill}

def profile_head(dy=0, sleeping=False):
    return {
        'head':shifted([(13,2),(16,2),(18,3),(18,7),(16,8),(13,8),(12,6),(12,4)],dy=dy),
        'face':shifted([(14,3),(16,3),(17,4),(17,6),(16,7),(14,7),(13,5)],dy=dy),
        'beak':shifted([(18,5),(19,6),(18,7)],dy=dy),
        'socket':[] if sleeping else shifted([(15,5),(16,4),(17,5),(16,6)],dy=dy),
        'eyes':[] if sleeping else shifted([(16,5)],dy=dy),
        'closed_eyes':shifted([(16,5),(17,5)],dy=dy) if sleeping else [],
        'crown':shifted([(13,3),(14,3)],dy=dy),
    }

FLY_WINGS = [
    [wing([(11,8),(10,5),(10,2),(12,0),(14,1),(14,4),(13,7)],fill='shadow'),
     wing([(12,8),(10,5),(9,2),(7,0),(4,0),(2,1),(1,3),(2,4),(3,6),(5,7),(6,7),(9,9),(12,9)],
          [[(3,2),(4,2)],[(5,3),(6,3)],[(7,5),(8,6)]],
          [[(3,4),(4,5)],[(5,5),(6,6)],[(8,7),(10,8)]])],
    [wing([(12,8),(9,6),(6,5),(5,3),(7,2),(10,3),(13,6)],fill='shadow'),
     wing([(12,8),(9,5),(5,4),(2,4),(0,5),(0,7),(2,8),(3,10),(5,10),(6,11),(9,12),(12,10)],
          [[(2,6),(3,6)],[(5,6),(6,7)],[(8,8),(9,8)]],
          [[(2,8),(4,8)],[(4,9),(6,9)],[(7,10),(9,10)]])],
    [wing([(12,8),(14,9),(15,12),(14,13),(12,12),(11,10)],fill='shadow'),
     wing([(12,8),(10,8),(8,10),(7,12),(7,14),(9,14),(10,13),(11,14),(12,13),(13,10)],
          [[(9,10),(10,10)],[(9,12),(10,12)]],
          [[(8,12),(8,13)],[(11,11),(11,12)]])],
    [wing([(12,8),(10,6),(9,4),(11,3),(13,4),(13,7)],fill='shadow'),
     wing([(12,8),(10,6),(7,5),(5,5),(3,6),(3,8),(5,9),(6,11),(8,12),(10,11),(12,10)],
          [[(5,7),(6,7)],[(8,8),(9,8)]],
          [[(5,9),(6,9)],[(8,10),(9,10)]])],
]

def flight_body():
    data = {
        'body':[(8,7),(10,6),(13,6),(15,8),(15,10),(13,12),(10,12),(7,10),(7,8)],
        'belly':[(11,8),(14,8),(14,10),(12,11),(10,11)],
        'tail':[(8,9),(5,9),(4,10),(4,11),(7,12),(9,11)],
        'tail_shade':[(5,11),(7,11)],
        'legs':[[(12,11),(13,12),(15,12)],[(14,10),(15,11),(16,11),(16,12)]],
        'leg_tips':[[(15,12),(15,13)],[(16,12),(17,12)]],
        'sleeping':False,
    }
    data.update(profile_head(dy=1))
    return data

def pose_data(animation, phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown owl pose {animation!r}/{phase!r}')
    data = flight_body()
    data['wings'] = FLY_WINGS[phase] if animation=='fly' else []
    if animation=='wind_up':
        data.update(profile_head(dy=-phase))
        if phase==0:
            data.update(
                body=[(8,6),(11,5),(14,6),(15,8),(14,11),(11,12),(8,10),(7,8)],
                belly=[(11,7),(14,7),(14,10),(12,11),(10,10)],
                legs=[[(12,10),(13,11),(14,12),(14,13),(16,13)],[(14,9),(15,10),(17,11),(18,12)]],
                leg_tips=[[(16,13),(16,14)],[(18,12),(18,13)]],
                wings=[
                    wing([(11,7),(12,3),(15,0),(17,1),(16,4),(14,7)],fill='shadow'),
                    wing([(12,8),(9,4),(6,2),(3,2),(1,3),(0,5),(1,6),(3,7),(4,9),(8,10),(12,9)],
                         [[(2,4),(3,4)],[(5,5),(6,5)],[(8,7),(9,7)]],
                         [[(2,6),(3,6)],[(4,7),(6,8)],[(8,8),(9,9)]])],
            )
        else:
            data.update(
                body=[(10,4),(13,3),(15,5),(16,8),(15,10),(13,11),(10,10),(9,7)],
                belly=[(13,5),(14,6),(15,8),(14,10),(12,10),(11,8)],
                tail=[(10,8),(8,9),(6,10),(7,12),(10,11),(11,10)],
                tail_shade=[(8,11),(9,10)],
                legs=[[(12,10),(13,12),(15,13),(17,13)],[(15,9),(16,11),(18,12),(19,12)]],
                leg_tips=[[(17,13),(17,14)],[(19,12),(19,13)]],
                wings=[
                    wing([(12,6),(11,3),(12,0),(14,0),(15,2),(14,5)],fill='shadow'),
                    wing([(12,7),(10,3),(8,0),(5,0),(3,1),(2,3),(3,4),(4,6),(6,7),(9,9),(12,9)],
                         [[(4,2),(5,2)],[(6,3),(7,4)],[(8,6),(9,6)]],
                         [[(4,4),(5,5)],[(6,6),(7,6)],[(9,7),(10,8)]])],
            )
    elif animation=='dive':
        data.update(
            body=[(6,4),(9,3),(12,5),(14,8),(14,11),(11,10),(8,7)],
            belly=[(9,5),(11,6),(13,8),(13,10),(11,9),(9,7)],
            tail=[(7,5),(4,4),(3,5),(5,7),(8,7)],
            tail_shade=[(4,5),(6,6)],
            head=[(12,5),(15,5),(17,6),(18,8),(18,10),(16,11),(13,10),(11,8),(11,6)],
            face=[(13,6),(15,6),(17,8),(16,10),(13,9),(12,8)],
            beak=[(17,9),(18,10),(18,11)],
            socket=[(14,7),(15,6),(16,7),(15,8)],
            eyes=[(15,7)], closed_eyes=[], crown=[(12,6),(13,6)],
            legs=[[(12,10),(13,12),(15,13),(17,13)],[(13,10),(14,11),(16,12),(18,13),(19,13)]],
            leg_tips=[[(17,13),(17,14)],[(19,13),(19,14)]],
        )
        if phase==0:
            data['wings']=[
                wing([(11,7),(8,3),(6,1),(4,1),(5,3),(8,6)],fill='shadow'),
                wing([(12,8),(10,5),(7,2),(3,1),(0,2),(0,3),(2,4),(3,6),(6,7),(9,9)],
                     [[(2,3),(3,3)],[(5,4),(6,4)],[(8,6),(9,6)]],
                     [[(3,5),(4,5)],[(6,6),(7,7)]])]
        else:
            data['wings']=[
                wing([(11,7),(9,4),(6,2),(4,2),(5,4),(8,7)],fill='shadow'),
                wing([(12,8),(10,6),(7,4),(4,2),(2,2),(1,3),(2,5),(4,6),(6,8),(10,9)],
                     [[(3,4),(4,4)],[(6,5),(7,6)],[(9,7),(10,7)]],
                     [[(3,5),(4,5)],[(5,7),(7,7)]])]
    elif animation=='perched':
        data.update(profile_head(dy=-1))
        data.update(
            body=[(8,5),(12,4),(15,5),(16,8),(15,12),(13,13),(8,13),(6,11),(6,8)],
            belly=[(12,6),(14,6),(15,8),(14,12),(12,12),(10,11)],
            tail=[(8,10),(5,10),(5,12),(7,13),(9,12)],
            tail_shade=[(6,12),(7,12)],
            legs=[[(9,12),(9,14),(11,14)],[(13,12),(13,14),(15,14)]],
            leg_tips=[[(10,14),(11,14)],[(14,14),(15,14)]],
            wings=[
                wing([(8,6),(6,7),(5,10),(6,12),(8,13),(9,9)],fill='shadow'),
                wing([(9,5),(12,6),(13,8),(12,10),(10,12),(8,12),(6,10),(6,8),(7,6)],
                     [[(8,7),(9,7)],[(9,9),(10,9)]],
                     [[(7,9),(8,10)],[(9,11),(10,11)]])],
        )
        if phase==1:
            data.update(
                head=[(11,1),(15,1),(17,3),(17,5),(15,7),(12,7),(10,5),(10,3)],
                face=[(12,2),(15,2),(16,3),(16,5),(15,6),(12,6),(11,5),(11,3)],
                beak=[(14,5),(14,6)],
                socket=[(11,3),(12,3),(11,4),(12,5),(15,3),(16,3),(16,4),(15,5)],
                eyes=[(12,4),(15,4)],closed_eyes=[],crown=[(13,2),(14,2)],
            )
    elif animation=='sleep':
        data.update(profile_head(dy=1,sleeping=True))
        top=5-phase
        data.update(
            body=[(8,top),(11,top),(14,6),(16,8),(16,11),(14,13),(7,13),(5,11),(5,8)],
            belly=[(12,7),(15,8),(15,11),(13,12),(10,12),(10,9)],
            tail=[(7,10),(4,11),(5,13),(8,13),(9,11)],
            tail_shade=[(5,12),(7,12)],
            legs=[[(9,12),(9,14),(10,14)],[(12,12),(12,14),(14,14)]],
            leg_tips=[[(9,14),(10,14)],[(13,14),(14,14)]],sleeping=True,
            wings=[
                wing([(8,6),(6,7),(4,10),(5,12),(8,13),(9,9)],fill='shadow'),
                wing([(8,6-phase),(11,6-phase),(13,8),(13,10),(11,12),(8,13),(5,11),(5,9),(6,7)],
                     [[(7,8-phase),(8,8-phase)],[(9,10),(10,10)]],
                     [[(6,10),(7,11)],[(9,12),(10,11)]])],
        )
    data['eye_pixels']=data['eyes']
    data['closed_eye_pixels']=data['closed_eyes']
    return data

def raster_path(points):
    """Connected one-pixel stair path, including the joints of talons."""
    result=[]
    for p,q in zip(points,points[1:]):
        count=max(abs(q[0]-p[0]),abs(q[1]-p[1]),1)
        for step in range(count+1):
            point=(round(p[0]+(q[0]-p[0])*step/count),round(p[1]+(q[1]-p[1])*step/count))
            if result and point!=result[-1] and point[0]!=result[-1][0] and point[1]!=result[-1][1]:
                result.append((point[0],result[-1][1]))
            if not result or point!=result[-1]: result.append(point)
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
        layer=Image.new('L',size,0)
        ImageDraw.Draw(layer).polygon(pts(points),fill=SLOTS[fill])
        if outline:_outline(layer)
        return layer
    def line(layer,path,color,clip=False):
        for x,y in raster_path(path):
            p=(x+MARGIN,y+MARGIN)
            if not clip or layer.getpixel(p) not in (0,SLOTS['outline']):layer.putpixel(p,SLOTS[color])
    def patch(layer,points,color,outline=False):
        painted=shape(points,color,outline=False)
        for y in range(size[1]):
            for x in range(size[0]):
                if painted.getpixel((x,y)) and layer.getpixel((x,y)) not in (0,SLOTS['outline']):
                    layer.putpixel((x,y),SLOTS[color])
    wings=[]
    for spec in data['wings']:
        layer=shape(spec['points'],spec['fill'])
        for path in spec['shade']:line(layer,path,'shadow',clip=True)
        for path in spec['markings']:line(layer,path,'gold',clip=True)
        wings.append(layer)
    body=shape(data['body']);patch(body,data['belly'],'belly')
    tail=shape(data['tail']);line(tail,data['tail_shade'],'shadow',clip=True)
    feet=[]
    for index,path in enumerate(data['legs']):
        layer=Image.new('L',size,0)
        line(layer,path,'gold_shadow' if index==0 else 'gold')
        line(layer,data['leg_tips'][index],'gold' if index==0 else 'gold_shadow')
        feet.append(layer)
    head=shape(data['head']);patch(head,data['face'],'belly')
    line(head,data['crown'],'gold',clip=True)
    for p in pts(data['socket']):head.putpixel(p,SLOTS['deep'])
    for p in pts(data['eyes']):head.putpixel(p,SLOTS['eye'])
    for p in pts(data['closed_eyes']):head.putpixel(p,SLOTS['deep'])
    ImageDraw.Draw(head).polygon(pts(data['beak']),fill=SLOTS['deep'])
    # Deliberate depth: far wing, tail and foot; body; near foot and wing;
    # head at the neck. The near wing covers the side of the white belly.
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
    result.putdata([colors[v] for v in values])
    return result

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
            image.paste(small,(x+140,y+185),small)
            index+=1
    image.save(path)

if __name__=='__main__':
    make_review(Path(__file__).with_name('owl_draft_review.png'))
