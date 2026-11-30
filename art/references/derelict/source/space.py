"""Native tileable void and orbital scrap outside the derelict's windows."""
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw


W,H=512,192
SKY=['#111527','#14192d','#171e34','#1c243b','#212b42','#292f46','#34354c']


def sky_and_dust():
    im=Image.new('RGBA',(W,H),SKY[0])
    pixels=im.load()
    # Broad orbital dust stream crossing both edges at matching altitude and slope.
    for x in range(W):
        t=2*math.pi*x/W
        spine=115-25*math.sin(t+.4)+19*math.sin(2*t+1.1)
        for y in range(H):
            f=(y-spine)/30
            grain=.24*math.cos(t*7+math.cos(y/17))+.12*math.cos(t*14+y/8)
            level=math.floor(.9+3.15*math.exp(-f*f)*(1+grain)-.38*math.cos(y/45))
            pixels[x,y]=tuple(bytes.fromhex(SKY[max(0,min(level,5))][1:]))+(255,)
    rng=random.Random(81163)
    draw=ImageDraw.Draw(im)
    # Clustered wisps trace a barred galaxy, viewed obliquely across its disk.
    def point(a,r,skew=0):
        xx=r*math.cos(a); yy=r*math.sin(a)*.228+skew
        return round(364+xx*.978+yy*.21),round(73-xx*.21+yy*.978)
    for arm in (0,math.pi):
        for i in range(2800):
            u=rng.random()
            r=3+u*93
            angle=arm-2.95*math.log(1+r/24)+rng.gauss(0,.17+.16*u)
            x,y=point(angle,r+rng.gauss(0,3.3+u*3),rng.gauss(0,.8))
            tint=rng.choices(['#22263e','#292b44','#302f49','#39344d'],[2,4,4-int(3*u),1])[0]
            draw.line((x,y,x+rng.choice([0,1,1,2]),y),fill=tint)
    for i in range(330):
        angle=rng.random()*math.tau; r=abs(rng.gauss(0,11.4))
        x,y=point(angle,r,rng.gauss(0,1.0))
        draw.point((x,y),fill=rng.choice(['#42394e','#514055','#4c4055']))
    draw.line((362,73,366,72),fill='#675365')
    # Avoid pairs that can masquerade as sprite pixels in the nearest scene plane.
    used=[]
    for i in range(235):
        x=rng.randrange(W); y=rng.randrange(H)
        if any((min(abs(x-sx),W-abs(x-sx))<4 and abs(y-sy)<3) for sx,sy in used):continue
        used.append((x,y))
        c=rng.choice(['#3e445c','#3c5262','#4d566f','#626b83','#77788a'])
        draw.point((x,y),fill=c)
    for x,y in [(218,33),(53,134),(387,27),(461,153)]:
        draw.line((x-1,y,x+1,y),fill='#545f79')
        draw.line((x,y-1,x,y+1),fill='#545f79')
        draw.point((x,y),fill='#9aa5ad')
    return im


def planet(im):
    """Airless, glancing-light moon, modelled at one sample per native pixel."""
    p=im.load();cx,cy,r=128,76,38
    craters=[(-.52,-.46,.16),(-.72,-.12,.085),(-.34,.33,.13),(-.26,-.69,.07),
             (-.3,-.15,.08),(-.70,.25,.064),(-.48,-.27,.057),(-.05,-.46,.15),
             (-.49,.10,.06),(-.2,.6,.06),(-.18,-.73,.05)]
    shades=['#15182b','#191d31','#20283b','#293447','#344655','#405866','#526e77','#68858a','#819996']
    rgba=[tuple(bytes.fromhex(s[1:]))+(255,) for s in shades]
    for y in range(cy-r,cy+r+1):
        for x in range(cx-r,cx+r+1):
            u,v=(x-cx)/r,(y-cy)/r; ds=u*u+v*v
            if ds>1:continue
            z=math.sqrt(1-ds)
            glow=-.78*u-.53*v-.44*z
            rock=.045*math.sin(15*u+6*math.sin(v*9))+.04*math.sin(18*v+u*8)
            for dx,dy,rad in craters:
                dd=((u-dx)/rad)**2+((v-dy)/(rad*.82))**2
                if dd<1.18:
                    relief=.125 if .76<dd<1.18 else -.15 if .25<dd<.76 and u+v<dx+dy else -.05
                    rock+=relief
            b=max(0,glow)*7+1
            level=max(0,min(8,int(b+rock*max(0,glow+.28)*11)))
            if glow<-.32:level=0
            if ds>.94 and glow>.10:level=min(8,level+1)
            p[x,y]=rgba[level]
    return im


def wrecks():
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
    dark='#101624';iron='#29384a';steel='#39495c';lit='#596777'
    oxide='#5c4b4c';mute='#785c53'
    def poly(points,color):d.polygon(points,fill=color)
    def line(points,color):d.line(points,fill=color)
    # Torn drive section, with the ribs and coolant lines exposed on its broken side.
    poly([(245,101),(252,95),(258,96),(262,90),(274,87),(279,82),(286,81),(285,85),
          (296,84),(302,87),(300,91),(304,92),(300,95),(288,96),(283,99),(277,99),
          (273,104),(264,105),(259,109),(255,109),(256,106),(248,109),(250,104)],dark)
    poly([(249,101),(255,97),(260,97),(264,92),(277,89),(285,86),(296,85),
          (298,87),(291,91),(279,93),(268,99),(257,102),(251,104)],iron)
    poly([(257,98),(266,92),(275,90),(272,93),(263,96)],steel)
    poly([(264,101),(278,95),(283,94),(280,97),(271,101)],steel)
    poly([(280,87),(283,82),(287,81),(284,85)],steel)
    poly([(283,90),(287,87),(294,86),(289,89)],oxide)
    for a,b in [((244,104),(253,100)),((246,108),(254,104)),((258,111),(268,104)),
                ((266,90),(276,87)),((294,92),(302,89))]:line([a,b],steel)
    for a,b in [((247,105),(251,103)),((262,93),(268,91)),((277,89),(281,87)),
                ((284,82),(287,81)),((292,86),(296,86))]:line([a,b],lit)
    d.point((297,90),fill=mute)
    # An abandoned solar-wing spar with four surviving photovoltaic plates.
    line([(409,138),(439,112)],iron)
    line([(418,131),(436,115)],steel)
    for x,y in [(417,131),(424,125),(431,119)]:
        poly([(x-6,y-6),(x-1,y-10),(x+3,y-5),(x-2,y-1)],iron)
        line([(x-6,y-6),(x-1,y-10),(x+2,y-6)],steel)
        line([(x-4,y-5),(x,y-8)],'#44455e')
        line([(x-3,y-3),(x+1,y-6)],'#44455e')
    poly([(421,130),(425,126),(429,131),(425,135)],iron)
    line([(421,130),(425,126),(428,130)],steel)
    # A dented lifepod: docking collar, blank canopy, cropped service stripes.
    poly([(32,71),(37,67),(42,67),(47,71),(47,74),(43,77),(35,76),(32,74)],dark)
    poly([(33,71),(37,68),(42,68),(45,71),(41,72),(35,73)],steel)
    line([(34,70),(38,68),(41,68)],lit)
    poly([(37,70),(40,68),(42,69),(40,71)],iron)
    line([(43,72),(46,71)],oxide)
    line([(34,75),(37,75)],iron)
    # A few scattered pieces of hull plating and broken antenna.
    for x,y,direction in [(76,59,1),(235,111,-1),(312,83,1),(367,145,-1),(482,62,1),(8,154,1)]:
        poly([(x,y),(x+3,y-2),(x+5,y-2),(x+4,y),(x+1,y+1)],iron)
        line([(x+1,y-1),(x+3,y-2)],steel)
        line([(x+8,y-3),(x+9,y-3-direction)],iron)
    return im


def export(out):
    dest=Path(out)/'parallax';dest.mkdir(parents=True,exist_ok=True)
    field=planet(sky_and_dust());bits=wrecks()
    field.save(dest/'starfield.png');bits.save(dest/'wreckage.png')
    data={'size':[W,H],'repeat_x':True,'repeat_y':False,'y_for_128px_room':-32,
          'x_rule':'tile at -floor(camera_x * factor) + offset_x, wrapping every 512 native pixels',
          'layers':[{'id':'distant_space','file':'parallax/starfield.png','factor':.09,'offset_x':0},
                    {'id':'orbital_wreckage','file':'parallax/wreckage.png','factor':.24,'offset_x':0}]}
    (dest/'parallax.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    return data
