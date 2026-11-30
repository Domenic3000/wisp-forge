"""Editable native pixel poses for the 28 x 20 Magma Hound. Requires Pillow."""
from PIL import Image, ImageDraw

PALETTE=["#1a0a08","#4a1a14","#8a3a1a","#ff8a2a","#ffd23a"]
INK,HIDE,RUST,EMBER,EYE=range(1,6)
W,H=28,20

class Art:
    def __init__(self):
        self.im=Image.new("P",(44,36))
        self.im.putpalette([0,0,0]+[int(c[i:i+2],16) for c in PALETTE for i in (1,3,5)])
        self.draw=ImageDraw.Draw(self.im)
        self.map=lambda x,y:(x,y)
    def coordinates(self,p):
        return [(x+8,y+8) for x,y in (self.map(*v) for v in p)]
    def poly(self,c,*p):self.draw.polygon(self.coordinates(p),fill=c)
    def line(self,c,*p,width=1):self.draw.line(self.coordinates(p),fill=c,width=width)
    def dot(self,c,x,y):self.draw.point(self.coordinates([(x,y)]),fill=c)
    def finish(self):
        l,t,r,b=self.im.getbbox()
        assert 8<=l<r<=36 and 8<=t<b<=28,(l,t,r,b)
        im=self.im.crop((8,8,36,28));im.info["transparency"]=0
        return im

# Hind knee / hock / paw and fore elbow / wrist / paw. Coordinates stay in
# actor space while the hip and shoulder follow the animated trunk.
STANCE=[((11,14),(9,16),(11,18)),((18,14),(21,17),(22,18)),
        ((9,14),(6,17),(7,19)),((16,14),(16,17),(16,19))]
TROT=[
 [((10,13),(12,15),(13,17)),((16,14),(15,17),(15,19)),((8,14),(5,16),(5,19)),((19,13),(21,16),(22,19))],
 [((12,14),(11,16),(12,19)),((16,14),(14,15),(15,17)),((8,14),(5,15),(7,17)),((19,14),(20,17),(19,19))],
 [((8,14),(5,16),(5,19)),((20,13),(22,16),(22,19)),((11,14),(12,16),(13,18)),((16,14),(14,17),(14,19))],
 [((8,13),(5,15),(7,17)),((19,14),(20,17),(19,19)),((11,14),(10,17),(10,19)),((16,14),(14,15),(16,17))]]
GALLOP=[
 [((10,13),(11,15),(13,16)),((18,14),(15,15),(14,17)),((11,14),(12,16),(14,18)),((18,14),(14,16),(12,18))],
 [((10,15),(8,17),(9,19)),((18,13),(20,13),(20,15)),((9,14),(6,16),(5,19)),((18,14),(20,15),(19,17))],
 [((8,12),(4,14),(3,16)),((19,12),(22,14),(23,16)),((8,13),(4,15),(1,16)),((19,12),(23,14),(25,16))],
 [((10,13),(8,14),(8,16)),((19,15),(20,17),(19,19)),((10,14),(7,16),(8,18)),((18,15),(17,17),(16,19))]]
TAIL={
 "idle":[[(0,4),(0,6),(2,8),(5,9)],[(1,3),(0,5),(1,7),(5,9)]],
 "trot":[[(1,4),(0,5),(1,7),(5,9)],[(0,5),(1,7),(3,8),(6,8)],[(0,6),(2,7),(4,7),(6,8)],[(0,5),(1,6),(3,7),(6,8)]],
 "wind_up":[[(1,3),(0,5),(1,7),(5,9)]],
 "gallop":[[(0,4),(0,6),(2,8),(5,9)],[(0,7),(2,7),(4,8),(6,9)],[(0,9),(2,8),(4,8),(6,9)],[(0,8),(1,8),(3,9),(6,10)]],
 "spit_fire":[[(1,4),(0,6),(2,8),(5,9)]],"recover":[[(0,6),(1,8),(3,9),(6,10)]]}
def curled(a):
    a.poly(INK,(4,16),(5,13),(8,11),(13,11),(17,12),(19,15),(18,18),(15,19),(7,19),(4,18))
    a.poly(HIDE,(5,16),(6,13),(9,12),(13,12),(16,13),(17,16),(14,18),(7,18))
    for x,y in [(6,13),(9,12),(12,12),(15,13)]:
        a.poly(INK,(x-2,y-3),(x,y-2),(x+1,y),(x-1,y))
        a.line(RUST,(x-2,y-3),(x-1,y-2))
    a.line(RUST,(6,15),(8,13),(11,13),(13,14))
    a.line(EMBER,(8,14),(10,13),(12,14));a.line(RUST,(12,14),(12,16),(14,17))
    # Curled tail turns around the hindquarter and lies across the forepaws.
    a.line(INK,(6,14),(3,15),(3,17),(6,18),(12,18),(15,17),width=2)
    a.line(RUST,(6,14),(4,15),(4,17),(7,18),(11,18))
    a.line(HIDE,(13,19),(16,18),(19,19),(22,19))
    a.poly(INK,(15,15),(15,10),(17,12),(18,11),(19,9),(20,13),(21,15),(25,16),(25,17),(22,18),(18,18))
    a.poly(HIDE,(16,14),(16,12),(18,14),(19,12),(20,15),(23,16),(23,17),(19,16),(17,17))
    a.line(RUST,(17,14),(19,14),(20,15));a.line(INK,(20,15),(21,15))
    return a.finish()

def frame(action,i):
    a=Art()
    if action=="asleep":return curled(a)
    hip={"idle":[0,0],"trot":[0,-1,0,-1],"wind_up":[1],"gallop":[0,1,-1,0],"spit_fire":[0],"recover":[1]}[action][i]
    chest={"idle":[0,1],"trot":[0,-1,0,-1],"wind_up":[2],"gallop":[1,0,-1,2],"spit_fire":[-1],"recover":[1]}[action][i]
    head={"idle":[0,0],"trot":[0,-1,0,-1],"wind_up":[5],"gallop":[2,1,2,3],"spit_fire":[-1],"recover":[2]}[action][i]
    def body(x,y):return x,y+(hip if x<=11 else round(hip+(chest-hip)*min(1,(x-11)/6)))
    joints=TROT[i] if action=="trot" else GALLOP[i] if action=="gallop" else STANCE
    if action=="wind_up":
        joints=[((11,14),(10,16),(11,18)),((18,15),(21,17),(22,18)),((10,15),(7,16),(6,19)),((17,16),(19,17),(20,19))]
    def leg(n):
        hind=n%2==0;near=n>=2
        root=body(9 if hind else 18,10 if hind else 11)
        knee,hock,paw=joints[n];x,y=paw
        a.line(INK,root,knee,hock,width=2)
        a.line(INK,hock,paw)
        a.line(HIDE if not near else RUST,root,knee,hock)
        a.line(HIDE,hock,paw);a.line(INK,paw,(x+2,y))
        if near:a.line(RUST,(x,y-1),(x+1,y-1))
    leg(0);leg(1)
    points=TAIL[action][i]+[body(8,10)]
    a.line(INK,*points);a.line(HIDE,*[(x,y+1) for x,y in points[1:]])
    a.line(RUST,*points[1:4])
    a.map=body
    a.poly(INK,(6,10),(8,8),(11,7),(14,8),(17,7),(19,6),(21,6),(21,9),(20,12),(18,14),(16,14),(13,12),(11,11),(9,13),(7,14))
    a.poly(HIDE,(7,10),(9,8),(12,8),(14,9),(18,7),(20,7),(20,10),(18,13),(16,13),(14,11),(11,10),(9,12),(7,13))
    a.poly(RUST,(7,11),(8,9),(10,8),(12,8),(10,9),(9,11),(8,12))
    for x,y,h in [(9,8,2),(12,8,3),(15,8,3),(18,7,4)]:
        a.poly(INK,(x-2,y-h),(x,y-h+1),(x+1,y),(x-1,y+1))
        a.line(RUST,(x-2,y-h),(x-1,y-h+1))
    a.line(RUST,(11,9),(13,9),(15,11),(16,11),(17,12))
    a.line(EMBER,(12,9),(13,9),(15,11))
    a.line(RUST,(15,8),(16,9),(18,9),(19,8))
    a.line(EMBER,(17,12),(17,10),(19,8))
    if action in ("wind_up","spit_fire"):
        a.line(EMBER,(8,12),(9,10),(11,9))
        a.line(EMBER,(14,8),(16,10),(17,10))
        a.line(EMBER,(18,9),(20,8),(20,7))
    a.map=lambda x,y:(x,y)
    leg(2);leg(3)
    # The neck bridges the moving shoulder and skull, including the low charge tell.
    a.poly(INK,body(17,8),(20,4+head),(22,4+head),(24,6+head),(22,8+head),body(20,11),body(18,13),body(17,10))
    a.poly(HIDE,body(18,8),(20,5+head),(22,5+head),(22,7+head),body(19,10),body(18,12))
    a.line(RUST,body(18,9),(20,6+head),(21,5+head))
    a.line(EMBER,body(17,12),body(18,11),body(18,10))
    if action in ("spit_fire","wind_up"):a.line(EMBER,body(18,10),(20,7+head),(21,6+head))
    a.map=lambda x,y:(x,y+head)
    a.poly(INK,(20,6),(20,1),(22,3),(23,3),(24,1),(24,4),(25,5),(25,6),(27,6),(27,8),(24,8),(22,7),(21,8))
    a.poly(HIDE,(21,5),(21,3),(22,4),(23,4),(24,3),(24,5),(25,6),(26,7),(24,7),(22,6),(21,7))
    a.line(RUST,(21,2),(22,4),(24,4));a.line(RUST,(24,6),(25,7),(26,7))
    a.dot(EYE,24,5);a.dot(INK,27,6)
    if action=="spit_fire":
        a.poly(INK,(21,7),(22,8),(23,10),(25,11),(27,10),(26,12),(24,12),(22,10))
        a.line(EMBER,(22,8),(23,9),(24,10));a.line(RUST,(24,11),(26,11))
    return a.finish()
