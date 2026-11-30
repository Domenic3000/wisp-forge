"""Brambelthorn, right-facing. Native pose geometry, articulated bark and palette."""
from math import atan2,cos,sin,hypot,pi
from PIL import Image,ImageDraw

P={
    "ink":"#201923","deep":"#382529","shade":"#553530","wood":"#80503B","bark":"#A96F48",
    "grain":"#D79B61","tip":"#E8B983","mdeep":"#3F432E","moss":"#646236","vine":"#8C8745","leaf":"#B9A75A",
    "wine":"#491D36","merlot":"#742341","red":"#A7334D","rose":"#D34A61","edge":"#F37B7C",
    "socket":"#332537","bone_shadow":"#8C7368","bone":"#C5AA8C","ivory":"#EAD4AA","pale":"#F9E5BF",
    "core":"#A91270","magic":"#EB299F","pink":"#FF76C6","white":"#FFE0F3"}
PALETTE=list(P.values());ID={k:i+1 for i,k in enumerate(P)}
def rot(x,y,angle):
    a=angle*pi/180
    return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
def local(x,y,angle=0,scale=1):
    def f(u,v):
        a,b=rot(u*scale,v*scale,angle)
        return (x+a,y+b)
    return f

class Cell:
    def __init__(self,w=88,h=92):
        self.w,self.h=w,h
        self.im=Image.new("P",(w+48,h+48)); self.im.putpalette([0,0,0]+[int(c[i:i+2],16) for c in PALETTE for i in (1,3,5)])
        self.d=ImageDraw.Draw(self.im);self.map=lambda x,y:(x,y)
    def xy(self,points):
        return [(24+round(x),24+round(y)) for x,y in (self.map(*p) for p in points)]
    def poly(self,c,*p):self.d.polygon(self.xy(p),fill=ID[c])
    def line(self,c,*p):self.d.line(self.xy(p),fill=ID[c])
    def dot(self,c,x,y):self.d.point(self.xy([(x,y)])[0],fill=ID[c])
    def oval(self,c,x,y,rx,ry):
        self.poly(c,*[(x+rx*cos(k*pi/10),y+ry*sin(k*pi/10)) for k in range(20)])
    def finish(self):
        l,t,r,b=self.im.getbbox()
        assert 24<=l<r<=self.w+24 and 24<=t<b<=self.h+24,(l-24,t-24,r-24,b-24)
        im=self.im.crop((24,24,self.w+24,self.h+24));im.info["transparency"]=0
        return im

def strip(c,col,nodes):
    # A tapered strip centered on a smooth Catmull-Rom spline with variable half-width.
    pts=[]
    for i in range(len(nodes)-1):
        a,b,d,e=nodes[max(i-1,0)],nodes[i],nodes[i+1],nodes[min(i+2,len(nodes)-1)]
        for j in range(4):
            t=j/4
            pts.append(tuple(.5*(2*b[k]+(-a[k]+d[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(-a[k]+3*b[k]-3*d[k]+e[k])*t*t*t) for k in range(3)))
    pts.append(nodes[-1]);left=[];right=[]
    for i,(x,y,r) in enumerate(pts):
        a,b=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];n=hypot(dx,dy) or 1
        left.append((x-dy*r/n,y+dx*r/n));right.append((x+dy*r/n,y-dx*r/n))
    c.poly(col,*left,*reversed(right))

def wood(c,pts,dark=False):
    strip(c,"ink",pts)
    strip(c,"shade" if dark else "wood",[(x,y,max(.15,r-.85)) for x,y,r in pts])
    strip(c,"wood" if dark else "bark",[(x-.33*r,y-.18*r,max(.12,r*.39)) for x,y,r in pts])
    if max(n[2] for n in pts)>=2.3:
        strip(c,"bark" if dark else "grain",[(x-.51*r,y-.23*r,max(.1,r*.13)) for x,y,r in pts])
def coil(c,x,y,angle,size):
    prev=c.map;f=local(x,y,angle,size);c.map=lambda a,b:prev(*f(a,b))
    strip(c,"mdeep",[(-5,1,1.5),(-1,1,2),(3,-1,1.8),(5,-3,.4)])
    strip(c,"vine",[(-5,0,.6),(-1,0,1.2),(3,-2,1.1),(5,-3,.25)])
    c.line("leaf",(-3,0),(0,-1),(2,-2));c.map=prev
def thorn(c,x,y,dx,dy):
    strip(c,"wine",[(x,y,2.1),(x+dx*.48,y+dy*.65,1.5),(x+dx,y+dy,.14)])
    strip(c,"red",[(x-.6,y-.4,.65),(x+dx*.45-.4,y+dy*.68,.65),(x+dx,y+dy,.08)])
    c.dot("edge",x+dx*.58,y+dy*.75)
def arm(c,start,elbow,wrist,far,rage):
    sx,sy=start;ex,ey=elbow;wx,wy=wrist
    for a,b,ra,rb in [(start,elbow,5.6,3.8),(elbow,wrist,4.5,3.0)]:
        x,y=a;xx,yy=b;dx,dy=xx-x,yy-y;n=hypot(dx,dy) or 1;nx,ny=-dy/n,dx/n
        xy=lambda t,k:(x+t*dx+nx*k,y+t*dy+ny*k)
        path=[(*xy(0,0),ra),(*xy(.34,.5),ra+.4),(*xy(.74,-.4),rb+1),(*xy(1,0),rb)]
        wood(c,path,far)
        for sign in [-1,1]:
            wood(c,[(*xy(0,sign*.32*ra),1.4),(*xy(.35,sign*2.5),1.9),(*xy(.72,-sign*1.5),1.35),(*xy(1,-sign*1.8),.45)],far)
        q=xy(.59,0);coil(c,*q,atan2(dy,dx)*180/pi+85,.8 if far else 1.05)
    thorn(c,ex,ey,-4,-5)
    if rage:thorn(c,(ex+wx)/2,(ey+wy)/2,4,-6)

def foot(c,x,y,spread,far):
    for d,h in [(-1,2),(.47,3),(1,0)]:
        wood(c,[(x,y-6,3.2),(x+d*2.4,y-3,2.5),(x+d*spread*.6,y-2-h*.3,1.25),(x+d*spread,y-h,.1)],far)
    wood(c,[(x,y-6,3.1),(x-1,y-2,2),(x+1,y-1,1.2),(x+4,y,.1)],far)
def leg(c,hip,knee,footpt,far,rage,rooted):
    x,y=hip;k,l=knee;u,v=footpt
    wood(c,[(x,y,6.5),(x+(k-x)*.55-1,y+(l-y)*.55,6),(k,l,4),(u+1,(l+v)/2,4),(u,v-4,3)],far)
    wood(c,[(x-2,y,2),(k+2,l-4,2.3),(k-1,l+2,1.7),(u-1,v-5,1.5)],far)
    coil(c,k,l-1,-28,.93);thorn(c,k-2,l,-5,-5)
    if rage:thorn(c,u+1,v-8,4,-5)
    foot(c,u,v,10.5 if rooted else 8.5,far)
def antler(c,far=False):
    if far:
        paths=[[(0,-4,2.6),(3,-9,2.4),(10,-11,1.9),(14,-15,1.4),(15,-20,.1)],
               [(8,-11,1.4),(9,-16,1),(8,-19,.1)],[(12,-14,1.1),(16,-15,.7),(18,-17,.1)]]
    else:
        paths=[[(-3,-5,2.8),(-7,-11,2.5),(-15,-13,2.2),(-19,-17,1.6),(-18,-24,.1)],
               [(-11,-12,1.9),(-12,-17,1.3),(-10,-21,.1)],[(-17,-15,1.7),(-22,-16,1.1),(-25,-20,.1)],
               [(-19,-18,1.1),(-22,-21,.8),(-22,-23,.1)]]
    for p in paths:wood(c,p,far)
def skull(c,pos,tilt,gape,rage,sleep):
    c.map=local(*pos,tilt)
    antler(c,True);antler(c)
    c.poly("deep",(-8,0),(-8,-6),(-3,-8),(3,-7),(8,-2),(11,0),(13,2),(12,5),(9,4),(6,4),(4,6),(0,8),(-5,5))
    c.poly("bone_shadow",(-7,-2),(-5,-6),(0,-7),(5,-4),(7,-1),(11,0),(13,2),(12,4),(8,3),(3,3),(0,6),(-4,5))
    c.poly("bone",(-7,-3),(-4,-6),(0,-6),(5,-3),(8,0),(12,1),(11,3),(7,2),(3,3),(0,5),(-3,4))
    c.poly("ivory",(-6,-4),(-2,-6),(1,-5),(4,-3),(2,-3),(-2,-4))
    c.line("ivory",(4,-2),(7,0),(11,1));c.dot("socket",10,1)
    c.poly("socket",(-4,0),(-2,-2),(3,-2),(4,-1),(1,2),(-2,3))
    if not sleep:
        c.line("magic" if not rage else "pink",(-2,1),(0,0),(2,-1));c.dot("pink" if not rage else "white",0,0)
        if rage:c.line("pink",(-2,2),(0,1),(3,-1));c.dot("white",1,0)
    c.line("ivory",(-4,-1),(-1,-3),(3,-3))
    c.poly("socket",(4,2),(6,1),(7,2),(6,4),(4,4))
    c.poly("bone",(-5,2),(-2,3),(-4,7),(-6,8),(-5,5))
    c.poly("ivory",(8,3),(10,3),(9,6));c.dot("pale",11,2)
    c.poly("bone_shadow",(-1,4),(2,5+gape),(6,5+gape),(10,4+gape),(9,6+gape),(5,7+gape),(1,7+gape),(-2,5))
    c.line("bone",(2,6+gape),(6,6+gape),(9,5+gape))
    c.map=local(0,0)

def blossom(c,x,y,turn,lit,rage,press=1,radius=10):
    prev=c.map
    def space(u,v):
        a,b=rot(u,v,turn);return prev(x+a*radius/10,y+b*radius/10*press)
    c.map=space
    c.oval("wine",0,0,8.4,8.0)
    for j in range(6):
        angle=j*60+[-9,2,-4,4,-2,7][j]
        def pet(k,points):c.poly(k,*[rot(a,b,angle) for a,b in points])
        pet("wine",[(-6,2),(-9,-2),(-9,-6),(-7,-10),(-6,-11),(-2,-9),(3,-9),(6,-7),(7,-3),(3,-3),(0,-5),(-4,-4)])
        pet("rose" if j in (0,1) else "red",[(-7,0),(-8,-4),(-7,-9),(-6,-10),(-3,-8),(1,-8),(4,-7),(6,-4),(2,-5),(-2,-5),(-5,-3)])
        pet("merlot",[(-6,0),(-7,-4),(-5,-6),(-2,-6),(1,-5),(-3,-4)])
        c.line("edge" if j in (0,5) else "rose",*[rot(a,b,angle) for a,b in [(-8,-5),(-7,-8),(-6,-10)]])
    for j in range(4):
        angle=j*90+30
        c.poly("merlot",*[rot(a,b,angle) for a,b in [(-6,1),(-6,-3),(-2,-6),(3,-5),(5,-2),(1,-3),(-2,-1),(-4,2)]])
        c.line("rose",*[rot(a,b,angle) for a,b in [(-5,0),(-4,-3),(-1,-5),(2,-5)]])
        c.dot("edge",*rot(-1,-5,angle))
    c.poly("wine",(-3,0),(-2,-3),(2,-3),(4,0),(2,3),(-2,3))
    c.line("magic" if lit or rage else "rose",(-3,0),(-1,-2),(2,-2),(3,0),(1,2),(-1,2))
    c.dot("pink" if lit or rage else "edge",0,0)
    if lit:c.line("pink",(-2,1),(0,-1),(2,-1));c.dot("white",0,0)
    c.map=prev
def claw(c,x,y,angle,grip,rage):
    c.map=local(x,y,angle)
    wood(c,[(-3,-3,2.8),(0,0,3.7),(2,2,2.2)],True)
    for u,v,length,flare in [(-3,1,8,-2),(0,2,10,1),(3,0,8,3)]:
        k=length if not grip else length*.81
        end=(u+flare+.3,v+k)
        wood(c,[(u,v,1.75),(u+flare+1,v+2,1.7),(u+flare+2,v+k*.68,1.2),(*end,.2)],True)
        c.line("rose",(u+flare+2,v+k*.68),(u+flare+1,v+k-.7),end)
    wood(c,[(1,-2,1.65),(4,-4,1.2),(7,-3,.3)],True)
    if rage:thorn(c,-2,-2,-4,-4)
    c.map=local(0,0)

# Shared registration across skins. The rose is the near, anatomical right arm.
# Each tuple records chest x/y/lean, skull pitch, rose elbow and fist, far elbow
# and palm, and root positions from back to front. World travel is game-owned.
def pose(a,i):
    S=(40,45,0,0,(19,47),(17,64),(58,46),(65,57),(51,90),(29,91))
    rows={
      "idle":[S,S],
      "walk":[(40,46,2,3,(19,49),(15,65),(57,47),(63,60),(57,91),(23,91)),
              (40,44,0,0,(17,48),(14,63),(56,45),(63,56),(47,88),(34,91)),
              (40,46,-2,1,(19,48),(20,66),(55,47),(61,61),(39,91),(51,91)),
              (40,44,1,-1,(20,46),(22,62),(57,45),(66,56),(44,91),(40,86))],
      "wind_up":[(39,53,17,29,(16,56),(16,70),(61,57),(70,65),(55,91),(24,91))],
      "charge":[(44,52,20,23,(22,51),(18,65),(63,47),(73,51),(57,91),(19,89)),
                (44,50,18,19,(24,45),(31,41),(58,57),(55,69),(47,88),(28,91)),
                (44,51,19,23,(30,53),(43,61),(64,55),(71,62),(25,90),(59,91)),
                (42,49,16,17,(18,49),(13,62),(64,46),(73,49),(34,91),(48,85))],
      "root_burst":[(40,59,11,15,(20,69),(23,82),(58,71),(64,83),(51,91),(29,91)),
                    (40,61,14,20,(18,72),(23,82),(59,73),(64,81),(54,91),(27,91))],
      "slam":[(39,58,10,12,(17,58),(15,70),(60,62),(65,70),(54,91),(25,91)),
              (41,45,-6,-3,(22,29),(17,15),(59,48),(65,57),(51,74),(28,78)),
              (42,61,18,24,(47,69),(67,82),(60,65),(70,71),(56,91),(23,91))],
      "roar":[(39,47,-4,-19,(18,46),(14,58),(55,38),(65,34),(54,91),(29,91)),
              (39,46,-8,-34,(17,40),(15,49),(52,33),(62,26),(56,91),(27,91))],
      "rose_cannon":[(41,48,7,3,(45,55),(67,45),(56,54),(61,65),(52,91),(27,91)),
                     (43,48,9,2,(50,49),(75,43),(57,55),(61,66),(55,91),(27,91)),
                     (38,48,-6,-7,(34,52),(57,38),(50,51),(54,59),(51,91),(24,91))],
      "petal_storm":[(40,47,-3,-5,(20,41),(17,27),(56,49),(65,59),(54,91),(28,91)),
                     (41,46,5,-1,(36,24),(48,14),(60,45),(69,50),(56,91),(28,91)),
                     (43,50,14,9,(51,44),(72,48),(56,58),(62,68),(57,91),(24,91))],
      "thorn_spit":[(39,49,-6,-19,(18,51),(17,64),(54,45),(64,50),(54,91),(26,91)),
                    (43,52,14,6,(20,51),(16,65),(60,52),(70,57),(55,91),(27,91))],
      "recover":[(40,53,9,13,(20,55),(24,69),(58,56),(61,68),(51,91),(30,91))],
      "asleep":[(39,51,0,17,(20,53),(21,67),(53,53),(58,65),(52,91),(28,91))]}
    return rows[a][i]

def torso(c,rage,light,sleep):
    c.poly("ink",(-13,-7),(-11,-12),(-5,-13),(0,-11),(6,-13),(12,-11),(15,-8),(14,-2),(11,5),(7,10),(5,18),(0,21),(-6,18),(-8,12),(-11,7),(-14,1))
    c.poly("shade",(-12,-6),(-9,-11),(-5,-11),(-1,-9),(7,-11),(12,-9),(13,-4),(10,4),(5,10),(4,17),(-2,18),(-6,14),(-8,8),(-11,3))
    # A hollow trunk frames the faceted heart. Crossed grain bands continue below it.
    c.poly("wine",(-8,-5),(-5,-9),(0,-6),(5,-10),(9,-7),(8,-1),(4,4),(0,7),(-5,3))
    c.poly("core" if not sleep else "merlot",(-7,-4),(-4,-7),(0,-5),(4,-8),(7,-6),(6,-1),(0,6),(-5,2))
    if not sleep:
        c.poly("magic",(-4,-4),(-2,-6),(0,-3),(4,-6),(4,-2),(1,2),(0,5),(-2,1))
        c.line("pink",(-3,-4),(-1,0),(0,2),(2,-2),(4,-4))
        if light or rage:
            c.poly("pink",(-4,-4),(-2,-5),(0,-1),(3,-5),(4,-3),(1,1),(0,4),(-1,1))
            c.line("white",(0,1),(1,-1),(2,-3))
        if rage:
            c.line("pink",(-7,-5),(-6,-1),(-4,1));c.line("white",(-2,-3),(0,0))
            if light:c.line("white",(-3,-4),(-1,-2),(0,1),(3,-4));c.dot("pink",5,-5)
    for path in [
      [(-10,-10,3.7),(-10,-4,3),(-6,2,2.5),(1,9,2.2),(3,16,1.4),(1,20,.3)],
      [(12,-10,3.3),(10,-4,3.1),(6,2,2.8),(-2,8,2.6),(-4,14,1.8),(-1,20,.3)],
      [(-13,-6,1.7),(-12,2,2.1),(-8,7,1.8),(-4,9,.4)],
      [(12,-4,1.7),(11,3,1.6),(7,8,1.7),(5,15,.3)]]:
        wood(c,path)
    strip(c,"mdeep",[(-8,15,1.65),(-4,13,2),(2,11,1.55),(5,8,.35)])
    strip(c,"vine",[(-8,15,.6),(-4,12.7,1),(2,10.5,.85),(5,8,.2)])
    for x,y,s in [(-10,-9,1),(9,-10,.8)]:
        c.poly("mdeep",(x-5,y+2),(x-2,y-2),(x+4,y-3),(x+5,y),(x+2,y+1),(x,y+3),(x-1,y+1),(x-4,y+4))
        c.line("vine",(x-4,y+1),(x-1,y-1),(x+3,y-2))
    thorn(c,-11,-8,-6,-8);thorn(c,10,-9,5,-7);thorn(c,-6,14,-6,-4)
    if rage:
        thorn(c,-7,-10,-3,-7);thorn(c,12,-3,6,-4);thorn(c,3,13,6,-4)
    for x,y,s in [(-5,16,6),(0,18,7),(4,15,5)]:
        c.poly("wine",(x-2,y),(x+2,y-1),(x+2,y+3),(x,y+s),(x-2,y+2))
        c.line("red",(x-1,y+1),(x,y+3))
    if light and not sleep:
        c.line("magic",(-8,-6),(-6,-4),(-5,-1));c.line("pink",(5,-6),(6,-7),(7,-8))

def frame(a,i,rage=False):
    c=Cell()
    x,y,lean,pitch,el,wr,fe,fw,farfoot,nearfoot=pose(a,i)
    base=local(x,y,lean)
    def joint(u,v):return base(u,v)
    sleep=a=="asleep";air=a=="slam" and i==1
    step=a in ("walk","charge")
    fhip=joint(4,16);nhip=joint(-3,16)
    def knee(hip,foot,offset):
        return ((hip[0]+foot[0])*.5+offset,(hip[1]+foot[1])*.5-1)
    leg(c,fhip,knee(fhip,farfoot,4),farfoot,True,rage,sleep)
    arm(c,joint(11,-7),fe,fw,True,rage)
    claw(c,fw[0],min(fw[1],79) if a=="root_burst" else fw[1],-4 if a=="root_burst" else -32 if a=="roar" else -12,a not in ("roar","root_burst","idle","walk","asleep"),rage)
    if a=="root_burst":
        # Fingertips enter the soil at the same world row as the root feet.
        for dx in (0,3,5):wood(c,[(fw[0]+dx,fw[1]+3,1.4),(fw[0]+dx+1,88,1.1),(fw[0]+dx,91,.1)],True)
        if i==1:
            for xx,sgn in [(fw[0]+2,1),(wr[0],-1)]:
                wood(c,[(xx,89,1.5),(xx+5*sgn,89,1.1),(xx+10*sgn,87,1.2),(xx+13*sgn,85,.7),(xx+14*sgn,81,.1)])
    leg(c,nhip,knee(nhip,nearfoot,-3 if not step else 2),nearfoot,False,rage,sleep)
    trunk_top=joint(3,-9)
    head=joint(9,-18)
    if a=="thorn_spit":head=(head[0]+(-3 if i==0 else 4),head[1]+(0 if i==0 else 1))
    if a=="wind_up":head=(head[0]+1,head[1]+3)
    if a=="roar":head=(head[0]-2,head[1]-1)
    wood(c,[(*trunk_top,4.8),(head[0]-2,head[1]+5,3.8),(*head,3)])
    c.map=base;torso(c,rage,(a=="idle" and i==1) or a=="roar" and i==1,sleep)
    skull(c,head,pitch,(4 if a=="roar" and i==1 else 3 if a=="thorn_spit" and i==1 else 2 if a=="roar" else 0),rage,sleep)
    arm(c,joint(-10,-8),el,wr,False,rage)
    c.map=base
    c.poly("deep",(-18,-4),(-17,-9),(-12,-13),(-6,-12),(-6,-9),(-9,-7),(-13,-6),(-17,-2))
    wood(c,[(-18,-5,.7),(-15,-9,2),(-11,-11,2.45),(-6,-11,.3)])
    coil(c,-12,-10,-12,.8);thorn(c,-15,-10,-4,-7)
    if rage:thorn(c,-11,-11,1,-7)
    c.map=local(0,0)
    rotation={"walk":[-7,-4,4,9],"charge":[-15,-28,12,22],"petal_storm":[-36,60,158],"rose_cannon":[-24,-10,14],"root_burst":[8,12],"slam":[18,-27,25]}.get(a,[0,0,0,0])[i]
    press=.65 if a=="root_burst" or a=="slam" and i==2 else .97
    if a=="root_burst" or a=="slam" and i==2:
        # The lowest folded petal flattens onto the common floor row.
        c.poly("wine",(wr[0]-5,86),(wr[0]+6,86),(wr[0]+8,90),(wr[0]+5,91),(wr[0]-4,91),(wr[0]-7,89))
    blossom(c,*wr,rotation,(a=="rose_cannon" and i<2) or (a=="petal_storm" and i==1),rage,press)
    return c.finish()

def effect(name,i):
    if name=="rose_bolt":
        c=Cell(10,10);c.poly("wine",(0,3),(2,3),(3,1),(6,0),(9,3),(9,6),(6,9),(4,8),(1,8),(2,6),(0,5))
        c.poly("red",(1,4),(3,4),(4,2),(6,1),(8,3),(8,6),(6,8),(3,7),(2,5))
        c.line("rose",(2,3),(5,2),(7,3));c.line("edge",(4,7),(7,7),(8,5))
        if i==0:c.line("magic",(3,5),(5,3),(7,4),(6,6),(4,6));c.dot("white",6,4)
        else:c.line("pink",(4,3),(7,3),(7,5),(5,6),(4,5));c.dot("white",5,5);c.dot("edge",2,6)
    elif name=="thorn_dart":
        c=Cell(7,3);c.poly("wine",(0,2),(1,0),(3,0),(6,1),(2,2));c.line("red",(1,1),(3,0),(6,1));c.dot("edge",3,0)
    else:
        c=Cell(3,3);c.poly("red",(0,0),(2,0),(2,1),(0,2));c.dot("edge",1,0);c.dot("merlot",0,2)
    return c.finish()
