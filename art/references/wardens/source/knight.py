"""Fallen Knight. Native pixel geometry, drawn from the far side to the near side."""
from math import cos, radians, sin
from PIL import Image, ImageDraw


class Surface:
    def __init__(self):
        self.im=Image.new("L",(72,72));self.d=ImageDraw.Draw(self.im)
    def points(self,pts):
        return [(x+12,y+12) for x,y in pts]
    def poly(self,color,*pts):
        self.d.polygon(self.points(pts),fill=color)
    def line(self,color,*pts,w=1):
        self.d.line(self.points(pts),fill=color,width=w)
    def dot(self,color,pt):
        self.d.point(self.points([pt]),fill=color)
    def finish(self):
        x,y,r,b=self.im.getbbox()
        assert 12<=x<r<=60 and 12<=y<b<=60,(x-12,y-12,r-12,b-12)
        return self.im.crop((12,12,60,60))

def leg(c,hip,knee,heel,far=False):
    x,y=heel
    c.line(1,hip,knee,(x,y-2),w=5)
    c.line(3 if far else 6,hip,knee,(x,y-2),w=3)
    kx,ky=knee
    c.poly(6 if far else 7,(kx-2,ky-2),(kx,ky-3),(kx+2,ky-1),(kx+1,ky+1),(kx-1,ky+1))
    c.line(7 if far else 8,(kx-1,ky-2),(kx+1,ky-2))
    c.line(6 if far else 7,(kx,ky+1),(x,y-3))
    c.poly(1,(x-2,y-3),(x+1,y-3),(x+2,y-2),(x+4,y-1),(x+4,y),(x-2,y))
    c.line(6 if far else 7,(x-1,y-2),(x,y-2),(x+2,y-1))
    c.dot(7 if far else 8,(x,y-2))

def torso(c,neck,hip,tail):
    x,y=neck;hx,hy=hip;tx,ty=tail
    # Split rear mantle and short tabard; ragged hems show through the plate.
    c.poly(1,(x-5,y-1),(x,y),(hx-1,hy+1),(tx+5,ty+1),(tx+4,ty-1),
           (tx,ty),(tx+1,ty-3),(tx-2,ty-2),(tx+1,ty-6))
    c.poly(3,(x-5,y),(x-1,y),(hx-2,hy),(tx+4,ty-1),(tx+4,ty-3),
           (tx+1,ty-1),(tx+2,ty-5),(tx,ty-4))
    c.poly(4,(x-5,y+1),(x-3,y+1),(tx+2,ty-4),(tx+1,ty-4))
    c.line(5,(x-5,y+1),(x-6,y+3))
    c.poly(1,(x-4,y-1),(x+2,y-1),(x+5,y+1),(x+5,y+4),(hx+4,hy),
           (hx+4,hy+4),(hx+2,hy+6),(hx,hy+4),(hx-3,hy+5),(hx-5,hy+3),(hx-4,hy-1),(x-5,y+2))
    c.poly(6,(x-3,y),(x+3,y),(x+4,y+2),(x+2,y+5),(hx+3,hy),(hx-3,hy),(x-4,y+3))
    c.poly(7,(x-2,y),(x+3,y),(x+4,y+2),(x,y+4),(x-3,y+3))
    c.line(8,(x-1,y+1),(x+2,y+1),(x+3,y+2))
    c.line(12,(x-2,y+4),(x+1,y+5),(x+3,y+4))
    c.poly(3,(hx-3,hy),(hx+3,hy),(hx+3,hy+4),(hx+1,hy+4),(hx,hy+3),(hx-3,hy+4))
    c.poly(4,(hx-1,hy+1),(hx+2,hy+1),(hx+2,hy+4),(hx,hy+3))
    c.line(13,(hx+1,hy+2),(hx+1,hy+3))
    c.line(1,(hx-3,hy),(hx+3,hy));c.line(12,(hx-2,hy),(hx+1,hy));c.dot(14,(hx+2,hy))

def helm(c,x,y,tilt=0,dark=False,howl=False):
    # Tilt drops the nose as the helm bows. The crest, stepped visor and flared
    # neck guard together give an enclosed helm rather than an exposed skull.
    def q(a,b):return x+a,y+b+round(max(0,a)*tilt/6)
    def p(color,*pts):c.poly(color,*[q(*pt) for pt in pts])
    def line(color,*pts):c.line(color,*[q(*pt) for pt in pts])
    p(1,(-8,-9),(-6,-12),(-2,-12),(1,-11),(2,-9),(-1,-7),(-4,-8),(-7,-7),(-9,-6))
    p(3,(-7,-9),(-5,-11),(-2,-11),(0,-10),(-2,-8),(-4,-9),(-7,-8))
    line(5,(-6,-10),(-4,-11),(-2,-11))
    p(1,(-4,-8),(-2,-10),(1,-10),(4,-8),(5,-5),(6,-4),(5,-2),(3,0),(0,1),(-4,-1),(-5,-4))
    p(6,(-3,-8),(-1,-9),(1,-9),(3,-7),(4,-5),(4,-3),(2,0),(-1,-1),(-3,-3),(-4,-5))
    p(7,(-3,-7),(-1,-9),(1,-9),(3,-7),(4,-6),(0,-6),(-3,-5))
    line(8,(-2,-7),(0,-8),(1,-8))
    p(2,(-1,-6),(3,-6),(5,-5),(5,-4),(2,-3),(0,-3))
    line(12,(-2,-6),(1,-7),(4,-6));line(13,(1,-7),(3,-7))
    if not dark:
        line(16,(1,-5),(3,-5));c.dot(17,q(3,-5))
    p(7,(0,-3),(2,-4),(5,-4),(4,-2),(2,-1),(0,0))
    line(8,(2,-3),(4,-4));c.dot(6,q(2,-2))
    if howl:
        p(2,(1,-2),(4,-3),(5,-2),(3,0),(1,0));c.dot(11,q(3,-2))
    c.dot(13,q(-2,-4))

def kite(c,center,ang=0,dark=False):
    x,y=center;co,si=cos(radians(ang)),sin(radians(ang))
    def q(a,b):return (x+round(a*co-b*si),y+round(a*si+b*co))
    def p(col,*pts):c.poly(col,*[q(*pt) for pt in pts])
    def l(col,*pts):c.line(col,*[q(*pt) for pt in pts])
    p(1,(-5,-7),(-2,-8),(3,-7),(6,-5),(5,1),(3,5),(0,8),(-4,4),(-6,0))
    p(12,(-4,-6),(-2,-7),(3,-6),(5,-5),(4,1),(2,5),(0,6),(-3,3),(-5,0))
    p(6,(-3,-5),(-1,-6),(3,-5),(4,-4),(3,1),(1,4),(0,5),(-2,2),(-4,0))
    p(7,(-3,-4),(-1,-5),(0,-5),(0,3),(-1,3),(-3,0))
    l(14,(-4,-6),(-2,-7),(1,-6));l(13,(4,-4),(3,1),(1,5))
    # A broken tower sigil. One bright accent edge sits above the lower point.
    l(9 if dark else 15,(-2,-1),(0,1),(2,-1))
    l(10 if dark else 16,(-2,-2),(0,0),(2,-2));l(10 if dark else 16,(0,-3),(0,2))
    c.dot(11 if dark else 17,q(0,-2))

def weapon(c,grip,angle,dark=False):
    x,y=grip;co,si=cos(radians(angle)),sin(radians(angle))
    def q(d,w=0):return x+round(d*si+w*co),y+round(-d*co+w*si)
    c.line(1,q(-4),q(2),w=3);c.line(12,q(-3),q(1));c.dot(14,q(-4))
    c.poly(1,q(2,-2),q(12,-2),q(17),q(12,1),q(2,2))
    c.poly(7,q(3,-1),q(12,-1),q(15),q(11,1),q(3,1))
    c.line(8,q(3),q(13),q(15))
    c.line(7 if dark else 15,q(4,-1),q(11,-1))
    c.line(8 if dark else 16,q(6,-1),q(12,-1));c.dot(8 if dark else 17,q(12,-1))
    c.line(1,q(1,-4),q(2,-2),q(2,2),q(1,4),w=2)
    c.line(13,q(1,-3),q(2,-1),q(2,1),q(1,3));c.dot(14,q(2,-2))

def arm(c,shoulder,elbow,hand,far=False,fingers=False):
    x,y=shoulder
    c.line(1,shoulder,elbow,hand,w=4)
    c.line(3 if far else 6,shoulder,elbow,w=3);c.line(6 if far else 7,elbow,hand,w=2)
    c.poly(1,(x-4,y),(x-2,y-3),(x+1,y-3),(x+3,y-1),(x+4,y+1),(x+1,y+3),(x-3,y+2))
    c.poly(6,(x-3,y),(x-1,y-2),(x+1,y-2),(x+3,y),(x+2,y+1),(x-2,y+1))
    c.line(7 if far else 8,(x-2,y),(x-1,y-1),(x+1,y-1))
    c.line(12,(x-2,y+2),(x+1,y+2));c.dot(13,(x+2,y+1))
    x,y=hand
    c.poly(1,(x-1,y-2),(x+1,y-2),(x+2,y),(x+1,y+2),(x-1,y+1))
    c.line(9 if far else 10,(x,y-1),(x+1,y));c.dot(10 if far else 11,(x,y-1))
    if fingers:
        c.line(10,(x-1,y),(x-2,y-2),(x-2,y-3));c.line(11,(x+1,y-1),(x+2,y-3))

def stance(a,i):
    p=dict(neck=(22,26),hip=(21,35),head=(22,26),tilt=0,tail=(12,38),
           farleg=((17,40),(17,47)),leg=((25,40),(25,47)),shield=(30,32),roll=4,
           elbow=(16,31),hand=(15,34),angle=-21)
    if a=="idle" and i:p.update(neck=(22,25),head=(22,25),shield=(30,31),hand=(15,33),angle=-16)
    elif a=="walk":
        p.update(farleg=[((23,40),(25,47)),((20,40),(20,47)),((17,40),(14,47)),((17,39),(17,44))][i],
                 leg=[((18,40),(15,47)),((17,39),(18,44)),((24,40),(27,47)),((22,41),(22,47))][i],
                 neck=(22,26+i%2),head=(22,26+i%2),hip=(21,35+i%2),shield=(30,31+i%2),
                 tail=(10+i%3,37+i%2),hand=[(15,33),(16,34),(18,33),(16,32)][i],angle=[-35,-27,-13,-19][i])
    elif a in ("charge_wind_up","charge"):
        j=i if a=="charge" else 4
        p.update(neck=[(24,29),(25,28),(24,30),(23,29),(21,30)][j],head=[(25,29),(26,28),(25,30),(24,29),(22,30)][j],tilt=1,
                 hip=[(19,35),(21,34),(21,36),(19,35),(20,36)][j],tail=[(7,34),(6,32),(7,35),(7,34),(12,39)][j],
                 shield=[(35,29),(36,29),(36,31),(34,30),(31,27)][j],roll=[-12,-14,-9,-13,-7][j],
                 farleg=[((18,40),(12,45)),((17,37),(14,42)),((23,41),(27,47)),((23,39),(20,45)),((18,41),(16,47))][j],
                 leg=[((27,40),(29,47)),((25,41),(23,47)),((15,39),(11,44)),((14,41),(11,47)),((26,40),(27,47))][j],
                 elbow=(17,30),hand=[(17,32),(16,31),(17,32),(16,32),(16,32)][j],angle=[-66,-63,-69,-58,-36][j])
    elif a in ("slam_wind_up","slam","roar"):
        j=0 if a=="slam_wind_up" else 3 if a=="roar" else i+1
        p.update(neck=[(20,25),(23,27),(23,31),(22,25)][j],head=[(20,25),(24,27),(25,31),(22,24)][j],tilt=[0,0,2,-2][j],
                 hip=[(20,35),(22,35),(20,36),(21,35)][j],tail=[(11,38),(9,37),(8,37),(10,37)][j],
                 farleg=((16,40),(14,47)),leg=((27,40),(27,47)),shield=[(27,34),(26,32),(22,34),(29,34)][j],roll=[6,-16,-23,12][j],
                 elbow=[(14,22),(24,21),(28,31),(15,23)][j],hand=[(17,15),(30,20),(31,35),(14,18)][j],angle=[-57,50,135,11][j])
    elif a=="summon":
        p.update(neck=(22,26-i),head=(22,26-i),tilt=-1,shield=(15,30),roll=13,
                 elbow=(28,30),hand=(34,30),angle=180,tail=(11,38),free=[((16,25),(11,21)),((15,22),(12,16))][i])
    elif a=="recover":
        p.update(neck=(23,29),head=(24,29),hip=(21,36),tilt=2,elbow=(23,33),hand=(26,34),
                 angle=120,shield=(28,35),roll=10,tail=(13,40))
    elif a in ("kneeling","rising","death"):
        if a=="death" and i==0:
            p.update(neck=(19,28),head=(19,28),hip=(21,36),tilt=-2,roll=21,shield=(30,35),
                     elbow=(14,30),hand=(12,31),angle=-17,farleg=((16,42),(15,47)),leg=((27,40),(28,46)))
        else:
            j=0 if a=="kneeling" or a=="death" else 1+i
            p.update(neck=[(21,34),(21,31),(22,28)][j],head=[(22,34),(22,31),(22,28)][j],hip=[(19,40),(20,39),(21,37)][j],
                     tilt=[2,1,0][j],farleg=[((21,45),(15,47)),((19,44),(15,47)),((18,41),(16,47))][j],
                     leg=[((26,38),(27,47)),((26,39),(27,47)),((25,39),(26,47))][j],
                     shield=[(28,38),(29,36),(30,34)][j],roll=[15,8,5][j],tail=[(10,44),(10,42),(11,40)][j],
                     elbow=[(24,35),(24,33),(21,31)][j],hand=[(32,30),(31,30),(22,32)][j],angle=[180,165,-25][j])
            if a=="death":p.update(hand=(17,36),elbow=(17,36),angle=-48,shield=(30,39),roll=40)
    return p

def collapsed(c,released):
    # Armor remains in a terminal heap as one discrete light separates from the visor.
    leg(c,(19,43),(13,43),(9,46),True);leg(c,(18,42),(13,40),(7,45))
    c.poly(1,(9,42),(14,38),(20,38),(25,40),(28,44),(25,47),(13,47),(8,45))
    c.poly(3,(10,44),(14,39),(19,39),(24,41),(24,45),(15,46))
    c.line(4,(11,44),(16,42),(19,42))
    kite(c,(22,41),70,dark=released)
    helm(c,30,45,tilt=2,dark=released)
    weapon(c,(24,43),87,dark=released)
    c.line(1,(23,43),(27,44),(30,46),w=3);c.line(10,(24,43),(26,44),(29,45))
    if released:
        c.poly(15,(28,24),(30,20),(31,18),(32,21),(34,20),(33,24),(31,26),(29,29),(29,26))
        c.line(16,(29,25),(31,23),(32,21));c.line(17,(30,25),(31,23))

def render(action,i):
    c=Surface()
    if action=="death" and i>=2:
        collapsed(c,i==3);return c.finish()
    p=stance(action,i);nx,ny=p["neck"];hx,hy=p["hip"]
    leg(c,(hx-2,hy),*p["farleg"],True)
    torso(c,p["neck"],p["hip"],p["tail"])
    leg(c,(hx+1,hy+1),*p["leg"])
    # Keep the heraldic edge and chest silver separate from the near gauntlet.
    if action=="summon":
        kite(c,p["shield"],p["roll"]);arm(c,(nx-2,ny+1),*p["free"],far=True,fingers=True)
    else:
        sx,sy=p["shield"]
        arm(c,(nx+1,ny+1),(nx+4,ny+3),(sx,sy),far=True)
    helm(c,*p["head"],p["tilt"],howl=action=="roar")
    if action!="summon":kite(c,p["shield"],p["roll"])
    weapon(c,p["hand"],p["angle"])
    arm(c,(nx-3,ny+1),p["elbow"],p["hand"])
    return c.finish()


