"""Native geometry for Sunmane. Requires Python and Pillow."""
from math import sin,cos,pi,hypot
from PIL import Image,ImageDraw

COLORS={"ink":"#30232A","night":"#432A2A","umber":"#59332C","cedar":"#754133",
        "russet":"#985638","ochre":"#A76B39","amber":"#C88B45","gold":"#E4AE57",
        "sun":"#F4C877","cream":"#F1D49B","ivory":"#FFF0CC","nose":"#413037",
        "mouth":"#57303B","tongue":"#BD7774","eye":"#FFDF36","glint":"#FFF7A0"}
PALETTE=list(COLORS.values());ID={k:i+1 for i,k in enumerate(COLORS)}
def local(x,y,ang,s=1):
    a=ang*pi/180
    return lambda u,v:(x+s*(u*cos(a)-v*sin(a)),y+s*(u*sin(a)+v*cos(a)))
class Cell:
    def __init__(self):
        self.im=Image.new("P",(104,80));self.d=ImageDraw.Draw(self.im)
        self.im.putpalette([0,0,0]+[int(c[i:i+2],16) for c in PALETTE for i in (1,3,5)])
        self.map=local(0,0,0)
    def xy(self,p):return [(16+round(x),16+round(y)) for x,y in (self.map(*pt) for pt in p)]
    def poly(self,c,*p):self.d.polygon(self.xy(p),fill=ID[c])
    def line(self,c,*p,width=1):self.d.line(self.xy(p),fill=ID[c],width=width)
    def dot(self,c,x,y):self.d.point(self.xy([(x,y)])[0],fill=ID[c])
    def end(self):
        l,t,r,b=self.im.getbbox();assert 16<=l<r<=88 and 16<=t<b<=64,(l-16,t-16,r-16,b-16)
        im=self.im.crop((16,16,88,64));im.info["transparency"]=0;return im
def sweep(c,col,nodes):
    left=[];right=[]
    for i,(x,y,w) in enumerate(nodes):
        a,b=nodes[max(0,i-1)],nodes[min(len(nodes)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];n=hypot(dx,dy) or 1
        left.append((x-dy*w/n,y+dx*w/n));right.append((x+dy*w/n,y-dx*w/n))
    c.poly(col,*left,*reversed(right))

# Knee, hock/wrist and paw for far hind, far fore, near hind and near fore.
STAND=[((28,33),(24,38),(25,45)),((51,32),(54,40),(55,45)),
       ((25,33),(18,39),(18,47)),((47,33),(46,41),(46,47))]
WALK=[
 [((27,32),(28,38),(29,41)),((46,33),(43,40),(42,47)),((24,33),(16,39),(14,47)),((50,32),(54,40),(56,47))],
 [((29,33),(26,39),(27,47)),((46,32),(42,37),(44,41)),((24,33),(18,38),(20,42)),((49,31),(51,40),(50,47))],
 [((24,33),(17,39),(15,47)),((50,32),(54,40),(56,47)),((28,32),(27,38),(30,41)),((46,33),(43,40),(42,47))],
 [((24,32),(18,37),(21,41)),((49,32),(51,40),(49,47)),((28,33),(25,39),(26,47)),((46,31),(42,37),(45,41))]]
RUN=[
 [((30,31),(30,35),(34,39)),((46,32),(40,34),(38,38)),((30,32),(29,37),(34,41)),((46,33),(39,36),(37,41))],
 [((26,32),(19,39),(20,43)),((48,29),(53,31),(51,36)),((23,33),(14,40),(11,47)),((48,30),(56,32),(55,38))],
 [((22,28),(14,31),(11,36)),((51,27),(57,30),(61,34)),((21,29),(11,32),(6,37)),((52,27),(60,30),(65,34))],
 [((28,32),(23,36),(24,40)),((52,32),(54,40),(53,47)),((29,33),(22,37),(22,42)),((49,34),(48,41),(46,47))]]
BRACE=[((29,34),(25,39),(26,45)),((52,34),(55,40),(56,45)),
       ((27,35),(18,39),(17,47)),((48,35),(50,42),(51,47))]
SLAM=[
 [((29,23),(24,28),(25,32)),((51,23),(57,23),(62,26)),((29,25),(24,30),(27,34)),((47,25),(56,27),(63,31))],
 [((29,36),(24,40),(24,46)),((54,37),(60,42),(62,47)),((24,36),(17,41),(15,47)),((48,38),(49,43),(48,47))]]
def leg(c,root,joints,hind,near):
    x,y=root;(k,l),(u,v),(p,q)=joints
    nodes=[(x,y,5 if hind else 4),((x+k)/2,(y+l)/2,4.2 if hind else 3.6),
           (k,l,3.4 if hind else 3),(u,v,1.95),(p,q-2,2)]
    sweep(c,"umber" if near else "night",nodes)
    sweep(c,"amber" if near else "ochre",[(a,b,max(.3,r-.8)) for a,b,r in nodes])
    sweep(c,"gold" if near else "amber",[(a-.28*r,b-.16*r,max(.2,r*.52)) for a,b,r in nodes])
    if near:c.line("sun",(u,v-1),(p,q-3))
    c.poly("umber",(p-2,q-2),(p,q-4),(p+2,q-4),(p+4,q-2),(p+5,q-1),(p+5,q),(p-1,q))
    c.poly("cream" if near else "amber",(p-1,q-2),(p,q-3),(p+2,q-3),(p+4,q-1),(p+1,q-1),(p-1,q-1))
    if near:c.dot("ochre",p+2,q-1)

def tuft(c,x,y):
    c.poly("night",(x-2,y+1),(x-3,y-1),(x-2,y-4),(x+1,y-6),(x+4,y-6),(x+6,y-4),(x+3,y-4),(x+4,y-2),(x+2,y-2),(x+1,y),(x-1,y+2))
    c.poly("cedar",(x-2,y),(x-2,y-2),(x,y-4),(x+3,y-5),(x+4,y-4),(x+2,y-4),(x+1,y-2))
    c.line("russet",(x-1,y-2),(x,y-4),(x+2,y-5))

def mane(c,x,y,ang,flare,scale=1):
    c.map=local(x,y,ang,scale);k=flare
    c.poly("night",(-16,1),(-13,-5),(-10,-7),(-13,-7),(-8,-10),(-5,-12),(-1,-12),(2,-14),(6,-14),(11,-11),(14,-7),(14,-2),(12,2),(13,5),(10,9),(9,7),(7,12),(5,10),(3,15),(0,12),(-3,15),(-4,12),(-9,14),(-8,10),(-13,12),(-12,8),(-17,9),(-15,5),(-18,6),(-17,3))
    c.poly("umber",(-15,3),(-12,-3),(-8,-7),(-10,-7),(-4,-11),(1,-11),(4,-13),(9,-12),(12,-8),(12,-3),(10,1),(12,4),(9,7),(8,6),(6,10),(5,8),(3,12),(0,10),(-2,12),(-3,9),(-8,12),(-6,8),(-12,10),(-11,7),(-15,7))
    # Blade-shaped locks gather at the brow and sweep around both sides of the neck.
    for path in [
        [(6,-10,3),(1,-11,2.8),(-5,-9,2),(-11-k,-5,.2)],
        [(1,-9,2.3),(-5,-7,2.6),(-10,-3,2),(-16-k,0,.2)],
        [(-5,-5,2.3),(-9,-1,2.2),(-10,2,1.5),(-16-k,6,.1)],
        [(-1,-5,2),(-4,-1,2.3),(-4,3,1.9),(-8-k,9,.1)],
        [(3,-5,2.5),(0,-1,2.5),(-1,5,1.9),(-4,11+k,.1)],
        [(6,-2,2.5),(3,3,2.3),(3,7,1.8),(2,12+k,.2)],
        [(10,-3,2.5),(8,2,2.3),(9,5,1.6),(7,10+k,.1)]]:
        sweep(c,"night",path)
        sweep(c,"cedar",[(a-.3,b-.5,r*.73) for a,b,r in path])
        sweep(c,"russet",[(a-.55,b-.7,r*.22) for a,b,r in path[:-1]])
    c.map=local(0,0,0)

def face(c,x,y,ang,gap,sleep=False):
    c.map=local(x,y,ang)
    # Rounded ear with dark interior. The short deep muzzle carries ivory whisker pads.
    c.poly("ink",(-7,-3),(-8,-6),(-7,-8),(-4,-9),(-2,-8),(0,-6),(4,-6),(8,-4),(9,-2),(11,0),(14,0),(15,2),(14,5),(11,6),(6,6),(3,7),(0,6),(-3,4),(-6,6),(-5,3),(-8,4),(-6,0))
    c.poly("amber",(-6,-4),(-7,-6),(-6,-7),(-4,-8),(-2,-7),(-1,-5),(4,-5),(7,-4),(8,-1),(11,1),(14,1),(14,4),(11,5),(6,5),(3,6),(0,5),(-2,3),(-5,4),(-4,1),(-7,2))
    c.poly("gold",(-4,-5),(-1,-4),(2,-5),(6,-4),(7,-2),(10,1),(13,1),(13,3),(10,4),(6,3),(4,5),(1,5),(0,3),(-3,2))
    c.poly("night",(-6,-6),(-4,-7),(-2,-6),(-2,-4),(-4,-4));c.dot("russet",-4,-6)
    c.line("sun",(-7,-6),(-6,-8),(-4,-8))
    c.poly("umber",(2,-2),(5,-2),(7,-1),(7,0),(4,1),(3,0))
    if not sleep:c.line("eye",(4,-1),(6,-1));c.dot("glint",5,-1)
    else:c.line("ink",(3,0),(5,0),(7,-1))
    c.line("sun",(1,-3),(4,-3),(7,-2))
    c.poly("cream",(6,2),(8,1),(11,2),(13,2),(13,4),(10,5),(7,4),(5,5))
    c.poly("nose",(11,0),(14,0),(15,1),(14,3),(12,3))
    c.dot("russet",13,0);c.dot("ochre",8,3);c.dot("ochre",10,4)
    if gap:
        c.poly("ink",(3,4),(7,4),(10,5),(14,3),(13,5),(10,6),(8,5),(9,5+gap),(13,5+gap),(14,4+gap),(13,7+gap),(9,8+gap),(6,7+gap),(4,6))
        c.poly("mouth",(5,5),(8,5),(9,6),(7,6),(8,6+gap),(11,6+gap),(9,7+gap),(6,6+gap))
        c.line("tongue",(7,6+gap//2),(9,6+gap),(11,6+gap))
        c.line("cream",(7,7+gap),(10,7+gap),(13,6+gap));c.poly("ivory",(10,5),(12,4),(11,7))
    else:
        c.line("ink",(6,5),(9,6),(12,5),(13,4))
        c.poly("cream",(6,6),(9,7),(12,6),(12,7),(10,8),(7,8))
    c.map=local(0,0,0)

# Hip and shoulder motion, skull pivot and pitch, mouth opening, tail position.
POSE={"idle":[(0,0,55,15,0,0,0),(0,-1,55,14,-1,0,-2)],
      "walk":[(0,1,55,16,2,0,0),(-1,-1,55,14,-1,0,-1),(0,1,55,16,1,0,1),(-1,-1,55,14,0,0,0)],
      "wind_up":[(1,5,55,23,15,0,-5)],
      "charge":[(-1,1,55,17,5,1,-5),(1,-1,55,15,0,0,-6),(-3,-2,56,15,2,1,-9),(0,3,55,19,7,1,-5)],
      "slam":[(-7,-7,54,12,-7,2,-7),(4,7,55,25,14,2,-4)],
      "roar":[(0,-1,54,14,-9,2,-2),(0,-2,54,15,-25,6,-4)],
      "recover":[(1,3,54,20,9,1,2)]}
def sleeping(c):
    c.poly("umber",(7,39),(9,34),(14,30),(22,28),(30,28),(36,30),(42,35),(44,40),(43,45),(36,47),(16,47),(10,45))
    c.poly("amber",(8,39),(11,34),(17,31),(24,29),(31,29),(37,32),(42,37),(41,43),(34,46),(16,46),(10,44))
    c.poly("gold",(10,38),(13,33),(21,30),(29,29),(34,31),(35,33),(29,33),(24,34),(21,36),(17,39),(16,37),(12,40))
    c.line("sun",(15,33),(22,30),(28,30))
    sweep(c,"ochre",[(11,39,2),(10,42,2),(17,45,1.6),(24,45,1.1),(28,43,1)])
    c.line("gold",(10,39),(11,42),(17,44),(24,45),(29,43));tuft(c,28,44)
    c.poly("amber",(40,43),(52,43),(57,45),(58,47),(43,47),(38,46))
    c.line("cream",(52,45),(55,45),(57,46))
    mane(c,41,35,9,0,.79);face(c,49,38,8,0,True)
    return c.end()
def frame(action,i):
    c=Cell()
    if action=="asleep":return sleeping(c)
    hip,shoulder,hx,hy,pitch,gap,t=POSE[action][i]
    def body(x,y):
        k=max(0,min(1,(x-23)/23));return x,y+round(hip*(1-k)+shoulder*k)
    joints=WALK[i] if action=="walk" else RUN[i] if action=="charge" else SLAM[i] if action=="slam" else BRACE if action in ("roar","wind_up") else STAND
    for n in (0,1):leg(c,body(24 if n==0 else 49,25),joints[n],n==0,False)
    # An unbroken, tapering tail carries the dark tuft through each pose.
    tail=[(*body(22,24),2),(*body(18,25),1.8),(14,29+t*.25,1.6),(10,31+t*.4,1.45),(6,31+t*.55,1.35),(3,28+t*.75,1.2),(3,24+t,1.1)]
    sweep(c,"umber",tail);sweep(c,"gold",[(x,y-.4,max(.4,r*.53)) for x,y,r in tail]);tuft(c,4,24+t)
    c.map=body
    c.poly("umber",(16,27),(17,22),(20,18),(24,17),(29,17),(33,18),(38,17),(43,15),(50,16),(54,20),(54,25),(51,30),(47,33),(41,32),(37,30),(32,29),(28,28),(23,32),(20,33),(17,31))
    c.poly("amber",(17,27),(18,22),(22,19),(27,18),(33,19),(37,18),(43,16),(50,17),(53,21),(52,26),(49,31),(44,32),(40,30),(33,28),(28,27),(23,31),(19,32))
    c.poly("gold",(17,25),(19,21),(24,18),(29,18),(34,19),(42,17),(48,17),(49,21),(47,24),(44,25),(40,26),(36,25),(34,26),(29,25),(26,27),(22,29),(21,27),(18,29))
    c.line("sun",(20,21),(24,19),(28,19));c.line("cream",(29,27),(33,28),(36,29),(40,30))
    c.poly("amber",(28,21),(31,20),(34,21),(38,20),(36,22),(33,23),(30,22))
    c.map=local(0,0,0)
    for n in (2,3):leg(c,body(23 if n==2 else 47,25),joints[n],n==2,True)
    c.map=body
    c.poly("amber",(17,27),(18,22),(22,19),(26,19),(30,21),(28,24),(26,27),(24,31),(21,33),(20,30),(18,31))
    c.poly("gold",(18,26),(19,22),(23,20),(26,20),(28,22),(26,24),(25,27),(22,29),(22,26),(19,29))
    c.line("sun",(19,24),(21,21),(24,20))
    c.map=local(0,0,0)
    mx=(45+hx)/2;my=(21+shoulder+hy)/2+int(action=="slam" and i==0)
    mane(c,mx,my,pitch*.57,2 if action in ("charge","roar") else 0)
    face(c,hx,hy,pitch,gap)
    return c.end()
