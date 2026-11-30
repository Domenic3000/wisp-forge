"""Sentinel. The pose paths and integer clusters below are authored at native size."""
from math import cos, sin, radians
from PIL import Image, ImageDraw


class Surface:
    def __init__(self):
        self.image = Image.new("L", (64, 64))
        self.draw = ImageDraw.Draw(self.image)

    def polygon(self, color, points, outline=None):
        self.draw.polygon([(x+8, y+8) for x,y in points], fill=color, outline=outline)

    def line(self, color, points, width=1):
        self.draw.line([(x+8,y+8) for x,y in points],fill=color,width=width)

    def dot(self,color,x,y):
        self.draw.point((x+8,y+8),fill=color)

    def stamp(self, x, y, rows):
        keys = ".123456789abcdefgh"
        for j,row in enumerate(rows):
            for i,char in enumerate(row):
                if char!=".":
                    self.dot(keys.index(char),x+i,y+j)

    def finish(self):
        l,t,r,b=self.image.getbbox()
        assert min(l,t)>=8 and max(r,b)<=56, (l-8,t-8,r-8,b-8)
        return self.image.crop((8,8,56,56))


def helmed_head(s,x,y,dim=False):
    # The helmet's swept-back crown, wedge nose and extended bevor stand out in profile.
    s.stamp(x-7,y-8,[
        "...111111....","..16788771...","11677887761..","167767778761.",
        "176677776681.","1166.........",
    ])
    s.polygon(6,[(x-6,y-4),(x+1,y-6),(x+5,y-4),(x+6,y-2),(x+3,y-2),(x+4,y+1),
                 (x+1,y+3),(x-2,y+2),(x-4,y),(x-6,y+1)],1)
    s.polygon(2,[(x-3,y-2),(x+3,y-4),(x+4,y-3),(x+3,y),(x+1,y+1),(x-2,y+1)])
    s.line(8,[(x-4,y-3),(x-1,y-4),(x+2,y-5),(x+4,y-4)])
    s.line(7,[(x-5,y-2),(x-4,y),(x-3,y+1)])
    s.line(13,[(x,y+2),(x+2,y+1),(x+3,y)])
    s.dot(8,x-2,y-3)
    if not dim:
        s.line(16,[(x-1,y-1),(x,y-1)]);s.dot(17,x+2,y-2)


def armor(s,h,k,f,near):
    t,bright=(7,8) if near else (6,7)
    toe,base=f
    s.line(1,[h,k,(toe,base-2)],width=5)
    s.line(3,[h,k,(toe,base-2)],width=3)
    hx,hy=h;kx,ky=k
    s.polygon(t,[(hx-2,hy),(hx+2,hy),(kx+2,ky-1),(kx,ky+1),(kx-2,ky)],1)
    s.line(bright,[(hx+1,hy+1),(kx+1,ky-1)])
    s.polygon(t,[(kx-2,ky),(kx,ky-2),(kx+2,ky-1),(kx+2,ky),(kx,ky+2),(kx-2,ky+1)],1)
    s.dot(bright,kx+1,ky-1)
    s.line(t,[(kx,ky+2),(toe,base-2)],width=2)
    s.line(bright,[(toe,base-3),(toe,base-2)])
    s.polygon(t,[(toe-2,base-2),(toe+1,base-2),(toe+3,base-1),(toe+4,base),
                 (toe-2,base)],1)
    s.line(bright,[(toe,base-1),(toe+2,base-1)])


def pole(s,g,angle,extinct=False):
    """One rigid asymmetric halberd: back spike, crescent axe, long central point."""
    a=radians(angle);co,si=cos(a),sin(a)
    def at(u,v=0):return g[0]+round(u*co-v*si),g[1]+round(u*si+v*co)
    def polygon(col,*points,edge=None):s.polygon(col,[at(*p) for p in points],edge)
    def line(col,*points,width=1):s.line(col,[at(*p) for p in points],width)
    line(1,(-15,0),(12,0),width=3);line(12,(-14,0),(11,0))
    line(13,(-11,0),(-7,0));line(14,(3,0),(7,0))
    line(7,(-15,-1),(-15,1))
    polygon(7,(8,0),(10,-2),(12,-4),(12,-2),(10,0),(14,-1),(17,0),(12,1),
            (11,2),(12,4),(14,5),(15,5),(14,6),(10,6),(7,5),(6,3),(7,2),(8,3),(9,2),edge=1)
    line(8,(10,-1),(14,0),(16,0));line(8,(8,3),(10,4),(12,4))
    line(8 if extinct else 16,(7,4),(10,5),(13,5))
    s.dot(8 if extinct else 17,*at(12,5))
    line(12,(7,-1),(7,1));s.dot(14,*at(7,0))
    return at


def gauntlet(s,h,near=True):
    x,y=h
    s.stamp(x-1,y-1,[".c1","ab1","691"] if near else [".61","9a1","691"])


def arm(s,root,elbow,hand,near=True):
    s.line(1,[root,elbow,hand],width=4)
    s.line(6 if near else 3,[root,elbow,hand],width=2)
    s.line(10 if near else 9,[elbow,hand])
    x,y=elbow;s.line(8 if near else 7,[(x-1,y),(x,y-1),(x+1,y)])
    gauntlet(s,hand,near)


def body(s,x,y,v,flap):
    # Neck point x,y. A separate narrow tabard crosses the overlapping waist lames.
    k=1 if v else 0
    s.polygon(3,[(x-5,y),(x,y),(x-1,y+11-k),(x-5,y+14-k),(x-6,y+11-k),
                  (x-9+flap,y+13-k),(x-8+flap,y+7),(x-6,y+4)],1)
    s.line(4,[(x-5,y+2),(x-6,y+7),(x-7+flap,y+10)])
    s.polygon(7,[(x-5,y),(x-1,y-2),(x+3,y-1),(x+5,y+1),(x+4,y+5),
                 (x+2,y+7-k),(x+4,y+10-k),(x+1,y+12-k),(x-2,y+9-k),
                 (x-5,y+11-k),(x-6,y+9-k),(x-4,y+5)],1)
    s.polygon(6,[(x-4,y+1),(x,y+1),(x+2,y+4),(x+1,y+6),(x-3,y+6)])
    s.line(8,[(x-2,y),(x+1,y),(x+3,y+1),(x+3,y+3)])
    s.line(13,[(x-4,y+5),(x,y+6),(x+3,y+5)])
    s.line(8,[(x-3,y+7-k),(x-1,y+8-k),(x+2,y+7-k)])
    s.polygon(4,[(x-1,y+2),(x+1,y+1),(x+2,y+5),(x+1,y+9-k),
                 (x+2,y+12-k),(x,y+14-k),(x-2,y+11-k),(x-1,y+7-k)],3)
    s.line(5,[(x,y+3),(x,y+6)]);s.dot(14,x+1,y+7-k)
    s.line(15,[(x,y+9-k),(x+1,y+10-k),(x,y+11-k)])


def corpse(s,departed):
    # Fallen pole behind the body, booted shins on the left, helmet turned to the right.
    pole(s,(23,41),-6,extinct=departed)
    armor(s,(21,43),(15,40),(11,46),False)
    armor(s,(21,44),(16,45),(12,47),True)
    s.polygon(4,[(16,45),(21,40),(28,39),(32,42),(29,45),(23,46),(18,47)],1)
    s.polygon(7,[(19,43),(23,40),(28,40),(31,42),(27,45),(22,45)],1)
    s.line(8,[(22,42),(25,41),(27,41)])
    s.line(13,[(21,43),(23,44),(26,44)])
    helmed_head(s,32,44,dim=departed)
    arm(s,(26,42),(30,45),(34,45))
    if departed:
        s.stamp(27,23,["....g.","...fg.","..fgh.","..ghg.",".ghhg.",".gghf.","..ggf.","...gf.","...f.."])


def render(action,i):
    s=Surface()
    if action=="death" and i>=2:
        corpse(s,i==3);return s.finish()
    # Baseline remains y=47; the leap and its tucked feet leave the ground together.
    x,y=23,24
    head_delta=0;far=((20,39),(18,47));near=((25,40),(25,47));flap=0
    elbow1,elbow2=(25,28),(21,30)
    grip=(30,29);angle=-74;special=None;tilt=0
    if action=="idle" and i:
        head_delta=-1;elbow2=(21,29);grip=(30,28);flap=-1
    if action=="walk":
        far=[((23,40),(26,47)),((21,40),(22,47)),((20,39),(16,47)),((20,37),(18,44))][i]
        near=[((21,39),(17,47)),((21,37),(18,44)),((26,40),(28,47)),((24,40),(23,47))][i]
        y+=i%2;angle=[-72,-70,-75,-77][i];grip=(30,28+i%2);flap=[-1,0,1,0][i]
    if action=="thrust_wind_up":
        x,y=20,26;far=((18,40),(16,47));near=((23,40),(26,47))
        grip=(22,29);angle=-18;elbow1=(24,30);elbow2=(15,32);flap=-1
    if action=="thrust":
        x,y=[(24,26),(27,27)][i];grip=[(27,28),(30,29)][i];angle=[-7,0][i]
        far=[((19,40),(14,47)),((18,40),(12,47))][i];near=[((28,40),(29,47)),((31,39),(31,47))][i]
        elbow1=(x+5,y+3);elbow2=(x-5,y+5);head_delta=1;flap=-3
    if action=="leap_wind_up":
        x,y=22,30;head_delta=1;near=((29,40),(26,47));far=((18,39),(17,47))
        grip=(28,33);angle=-57;flap=-2;elbow1=(25,31);elbow2=(19,33);tilt=1
    if action=="leap":
        x,y=23,17;far=((15,30),(18,36));near=((29,31),(27,38))
        grip=(26,19);angle=32;elbow1=(26,19);elbow2=(19,19);flap=-2
    if action=="landing_slam":
        x,y=24,29;head_delta=2;far=((17,40),(13,47));near=((30,40),(30,47))
        grip=(28,31);angle=52;elbow1=(28,33);elbow2=(20,31);flap=-4;tilt=1
    if action=="spear_throw_wind_up":
        x,y=21,25;grip=(14,31);angle=-93;far=((17,40),(15,47));near=((25,40),(27,47))
        special=((18,30),grip,(12,21),(17,17));flap=-1
    if action=="throw":
        x,y=25,26;head_delta=1;near=((30,39),(29,47));far=((18,40),(14,47));flap=-3
        grip=(16,32);angle=-95;special=((19,30),grip,(32,25),(38,22))
    if action=="summon":
        x,y=22,25-i;grip=(32,32);angle=-90;flap=i-1
        special=((29,30),(32,31),(13,21-i),(10-i,16-2*i))
    if action=="recover":
        x,y=22,26;grip=(27,31);angle=-51;head_delta=1;elbow2=(18,31)
    if action=="kneeling" or action=="rising" or (action=="death" and i==1):
        stage=0 if action!="rising" else i+1
        y=[32,30,27][stage];x=22;head_delta=[2,1,1][stage];tilt=1
        far=[((18,45),(13,47)),((18,43),(14,47)),((19,40),(16,47))][stage]
        near=[((29,41),(28,47)),((28,39),(27,47)),((27,39),(26,47))][stage]
        grip=(30,32);angle=-90;elbow1=(27,y+3);elbow2=(22,y+4)
        if action=="death":grip=(24,33);angle=19;head_delta=1;flap=-2
    if action=="death" and i==0:
        x,y=19,25;head_delta=-1;far=((17,40),(16,47));near=((25,40),(28,47))
        grip=(26,29);angle=-42;flap=0
    torso_short=tilt or y>26
    hip_y=min(y+10,40)
    armor(s,(x-2,hip_y),*far,False);armor(s,(x+1,hip_y),*near,True)
    co,si=cos(radians(angle)),sin(radians(angle))
    h1=(grip[0]+round(4*co),grip[1]+round(4*si))
    h2=(grip[0]-round(4*co),grip[1]-round(4*si))
    if special:elbow1,h1,elbow2,h2=special
    throwing=action in ("throw","spear_throw_wind_up")
    if throwing:pole(s,grip,angle)
    arm(s,(x+1,y+1),elbow1,h1,False)
    body(s,x,y,torso_short,flap)
    helmed_head(s,x+head_delta,y-2+int(tilt))
    s.polygon(7,[(x-6,y+1),(x-4,y-1),(x-1,y-1),(x+1,y+2),(x-1,y+4),(x-5,y+4),(x-7,y+3)],1)
    s.line(8,[(x-5,y+1),(x-4,y),(x-2,y)]);s.line(13,[(x-6,y+3),(x-3,y+3)])
    arm(s,(x-3,y+3),elbow2,h2)
    if not throwing:
        pole(s,grip,angle)
        # Partial metal knuckles cross the shaft so both hands actually grip it.
        gauntlet(s,h1,False)
        if action!="summon":gauntlet(s,h2)
    if action=="spear_throw_wind_up":
        # The far arm supports the halberd; the near hand cocks a narrower javelin.
        s.line(1,[(7,20),(32,14)],width=2);s.line(13,[(7,20),(32,14)])
        s.polygon(7,[(29,14),(34,13),(32,15),(29,16)],1)
        s.line(16,[(30,15),(33,14)]);gauntlet(s,h2)
    if action=="summon":
        j,k=h2;s.dot(16,j-1,k-1);s.dot(17,j,k-1)
    return s.finish()
