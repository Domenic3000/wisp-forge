"""Pixel maps, costume layers, and authored key poses for the 32 px player."""
from PIL import Image, ImageDraw
from mage_backstep import apply_pose, CLOAK as BACKSTEP_CLOAK, wrap_hem

COLORS={
    "i":"#120A1A","v":"#30203F","s":"#4B2A60","p":"#693B83","h":"#92579F","l":"#B174AE",
    "g":"#D28B4F","G":"#F5B058","k":"#3E211B","b":"#80412A","B":"#A45E37",
    "e":"#EDB4FF","a":"#7740B3","A":"#BD83F3","j":"#E5C5FF","t":"#216B81",
    "T":"#6ACFD0","r":"#9D405D","R":"#F18A91","m":"#C7AC84","f":"#221328"}
IDX={k:i+1 for i,k in enumerate(COLORS)}
PAL=[0,0,0]+[int(v[n:n+2],16) for v in COLORS.values() for n in (1,3,5)]
GRIP=(24,23)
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

# The downturned tip and two single-pixel eye lights follow the earlier 16x24 body.
HOOD=[".....iiii.....","...iihhhhi....","..ihlhppphi...",".ihhpsppphGi..",
      "ihisvsphgGiii.",".i.ivspgGiffii","...ivspgiefiei","...ivvsgifffii",
      "....ivpsiiiii.",".....iii......"]
def hood(c,x,y,look=False,closed=False):
    rows=[row.replace("e","i") if closed else row for row in HOOD]
    c.stamp([r[::-1] for r in rows] if look else rows,x,y)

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

def params(a,i):
    # head, neck, pelvis rake, knees/feet, camera-side elbow/fist,
    # staff-side elbow/fist. Foot coordinates locate the bottom of the sole.
    p=dict(head=(9,7),neck=(16,16),bend=0,
           farleg=((14,27),(12,31)),nearleg=((18,27),(18,31)),
           free_arm=((12,20),(12,22)),staff_arm=((21,20),(24,20)))
    def setp(**kw):p.update(kw)
    if a=="idle" and i in (1,2):setp(head=(9,6),free_arm=((12,19),(12,21)))
    if a=="glance_back":setp(head=(8,7),free_arm=((11,20),(10,21)))
    if a=="walk":
        far=[((16,27),(19,31)),((16,27),(17,31)),((14,27),(13,31)),((12,27),(10,31)),((12,25),(12,29)),((16,25),(17,29))]
        near=[((13,27),(10,31)),((12,26),(12,29)),((17,25),(17,29)),((19,27),(21,31)),((18,27),(18,31)),((16,27),(15,31))]
        hx=[9,10,9,9,10,9][i];hy=[7,8,7,6,7,6][i]
        setp(head=(hx,hy),neck=(16,hy+9),farleg=far[i],nearleg=near[i],
             free_arm=[((13,20),(12,22)),((12,20),(10,21)),((11,19),(9,20)),((11,18),(9,18)),((12,19),(11,20)),((13,19),(13,22))][i])
    if a=="jump":
        if i==0:
            # The trailing boot drives against the floor as the forward knee rises.
            setp(head=(10,6),neck=(17,15),bend=-1,farleg=((13,26),(10,31)),
                 nearleg=((21,23),(19,27)),free_arm=((13,17),(12,15)),staff_arm=((22,18),(24,20)))
        else:setp(head=(10,3),neck=(17,12),nearleg=((21,22),(21,25)),farleg=((13,22),(10,23)),free_arm=((13,15),(11,13)),staff_arm=((21,18),(24,20)))
    if a=="fall":setp(head=(9,5),neck=(16,14),nearleg=((19,25),(20,29)),farleg=((13,24),(11,27)),free_arm=((11,16),(9,13)))
    if a=="float":setp(head=(9,3),neck=(16,12),nearleg=((20,23),(18,26)),farleg=((13,23),(13,25)),free_arm=((11,16),(8,15)))
    if a=="float" and i in (1,2):
        setp(head=(9,2),neck=(16,11),nearleg=((20,22),(18,25)),farleg=((13,22),(13,24)),
             free_arm=((11,15),(8,14)),staff_arm=((21,19),(24,20)))
    if a=="land":setp(head=(10,12),neck=(17,20),bend=-1,nearleg=((21,27),(20,31)),farleg=((10,28),(11,31)),free_arm=((11,22),(10,25)),staff_arm=((21,22),(24,20)))
    if a=="cast":
        if i==0:setp(head=(8,7),neck=(15,16),free_arm=((11,20),(10,23)),staff_arm=((20,18),(22,14)))
        else:setp(head=(11,7),neck=(18,16),bend=-2,free_arm=((12,20),(10,22)),staff_arm=((23,21),(28,17)))
    if a=="cast_up":setp(head=(9,7),staff_arm=((24,14),(25,7)),free_arm=((11,21),(10,23)))
    if a=="cast_down":setp(head=(10,9),neck=(17,17),bend=-1,staff_arm=((22,22),(25,26)),free_arm=((12,21),(10,20)))
    if a=="hurt":setp(head=(6,8),neck=(14,17),bend=2,nearleg=((19,27),(20,31)),farleg=((11,27),(11,30)),free_arm=((10,16),(8,13)),staff_arm=((20,19),(24,20)))
    if a=="dig":
        if i==0:setp(head=(13,11),neck=(19,20),bend=-3,free_arm=((16,21),(19,24)),staff_arm=((23,23),(25,26)),nearleg=((21,27),(21,31)),farleg=((12,28),(10,31)))
        else:setp(head=(6,7),neck=(14,16),bend=2,free_arm=((12,18),(15,16)),staff_arm=((21,17),(24,13)),nearleg=((19,26),(20,31)),farleg=((12,26),(11,31)))
    if a=="die":
        if i==0:setp(head=(7,9),neck=(14,18),bend=2,farleg=((10,27),(11,31)),nearleg=((18,27),(21,30)),free_arm=((10,18),(8,16)),staff_arm=((20,20),(23,23)))
        if i==1:setp(head=(10,12),neck=(16,20),bend=-2,farleg=((11,29),(9,31)),nearleg=((21,29),(17,31)),free_arm=((12,24),(11,27)),staff_arm=((21,24),(22,27)))
        if i==2:setp(head=(13,17),neck=(17,23),bend=-4,farleg=((11,29),(8,31)),nearleg=((18,28),(15,31)),free_arm=((14,27),(12,29)),staff_arm=((22,27),(24,30)))
    return apply_pose(a,i,p)

def swim(c,i):
    # Horizontal key poses keep the face readable and open space between the kicking boots.
    leg(c,(14,20),(9,18 if i else 23),(5,20 if i else 24),True)
    leg(c,(16,21),(11,24 if i else 19),(7,26 if i else 21),False)
    c.poly("i",(11,18),(16,15),(21,16),(23,19),(20,22),(15,23),(10,21))
    c.poly("p",(12,19),(17,16),(20,16),(21,19),(18,21),(14,22),(11,21))
    c.ln("G",(12,18),(11,20),(13,21));c.ln("k",(16,17),(15,21))
    c.stamp([".m.m","RrTt",".r.t"],13,19);c.stamp([".G.","gAa",".a."],18,16)
    hood(c,15,7 if i else 8)
    sleeve(c,(18,18),(15,21) if i else (22,19),(11,21) if i else (26,17),True)

def heap(c):
    # Side-lying figure. Bent trouser legs and two boots break the left silhouette.
    leg(c,(14,28),(10,26),(7,28),True)
    leg(c,(15,28),(12,28),(9,31),False)
    c.poly("i",(10,27),(13,25),(17,25),(21,27),(21,30),(17,31),(11,30))
    c.poly("p",(11,27),(14,26),(17,26),(20,28),(18,30),(12,29))
    c.ln("g",(12,27),(11,28),(12,29))
    c.stamp(["m.m","RrT",".rt"],13,26)
    hood(c,17,21,closed=True)
    sleeve(c,(20,28),(17,29),(15,29),True)

def cape_anchor(a,i):
    """Rear collar attachment in body pixel coordinates."""
    if a=="swim":return (17,17)
    if a=="die" and i==3:return (18,27)
    tx,ty=params(a,i)["neck"]
    return tx-3,ty+1

# Positions along the windward edge, then the two ends of the flared hem.
# These are screen-space key poses. The collar follows the body, while the
# fold and tips have their own phase, giving the fabric a delayed swing.
_CLOAK={
    "idle":[((10,21),(5,27),(14,29)),((10,20),(6,26),(15,29)),
            ((11,20),(7,27),(15,30)),((11,21),(6,28),(14,30))],
    "blink":[((10,21),(5,27),(14,29))],
    "glance_back":[((9,20),(4,26),(14,28))],
    "walk":[((9,21),(4,26),(13,29)),((10,22),(5,27),(14,30)),
            ((10,21),(6,27),(15,29)),((9,20),(4,26),(14,28)),
            ((9,21),(2,24),(13,28)),((8,19),(2,23),(12,28))],
    "jump":[((10,20),(5,27),(14,30)),((11,16),(6,23),(14,26))],
    "fall":[((9,13),(3,7),(5,17)),((6,14),(2,4),(10,7))],
    # In hover the upper fold starts the ripple. The two hem corners follow a beat later.
    "float":[((9,16),(3,16),(9,22)),((8,14),(3,15),(8,20)),
             ((9,13),(4,12),(8,19)),((10,15),(3,13),(9,21))],
    "land":[((10,19),(2,19),(9,25))],
    "cast":[((10,20),(5,26),(13,29)),((9,17),(1,17),(7,26))],
    "cast_up":[((10,21),(4,26),(12,30))],
    "cast_down":[((10,18),(3,16),(6,24))],
    "hurt":[((7,18),(2,21),(9,28))],
    "swim":[((10,15),(2,10),(4,18)),((10,13),(2,15),(7,20))],
    "dig":[((11,20),(3,19),(8,26)),((8,21),(3,26),(12,30))],
    "die":[((8,21),(2,25),(10,29)),((9,24),(4,28),(12,30)),
           ((10,26),(4,28),(11,31)),((10,25),(3,27),(8,30))]
}
_CLOAK.update(BACKSTEP_CLOAK)

def cloak(c,a,i):
    root=cape_anchor(a,i)
    bend,outer,inner=_CLOAK[a][i]
    def between(u,v,t):
        return (u[0]+round((v[0]-u[0])*t),u[1]+round((v[1]-u[1])*t))
    def shift(p,x,y):return (p[0]+x,p[1]+y)
    # Two pleats share a narrow collar and spread out at the hem. A fold
    # turns under at the lower-left edge, with a broken band of gold piping.
    collar=shift(root,2,0)
    lip=shift(between(outer,inner,.28),0,1)
    notch=shift(between(outer,inner,.54),0,-1)
    low=shift(between(outer,inner,.76),0,1)
    back=between(collar,inner,.54)
    edge1=between(root,bend,.50)
    edge2=shift(between(bend,outer,.6),-1,0)
    outline=(root,edge1,bend,edge2,outer,lip,notch,low,inner,back,collar)
    c.poly("s",*outline)
    ridge=between(bend,back,.38)
    c.poly("p",root,bend,edge2,outer,lip,between(notch,ridge,.43),ridge)
    c.poly("v",ridge,between(notch,ridge,.43),notch,low,between(low,back,.68))
    c.poly("p",collar,shift(back,-1,0),inner,low,between(low,back,.68))
    c.ln("i",*outline,root)
    # The piping sits one pixel inboard so the garment keeps its outline.
    toward=between(bend,back,.4)
    def inboard(p):
        delta=(toward[0]-p[0],toward[1]-p[1]);length=max(1,abs(delta[0]),abs(delta[1]))
        return shift(p,round(delta[0]/length),round(delta[1]/length))
    c.ln("g",inboard(outer),inboard(lip),inboard(notch))
    c.dot("G",*inboard(lip))
    c.ln("g",inboard(low),inboard(inner))
    c.ln("h",between(root,ridge,.25),ridge,between(ridge,lip,.48))

def merged(bottom,top):
    out=bottom.copy()
    mask=Image.frombytes("L",top.size,bytes(255 if value else 0 for value in top.tobytes()))
    out.paste(top,(0,0),mask)
    return out

def _layers(a,i):
    # The far sleeve and cape share the back layer. Its gripping fingers
    # are in front of the shaft but remain behind the tunic and camera-side arm.
    back,c,fingers=Canvas(),Canvas(),Canvas()
    cloak(back,a,i)
    if a=="swim":
        hand=GRIP
        sleeve(back,(20,18),(21,22) if i else (24,19),hand,False)
        swim(c,i)
    elif a=="die" and i==3:
        hand=(28,29);sleeve(back,(21,28),(25,29),hand,False)
        heap(c)
    else:
        p=params(a,i);tx,ty=p["neck"];bend=p["bend"]
        elbow,posed_hand=p["staff_arm"]
        hand=posed_hand if a in ("cast","cast_up","cast_down","dig","die") else GRIP
        sleeve(back,(tx+2,ty+1),elbow,hand,False)
        hip_y=min(28,ty+8)
        leg(c,(tx-2+bend,hip_y),*p["farleg"],True)
        leg(c,(tx+1+bend,hip_y),*p["nearleg"],False)
        if a in ("walk_backwards","stop"):wrap_hem(c,a,i)
        torso(c,tx,ty,bend,folded=(a=="die" and i==2))
        hood(c,*p["head"],look=a=="glance_back",closed=a=="blink" or (a=="die" and i==2))
        sleeve(c,(tx-2,ty+2),*p["free_arm"],True)
    fist(fingers,hand)
    fore=c.finish();digits=fingers.finish()
    visible=Image.frombytes("P",digits.size,bytes(0 if v else d for v,d in zip(fore.tobytes(),digits.tobytes())))
    visible.putpalette(PAL);visible.info["transparency"]=0
    return back.finish(),merged(digits,fore),visible,hand

def render_layers(a,i):
    """Draw back, the rotated far-hand staff, then front. Coordinates are pixel indices."""
    back,front,_,hand=_layers(a,i)
    return back,front,hand

def render(a,i):
    back,front,visible,hand=_layers(a,i)
    return merged(back,front),visible,hand

STAFF=["..ibb..",".iBGbi.","iB...Bi","ib.Aa.i","ibAjAa.","ib.aa.i",".Bbiibi","..iGBi.","..ibBi.","..iBi..","..iBi..","..ibi..","..ibi..","..iBi..","..ibi..","..ibi..","..ibi..","..ibi..","..iGi..","..ibi..","..iBi..","..ibi..","..ibi..","..ibi..","..iBi..","..ibi..","..ibi..","..ibi..","..ibi..","..iGi..","..ibi..","...i..."]
def staff():
    im=indexed((7,32));mask=Image.new("L",im.size)
    for y,row in enumerate(STAFF):
        assert len(row)==7
        for x,c in enumerate(row):
            if c!=".":im.putpixel((x,y),IDX[c])
            if c in "aAj":mask.putpixel((x,y),{"a":100,"A":178,"j":255}[c])
    return im,mask,(3,21)





