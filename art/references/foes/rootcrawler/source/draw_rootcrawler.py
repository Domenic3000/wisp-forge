"""Eleven native 22x8 Rootcrawler poses, authored with the legs down.

The body is one continuous silhouette. Plate colors describe segments without
black cross-body cuts. Far limbs sit behind the torso; colored near limbs sit
in front. A phased return/stance cycle travels from the head toward the tail.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

W,H=22,8
MARGIN=12
ANIMATIONS={'idle':2,'crawl':4,'wind_up':1,'drop':1,'bite':1,'recover':1,'sleep':1}
SLOTS={'outline':1,'body':2,'belly':3,'mint':4,'plate':5,'shadow':6,'fang':7,'dim_mint':8}
PALETTE={'outline':'#261b16','body':'#5a3e24','belly':'#c8a070','mint':'#7affc0',
         'plate':'#855d36','shadow':'#3d2b1d','fang':'#eed9b0','dim_mint':'#426d50'}
BODY_REFERENCE_ANCHOR=(11,4)
ROOTS=[15,12,9,6,3]  # front to back

def line_points(points):
    result=[]
    if len(points)==1:return list(points)
    for a,b in zip(points,points[1:]):
        count=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1)
        for step in range(count+1):
            p=(round(a[0]+(b[0]-a[0])*step/count),round(a[1]+(b[1]-a[1])*step/count))
            if result and p!=result[-1] and p[0]!=result[-1][0] and p[1]!=result[-1][1]:
                result.append((p[0],result[-1][1]))
            if not result or p!=result[-1]:result.append(p)
    return result

def plate(points,color='plate'):return {'points':points,'color':color}

def stepping_leg(root,stage,far=False):
    # Grounded toes sweep backward. Their forward reset is one row above ground.
    dx,foot_y=[(1,6),(1,7),(0,7),(-1,7)][stage]
    if far:root+=1
    return [(root,5),(root+dx,6),(root+dx,foot_y)]

def pose_data(animation,phase=0):
    if animation not in ANIMATIONS or type(phase) is not int or not 0<=phase<ANIMATIONS[animation]:
        raise ValueError(f'Unknown Rootcrawler pose {animation!r}/{phase!r}')
    data={
      'body':[(0,4),(2,3),(17,3),(18,4),(17,5),(2,5)],
      'body_lobes':[[(c-1,3),(c,2),(c+1,2),(c+2,3),(c+2,5),(c-1,5)] for c in (3,6,9,12,15)],
      'head':[(17,2),(19,2),(20,3),(20,5),(18,5),(17,4)],
      'belly':[[(2,4),(17,4),(18,5),(3,5)]],
      'plates':[plate([(c,3),(c+1,3),(c+1,4)]) for c in (3,6,9,12,15)],
      'seams':[(5,4),(8,4),(11,4),(14,4),(17,4)],
      'spots':[(3,3),(6,3),(9,3),(12,3),(15,3)],
      'eye_pixels':[(19,3)],'closed_eye_pixels':[],
      'antennae':[[(18,2),(19,1),(21,1)],[(17,2),(17,1),(18,0),(19,0)]],
      'fangs':[[(21,4)],[(20,5)]],
      'legs':[[(x,5),(x-1,6),(x-1,7)] for x in ROOTS],
      'far_legs':[[(x+1,5),(x+1,6),(x+2,7)] for x in ROOTS],
      'sleeping':False,
    }
    if animation=='idle' and phase==1:
        data['antennae']=[[(18,2),(19,1),(20,0),(21,0)],[(17,2),(18,1),(19,1)]]
    elif animation=='crawl':
        data['legs']=[stepping_leg(x,(phase-i)%4) for i,x in enumerate(ROOTS)]
        data['far_legs']=[stepping_leg(x,(phase-i+2)%4,True) for i,x in enumerate(ROOTS)]
    elif animation=='wind_up':
        data.update(
          body=[(1,5),(3,4),(10,4),(13,3),(15,2),(16,1),(18,2),(18,4),(15,5),(11,6),(3,6)],
          body_lobes=[],
          head=[(17,0),(19,0),(20,1),(20,2),(18,3),(16,3),(16,2)],
          belly=[[(3,5),(11,5),(15,4),(17,3),(18,3),(16,5),(11,6),(4,6)]],
          plates=[plate([(3,4),(5,4),(5,5),(3,5)]),plate([(6,4),(8,4),(8,5),(6,5)]),
                  plate([(9,4),(11,4),(11,5),(9,5)]),plate([(12,3),(14,3),(14,4),(12,4)]),
                  plate([(15,2),(16,2),(16,3),(15,4)])],
          seams=[(5,5),(8,5),(11,5),(14,4)],spots=[(4,4),(7,4),(10,4),(13,3),(15,2)],
          eye_pixels=[(19,1)],antennae=[[(18,0),(20,0),(21,0)],[(17,1),(16,0),(15,0)]],
          fangs=[[(20,1),(21,1),(21,2)],[(18,3),(19,4),(20,4)]],
          legs=[[(3,6),(2,7)],[(6,6),(5,7)],[(9,6),(9,7)],[(12,5),(13,6),(13,7)],[(15,4),(16,5),(16,6)]],
          far_legs=[[(4,6),(4,7)],[(7,6),(8,7)],[(10,6),(11,7)],[(13,5),(14,6)],[(16,4),(17,5)]],
        )
    elif animation=='drop':
        data.update(
          # The lower-right head and upper-right tail leave the C open at right.
          body=[(15,0),(9,0),(6,1),(4,3),(5,5),(8,6),(16,6),(18,5),(17,4),
                (9,4),(8,3),(9,2),(14,2),(15,1)],body_lobes=[],
          head=[(17,4),(19,4),(20,5),(20,6),(18,6),(17,5)],
          belly=[[(9,0),(13,0),(14,1),(9,1)],[(5,2),(6,2),(6,4),(5,4)],
                 [(8,5),(16,5),(17,6),(8,6)]],
          plates=[plate([(11,1),(13,1)]),plate([(8,1),(9,1),(8,2),(7,2)]),
                  plate([(5,3),(6,3),(7,4),(6,4)]),plate([(9,5),(11,5)]),plate([(13,5),(15,5)])],
          seams=[(10,1),(7,3),(12,5)],
          spots=[(12,1),(8,2),(6,3),(10,5),(14,5)],
          eye_pixels=[(19,5)],antennae=[[(18,4),(19,3),(20,2)],[(17,4),(17,3),(16,3)]],
          fangs=[[(21,5)],[(20,6)]],
          legs=[[(8,1),(7,0),(6,0)],[(5,3),(3,2),(2,2)],[(6,4),(4,5),(3,5)],
                [(10,6),(10,7),(9,7)],[(14,6),(15,7)]],
          far_legs=[[(9,1),(8,0)],[(6,3),(4,3)],[(8,5),(7,6)],[(11,6),(12,7)],[(15,6),(16,7)]],
        )
    elif animation=='bite':
        data.update(
          body=[(0,5),(2,4),(16,3),(18,4),(19,5),(18,6),(2,6)],
          body_lobes=[[(c-1,4),(c,3),(c+1,3),(c+2,4),(c+2,6),(c-1,6)] for c in (3,6,9,12,15)],
          head=[(18,3),(20,3),(21,4),(21,5),(20,6),(18,6),(17,5)],
          belly=[[(2,5),(17,5),(19,6),(3,6)]],
          plates=[plate([(c,4),(c+1,4),(c+1,5)]) for c in (3,6,9,12,15)],
          seams=[(5,5),(8,5),(11,5),(14,5)],spots=[(3,4),(6,4),(9,4),(12,4),(15,4)],
          eye_pixels=[(20,4)],antennae=[[(19,3),(19,2),(18,1)],[(18,3),(17,2),(16,2)]],
          fangs=[[(21,5)],[(20,6),(21,6)]],
          legs=[[(x,6),(x-1,7)] for x in ROOTS],
          far_legs=[[(x+1,6),(x+2,7)] for x in ROOTS],
        )
    elif animation=='recover':
        data.update(
          body=[(1,4),(3,3),(8,3),(10,2),(13,2),(15,3),(18,4),(17,6),(12,5),(7,5),(2,5)],
          body_lobes=[],head=[(18,3),(20,3),(20,5),(19,6),(17,5),(17,4)],
          belly=[[(3,4),(8,4),(11,3),(13,3),(17,4),(18,5),(15,5),(11,4),(8,5),(3,5)]],
          plates=[plate([(3,3),(5,3),(5,4)]),plate([(6,3),(8,3),(8,4)]),
                  plate([(10,2),(12,2),(12,3)]),plate([(13,3),(15,3),(15,4)])],
          seams=[(5,4),(8,4),(12,3),(15,4)],spots=[(3,3),(6,3),(10,3),(13,3),(16,4)],
          eye_pixels=[(19,4)],antennae=[[(19,3),(20,2),(21,2)],[(18,3),(17,2),(16,2)]],
          fangs=[[(21,5)],[(20,6)]],
          legs=[[(3,5),(2,6),(2,7)],[(6,5),(7,6),(7,7)],[(10,4),(10,6),(10,7)],
                [(13,5),(12,6),(12,7)],[(16,5),(17,6),(18,7)]],
          far_legs=[[(4,5),(4,6)],[(7,5),(6,6),(6,7)],[(11,4),(12,5),(12,6)],
                    [(14,5),(15,6),(15,7)],[(17,5),(18,6),(19,6)]],
        )
    elif animation=='sleep':
        data.update(
          body=[(0,6),(2,5),(4,4),(15,4),(17,5),(18,6),(16,6),(2,6)],
          body_lobes=[],head=[(17,4),(19,4),(20,5),(20,6),(18,6),(17,5)],
          belly=[[(3,6),(16,6)]],
          plates=[plate([(c,5),(c+1,5),(c+1,6)]) for c in (3,6,9,12,15)],
          seams=[(5,6),(8,6),(11,6),(14,6)],spots=[(3,5),(6,5),(9,5),(12,5),(15,5)],
          eye_pixels=[],closed_eye_pixels=[(19,5),(20,5)],
          antennae=[[(18,4),(19,3),(21,3)],[(17,4),(17,3),(18,3)]],fangs=[],
          legs=[[(x,6),(x-1,7)] for x in ROOTS],far_legs=[],sleeping=True,
        )
    return data

def _outline(image):
    source=image.copy();src,dst=source.load(),image.load()
    for y in range(1,image.height-1):
        for x in range(1,image.width-1):
            if src[x,y] and any(src[nx,ny]==0 for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
                dst[x,y]=SLOTS['outline']

def _render_work(animation,phase):
    data=pose_data(animation,phase);size=(W+2*MARGIN,H+2*MARGIN)
    shifted=lambda pts:[(x+MARGIN,y+MARGIN) for x,y in pts]
    mask=lambda im:im.point(lambda v:255 if v else 0)
    body=Image.new('L',size,0);draw=ImageDraw.Draw(body)
    for shape in [data['body'],*data['body_lobes'],data['head']]:
        draw.polygon(shifted(shape),fill=SLOTS['body'])
    _outline(body)
    def detail_pixel(x,y,color):
        if body.getpixel((x+MARGIN,y+MARGIN)):
            body.putpixel((x+MARGIN,y+MARGIN),SLOTS[color])
    def detail_polygon(points,color):
        paint=Image.new('L',size,0);pd=ImageDraw.Draw(paint)
        if len(points)<3:pd.line(shifted(points),fill=1)
        else:pd.polygon(shifted(points),fill=1)
        for y in range(size[1]):
            for x in range(size[0]):
                if paint.getpixel((x,y)) and body.getpixel((x,y)):
                    body.putpixel((x,y),SLOTS[color])
    for shape in data['belly']:detail_polygon(shape,'belly')
    for spec in data['plates']:detail_polygon(spec['points'],spec['color'])
    for x,y in data['seams']:detail_pixel(x,y,'body')
    for x,y in data['spots']:detail_pixel(x,y,'dim_mint' if data['sleeping'] else 'mint')
    for x,y in data['eye_pixels']:detail_pixel(x,y,'mint')
    for x,y in data['closed_eye_pixels']:detail_pixel(x,y,'shadow')

    def leg_layer(paths,near):
        layer=Image.new('L',size,0)
        for path in paths:
            for x,y in line_points(path):
                layer.putpixel((x+MARGIN,y+MARGIN),SLOTS['plate' if near else 'body'])
            x,y=path[-1]
            layer.putpixel((x+MARGIN,y+MARGIN),SLOTS['belly' if near else 'shadow'])
        return layer
    far=leg_layer(data['far_legs'],False);near=leg_layer(data['legs'],True)
    combined=far.copy();combined.paste(body,(0,0),mask(body));combined.paste(near,(0,0),mask(near))
    # The farther feeler is darker, separating the two thin antennae at this scale.
    for index in (1,0):
        for x,y in line_points(data['antennae'][index]):
            combined.putpixel((x+MARGIN,y+MARGIN),SLOTS['plate' if index==0 else 'body'])
    for path in data['fangs']:
        for x,y in line_points(path):combined.putpixel((x+MARGIN,y+MARGIN),SLOTS['fang'])
    return combined

def render_indexed(animation,phase=0,padding=0):
    if type(padding) is not int or not 0<=padding<=MARGIN:
        raise ValueError(f'Padding must be an integer from 0 to {MARGIN}')
    return _render_work(animation,phase).crop((MARGIN-padding,MARGIN-padding,MARGIN+W+padding,MARGIN+H+padding))

def render(animation,phase=0,padding=0):
    indexed=render_indexed(animation,phase,padding)
    table=[(0,0,0,0)]+[(*ImageColor.getrgb(PALETTE[name]),255) for name in SLOTS]
    values=indexed.get_flattened_data() if hasattr(indexed,'get_flattened_data') else indexed.getdata()
    image=Image.new('RGBA',indexed.size);image.putdata([table[i] for i in values]);return image

def make_review(path):
    scale,cw,ch=20,470,220
    image=Image.new('RGB',(cw*4+20,ch*3+90),'#24292d');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',27)
    draw.text((16,15),'ROOTCRAWLER / 22 x 8 NATIVE / LEGS DOWN',font=title,fill='#e8e1cd')
    draw.text((16,51),'11 poses / continuous segmented body / front-to-back leg ripple',font=font,fill='#b4cdbb')
    for index,(state,phase) in enumerate((a,i) for a,n in ANIMATIONS.items() for i in range(n)):
        x=10+(index%4)*cw;y=90+(index//4)*ch
        draw.rectangle((x,y,x+W*scale-1,y+H*scale-1),fill='#46514b')
        sprite=render(state,phase).resize((W*scale,H*scale),Image.Resampling.NEAREST)
        image.paste(sprite,(x,y),sprite);draw.text((x,y+H*scale+10),f'{state} {phase+1}',font=font,fill='#e8e1cd')
    image.save(path)

if __name__=='__main__':make_review(Path(__file__).with_name('rootcrawler_draft_review.png'))
