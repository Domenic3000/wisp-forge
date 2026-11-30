"""Native forest silhouettes in central 320x180 view-space plus the 32px bleed."""
from math import floor
from random import Random
from PIL import Image, ImageDraw

SIZE=(384,180)
BLEED=32

def plane():
    return Image.new("RGBA", SIZE)

class Paint:
    def __init__(self,image,x_offset=BLEED):
        self.d=ImageDraw.Draw(image)
        self.x_offset=x_offset
    def polygon(self,points,c):
        self.d.polygon([(x+self.x_offset,y) for x,y in points],fill=c)
    def line(self,points,c,w=1):
        self.d.line([(x+self.x_offset,y) for x,y in points],fill=c,width=w)
    def dot(self,x,y,c):
        self.d.point((x+self.x_offset,y),fill=c)

def clump(x,y,rx,ry,seed):
    """One scalloped mass, subtly asymmetric and with an irregular lower skirt."""
    rng=Random(seed)
    perimeter=[(-.98,-.16),(-.86,-.29),(-.9,-.45),(-.71,-.49),(-.64,-.72),
          (-.4,-.77),(-.32,-.93),(-.05,-1),(.12,-.91),(.34,-.95),
          (.44,-.76),(.66,-.72),(.78,-.49),(.88,-.43),(.87,-.2),
          (1,-.09),(.96,.14),(.89,.2),(.91,.36),(.71,.45),(.65,.67),
          (.51,.7),(.42,.88),(.24,.85),(.11,.98),(-.08,.89),(-.18,1),
          (-.33,.79),(-.52,.74),(-.56,.57),(-.75,.57),(-.75,.36),
          (-.94,.32),(-.9,.14),(-1,.05)]
    return [(x+round(rx*dx)+rng.choice((0,0,1,-1)),y+round(ry*dy)+rng.choice((0,0,1,-1))) for dx,dy in perimeter]

def leaves(p,x,y,rx,ry,light,shadow,seed,bright=False):
    p.polygon(clump(x,y,rx,ry,seed),shadow)
    p.polygon(clump(x-1,y-2,rx-1,ry-2,seed+1),light)
    rng=Random(seed)
    # Broken slanted strokes catch light on the tips nearest the upper left.
    for i in range(max(3,rx//2)):
        dx=rng.randrange(-max(2,rx*2//3),max(3,rx//2))
        dy=rng.randrange(-max(2,ry//2),max(2,ry//3))
        if i%3==0:
            p.line([(x+dx-2,y+dy),(x+dx,y+dy-1),(x+dx+1,y+dy-1)],"#70947D" if bright else "#42766F")
        elif i%3==1:
            p.line([(x+dx,y+dy),(x+dx+2,y+dy),(x+dx+3,y+dy-1)],shadow)
        else:
            p.dot(x+dx,y+dy,shadow)

def oak(root_y,image=None,x_offset=BLEED):
    im=plane() if image is None else image
    p=Paint(im,x_offset)
    # Flaring roots and two distinct, exposed supporting boughs.
    t=root_y
    p.polygon([(-9,t),(0,t-3),(2,t-15),(-2,t-22),(-15,t-32),(-20,t-40),
               (-17,t-40),(-12,t-33),(1,t-28),(-1,t-43),(3,t-50),(6,t-45),
               (7,t-29),(18,t-36),(26,t-47),(29,t-46),(25,t-34),
               (15,t-26),(10,t-21),(8,t-12),(10,t-4),(16,t),(5,t-1)],"#252736")
    p.polygon([(0,t),(4,t-9),(3,t-21),(-9,t-31),(0,t-27),(6,t-22),
               (6,t-31),(12,t-28),(20,t-35),(13,t-25),(8,t-20),(7,t-9),(5,t-2)],"#484143")
    p.line([(2,t-15),(4,t-19),(3,t-22),(-4,t-29)],"#75605A")
    p.line([(8,t-10),(8,t-18),(12,t-24),(18,t-29)],"#4C6968")
    p.line([(-3,t-1),(2,t-4),(3,t-8)],"#6B5751")
    # Back pocket of foliage, visible where the top clusters lift.
    for j,(x,y,rx,ry) in enumerate([(-31,78,20,20),(-19,79,22,19),(1,78,24,22),(22,75,20,18),(31,72,14,15)]):
        leaves(p,x,y,rx,ry,"#234748","#223740",74+j)
    for j,(x,y,rx,ry,bright) in enumerate([
            (-25,65,24,16,True),(-9,59,21,14,True),(14,59,19,13,True),(28,69,15,13,False),
            (8,74,19,14,False),(-11,74,18,13,False),(-31,79,16,12,False)]):
        leaves(p,x,y,rx,ry,"#477866" if bright else "#335F58","#315950" if bright else "#294A49",30+j,bright)
    # A few lit, smaller upper-left boughs break the circular mass.
    for j,(x,y,rx,ry) in enumerate([(-27,58,11,7),(-15,53,11,7),(-1,51,10,7),(10,53,8,5)]):
        leaves(p,x,y,rx,ry,"#64866C","#537A65",185+j,True)
    for coords in [[(41,70),(42,72),(41,74)],[(37,78),(35,80),(33,80)],[(15,88),(12,90),(10,90)]]:
        p.line(coords,"#437271")
    return im

def pine(x,ground,height,radius,seed,distant=False):
    im=plane();p=Paint(im);rng=Random(seed)
    top=ground-height
    ink,deep,base,lit,rim=("#263842","#25494A","#32615C","#467467","#4D7779") if distant else ("#182D38","#183D3C","#24554B","#3E735C","#498182")
    p.polygon([(x-3,ground),(x-1,ground-5),(x-1,top+11),(x,top+1),(x+1,top+12),(x+2,ground-2),(x+4,ground)],"#302D37")
    p.line([(x,ground-17),(x,ground-6),(x-1,ground-2)],"#5C4945")
    p.line([(x+1,ground-9),(x+1,ground-4)],"#47706C")
    # Bottom boughs fan farther from the trunk, with gaps and asymmetrical tips.
    for i in range(6,-1,-1):
        y=top+2+round(i*(height-16)/6)
        l=round((.2+.8*i/6)*radius)+rng.randrange(-1,2)
        r=round((.19+.8*i/6)*radius)+rng.randrange(-1,2)
        length=5+round(i*.9);off=rng.choice((-1,0,0,1))
        cx=x+off; bottom=y+length
        L=cx-l;R=cx+r
        p.polygon([(cx,y-4),(cx+2,y),(R-3,bottom-5),(R-2,bottom-3),(R,bottom-1),
              (R,bottom),(R-3,bottom),(R-3,bottom+2),(cx+2,bottom-1),
              (cx+1,bottom+2),(cx-2,bottom),(L+3,bottom+3),(L+3,bottom+1),
              (L,bottom+2),(L+2,bottom-2),(L-1,bottom-1),(L+2,bottom-4),(cx-2,y+1)],ink)
        p.polygon([(cx,y-3),(cx+2,y+1),(R-3,bottom-4),(R-1,bottom-1),
              (cx+2,bottom-3),(cx,bottom),(cx-2,bottom-2),(L+2,bottom),(L+4,bottom-4),
              (L+1,bottom-3),(cx-2,y+2)],deep)
        p.polygon([(cx,y-3),(cx+1,y+1),(cx-1,y+3),(cx+1,y+4),
                  (cx-3,bottom-3),(L+2,bottom-1),(L+5,bottom-5),(L+2,bottom-4),(cx-2,y+1)],base)
        p.line([(cx-1,y),(cx-3,y+3),(L+3,bottom-4)],lit)
        if i in (1,3,4,6):
            p.line([(R-3,bottom-4),(R-2,bottom-2),(R,bottom-1)],rim)
    p.line([(x,top),(x-1,top+3),(x-2,top+4)],lit)
    return im

def sway(im,phase,ground,height,delay=0):
    # Shift complete scanlines. Lower trunk and root pixels remain identically registered.
    out=plane()
    for y in range(max(0,ground-height-8),ground+1):
        t=min(1,max(0,(ground-y-13)/(height-13)))
        # The crown follows the trunk on the outward lean, then lingers on return.
        excursion=(0,1.85-.16*delay,2.95-.18*delay,1.2+.16*delay)[phase]
        power=(1,1.55,1.04,.83)[phase]
        shift=floor(excursion*t**power+.5)
        if phase==3 and .18<t<.5:shift=0
        # Source reads include the full overscan and retain actual edge foliage.
        row=im.crop((0,y,SIZE[0],y+1));out.paste(row,(shift,y))
        if shift:
            out.paste(row.crop((0,0,1,1)).resize((shift,1)),(0,y))
    return out

def shrubs(p,x,ground,r,seed):
    rng=Random(seed)
    for k in range(6):
        cx=x-r+round(2*r*k/5);ww=rng.randrange(3,6);hh=rng.randrange(3,6)
        p.polygon(clump(cx,ground-hh,ww,hh,seed+k),"#24483E")
        p.polygon(clump(cx-1,ground-hh-1,max(2,ww-1),max(2,hh-2),seed+k+12),"#3B6950")
        p.line([(cx-2,ground-hh-2),(cx-1,ground-hh-3),(cx,ground-hh-3)],"#5C855C")
    p.line([(x+r,ground-2),(x+r+1,ground-4),(x+r+3,ground-4)],"#4B7573")

def render(i=0):
    from cliff import top_y
    phase=i%4
    im=plane()
    ground=top_y(4);im.alpha_composite(sway(oak(ground),phase,ground,77,2))
    for x,h,r,seed,far in [(20,46,11,25,True),(43,56,12,62,False),(61,42,10,74,False)]:
        ground=top_y(x);im.alpha_composite(sway(pine(x,ground,h,r,seed,far),phase,ground,h,0 if far else 1))
    p=Paint(im)
    for x,r,seed in [(-28,7,88),(-12,7,54),(5,4,110),(27,6,23),(51,5,71)]:
        shrubs(p,x,top_y(x),r,seed)
    return im
