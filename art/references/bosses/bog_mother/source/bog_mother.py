"""Editable Bog Mother sprite geometry. Pixel centers are in a 64 by 48 cell."""
from math import hypot, pi, cos, sin
from PIL import Image, ImageDraw

COLORS={
    "ink":"#252923","deep":"#39402D","moss":"#555C39","olive":"#737849",
    "sage":"#94945D","lichen":"#B2AA75","peat":"#534130","bark":"#73513A",
    "clay":"#92694A","sand":"#B69B73","shade":"#8E8364","cream":"#D2C39A",
    "ivory":"#EBDBB4","amber":"#D69037","sun":"#F6BC5E",
    "mouth":"#472C30","tongue":"#A86A62"}
PALETTE=list(COLORS.values())
ID={k:i+1 for i,k in enumerate(COLORS)}

class Cell:
    def __init__(self):
        self.im=Image.new("P",(96,80));self.d=ImageDraw.Draw(self.im)
        self.im.putpalette([0,0,0]+[int(c[j:j+2],16) for c in PALETTE for j in (1,3,5)])
        self.map=lambda x,y:(x,y)
    def pts(self,points):
        return [(16+round(x),16+round(y)) for x,y in (self.map(*p) for p in points)]
    def poly(self,c,*points):self.d.polygon(self.pts(points),fill=ID[c])
    def line(self,c,*points):self.d.line(self.pts(points),fill=ID[c])
    def dot(self,c,x,y):self.d.point(self.pts([(x,y)]),fill=ID[c])
    def oval(self,c,x,y,rx,ry):
        self.poly(c,*[(x+rx*cos(2*pi*i/16),y+ry*sin(2*pi*i/16)) for i in range(16)])
    def end(self):
        x,y,r,b=self.im.getbbox()
        assert x>=16 and y>=16 and r<=80 and b<=64,(x,y,r,b)
        out=self.im.crop((16,16,80,64));out.info["transparency"]=0
        return out

# Body compression, vertical travel inside the cell, pitch and horizontal offset.
POSE={
    "idle":[(1,0,0,0),(1,0,0,0)],"hop":[(.82,5,.02,0),(1,-6,-.13,1),(.96,-4,.13,0)],
    "slam":[(1.03,-2,-.28,-1),(.68,9,.08,0)],"spit":[(.96,1,-.07,-1),(1,-1,-.04,2)],
    "summon":[(1,-1,-.06,-1),(1,-3,-.10,-1)],
    "recover":[(.91,3,.07,-1)],"asleep":[(.82,5,.1,-1)]}
def welt(c,x,y,k=1):
    c.poly("deep",(x-k-1,y),(x-k,y-1),(x+k,y-1),(x+k+1,y),(x+k,y+1),(x-k,y+1))
    c.line("sage",(x-k,y-1),(x,y-2),(x+k,y-1));c.line("lichen",(x-k,y-1),(x,y-1))
def limb(c,pts,radii,far):
    """Variable-width articulated leg; overlapping joints keep its bends rounded."""
    for k,(p,q) in enumerate(zip(pts,pts[1:])):
        x,y=p;xx,yy=q;length=hypot(xx-x,yy-y) or 1
        nx,ny=-(yy-y)/length,(xx-x)/length;r,s=radii[k:k+2]
        for shade,shrink in [(("deep" if far else "ink"),0),(("moss" if far else "olive"),.8)]:
            u=max(.3,r-shrink);v=max(.3,s-shrink)
            c.poly(shade,(x+nx*u,y+ny*u),(xx+nx*v,yy+ny*v),(xx-nx*v,yy-ny*v),(x-nx*u,y-ny*u))
            c.oval(shade,x,y,u,u)
    c.line("moss" if far else "sage",*[(x,y-1) for x,y in pts])
def toes(c,x,y,far=False,back=False):
    col="moss" if far else "olive";lt="sage" if far else "lichen"
    for dx,dy in ([(3,-2),(6,0),(2,1)] if back else [(6,-2),(8,0),(4,1)]):
        end=(x+dx,y+dy);mid=(x+max(1,dx//2),y+dy-1)
        c.line("deep" if far else "ink",(x,y),mid,end)
        c.line(col,(x,y-1),mid,(end[0]-1,end[1]-1))
        c.dot(lt,end[0],end[1]-1)

def frame(a,i):
    c=Cell();scale,dy,pitch,dx=POSE[a][i]
    def body(x,y):
        return (x+dx,round(26+(y-26)*scale+dy+(x-30)*pitch))
    air=a=="hop" and i>0
    rearing=a=="slam" and i==0
    crash=a=="slam" and i==1
    # Far limbs, then the belly and dorsal mass, then the near haunch and forelimb.
    # The spread fingers of the forelimb lift completely on the rearing pose.
    rearh=(12,43);rearf=(49,43);hind=(9,46);fore=(45,46)
    if air:
        hind,fore=((2,43),(44,31)) if i==1 else ((10,33),(50,37))
        rearh,rearf=(hind[0]+3,hind[1]-2),(fore[0]+3,fore[1]-3)
    if rearing:fore=(48,29);rearf=(46,25)
    if crash:hind,fore=(4,46),(53,46);rearh,rearf=(11,44),(50,44)
    if a=="recover":fore=(49,46)
    if a=="asleep":fore=(40,46);rearf=(43,44)
    limb(c,[body(17,33),body(12,36),rearh],[4,3,1],True);toes(c,*rearh,True,True)
    limb(c,[body(41,30),body(45,36),rearf],[3,2.4,1],True);toes(c,*rearf,True)
    c.map=body
    c.poly("ink",(3,34),(5,27),(9,21),(14,17),(22,14),(29,12),(37,11),(43,12),(49,15),(52,20),(54,26),(50,33),(44,37),(35,40),(25,41),(15,40),(7,38))
    c.poly("moss",(4,34),(6,27),(11,21),(15,18),(23,15),(31,13),(39,12),(45,14),(49,17),(52,24),(49,31),(43,36),(33,39),(22,40),(12,38))
    c.poly("olive",(6,30),(9,24),(15,19),(23,16),(30,14),(39,13),(44,15),(47,22),(42,27),(38,28),(35,31),(29,31),(26,34),(21,32),(16,32),(11,34))
    c.poly("sage",(8,27),(14,20),(23,16),(31,14),(37,14),(32,16),(27,17),(24,19),(18,19),(14,22))
    # Underside follows gravity as the torso pitches up and down.
    c.poly("shade",(17,35),(26,35),(31,32),(36,29),(42,29),(49,26),(51,24),(52,28),(49,33),(43,37),(35,39),(27,40),(22,39))
    c.poly("cream",(23,36),(29,35),(34,32),(39,31),(44,31),(49,28),(48,32),(44,35),(39,37),(31,39),(27,39))
    c.line("ivory",(28,37),(33,36),(37,34),(40,34));c.line("shade",(31,38),(36,37),(39,35))
    # Asymmetric islands of brown pigment follow the dorsal surface.
    for ps in [
        [(8,25),(12,21),(16,20),(17,21),(16,23),(13,23),(11,26),(9,26)],
        [(17,18),(20,16),(24,16),(25,17),(23,19),(20,19),(19,20),(16,20)],
        [(26,21),(29,18),(33,18),(34,19),(33,22),(30,22),(28,24),(25,24)],
        [(31,15),(35,13),(38,13),(38,15),(35,16),(32,16)],
        [(18,26),(21,24),(24,25),(24,27),(21,28),(19,28)],
        [(30,28),(33,25),(35,26),(34,28),(31,30)]]:
        c.poly("peat",*ps);c.line("bark",*ps[:4])
    for x,y,k in [(8,27,1),(13,21,1),(18,18,1),(23,16,1),(29,14,1),(35,13,2),(38,16,1),(18,23,1),(24,21,1),(30,25,1),(26,29,1)]:
        welt(c,x,y,k)
    # A second eye ridge peeks above the skull behind the near eye.
    c.oval("deep",46,13,4,4);c.oval("olive",46,12,3,2);c.line("sage",(45,11),(47,10),(48,11))
    # Vocal sac has its own silhouette and folds, independent from body breathing.
    sac={"idle":[0,2],"summon":[4,9],"spit":[3,-1]}.get(a,[0,0,0])[i]
    c.poly("deep",(37,25),(47,24),(56,21),(57,23),(56+sac//2,26),(54+sac//2,29+sac),(50+sac//2,32+sac),(45,33+sac),(40,31+sac//2),(37,28))
    c.poly("shade",(38,25),(47,25),(56,22),(56,25),(55+sac//2,26),(53+sac//2,29+sac),(49+sac//2,31+sac),(45,32+sac),(41,30+sac//2))
    c.poly("cream",(40,26),(49,25),(55,24),(55+sac//2,26),(52+sac//2,28+sac),(49,30+sac),(46,31+sac),(42,29+sac//2))
    c.poly("ivory",(45,27),(52,25),(54,25),(53+sac//2,27),(50+sac//2,28+sac),(47,29+sac),(44,28+sac//2))
    c.line("sand",(40,27),(42,29+sac//2),(45,30+sac//2))
    if sac>=4:c.line("sand",(53+sac//2,27),(53+sac//2,29),(51+sac//2,30+sac//2))
    # Skull and blunt snout. The near eye stays legible behind the heavy brow.
    openjaw=a=="spit" and i==1
    c.poly("ink",(33,23),(34,17),(38,14),(40,11),(43,9),(47,10),(50,13),(54,15),(57,18),(59,19),(59,22),(56,23),(50,24),(45,27),(40,27),(36,26))
    c.poly("olive",(34,23),(35,18),(39,15),(41,12),(45,10),(48,12),(50,15),(54,16),(58,19),(58,21),(53,22),(48,23),(44,25),(38,26))
    c.poly("sage",(47,17),(51,16),(54,17),(58,20),(55,20),(50,21),(45,23),(41,23),(43,20))
    c.line("lichen",(46,22),(50,21),(55,20),(57,20))
    c.dot("deep",55,18);c.dot("lichen",56,18)
    c.poly("deep",(38,15),(39,12),(42,10),(46,10),(49,12),(50,15),(48,18),(45,19),(41,18),(39,17))
    sleep=a=="asleep"
    if not sleep:
        c.poly("bark",(40,15),(43,13),(47,13),(49,14),(48,16),(46,18),(43,18),(41,17))
        c.poly("amber",(41,14),(45,13),(48,14),(47,16),(45,17),(43,17),(42,16))
        c.line("sun",(42,15),(45,15),(47,14));c.line("ink",(42,15),(45,15),(47,14));c.dot("sun",43,14)
    c.poly("moss",(38,15),(39,12),(42,10),(45,9),(48,11),(50,14),(48,14),(46,13),(43,13),(40,15))
    c.line("sage",(39,13),(42,11),(45,10),(47,11));c.line("lichen",(42,11),(44,10),(45,10))
    if sleep:
        c.poly("olive",(40,15),(44,13),(47,13),(48,15),(45,16),(42,17))
        c.line("ink",(41,16),(44,16),(47,15));c.line("sage",(42,17),(44,17))
    if openjaw:
        c.poly("ink",(39,25),(46,23),(52,21),(59,21),(56,23),(52,24),(49,25),(53,27),(58,26),(60,25),(59,28),(55,30),(49,30),(44,28))
        c.poly("mouth",(41,25),(48,23),(56,22),(58,22),(55,24),(51,25),(54,27),(58,27),(56,28),(53,29),(48,28))
        c.line("tongue",(46,26),(49,27),(53,28));c.line("cream",(49,29),(55,29),(59,27))
    else:
        c.line("ink",(39,24),(41,25),(45,24),(49,22),(54,21),(58,21))
        c.line("cream",(41,26),(45,25),(50,23),(55,22),(58,22))
    # Large parotoid gland behind the eye, with a ragged amber-brown edge.
    c.poly("deep",(32,19),(35,16),(38,15),(40,16),(40,19),(37,23),(34,25),(31,24),(30,22))
    c.poly("bark",(32,20),(35,17),(38,16),(39,17),(38,20),(35,23),(32,24),(31,22))
    c.line("clay",(32,21),(34,19),(37,17));c.line("sand",(33,20),(34,19))
    for x,y in [(35,21),(37,19),(33,22)]:c.dot("clay",x,y)
    # Folded haunch and its shin. Rear toes extend behind the body while rising.
    c.map=lambda x,y:(x,y)
    hk=body(20,34);ankle=(hind[0]-1,hind[1]-2)
    limb(c,[hk,(max(3,ankle[0]-1),ankle[1]-3),(max(2,ankle[0]),ankle[1]),hind],[3.8,2.7,1.8,1.2],False)
    toes(c,*hind,back=True)
    c.map=body
    c.poly("ink",(4,33),(6,29),(10,26),(16,25),(21,26),(25,29),(25,33),(21,36),(16,38),(12,41),(6,42),(3,40),(2,37))
    c.poly("moss",(4,34),(7,29),(11,27),(16,26),(21,27),(24,29),(24,32),(20,35),(15,37),(11,40),(6,41),(4,39))
    c.poly("olive",(4,36),(7,31),(11,28),(17,27),(21,28),(23,30),(20,32),(16,33),(11,36),(7,38),(4,38))
    c.line("sage",(6,33),(10,29),(15,27),(18,27));c.line("deep",(8,40),(13,37),(18,35),(21,33))
    c.poly("bark",(6,34),(8,31),(12,30),(13,31),(11,33),(8,34))
    c.poly("peat",(14,30),(16,28),(19,29),(21,30),(20,32),(18,31),(16,32))
    welt(c,11,35,1);welt(c,18,33,1);c.dot("sage",8,36)
    # Near forelimb is projected over the belly and crosses below the vocal sac.
    shoulder=body(33,29);elbow=body(32,36)
    if rearing:elbow=(33,34)
    if air:elbow=(34,30 if i==1 else 31)
    if crash:elbow=(39,43)
    wrist=(fore[0]-2,fore[1]-2)
    c.map=lambda x,y:(x,y)
    limb(c,[shoulder,elbow,wrist,fore],[4.1,4.3,1.9,1.3],False)
    c.line("moss",(elbow[0]-2,elbow[1]),(elbow[0],elbow[1]+1),(elbow[0]+2,elbow[1]))
    c.line("bark",(shoulder[0]-1,shoulder[1]+1),(shoulder[0],shoulder[1]+3),(shoulder[0]+2,shoulder[1]+4))
    c.dot("lichen",elbow[0]+1,elbow[1]-2);toes(c,*fore)
    return c.end()
