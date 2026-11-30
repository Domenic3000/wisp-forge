"""Shared player costume pixel maps, from the native gameplay mage."""
from PIL import Image, ImageDraw
COLORS={
    "i":"#120A1A","v":"#30203F","s":"#4B2A60","p":"#693B83","h":"#92579F","l":"#B174AE",
    "g":"#D28B4F","G":"#F5B058","k":"#3E211B","b":"#80412A","B":"#A45E37",
    "e":"#EDB4FF","a":"#7740B3","A":"#BD83F3","j":"#E5C5FF","t":"#216B81",
    "T":"#6ACFD0","r":"#9D405D","R":"#F18A91","m":"#C7AC84","f":"#221328"}

IDX={k:i+1 for i,k in enumerate(COLORS)}

PAL=[0,0,0]+[int(v[n:n+2],16) for v in COLORS.values() for n in (1,3,5)]

def indexed(size):
    im=Image.new("P",size);im.putpalette(PAL);im.info["transparency"]=0;return im

class Canvas:
    def __init__(self):
        self.im=indexed((48,48));self.d=ImageDraw.Draw(self.im)
    def poly(self,c,*xy):self.d.polygon([(x+8,y+8) for x,y in xy],fill=IDX[c])
    def ln(self,c,*xy,w=1):self.d.line([(x+8,y+8) for x,y in xy],fill=IDX[c],width=w)
    def dot(self,c,x,y):self.d.point((x+8,y+8),fill=IDX[c])
    def stamp(self,rows,x,y):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c!=".":self.dot(c,x+i,y+j)
    def finish(self):
        x,y,r,b=self.im.getbbox()
        assert 8<=x<r<=40 and 8<=y<b<=40,(x-8,y-8,r-8,b-8)
        return self.im.crop((8,8,40,40))

HOOD=[".....iiii.....","...iihhhhi....","..ihlhppphi...",".ihhpsppphGi..",
      "ihisvsphgGiii.",".i.ivspgGiffii","...ivspgiefiei","...ivvsgifffii",
      "....ivpsiiiii.",".....iii......"]

def leg(c,hip,knee,foot,far):
    x,y=foot
    c.ln("i",hip,knee,(x,y-1),w=4)
    c.ln("v" if far else "s",hip,knee,(x,y-2),w=2)
    c.poly("i",(x-2,y-3),(x+1,y-3),(x+1,y-2),(x+3,y-1),(x+3,y),(x-2,y))
    c.ln("k",(x-1,y-3),(x,y-2),(x+2,y-1),w=2)
    c.ln("b" if far else "B",(x-1,y-3),(x,y-3))
    c.ln("b",(x-1,y-1),(x+1,y-1))

def sleeve(c,shoulder,elbow,hand,front):
    hx,hy=hand;ex,ey=elbow
    c.ln("i",shoulder,elbow,hand,w=4 if front else 3)
    c.ln("p" if front else "s",shoulder,elbow,hand,w=2)
    c.ln("h" if front else "p",shoulder,elbow)
    dx,dy=hx-ex,hy-ey
    dist=max(1,abs(dx),abs(dy));cx,cy=hx-round(2*dx/dist),hy-round(2*dy/dist)
    if abs(dx)>=abs(dy):c.ln("G" if front else "g",(cx,cy-1),(cx,cy+1))
    else:c.ln("G" if front else "g",(cx-1,cy),(cx+1,cy))
    fist(c,hand,front)

def fist(c,point,front=True):
    x,y=point
    c.stamp([".Gi","Bbi","iki"] if front else [".bi","bki",".ii"],x-1,y-1)

def torso(c,tx,ty,bend,folded=False):
    # Local position (0,0) is the neck; the pelvis can trail the leading shoulder.
    def at(x,y):return (tx+x+round(bend*y/10),ty+round(y*.69) if folded else ty+y)
    def poly(col,*coords):c.poly(col,*[at(*p) for p in coords])
    def ln(col,*coords):c.ln(col,*[at(*p) for p in coords])
    poly("i",(-4,1),(-2,-1),(2,-1),(4,1),(3,5),(3,7),(4,9),(2,10),(-1,9),(-4,10),(-5,9),(-4,6))
    poly("s",(-3,1),(-2,0),(2,0),(3,1),(2,5),(2,7),(3,8),(2,9),(0,8),(-3,9),(-4,8),(-3,6))
    poly("p",(-3,1),(-1,0),(2,1),(2,4),(-2,5),(-3,3))
    ln("h",(-3,1),(-2,1),(-1,2));ln("g",(-3,1),(-1,2),(2,0))
    ln("g",(-4,8),(-3,9),(-1,8));c.dot("G",*at(2,8))
    ln("k",(-4,5),(3,5));ln("b",(-3,5),(1,5));c.dot("G",*at(2,5))
    # A dark pixel separates the two glass bottles from each other and the clasp.
    for u,col,shine in [(-3,"r","R"),(0,"t","T")]:
        xx,yy=at(u,6);c.dot("m",xx,yy-1);c.dot(shine,xx-1,yy)
        c.ln(col,(xx,yy),(xx,yy+1));c.dot(col,xx-1,yy+1)
    xx,yy=at(0,2);c.stamp([".G.","gAa",".a."],xx-1,yy-1)

STAFF=["..ibb..",".iBGbi.","iB...Bi","ib.Aa.i","ibAjAa.","ib.aa.i",".Bbiibi","..iGBi.","..ibBi.","..iBi..","..iBi..","..ibi..","..ibi..","..iBi..","..ibi..","..ibi..","..ibi..","..ibi..","..iGi..","..ibi..","..iBi..","..ibi..","..ibi..","..ibi..","..iBi..","..ibi..","..ibi..","..ibi..","..ibi..","..iGi..","..ibi..","...i..."]

def staff():
    im=indexed((7,32));mask=Image.new("L",im.size)
    for y,row in enumerate(STAFF):
        assert len(row)==7
        for x,c in enumerate(row):
            if c!=".":im.putpixel((x,y),IDX[c])
            if c in "aAj":mask.putpixel((x,y),{"a":100,"A":178,"j":255}[c])
    return im,mask,(3,21)
