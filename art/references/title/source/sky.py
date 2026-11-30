"""Native 384 x 180 indigo sky, with a separately composited celestial layer."""
from functools import lru_cache
from math import exp, hypot, sin
from random import Random
from PIL import Image, ImageColor, ImageDraw


W, H = 384, 180
MOON = (302, 40)


def _rgb(value):
    return ImageColor.getrgb(value)


def _mix(low, high, fraction):
    return tuple(round(a + (b-a)*fraction) for a,b in zip(low,high))


@lru_cache(maxsize=32768)
def _node(x,y,salt):
    n=(x*0x1f123bb5 ^ y*0x5f356495 ^ salt*0x6c8e9cf5)&0xffffffff
    n ^= n>>15
    n=(n*0x2c1b3c6d)&0xffffffff
    n ^= n>>12
    return (n&65535)/65535


def _noise(x,y,scale,salt):
    u,v=x/scale,y/scale
    ix,iy=int(u//1),int(v//1)
    fx,fy=u-ix,v-iy
    fx,fy=fx*fx*(3-2*fx),fy*fy*(3-2*fy)
    a=_node(ix,iy,salt)*(1-fx)+_node(ix+1,iy,salt)*fx
    b=_node(ix,iy+1,salt)*(1-fx)+_node(ix+1,iy+1,salt)*fx
    return a+(b-a)*fy


def _sky(x_origin=0, width=W):
    night = [
        (0,"#14142d"),(31,"#211d3b"),(67,"#332846"),
        (96,"#4b3455"),(117,"#674259"),(138,"#75495d"),
        (163,"#704559"),(179,"#654156"),
    ]
    anchors=[(y,_rgb(c)) for y,c in night]
    shades=[]
    for y in range(H):
        y0,c0=anchors[0]
        for y1,c1 in anchors[1:]:
            if y<=y1:break
            y0,c0=y1,c1
        shades.append(_mix(c0,c1,(y-y0)/(y1-y0)))
    # The broad rose band crests at the planet horizon. Only the distant
    # right lobe catches the dusty-teal nebula; the central title area is quiet.
    im=Image.new("RGBA",(width,H))
    pixels=im.load()
    for column in range(width):
        x=x_origin+column
        warmth=0.68*exp(-((x-287)/158)**2)
        axis=75-(x-220)*.46 + 3.5*sin(x/17)
        nebula_fade=min(1,max(0,(x-193)/80))
        for y in range(H):
            fog=_noise(x,y,31,17)
            tint=warmth*exp(-((y-103)/26)**2)
            shift=int((fog-.5)*4 + .9*sin(x/79))
            base=shades[min(H-1,max(0,y+shift))]
            r,g,b=base
            r+=round(15*tint);g+=round(4*tint);b+=round(6*tint)
            if nebula_fade and abs(y-axis)<42:
                billow=_noise(x,y,20,31)
                filament=_noise(x,y,7,41)
                dist=y-axis + (billow-.5)*15 + (filament-.5)*3
                mist=exp(-(dist/11)**2)*nebula_fade
                veil=mist*(.25+.75*billow)*(.68+.32*filament)
                # Broad translucent islands. Quantized haze is tooled in native
                # clusters, with a thin indigo dust cut and some cool wisps.
                grade=int(veil*6+.28)
                teal=exp(-((dist+5)/4.5)**2)*billow*nebula_fade
                blue=int(teal*4)
                shadow=int(3*nebula_fade*exp(-((dist-2)/2.6)**2)*filament)
                r+=grade*2-blue-shadow;g+=grade+blue*2-shadow;b+=grade*3+blue-shadow
            pixels[column,y]=(r,g,b,255)
    return im


def _moon():
    lunar=Image.new("RGBA",(22,22));p=lunar.load()
    # Clustered maria nest inside the disk; the right edge remains in shadow.
    plains=[((7,7),4.2,1.6),((10,10),3,2.4),((14,6),2.5,2),
            ((6,14),2.9,2.0),((12,17),2.6,1.2)]
    palette=list(map(_rgb,["#403d53","#625d72","#7d798c","#9791a1",
                          "#aea9b3","#c1bcc5","#d1cbd0","#e1dad6"]))
    for y in range(22):
        for x in range(22):
            dx,dy=x-10.5,y-10.5
            r2=dx*dx+dy*dy
            if r2>119:continue
            z=(119-r2)**.5
            light=.72*z-.41*dx-.20*dy
            band=0 if light<-.3 else 1 if light<1.5 else 2 if light<2.8 else 3 if light<4.4 else 4 if light<6.1 else 5 if light<7.9 else 6
            if dx<-6 and dy<-2 and r2>94:band=7
            if any(((x-cx)/rx)**2+((y-cy)/ry)**2<1 for (cx,cy),rx,ry in plains):
                band=max(1,band-1)
            p[x,y]=(*palette[band],255)
    draw=ImageDraw.Draw(lunar)
    for x,y,w in [(5,7,4),(12,13,3),(8,4,2),(7,16,2),(15,7,2)]:
        draw.line((x,y,x+w-2,y),fill=palette[3])
        draw.point((x-1,y+1),fill=palette[4])
        draw.line((x,y+1,x+w-2,y+1),fill=palette[4])
        draw.line((x,y+2,x+w-2,y+2),fill=palette[6])
    return lunar


def render():
    """Return sky, stars/moon RGBA canvases and star records in padded scene pixels."""
    sky=_sky()
    stars=Image.new("RGBA",(W,H));d=ImageDraw.Draw(stars)
    entries=[]
    crosses=[(22,24),(64,13),(103,70),(153,11),(262,21),(326,60),(370,19)]
    singles=[]
    rng=Random(31211)
    occupied=list(crosses)
    while len(singles)<120:
        x=rng.randrange(2,W-2);y=2+int((rng.random()**1.9)*130)
        if hypot(x-MOON[0],y-MOON[1])<17:continue
        if 160<=x<=305 and y>=87:continue
        if any(abs(x-u)<4 and abs(y-v)<3 for u,v in occupied):continue
        c=rng.choice(["#727083","#888299","#9b92a7","#9a9aaf","#a8a4b3","#a2acbf"])
        if 95<=x<=284 and 19<=y<=49:c=rng.choice(["#6d667b","#80788a","#7c768b"])
        if y>91:c="#948199"
        singles.append((x,y,c));occupied.append((x,y))
    for x,y,c in singles:
        d.point((x,y),fill=c)
        entries.append({"x":x,"y":y,"shape":"point","color":c})
    for j,(x,y) in enumerate(crosses):
        outline=("#81809e","#8c90ad","#9b8caa")[j%3]
        center=("#d2c5d5","#c9daec","#d9c9df")[j%3]
        d.line((x-1,y,x+1,y),fill=outline);d.line((x,y-1,x,y+1),fill=outline);d.point((x,y),fill=center)
        entries.append({"x":x,"y":y,"shape":"cross_3x3","color":center,"arm_color":outline})
    stars.alpha_composite(_moon(),(MOON[0]-11,MOON[1]-11))
    return sky,stars,entries
