"""Rimefang, a right-facing native 72 x 44 tundra wolf. Requires Pillow."""
from math import sin, cos, pi, hypot
from PIL import Image,ImageDraw

COLORS={"outline":"#263347","dark":"#3E526A","slate":"#627991","grey":"#8FA3B5",
        "mist":"#B7C6D3","snow":"#DCE5EB","pearl":"#EEF2F2","white":"#FEFDF5",
        "deepice":"#19587F","ice":"#208DB1","cyan":"#41C9DD","frost":"#98EDFA",
        "light":"#DDFEFF","eye":"#00CDFF","mouth":"#473648","tongue":"#A17383"}
PALETTE=list(COLORS.values());ID={k:i+1 for i,k in enumerate(COLORS)}
class Cell:
    def __init__(self):
        self.im=Image.new("P",(104,76));self.d=ImageDraw.Draw(self.im)
        self.im.putpalette([0,0,0]+[int(c[i:i+2],16) for c in PALETTE for i in (1,3,5)])
        self.map=lambda x,y:(x,y)
    def xy(self,ps):return [(16+round(x),16+round(y)) for x,y in (self.map(*p) for p in ps)]
    def poly(self,c,*ps):self.d.polygon(self.xy(ps),fill=ID[c])
    def line(self,c,*ps):self.d.line(self.xy(ps),fill=ID[c])
    def dot(self,c,x,y):self.d.point(self.xy([(x,y)])[0],fill=ID[c])
    def finish(self):
        x,y,r,b=self.im.getbbox();assert 16<=x<r<=88 and 16<=y<b<=60,(x-16,y-16,r-16,b-16)
        out=self.im.crop((16,16,88,60));out.info["transparency"]=0
        return out

def stripe(c,col,nodes):
    left=[];right=[]
    for k,(x,y,r) in enumerate(nodes):
        a,b=nodes[max(0,k-1)],nodes[min(len(nodes)-1,k+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];length=hypot(dx,dy) or 1
        left.append((x-dy*r/length,y+dx*r/length));right.append((x+dy*r/length,y-dx*r/length))
    c.poly(col,*left,*reversed(right))

def crystal(c,x,y,height,width,lean,far=False):
    c.poly("deepice",(x-width,y-1),(x+lean,y-height),(x+1,y-height//2),(x+width,y),(x+2,y+1))
    c.poly("ice" if far else "cyan",(x-width+1,y-1),(x+lean,y-height),(x,y-height//2),(x+1,y))
    c.poly("deepice" if far else "ice",(x+lean+1,y-height+2),(x+2,y-height//2),(x+width,y),(x+1,y))
    c.line("cyan" if far else "frost",(x+lean,y-height),(x-1,y-height//2),(x,y-2))
    if height>6 and not far:c.line("light",(x+lean,y-height),(x+lean+1,y-height+2))

# Each limb has an upper joint, ankle and trailing edge of the paw. Far limbs
# stay behind the torso. The charge includes both gathered and extended suspension.
STAND=[((27,30),(24,36),(24,41)),((49,29),(53,38),(53,41)),
       ((25,30),(17,36),(18,43)),((43,30),(42,38),(42,43))]
WALK=[
 [((27,30),(27,36),(29,39)),((45,30),(41,39),(40,43)),((22,30),(15,36),(15,43)),((48,30),(52,38),(54,43))],
 [((27,31),(24,37),(26,43)),((45,29),(41,35),(43,38)),((23,30),(17,35),(19,39)),((48,29),(50,38),(49,43))],
 [((22,31),(16,36),(16,43)),((49,29),(52,38),(54,43)),((27,31),(26,36),(29,39)),((43,30),(40,38),(40,43))],
 [((24,30),(18,35),(21,39)),((47,30),(50,38),(49,43)),((28,30),(24,37),(26,43)),((43,29),(40,34),(43,38))]]
RUN=[
 [((29,28),(28,33),(32,36)),((43,29),(38,30),(36,34)),((28,31),(27,35),(31,39)),((43,30),(36,34),(34,39))],
 [((23,30),(16,35),(18,40)),((46,27),(51,29),(49,34)),((24,30),(14,35),(11,43)),((46,27),(53,31),(52,36))],
 [((21,25),(13,29),(10,33)),((49,24),(56,28),(60,32)),((19,26),(9,29),(5,34)),((49,24),(57,28),(64,31))],
 [((27,29),(22,33),(23,37)),((50,30),(52,38),(51,43)),((27,30),(20,34),(20,39)),((46,31),(47,38),(45,43))]]
BRACE=[((28,32),(24,36),(25,41)),((49,32),(54,37),(54,41)),
       ((26,33),(17,36),(16,43)),((46,33),(48,38),(49,43))]
def leg(c,root,joints,hind,near):
    x,y=root;(k,l),(u,v),(p,q)=joints
    nodes=[(x,y,4.7 if hind else 3.6),((x+k)/2,(y+l)/2,3.8 if hind else 3),
           (k,l,3 if hind else 2.5),(u,v,1.65),(p,q-2,1.6)]
    stripe(c,"outline" if near else "dark",nodes)
    stripe(c,"mist" if near else "slate",[(a,b,max(.4,r-.8)) for a,b,r in nodes])
    stripe(c,"snow" if near else "grey",[(a-.38*r,b-.24*r,max(.35,r*.42)) for a,b,r in nodes])
    if near:
        c.poly("pearl",(k-2,l-1),(k,l-2),(k+1,l),(u,v-1),(k,l+1),(k-2,l+2))
    c.poly("dark" if near else "outline",(p-2,q-2),(p,q-3),(p+2,q-2),(p+4,q-1),(p+4,q),(p-1,q))
    c.poly("snow" if near else "grey",(p-1,q-2),(p+1,q-2),(p+3,q-1),(p+2,q-1),(p,q-1))
    if near:c.dot("white",p+1,q-2)

def head(c,position,angle,gap,excited,asleep=False,ice_spit=False):
    cx,cy=position;a=angle*pi/180
    c.map=lambda x,y:(cx+x*cos(a)-y*sin(a),cy+x*sin(a)+y*cos(a))
    c.poly("dark",(-2,-5),(1,-9),(3,-11),(4,-7),(4,-4),(6,-2))
    c.poly("mist",(1,-6),(3,-9),(3,-5),(4,-3))
    c.poly("dark",(-9,-1),(-7,-4),(-8,-12),(-6,-11),(-2,-7),(0,-6),(4,-5),(7,-3),(8,-1),(13,1),(15,1),(15,4),(13,5),(7,5),(4,6),(1,8),(-2,7),(-5,10),(-5,7),(-9,8),(-8,5),(-11,6),(-9,2),(-12,2))
    c.poly("mist",(-9,1),(-6,-3),(-7,-10),(-2,-6),(2,-5),(5,-4),(7,0),(10,1),(14,2),(14,4),(9,5),(6,4),(2,6),(-3,8),(-3,5),(-7,7),(-6,4),(-10,5))
    c.poly("pearl",(-7,-1),(-5,-4),(-6,-8),(-1,-5),(3,-4),(6,-2),(8,1),(13,2),(12,4),(7,3),(4,4),(1,6),(2,3),(-4,6),(-2,2),(-7,4),(-5,1))
    c.poly("grey",(-6,-8),(-3,-4),(-5,-3))
    c.line("white",(-5,-3),(-2,-4),(1,-4),(4,-3))
    c.line("mist",(-2,1),(1,-1),(4,-1),(7,1),(9,1))
    c.poly("dark",(1,-2),(4,-2),(6,-1),(5,1),(3,1))
    if not asleep:
        c.line("eye",(2,-1),(4,0),(5,0));c.dot("light",4,-1)
        if excited:c.dot("cyan",2,0);c.dot("frost",5,-1)
    c.line("white",(0,-3),(2,-3),(5,-2))
    c.poly("outline",(12,1),(15,1),(15,3),(13,4),(12,3));c.dot("slate",13,1)
    if gap:
        c.poly("outline",(0,4),(5,3),(9,4),(13,4),(11,6),(7,5),(8,6+gap),(12,6+gap),(13,5+gap),(12,8+gap),(8,9+gap),(5,8+gap),(2,6))
        c.poly("mouth",(3,4),(9,4),(7,5),(6,5),(7,6+gap),(10,7+gap),(7,7+gap),(4,6))
        c.line("tongue",(5,5+gap//2),(7,6+gap),(10,7+gap))
        c.line("mist",(6,7+gap),(9,8+gap),(12,7+gap))
        c.poly("white",(10,4),(12,4),(11,6))
        if ice_spit:
            c.poly("ice",(5,6),(8,5),(11,6),(9,8),(6,8))
            c.line("frost",(6,6),(8,6),(10,6));c.dot("light",8,6)
    else:
        c.line("dark",(4,4),(7,5),(11,5),(13,4))
        c.line("snow",(5,6),(8,6),(11,6))
    c.map=lambda x,y:(x,y)

def sleeping(c):
    c.poly("dark",(8,36),(10,31),(16,27),(23,24),(31,24),(38,25),(45,27),(50,31),(51,37),(47,41),(40,43),(22,43),(14,42),(8,40))
    c.poly("mist",(9,36),(12,31),(20,26),(29,25),(36,26),(45,29),(49,32),(49,37),(44,41),(32,42),(18,41),(10,39))
    c.poly("pearl",(11,35),(15,30),(21,27),(29,25),(34,26),(41,27),(45,30),(39,29),(40,31),(35,30),(31,33),(32,30),(27,32),(19,35),(18,33),(12,37))
    for x,y,h,w,l in [(16,29,4,2,-3),(23,26,6,3,-4),(30,26,7,3,-4),(37,27,9,4,-5),(43,28,5,2,-2)]:crystal(c,x,y,h,w,l)
    c.line("grey",(17,32),(21,29),(26,28),(28,28))
    # Wrapped tail tip rests beside the muzzle and hides the tucked paws.
    c.poly("dark",(12,32),(9,33),(6,36),(6,39),(9,42),(14,43),(29,43),(36,41),(38,39),(42,38),(37,37),(33,37),(29,38),(21,39),(16,37))
    c.poly("mist",(12,33),(9,35),(8,38),(12,41),(18,42),(28,42),(34,40),(39,38),(33,38),(26,40),(17,38))
    c.poly("snow",(12,33),(10,36),(12,38),(17,40),(23,41),(19,41),(15,41),(11,39),(8,37))
    c.poly("white",(21,40),(25,39),(31,39),(36,38),(33,40),(27,41))
    c.poly("grey",(42,39),(48,38),(54,40),(54,42),(45,42),(40,41))
    head(c,(45,33),14,0,False,True)
    return c.finish()

# Hip and shoulder offsets, with muzzle pivot, pitch, gape and tail lift per pose.
POSE={"idle":[(0,0,55,13,0,0,0),(0,-1,55,12,-2,0,-2)],
      "walk":[(0,0,55,13,2,0,0),(-1,-1,55,12,-1,0,-1),(0,0,55,13,1,0,1),(-1,-1,55,12,0,0,0)],
      "wind_up":[(1,4,55,22,13,0,-6)],
      "charge":[(-1,1,55,16,4,1,-6),(1,-1,55,14,1,1,-5),(-3,-2,56,14,1,1,-9),(0,2,55,17,5,1,-7)],
      "howl":[(1,-1,54,13,-26,2,1),(1,-2,53,15,-60,3,3)],
      "spit":[(0,-1,56,13,-1,3,-1)],"roar":[(1,1,55,14,-13,7,-5)],
      "recover":[(1,2,54,17,8,1,2)]}
def frame(action,i):
    c=Cell()
    if action=="asleep":return sleeping(c)
    hip,shoulder,hx,hy,angle,gape,tip=POSE[action][i]
    def body(x,y):
        k=max(0,min(1,(x-22)/23))
        return (x,y+round((1-k)*hip+k*shoulder))
    joints=WALK[i] if action=="walk" else RUN[i] if action=="charge" else BRACE if action in ("wind_up","roar") else STAND
    for n in [0,1]:
        leg(c,body(23 if n==0 else 47,23),joints[n],n==0,False)
    # The brush tail bends along its length while preserving its white, hooked tip.
    def tail(x,y):
        return x,y+round(hip+(tip-hip)*max(0,min(1,(20-x)/18)))
    c.map=tail
    c.poly("dark",(23,19),(24,23),(20,27),(16,30),(11,33),(6,34),(1,35),(2,32),(0,33),(2,29),(5,26),(3,26),(9,23),(14,23),(17,21))
    c.poly("grey",(22,20),(22,23),(18,27),(13,30),(7,32),(2,34),(3,31),(1,32),(4,28),(8,25),(13,24),(17,22))
    c.poly("snow",(20,21),(17,24),(12,27),(13,25),(8,28),(4,31),(5,29),(2,31),(6,27),(11,24),(16,24))
    c.line("pearl",(7,26),(11,24),(14,24));c.line("mist",(6,31),(9,29),(14,28),(17,25))
    c.map=body
    c.poly("dark",(16,23),(18,19),(23,16),(28,15),(33,15),(37,13),(42,12),(46,10),(51,11),(55,14),(57,20),(54,25),(50,28),(46,31),(42,30),(40,29),(39,31),(37,28),(32,26),(27,25),(23,27),(19,30),(17,28))
    c.poly("mist",(17,23),(19,20),(24,17),(31,16),(35,16),(41,13),(46,12),(50,12),(54,16),(54,21),(50,25),(48,28),(46,27),(44,29),(40,26),(40,28),(36,26),(32,24),(27,24),(23,26),(19,28))
    c.poly("pearl",(18,22),(22,18),(28,16),(33,17),(39,14),(44,13),(49,12),(52,15),(49,19),(45,21),(45,18),(41,22),(40,20),(37,23),(31,23),(34,21),(28,22),(24,25),(24,22),(19,25))
    c.poly("snow",(22,20),(27,17),(35,17),(31,18),(29,20),(30,18),(26,20),(25,19))
    c.poly("grey",(30,25),(34,23),(39,23),(43,20),(40,25),(42,25),(41,28),(37,26))
    for x,y,h,w,l,f in [(24,17,4,2,-4,True),(29,16,6,3,-4,False),(35,15,8,4,-5,False),(39,14,5,3,-1,True),(43,14,12,5,-6,False),(47,14,7,3,-2,False)]:
        crystal(c,x,y,h,w,l,f)
    c.poly("snow",(20,20),(24,17),(28,16),(26,18),(30,17),(33,16),(32,18),(35,16),(38,16),(39,15),(38,17),(32,19),(32,18),(28,19),(26,18),(23,20))
    c.map=lambda x,y:(x,y)
    leg(c,body(22,22),joints[2],True,True);leg(c,body(45,21),joints[3],False,True)
    c.map=body
    c.poly("mist",(17,24),(18,21),(22,18),(27,18),(30,19),(27,21),(25,24),(23,27),(22,25),(19,28))
    c.poly("pearl",(18,23),(20,20),(24,18),(28,18),(26,20),(23,21),(21,24),(21,22))
    # A continuous neck bridge lets the skull rotate freely for the howl.
    c.map=lambda x,y:(x,y)
    c.poly("dark",body(41,15),(hx-4,hy-4),(hx+1,hy+1),(hx+2,hy+7),body(53,24),body(52,28),body(49,26),body(48,30),body(46,28),body(42,31),body(44,25),body(40,26))
    c.poly("mist",body(42,15),(hx-3,hy-3),(hx+1,hy+1),(hx,hy+7),body(52,24),body(52,26),body(49,24),body(48,28),body(47,26),body(43,29),body(45,23),body(41,25))
    c.poly("snow",body(40,16),(hx-5,hy-3),(hx-2,hy),(hx,hy+4),body(52,21),body(50,25),body(49,23),body(46,26),body(47,22),body(42,24),body(45,20),body(39,22),body(42,18),body(38,19))
    c.poly("white",body(42,16),(hx-5,hy-3),(hx-3,hy-1),body(50,17),body(47,19),body(48,17),body(43,20),body(45,17))
    head(c,(hx,hy),angle,gape,action in ("howl","spit","roar"),ice_spit=action=="spit")
    return c.finish()
