"""The Choir keeper, authored on its palette-ID grid. All points are body-local pixels."""
from math import cos, sin, radians
from PIL import Image, ImageDraw

# Semantic slots. ID zero is the empty cell.
INK, VOID, CD, CM, CL, AD, AM, AL, BD, BM, BL, TD, TM, TL, XD, XM, XL = range(1,18)

class Brush:
    """Overscan catches stray fingertips, hems and staff tips at export."""
    def __init__(self):
        self.im=Image.new("L",(64,64))
        self.d=ImageDraw.Draw(self.im)
    def points(self,pts):return [(round(x)+8,round(y)+8) for x,y in pts]
    def p(self,col,*pts):self.d.polygon(self.points(pts),fill=col)
    def l(self,col,*pts,w=1):self.d.line(self.points(pts),fill=col,width=w)
    def dot(self,col,x,y):self.d.point((x+8,y+8),fill=col)
    def finish(self):
        box=self.im.getbbox()
        assert box and box[0]>=8 and box[1]>=8 and box[2]<=56 and box[3]<=56,box
        return self.im.crop((8,8,56,56))

def hood(c,x,y,bow,glow=True):
    """Pointed choir cowl with swept-back tip and a single open profile."""
    def q(a,b):return x+a,y+b+round(bow*max(0,min(1,(a+2)/7)))
    def poly(col,*ps):c.p(col,*[q(*p) for p in ps])
    def line(col,*ps):c.l(col,*[q(*p) for p in ps])
    poly(INK,(-7,2),(-6,-5),(-6,-9),(-3,-7),(0,-6),(3,-5),(5,-2),(6,0),(4,0),(5,3),(3,5),(0,5),(-2,6),(-7,4))
    poly(CD,(-6,3),(-5,-4),(-5,-7),(-2,-5),(1,-4),(4,-2),(5,-1),(2,0),(0,3),(-1,5),(-4,4))
    poly(CM,(-6,2),(-4,-4),(-5,-7),(-1,-4),(2,-4),(4,-2),(1,-2),(-1,-1),(-4,4))
    line(CL,(-5,-6),(-2,-4),(0,-4));line(TD,(-4,4),(-1,0),(2,-2),(4,-1))
    line(TM,(-3,3),(-1,0),(2,-2));line(TL,(1,-1),(3,-2))
    poly(VOID,(-1,1),(2,-1),(4,0),(4,2),(2,4),(-1,4))
    if glow:
        line(XM,(0,1),(1,1));c.dot(XL,*q(3,0))
    c.dot(BD,*q(1,4));c.dot(BM,*q(2,3))

def shoe(c,x,y,near):
    c.p(INK,(x-1,y-5),(x+1,y-4),(x+1,y-2),(x+3,y-1),(x+3,y),(x-2,y),(x-2,y-2))
    c.p(AM if near else AD,(x-1,y-4),(x,y-3),(x,y-2),(x+2,y-1),(x-1,y-1))
    c.dot(BM if near else BD,x,y-3)

def vestments(c,nx,ny,hem,bottom,sway,flare,lit):
    """Shoulders, slender fitted yoke, divided outer robe and front stole."""
    spread=6+flare
    left,right=hem-spread,hem+5
    c.p(INK,(nx-3,ny-1),(nx+2,ny-1),(nx+5,ny+1),(nx+3,ny+6),(right-2,bottom-8),
        (right+1,bottom-3),(right+2,bottom-1),(right-1,bottom),(hem+2,bottom-1),
        (hem,bottom-3),(hem-2,bottom),(hem-4,bottom-1),(left-3,bottom),(left-1,bottom-4),
        (left+1,bottom-10),(nx-6,ny+3))
    c.p(CD,(nx-3,ny),(nx+2,ny),(nx+4,ny+1),(nx+2,ny+6),(right-3,bottom-8),
        (right,bottom-2),(hem+2,bottom-2),(hem,bottom-5),(hem-3,bottom-1),(hem-5,bottom-2),
        (left-1,bottom-1),(left+2,bottom-8),(nx-5,ny+3))
    c.p(CM,(nx-4,ny+1),(nx+1,ny),(nx+2,ny+3),(nx,ny+6),(hem,bottom-6),
        (hem-3,bottom-2),(hem-5,bottom-3),(left,bottom-2),(left+2,bottom-5),
        (hem-3,bottom-8),(nx-4,ny+4))
    c.l(CL,(nx-3,ny+2),(nx-1,ny+5),(hem-3,bottom-6),(left+1,bottom-3))
    # Distinct long metal-edged sash on the front; woven chevron and a single chime.
    c.p(TD,(nx+1,ny+2),(nx+3,ny+1),(nx+2,ny+6),(right,bottom-4),
        (right+1,bottom-2),(right-2,bottom),(hem+1,bottom-2),(hem,bottom-6),(nx,ny+6))
    c.p(CM,(nx+1,ny+4),(nx+2,ny+5),(right-1,bottom-4),(right,bottom-2),
        (right-2,bottom-1),(hem+2,bottom-3))
    c.l(TM,(hem+1,bottom-5),(hem+2,bottom-3),(right,bottom-4))
    # Three unequal pipes in the embroidered Choir device.
    if bottom-ny>=13:
        c.l(BD,(nx,ny+6),(nx,ny+9))
        c.l(BM,(nx+1,ny+5),(nx+1,ny+9))
        c.l(TM,(nx+3,ny+7),(nx+3,ny+9))
    c.l(XM if lit else XD,(hem+1,bottom-7),(hem+2,bottom-6),(right-2,bottom-7))
    c.dot(TL,right-2,bottom-1)
    # Fan-shaped gorget, with a small dark gap under the jaw.
    c.p(INK,(nx-6,ny+1),(nx-4,ny-1),(nx-1,ny),(nx+2,ny-1),(nx+4,ny),(nx+3,ny+3),(nx,ny+4),(nx-3,ny+3))
    c.l(AM,(nx-5,ny+1),(nx-3,ny),(nx,ny+2),(nx+3,ny));c.l(AL,(nx-4,ny+1),(nx-3,ny+1))
    c.l(TM,(nx-2,ny+2),(nx,ny+3),(nx+2,ny+2));c.dot(XL if lit else XM,nx,ny+2)

def arm(c,shoulder,elbow,hand,near,opened):
    x,y=hand
    c.l(INK,shoulder,elbow,hand,w=4)
    c.l(AD,shoulder,elbow,hand,w=2)
    c.l(CM if near else CD,shoulder,elbow,w=3)
    c.l(CL if near else CM,shoulder,((shoulder[0]+elbow[0])//2,(shoulder[1]+elbow[1])//2))
    c.l(BM if near else BD,elbow,hand)
    c.dot(TM,*elbow)
    c.l(INK,(x-1,y+1),(x+1,y));c.dot(BL if near else BM,x,y)
    if opened:
        c.l(BM,(x-1,y),(x-2,y-2));c.l(BL,(x,y),(x+1,y-2));c.dot(BM,x+2,y-2)

def staff(c,grip,angle,hot=False,length=1):
    """Cracked tuning-fork standard: right prong breaks above the inscribed socket."""
    a=radians(angle);s=sin(a);v=cos(a)
    def q(along,side=0):return grip[0]+round(s*along+v*side),grip[1]+round(-v*along+s*side)
    c.l(INK,q(-11*length),q(8),w=3);c.l(TD,q(-10*length),q(8),w=2)
    c.l(TM,q(-9*length),q(-5*length));c.l(BM,q(3),q(8))
    c.l(INK,q(7,-2),q(9,-3),q(13,-3),w=3);c.l(INK,q(7,-1),q(8,2),q(10,2),w=3)
    c.l(TM,q(7,-2),q(9,-3),q(13,-3));c.dot(TL,*q(13,-3))
    c.l(AM,q(7,-1),q(8,2),q(10,2));c.dot(XL if hot else XM,*q(10,2))
    c.l(XD,q(7,-1),q(8,0),q(9,1));c.dot(XL if hot else XM,*q(8,0))
    c.l(TL,q(5,-1),q(5,1));c.dot(AD,*q(-11*length))

def mist(c,i,front):
    if not front:
        if i==0:
            c.l(XD,(14,39),(10,37),(8,34),(8,32),(10,31),(13,31));c.l(XM,(9,33),(10,32),(12,32))
            c.l(XD,(27,22),(32,21),(35,22),(36,24),(34,25))
        else:
            c.l(XD,(14,39),(9,38),(6,35),(6,32),(9,30),(14,30));c.l(XM,(7,34),(7,32),(10,31))
            c.l(XD,(27,20),(33,18),(38,19),(40,21),(40,24),(37,25));c.l(XM,(37,19),(39,20),(39,22))
    elif i==0:
        c.l(XD,(15,39),(21,39),(27,37),(33,37),(35,35));c.l(XM,(23,38),(27,37),(30,37))
    else:
        c.l(XD,(8,36),(15,37),(23,35),(28,32),(34,32),(37,30),(37,28))
        c.l(XM,(19,36),(23,35),(28,32),(32,32));c.dot(XL,28,32)

def wisp(c,x,y):
    c.p(XD,(x-3,y+1),(x-2,y-2),(x,y-4),(x+1,y-7),(x+2,y-5),(x+1,y-2),(x+3,y),(x+2,y+3),(x,y+5),(x-1,y+4))
    c.p(XM,(x-2,y),(x,y-2),(x+1,y-4),(x+1,y-1),(x+2,y+1),(x,y+3),(x-1,y+2))
    c.l(XL,(x,y),(x,y+2));c.dot(XM,x-2,y+7);c.dot(XD,x-3,y+9)

def collapsed(c,departed):
    # A vacant cowl and the fractured staff settle on the floor.
    staff(c,(28,44),87,False)
    shoe(c,12,47,False);shoe(c,16,47,True)
    c.p(INK,(9,45),(12,42),(16,42),(19,39),(23,40),(26,41),(28,44),(26,47),(17,47),(14,46),(10,47))
    c.p(CD,(11,45),(15,43),(19,40),(22,41),(25,42),(26,44),(25,46),(17,46),(14,45))
    c.l(CM,(12,45),(17,44),(19,42),(23,42));c.l(TM,(13,45),(16,45),(19,43),(22,43))
    c.p(INK,(21,43),(22,40),(26,38),(30,39),(32,42),(32,44),(29,46),(24,46))
    c.p(CM,(22,43),(23,40),(27,39),(30,40),(31,42),(27,42),(24,45))
    c.p(VOID,(26,44),(29,42),(31,42),(31,44),(29,45),(26,45))
    c.l(TM,(24,45),(27,42),(30,41))
    if not departed:c.dot(XM,29,44)
    c.l(AD,(25,45),(29,46),(34,46),w=2);c.l(BM,(31,46),(34,46))
    if departed:wisp(c,29,30)

def render(action,i):
    c=Brush()
    if action=="death" and i>=2:
        collapsed(c,i==3);return c.finish()
    # Anatomical controls: neck, robe hem, head bow, staff grip, free palm and foot supports.
    nx,ny,hem,bottom=23,25,23,44;bow=0;angle=8;sw=0;flare=1
    shoe1=(21,47);shoe2=(26,47)
    hx,hy=34,32;el=(28,33);fx,fy=17,32;fel=(17,29)
    opened=False;hot=False
    if action=="idle":
        ny-=i;angle+=i*5;hy-=i;fy-=i
    elif action=="walk":
        nx+=[0,1,0,-1][i];ny-=[1,2,0,1][i]
        hem+=[-1,-2,1,0][i];bottom-=[1,2,0,1][i]
        shoe1=[(17,47),(21,45),(26,47),(24,45)][i];shoe2=[(26,46),(25,47),(19,46),(20,47)][i]
        angle=[4,8,12,6][i];hy-=i%2;fx-=2*(i==0);flare=1+i%2
    elif action=="cast_wind_up":
        nx-=2;bow=-1;hx,hy,angle=28,26,-30;el=(24,30);fx,fy=18,29;fel=(16,32);hot=True
    elif action=="cast_release":
        nx+=2;ny+=1;hem-=1;hx,hy,angle=34,26,76;el=(30,27);fx,fy=13,34;fel=(17,32);hot=True
    elif action=="call_down":
        ny-=i;hx,hy,angle=(33,22,10) if i==0 else (35,18,14);el=(31,26-i*3)
        fx,fy=(14,22) if i==0 else (12,18);fel=(15,27-i*2);opened=True;hot=True;bow=-1-i
    elif action=="veil":
        fx,fy=14-i*2,30-i*3;fel=(15,32);hx,hy,angle=31+i,31-i*2,13-i*20
        el=(27,33);opened=True;hot=True;mist(c,i,False)
    elif action=="summon":
        hx,hy,angle=33,36,0;el=(27,34);fx,fy=[(14,29),(14,22)][i];fel=(15,32-i*4)
        opened=True;hot=True;bow=1-i*2;ny-=i
    elif action=="recover":
        ny+=2;nx+=1;bow=2;hx,hy,angle=33,34,5;el=(27,35);fx,fy=18,35;fel=(16,31)
    elif action in ("kneeling","rising") or action=="death" and i==1:
        n=(0 if action!="rising" else i+1)
        nx,ny=(24-n,34-n*3);hem,bottom=21+n,45-n//2;bow=3-n
        shoe1=(17+n,47);shoe2=(25,47);hx,hy,angle=32,35-n,2+n
        el=(27,36-n*2);fx,fy=23-n*2,38-n*2;fel=(19-n,36-n);flare=1
        if action=="death":nx,ny,bow=26,36,4;hx,hy,angle=34,36,40;el=(30,38);fx,fy=17,40
    elif action=="death":
        nx-=3;ny+=1;bow=-2;hx,hy,angle=32,30,-29;el=(26,34);fx,fy=13,28;fel=(16,33);opened=True
    else:raise ValueError(action)
    tucked=action=="kneeling" or (action=="rising" and i==0) or (action=="death" and i==1)
    if tucked:
        ax,ay=shoe1
        c.p(INK,(ax-4,ay-3),(ax-2,ay-4),(ax,ay-2),(ax+4,ay-3),(ax+7,ay-3),(ax+7,ay),(ax-1,ay),(ax-4,ay-1))
        c.l(AD,(ax-3,ay-2),(ax,ay-1),(ax+5,ay-2));c.l(AM,(ax+2,ay-1),(ax+6,ay-2))
    else:shoe(c,*shoe1,False)
    shoe(c,*shoe2,True)
    arm(c,(nx-4,ny+1),fel,(fx,fy),False,opened)
    vestments(c,nx,ny,hem,bottom,sw,flare,hot)
    hood(c,nx+1,ny-3,bow)
    staff(c,(hx,hy),angle,hot)
    arm(c,(nx+1,ny+2),el,(hx,hy),True,False)
    if action=="veil":mist(c,i,True)
    return c.finish()
