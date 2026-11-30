"""Skarn, a right-facing mountain roc authored on a 72 x 48 native grid."""
from math import pi, sin, cos
from PIL import Image, ImageDraw

COLORS={"ink":"#291F29","dark":"#473039","umber":"#624033","brown":"#815039",
        "russet":"#9E613E","copper":"#B97C4C","tan":"#CD9865","buff":"#BA9B78",
        "sand":"#D6BD95","cream":"#EFDBB4","ivory":"#FFF0CC","bronze":"#95612E",
        "gold":"#DB9F43","sun":"#FFD673","fire":"#FF6B20","hot":"#FFDA69"}
PALETTE=list(COLORS.values());ID={k:i+1 for i,k in enumerate(COLORS)}
class Cell:
    def __init__(self):
        self.im=Image.new("P",(104,80));self.d=ImageDraw.Draw(self.im)
        self.im.putpalette([0,0,0]+[int(c[i:i+2],16) for c in PALETTE for i in (1,3,5)])
        self.map=lambda x,y:(x,y)
    def xy(self,ps):return [(16+round(x),16+round(y)) for x,y in (self.map(*p) for p in ps)]
    def poly(self,c,*ps):self.d.polygon(self.xy(ps),fill=ID[c])
    def line(self,c,*ps,width=1):self.d.line(self.xy(ps),fill=ID[c],width=width)
    def dot(self,c,x,y):self.d.point(self.xy([(x,y)])[0],fill=ID[c])
    def finish(self):
        l,t,r,b=self.im.getbbox()
        assert 16<=l<r<=88 and 16<=t<b<=64,(l-16,t-16,r-16,b-16)
        a=self.im.crop((16,16,88,64));a.info["transparency"]=0;return a
def local(x,y,angle):
    a=angle*pi/180;return lambda u,v:(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
def lerp(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)

# The wrist, finger tip and trailing-edge offsets are individually staged for
# each wingstroke. Primary markings follow their feather throughout the cycle.
NEAR={
    "high":((26,6),(6,1),(-8,10),(-2,9)),
    "drive":((24,15),(2,12),(-6,10),(-1,10)),
    "low":((26,31),(8,40),(-3,-8),(-4,-7)),
    "return":((29,17),(13,7),(-6,11),(-5,8)),
    "glide":((25,18),(1,12),(-6,9),(0,7)),
    "flex":((25,18),(2,14),(-6,9),(0,7)),
    "check":((29,8),(16,2),(-8,10),(-7,6)),
    "tuck":((33,11),(18,6),(-6,8),(-6,4)),
    "stoop":((35,12),(20,2),(-6,4),(-4,3)),
    "tight":((36,13),(21,3),(-4,5),(-4,2)),
    "gust_up":((26,5),(7,0),(-10,13),(-5,9)),
    "gust_down":((26,35),(10,46),(-5,-10),(-5,-9)),
    "drop":((23,13),(1,7),(-6,11),(0,8))}
FAR={
    "high":((51,7),(65,2),(5,8),(4,6)),
    "drive":((54,14),(70,12),(2,8),(1,6)),
    "low":((53,29),(67,37),(-1,-6),(3,-5)),
    "return":((51,13),(63,7),(5,8),(4,5)),
    "glide":((54,11),(70,6),(2,8),(1,5)),
    "flex":((54,11),(70,7),(2,8),(1,5)),
    "check":((48,8),(57,2),(5,7),(5,6)),
    "tuck":((45,12),(52,4),(6,7),(4,5)),
    "stoop":((40,12),(36,3),(5,3),(5,4)),
    "tight":((41,13),(36,4),(5,3),(5,4)),
    "gust_up":((52,6),(66,1),(4,10),(4,7)),
    "gust_down":((55,33),(68,41),(0,-9),(3,-7)),
    "drop":((53,11),(68,5),(3,8),(2,6))}

def wing(c,stage,root,far):
    wrist,tip,middepth,tipdepth=(FAR if far else NEAR)[stage]
    def project(u,v):
        if u<=20:
            t=u/20;p=lerp(root,wrist,t);d=lerp((-4,8),middepth,t)
        else:
            t=(u-20)/20;p=lerp(wrist,tip,t);d=lerp(middepth,tipdepth,t)
        return p[0]+v*d[0]/10,p[1]+v*d[1]/10
    c.map=project
    # Primaries separate into five fingers. Their tapered ends sit beyond the coverts.
    c.poly("ink",(0,0),(12,-1),(21,-1),(30,0),(40,0),(39,2),(34,3),(36,4),(32,6),(33,7),(28,9),(30,10),(24,12),(25,13),(20,14),(18,13),(13,15),(12,13),(8,15),(6,12),(2,12),(-1,7))
    c.poly("dark" if far else "umber",(0,1),(13,0),(21,0),(32,1),(38,1),(33,3),(35,4),(29,6),(31,7),(26,9),(28,10),(22,12),(23,13),(18,13),(13,14),(10,12),(7,13),(2,10))
    for u,v,tu,tv in [(22,1,40,0),(20,3,36,4),(18,5,33,7),(16,7,30,10),(14,9,25,13)]:
        c.poly("ink",(u-3,v),(u+2,v-1),(tu-2,tv-1),(tu,tv),(tu-2,tv+1),(u+1,v+3),(u-3,v+2))
        c.poly("umber" if far else "brown",(u-3,v),(u+1,v-1),(tu-3,tv),(tu-1,tv),(u+1,v+2),(u-2,v+2))
        c.poly("dark",(tu-6,tv),(tu-2,tv-1),(tu,tv),(tu-2,tv+1),(tu-7,tv+1))
        c.line("bronze" if far else "gold",(tu-7,tv-1),(tu-6,tv),(tu-5,tv+1))
    c.poly("brown" if far else "russet",(0,0),(13,-1),(21,-1),(25,0),(23,2),(25,3),(19,4),(21,6),(16,7),(16,9),(11,10),(9,12),(5,10),(3,11),(0,8))
    for u,v in [(15,2),(10,4),(5,6)]:
        c.poly("umber" if far else "brown",(u-5,v),(u,v-1),(u+5,v),(u+2,v+2),(u-2,v+3))
        c.line("russet" if far else "copper",(u-4,v),(u,v-1),(u+3,v))
    c.poly("russet" if far else "copper",(0,1),(5,-1),(12,-1),(17,0),(12,2),(11,3),(4,5),(1,7),(-1,5))
    c.line("copper" if far else "tan",(1,1),(6,0),(11,0));c.map=local(0,0,0)

def tail(c,spread):
    # Long rectrices emerge from one rump and spread at their trailing ends.
    for y,end in [(-2,1),(0,4),(2,7)]:
        f=round(spread*(end-4)/3)
        c.poly("ink",(-5,y-2),(-15,y+1),(-26,end+f-1),(-30,end+f),(-27,end+f+2),(-22,end+f+3),(-12,y+5),(-4,y+3))
        c.poly("brown",(-8,y-1),(-16,y+1),(-27,end+f),(-28,end+f),(-24,end+f+2),(-13,y+4))
        c.line("copper",(-11,y),(-17,y+2),(-24,end+f+1))
        c.line("bronze",(-22,end+f),(-21,end+f+2))
def foot(c,src,heel,kind,far=False):
    x,y=heel
    c.line("ink",src,(x-1,y-1),heel,width=3);c.line("bronze" if far else "gold",src,heel)
    if kind=="perch":
        ends=[(-5,1),(-1,3),(5,2),(8,1)]
    elif kind=="drop":
        ends=[(-6,1),(-2,5),(4,5),(7,2)]
    else:ends=[(-3,0),(-1,2),(3,2),(5,0)]
    for dx,dy in ends:
        kn=(x+round(dx*.65),y+dy-(1 if kind=="perch" else 0))
        end=(x+dx,y+dy)
        hook=(end[0]-(1 if dx>0 else -1),end[1]+1)
        c.line("ink",heel,kn,end,hook)
        c.line("bronze" if far else "gold",heel,(kn[0],kn[1]-1), (end[0],end[1]-1))
    if not far:c.dot("sun",x,y-1)
def body(c):
    c.poly("ink",(-13,-1),(-8,-5),(-3,-7),(4,-8),(10,-8),(14,-6),(16,-2),(15,3),(12,6),(10,9),(8,9),(5,12),(5,10),(1,12),(-1,10),(-6,10),(-4,8),(-10,8),(-9,6),(-15,7),(-11,3),(-16,4))
    c.poly("brown",(-13,2),(-9,-3),(-3,-6),(5,-7),(11,-7),(14,-4),(14,1),(11,5),(6,9),(1,10),(-3,9),(-2,7),(-9,7),(-7,4),(-12,5))
    c.poly("buff",(-4,5),(1,0),(8,-5),(12,-6),(15,-3),(14,2),(11,6),(8,7),(6,10),(5,8),(1,10),(1,8),(-3,9))
    c.poly("cream",(0,4),(5,-1),(10,-5),(13,-5),(14,-2),(12,2),(10,3),(9,6),(7,6),(5,8),(5,6),(1,8),(2,5))
    c.line("ivory",(6,0),(10,-3),(13,-3));c.line("sand",(8,2),(7,4),(6,5));c.line("sand",(4,4),(3,6))
    c.poly("russet",(-10,0),(-6,-4),(1,-6),(6,-6),(5,-4),(1,-3),(-1,0),(-6,0),(-9,3))
def head(c,pos,angle,sleep=False):
    c.map=local(*pos,angle)
    c.poly("ink",(-9,0),(-6,-3),(-10,-5),(-4,-4),(-7,-7),(-1,-5),(3,-5),(7,-3),(8,-1),(11,0),(13,2),(13,5),(11,7),(10,7),(10,4),(6,3),(4,5),(2,5),(-1,7),(0,4),(-5,6),(-3,3),(-8,4),(-6,1))
    c.poly("russet",(-8,-4),(-4,-3),(-5,-5),(1,-4),(5,-3),(7,-1),(7,2),(4,4),(-1,5),(0,2),(-5,4),(-3,1),(-7,2))
    c.poly("cream",(-6,-3),(-1,-3),(3,-2),(7,-1),(6,1),(4,2),(3,4),(-1,5),(1,2),(-4,3),(-2,1),(-6,1),(-3,-1))
    c.line("tan",(-4,-4),(-1,-3),(4,-3))
    c.poly("ink",(1,-2),(6,-1),(6,1),(3,2),(1,0))
    if not sleep:
        c.line("fire",(2,-1),(3,0),(5,0));c.dot("hot",4,-1)
    else:c.line("buff",(1,-1),(3,0),(5,0))
    c.line("ivory",(-1,-3),(2,-3),(6,-2))
    c.poly("bronze",(7,-1),(10,0),(12,1),(13,3),(12,5),(11,6),(11,3),(9,2),(6,2))
    c.poly("gold",(7,-1),(10,0),(12,2),(12,3),(11,2),(8,1),(6,1))
    c.line("sun",(7,-1),(9,-1),(11,1));c.dot("brown",8,0)
    c.map=local(0,0,0)
def folded(c,shift=0):
    c.poly("ink",(44,20+shift),(39,19+shift),(32,22+shift),(28,27),(23,34),(21,38),(25,36),(23,39),(28,37),(27,39),(35,36),(40,32),(44,27))
    c.poly("brown",(43,21+shift),(38,21+shift),(33,23),(28,29),(23,36),(29,33),(26,37),(32,35),(30,37),(36,34),(41,29))
    for j in range(3):
        x=27+3*j;y=34+j%2
        c.line("dark",(37+j,25),(x+3,y-1),(x-2,y+3))
        c.line("gold",(x,y),(x+1,y+1))
    c.poly("russet",(42,21+shift),(37,21+shift),(32,24),(29,29),(33,28),(31,31),(36,28),(36,29),(41,25))
    c.line("copper",(32,25),(36,22+shift),(40,21+shift));c.line("tan",(36,24),(38,23))

def frame(action,i):
    c=Cell()
    if action in ("perched","asleep"):
        asleep=action=="asleep"
        base=local(38,29+int(asleep),-51 if not asleep else -41)
        # Shortened, folded fan clears the perch.
        c.map=base
        for off in (-2,1,3):
            c.poly("dark",(-5,off-2),(-18,off-1),(-20,off+1),(-15,off+3),(-6,off+2))
            c.line("brown",(-7,off),(-17,off+1))
        c.map=local(0,0,0)
        foot(c,(36,34),(33,43),"perch",True);foot(c,(41,34),(42,43),"perch")
        c.map=base;body(c)
        if asleep:
            c.map=local(0,0,0)
            c.poly("ink",(34,22),(36,19),(40,17),(45,18),(47,21),(47,24),(45,27),(41,28),(38,26),(35,26),(32,25))
            c.poly("russet",(34,23),(37,20),(41,18),(44,19),(46,21),(46,24),(43,26),(39,25))
            c.poly("cream",(34,23),(38,21),(42,21),(45,23),(45,25),(43,26),(40,24),(36,25))
            c.line("dark",(36,23),(38,23),(39,22));c.line("sand",(36,22),(38,21))
            c.poly("gold",(35,23),(34,25),(32,26),(32,24));folded(c,3)
        else:
            head(c,(44,17-i),-4+i*4);folded(c,-i)
        return c.finish()
    data={
        "fly":[("high",40,25,-7,-5,2),("drive",40,24,-6,-4,2),("low",40,22,-5,-3,1),("return",40,24,-8,-6,1)],
        "glide":[("glide",40,24,-6,-3,0),("flex",40,24,-6,-3,0)],
        "wind_up":[("check",40,24,-17,-14,4),("tuck",40,23,10,15,2)],
        "dive":[("stoop",41,22,40,35,-1),("tight",41,23,52,47,-1)],
        "gust":[("gust_up",39,26,-14,-8,4),("gust_down",40,20,-5,-1,5)],
        "rock_drop":[("drop",40,22,-12,6,4)]}
    stage,x,y,pitch,ha,fan=data[action][i]
    base=local(x,y,pitch);wing(c,stage,base(3,-4),True)
    c.map=base;tail(c,fan);c.map=local(0,0,0)
    drop=action=="rock_drop";kind="drop" if drop else "tuck"
    for far in (True,False):
        u,v=(5,5) if far else (0,6)
        src=base(u,v);heel=base(u+(2 if drop else -4),v+(6 if drop else 5))
        foot(c,tuple(round(n) for n in src),tuple(round(n) for n in heel),kind,far)
    c.map=base;body(c)
    head(c,base(12,-5),ha)
    wing(c,stage,base(0,-3),False)
    return c.finish()
