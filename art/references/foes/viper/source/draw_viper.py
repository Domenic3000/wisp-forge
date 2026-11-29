"""Vine Viper: deterministic native24x16 pixel-animation artwork.

The head is anchored during crawling. The body's sine phase advances so
its crests travel leftward, toward the tail of the right-facing snake.
Every pose is drawn at native resolution with binary transparency.
"""
from pathlib import Path
from math import sin, cos, pi, hypot
from PIL import Image, ImageDraw, ImageFont, ImageColor

W, H = 24, 16
PALETTE = {
    'outline': '#1e302c',
    'dark': '#2b563c',
    'green': '#3c8a50',
    'light': '#7bbb72',
    'belly': '#c2cda3',
    'belly_shadow': '#819b73',
    'eye': '#ee995b',
    'tongue': '#bd527c',
    'mouth': '#513245',
    'fang': '#e7e2c7',
}
ANIMATIONS = [('idle',2),('crawl',4),('wind_up',2),('lunge',1),
              ('spit',1),('sleep',1),('recover',1),('swallow',1)]
CRAWL_PHASES = (0, pi/2, pi, 3*pi/2)
CRAWL_WAVELENGTH = 14.0
CRAWL_HEAD_ANCHOR = (16,7)
CRAWL_EYE_ANCHOR = (19,8)


def crawl_wave_offset(phase):
    """Unwrapped crest displacement in pixels: negative means toward tail."""
    return -phase*CRAWL_WAVELENGTH/4


def crawl_centerline(phase):
    points=[]
    for step in range(61):
        x=2+step/4
        y=12.0+1.65*sin(2*pi*(x-3)/CRAWL_WAVELENGTH+CRAWL_PHASES[phase])
        # Pin the last neck segment to the unchanged head attachment.
        mix=max(0,min(1,(x-14)/3))
        mix=mix*mix*(3-2*mix)
        y=y*(1-mix)+9.6*mix
        points.append((x,y))
    return points


def _catmull(points, steps=8):
    """Smooth body-centerline samples; rasterization remains native/binary."""
    if len(points)<3:return list(points)
    pad=[points[0],*points,points[-1]]
    result=[]
    for i in range(1,len(pad)-2):
        p0,p1,p2,p3=pad[i-1:i+3]
        for step in range(steps):
            t=step/steps;t2=t*t;t3=t2*t
            result.append(tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*t+
                (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2+
                (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0,1)))
    result.append(points[-1])
    return result


def body_centerline(animation,phase=0):
    if animation=='crawl':return crawl_centerline(phase)
    if animation in ('idle','swallow'):
        return _catmull([(2,13),(4,13),(6,11),(8,10),(10,11),(12,13),
                         (14,13),(16,11),(17,9.6)])
    if animation=='wind_up' and phase==0:
        return _catmull([(5,13),(7,14),(12,14),(15,13),(14,11),
                         (10,11),(8,12),(10,13),(13,12),(14,9.5)])
    if animation=='spit' or animation=='wind_up':
        return _catmull([(5,13),(7,14),(12,14),(15,13),(14,11),
                         (10,11),(9,12),(11,13),(14,11),(14,8),(16,4)])
    if animation=='lunge':
        return _catmull([(0,11),(3,11),(7,10),(11,10),(15,10),(19,10)])
    if animation=='sleep':
        return _catmull([(5,13),(8,14),(13,14),(16,13),(16,11),
                         (13,10),(9,10),(7,11),(8,12),(11,12),(13,10.5)])
    if animation=='recover':
        return _catmull([(1,13),(4,13),(7,12),(9,11),(12,12),
                         (15,13),(17,12),(18,10.5)])
    raise ValueError((animation,phase))


def head_anchor(animation,phase=0):
    if animation in ('idle','crawl','swallow'):return CRAWL_HEAD_ANCHOR
    if animation=='wind_up':return (13,7) if phase==0 else (15,1)
    if animation=='lunge':return (18,7)
    if animation=='spit':return (15,1)
    if animation=='sleep':return (12,8)
    if animation=='recover':return (17,8)
    raise ValueError((animation,phase))


def mouth_anchor(animation,phase=0):
    x,y=head_anchor(animation,phase)
    opened=animation in ('spit','lunge') or (animation=='wind_up' and phase==1)
    return (x+5.5,y+(4.5 if opened else 2.5))


def render(animation='idle',phase=0,padding=0):
    counts=dict(ANIMATIONS)
    if animation not in counts or not 0<=phase<counts[animation]:
        raise ValueError(f'Unknown pose {animation} {phase}')
    im=Image.new('RGBA',(W+padding*2,H+padding*2))
    d=ImageDraw.Draw(im)
    colors={k:(*ImageColor.getrgb(v),255) for k,v in PALETTE.items()}
    def dot(x,y,key):d.point((x+padding,y+padding),fill=colors[key])
    def line(points,key,width=1):
        d.line([(x+padding,y+padding) for x,y in points],fill=colors[key],width=width)
    def poly(points,key,edge=None):
        d.polygon([(x+padding,y+padding) for x,y in points],fill=colors[key],
                  outline=colors[edge] if edge else None)
    def rectangle(box,key):
        a,b,c,e=box;d.rectangle((a+padding,b+padding,c+padding,e+padding),fill=colors[key])
    def visible(x,y):
        xx,yy=x+padding,y+padding
        return 0<=xx<im.width and 0<=yy<im.height and im.getpixel((xx,yy))[3]>0

    points=body_centerline(animation,phase)
    # Approximate material distance along the continuous curve. Pattern marks
    # are attached at fixed arc fractions, so they follow the animal's body.
    lengths=[0.0]
    for a,b in zip(points,points[1:]):lengths.append(lengths[-1]+hypot(b[0]-a[0],b[1]-a[1]))
    total=lengths[-1]
    raster=[(round(x),round(y)) for x,y in points]
    normals=[]
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)];b=points[min(len(points)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];n=hypot(dx,dy) or 1
        normals.append((-dy/n,dx/n))
    # Draw successive cross sections rather than resizing a painted image.
    for i,(x,y) in enumerate(raster):
        r=0 if lengths[i]<1.4 else 1
        if r:rectangle((x-1,y-1,x+1,y+1),'outline')
        else:dot(x,y,'dark')
        if i:line([raster[i-1],(x,y)],'outline',1 if r==0 else 3)
    for i,(x,y) in enumerate(raster):
        if lengths[i]>.4:dot(x,y,'green')
    # Narrow underside, oriented by the local body tangent.
    for i,((x,y),(nx,ny)) in enumerate(zip(points,normals)):
        if lengths[i]<2.1:continue
        bx,by=round(x+.82*nx),round(y+.82*ny)
        if visible(bx,by):dot(bx,by,'belly' if nx+ny>-.4 else 'belly_shadow')
        if 2.0<lengths[i]<total-2 and i%5 in (0,1):
            tx,ty=round(x-.45*nx),round(y-.45*ny)
            if visible(tx,ty):dot(tx,ty,'light')
    # Three dark leaf-like marks, attached to material positions along body.
    for fraction in (.24,.49,.73):
        j=min(range(len(points)),key=lambda n:abs(lengths[n]-total*fraction))
        for k in (j,min(j+2,len(points)-1)):
            x,y=raster[k];dot(x,y,'dark')
    if animation=='swallow':
        # Merge the belly with the body before outlining it. Drawing an
        # outlined oval on top of the snake creates transverse black seams.
        mask=im.getchannel('A')
        md=ImageDraw.Draw(mask)
        bulge=[(8,10),(10,9),(12,10),(13,12),(13,14),
               (11,15),(9,15),(7,13),(7,11)]
        md.polygon([(x+padding,y+padding) for x,y in bulge],fill=255)
        def inside(x,y):
            xx,yy=x+padding,y+padding
            return 0<=xx<mask.width and 0<=yy<mask.height and mask.getpixel((xx,yy))!=0
        for y in range(8,16):
            for x in range(6,16):
                if inside(x,y):
                    boundary=not all(inside(x+ox,y+oy) for ox,oy in ((-1,0),(1,0),(0,-1),(0,1)))
                    dot(x,y,'outline' if boundary else 'green')
        def belly_path(points,key):
            for a,b in zip(points,points[1:]):
                count=max(abs(b[0]-a[0]),abs(b[1]-a[1]))
                prev=a
                if inside(*a):dot(*a,key)
                for n in range(1,count+1):
                    q=(round(a[0]+(b[0]-a[0])*n/count),round(a[1]+(b[1]-a[1])*n/count))
                    if q[0]!=prev[0] and q[1]!=prev[1] and inside(q[0],prev[1]):
                        dot(q[0],prev[1],key)
                    if inside(*q):dot(*q,key)
                    prev=q
        belly_path([(7,11),(8,12),(9,13),(11,13),(12,12),(13,12),(14,13)],'belly_shadow')
        belly_path([(6,12),(7,12),(8,13),(9,14),(11,14),(12,13),(13,13),(14,14),(15,13)],'belly')
        belly_path([(8,10),(9,10),(10,10),(11,11)],'light')

    hx,hy=head_anchor(animation,phase)
    def h(a,b):return (hx+a,hy+b)
    opened=2 if animation in ('spit','lunge') else (1 if animation=='wind_up' and phase==1 else 0)
    if opened:
        # Explicit native clusters keep the green upper jaw legible. The
        # hanging fang has a visible mouth-colored gap above the lower jaw.
        # Eye, skull anchor and muzzle reach match the previous poses.
        rows=(
            '.ooo..',
            'ollego',
            'oggggo',
            'ogmmfm',
            'obcmmm',
            '.occco',
            '..ooo.',
        ) if opened==2 else (
            '.ooo..',
            'ollego',
            'oggggo',
            'ogmmmo',
            'oobcco',
            '.oooo.',
        )
        keys={'o':'outline','g':'green','l':'light','e':'eye',
              'm':'mouth','f':'fang','b':'belly_shadow','c':'belly'}
        for yy,row in enumerate(rows):
            for xx,token in enumerate(row):
                if token!='.':dot(*h(xx,yy),keys[token])
    else:
        poly([h(0,1),h(1,0),h(3,0),h(4,1),h(5,1),h(5,2),h(3,3),h(1,3),h(0,2)],'green','outline')
        line([h(1,1),h(2,1)],'light')
        line([h(1,2),h(4,2)],'belly')
        dot(*h(3,1),'eye')
        dot(*h(4,1),'outline')
        if animation=='sleep':
            line([h(2,1),h(3,1)],'outline')
        if animation=='idle' and phase==1:
            line([h(5,2),h(7,2)],'tongue')
            line([h(7,1),h(7,3)],'tongue')
    return im


if __name__=='__main__':
    root=Path(__file__).resolve().parent
    all_poses=[(a,i) for a,n in ANIMATIONS for i in range(n)]
    cw,ch=W*14,H*14
    panel=Image.new('RGB',(4*(cw+16)+24,4*(ch+42)+24),'#252a29')
    pd=ImageDraw.Draw(panel)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    for i,(a,phase) in enumerate(all_poses):
        x=12+(i%4)*(cw+16);y=12+(i//4)*(ch+42)
        pd.rectangle((x,y,x+cw-1,y+ch-1),fill='#3a4540')
        big=render(a,phase).resize((cw,ch),Image.Resampling.NEAREST)
        panel.paste(big,(x,y),big)
        pd.text((x,y+ch+8),f'{a} {phase+1}',font=font,fill='#e3dcc8')
    panel.save(root/'viper_draft_review.png')
    print(root/'viper_draft_review.png')
