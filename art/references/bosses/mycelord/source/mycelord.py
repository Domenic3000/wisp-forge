"""Editable native geometry for The Mycelord. Requires Pillow."""
from math import hypot,cos,sin,pi
from PIL import Image,ImageDraw

COLORS={"ink":"#241D34","deep":"#382440","aubergine":"#4E2E53","plum":"#6B3D70",
        "violet":"#895297","mauve":"#AA71AD","lilac":"#C893C2","blush":"#DEB4D0",
        "shadowspot":"#AB8995","ochre":"#D1AC9E","cream":"#F2D7B2","pale":"#FFF0D0",
        "gill":"#234B52","jade":"#297D79","teal":"#44B8A4","aqua":"#79E8CB","spark":"#C9FFE4"}
PALETTE=list(COLORS.values());ID={k:i+1 for i,k in enumerate(COLORS)}
class Cell:
    def __init__(self):
        self.im=Image.new("P",(88,104));self.d=ImageDraw.Draw(self.im)
        self.im.putpalette([0,0,0]+[int(c[i:i+2],16) for c in PALETTE for i in (1,3,5)])
        self.map=lambda x,y:(x,y)
    def xy(self,ps):return [(16+round(x),16+round(y)) for x,y in (self.map(*p) for p in ps)]
    def poly(self,c,*ps):self.d.polygon(self.xy(ps),fill=ID[c])
    def line(self,c,*ps):self.d.line(self.xy(ps),fill=ID[c])
    def dot(self,c,x,y):self.d.point(self.xy([(x,y)])[0],fill=ID[c])
    def end(self):
        l,t,r,b=self.im.getbbox();assert 16<=l<r<=72 and 16<=t<b<=88,(l-16,t-16,r-16,b-16)
        im=self.im.crop((16,16,72,88));im.info["transparency"]=0;return im
def straight(x,y):return x,y
def sweep(c,col,pts):
    left=[];right=[]
    for i,(x,y,r) in enumerate(pts):
        a,b=pts[max(i-1,0)],pts[min(i+1,len(pts)-1)]
        dx,dy=b[0]-a[0],b[1]-a[1];n=hypot(dx,dy) or 1
        left.append((x-dy*r/n,y+dx*r/n));right.append((x+dy*r/n,y-dx*r/n))
    c.poly(col,*left,*reversed(right))
def strand(c,pts,far=False):
    sweep(c,"ink",pts)
    sweep(c,"aubergine" if far else "plum",[(x,y,max(.08,r-.7)) for x,y,r in pts])
    sweep(c,"plum" if far else "mauve",[(x-.33*r,y-.1*r,max(.08,r*.37)) for x,y,r in pts])
    if max(p[2] for p in pts)>3:
        sweep(c,"violet" if far else "lilac",[(x-.46*r,y-.24*r,max(.07,r*.14)) for x,y,r in pts])
def shelf(c,x,y,r):
    c.poly("aubergine",(x-r,y),(x-r*.6,y-2),(x,y-3),(x+r*.6,y-2),(x+r,y),(x+1,y+2),(x,y+3),(x-1,y+1))
    c.poly("violet",(x-r,y),(x-r*.5,y-2),(x,y-2),(x+r*.7,y-1),(x+r,y))
    c.line("ochre",(x-r+1,y-1),(x-1,y-2),(x+1,y-2));c.line("mauve",(x-r+1,y),(x,y+1),(x+r-1,y))

# Small jets of lit spores leave the gills on the burst frame.
SPORE_CLUSTERS=[[(1,29,"jade"),(2,29,"teal"),(2,28,"aqua")],
                [(5,32,"teal"),(6,32,"aqua")],[(8,28,"teal")],
                [(51,26,"teal"),(52,25,"aqua"),(52,26,"jade")],
                [(54,29,"teal")],[(47,30,"aqua")]]
def arm(c,shoulder,elbow,palm,far,planted=False):
    (x,y),(k,l),(p,q)=shoulder,elbow,palm
    strand(c,[(x,y,3.7),(x+(k-x)*.55-1,y+(l-y)*.55,3.4),(k,l,2.5),((k+p)/2+1,(l+q)/2,2.8),(p,q,2)],far)
    strand(c,[(x+1,y,1.3),(k+1,l-1,1.1),(k-1,l+3,1.25),(p-1,q,1.1)],far)
    c.line("jade" if far else "teal",(k+1,l-2),(k,l),(k,l+1))
    for du,dv in [(-2,4),(1,6),(4,4)]:
        end=71 if planted else q+dv
        strand(c,[(p+(du//2),q-1,1.25),(p+du,q+2,1.0),(p+du+(1 if planted else -1),end,.1)],far)
def leg(c,hip,knee,foot,far):
    (x,y),(k,l),(p,q)=hip,knee,foot
    strand(c,[(x,y,4.7),((x+k)/2+1,(y+l)/2,4),(k,l,3),((k+p)/2-.7,(l+q)/2,2.7),(p,q-3,2.7)],far)
    strand(c,[(x-2,y,1.5),(k+1,l-3,1.45),(k,l+1,1.25),(p-1,q-3,1.2)],far)
    for dx,up in [(-5,0),(1,1),(6,0)]:
        strand(c,[(p,q-5,2),(p+dx*.3,q-2.6,1.6),(p+dx*.7,q-1-up,.8),(p+dx,q-up,.1)],far)
    if not far:c.line("teal",(k-1,l+3),(k-1,l+5));shelf(c,k+1,l-1,3)

def cap(c,cx,cy,w,h,tilt,lit,sleep):
    # Crown spots and gill ridges share the cap transform as it inflates and fans out.
    c.map=lambda x,y:(cx+x*w,cy+y*h+x*tilt)
    c.poly("ink",(-21,0),(-20,-4),(-17,-7),(-13,-8),(-10,-11),(-7,-14),(-4,-16),(-1,-16),(0,-14),(2,-13),(6,-12),(10,-10),(14,-9),(17,-7),(19,-4),(22,-2),(23,0),(21,2),(18,2),(15,4),(12,4),(9,6),(5,7),(2,6),(-2,7),(-6,6),(-9,5),(-13,6),(-16,4),(-19,4))
    c.poly("gill" if not sleep else "deep",(-20,0),(-15,-4),(-7,-4),(1,-4),(9,-4),(17,-3),(22,0),(19,1),(16,2),(13,3),(10,4),(6,6),(2,5),(-2,6),(-8,4),(-12,5),(-16,3),(-18,3))
    for a,b in [(-18,-10),(-15,-8),(-11,-6),(-8,-4),(-5,-2),(-1,1),(3,3),(6,4),(10,5),(14,6),(18,8),(21,10)]:
        c.line("plum" if sleep else "teal" if lit else "jade",(a,-1),((a+b)*.5,1),(b,4))
        if lit:c.dot("aqua",a,0)
    # Undulating brim: the near rim crosses in front of the radial gills.
    c.poly("aubergine",(-21,0),(-20,-4),(-17,-7),(-13,-8),(-10,-11),(-7,-14),(-4,-16),(-1,-16),(0,-14),(3,-12),(7,-11),(10,-9),(15,-8),(18,-5),(20,-3),(23,-1),(23,1),(20,0),(17,-1),(13,0),(10,2),(7,2),(4,1),(0,1),(-3,3),(-6,3),(-9,1),(-12,0),(-15,1),(-18,3),(-20,2))
    c.poly("violet",(-20,0),(-19,-3),(-16,-6),(-12,-7),(-9,-11),(-5,-14),(-2,-15),(-2,-13),(1,-11),(7,-10),(11,-8),(15,-7),(19,-3),(21,-2),(17,-2),(14,-2),(10,0),(7,1),(3,0),(-1,0),(-4,2),(-7,2),(-10,0),(-13,-1),(-16,0),(-18,2))
    c.poly("mauve",(-19,0),(-17,-4),(-12,-6),(-9,-10),(-5,-13),(-3,-14),(-4,-11),(-7,-9),(-9,-7),(-9,-5),(-12,-3),(-15,-3),(-17,-1))
    c.poly("plum",(-5,-11),(-2,-13),(0,-11),(4,-10),(8,-9),(9,-7),(14,-6),(17,-4),(13,-5),(9,-5),(6,-7),(1,-7),(-2,-9))
    c.line("lilac",(-19,1),(-17,-1),(-14,-2),(-11,-1));c.line("mauve",(-6,2),(-3,2),(0,0),(3,0))
    for x,y,r in [(-13,-4,2),(-6,-10,1),(-4,-5,2),(1,-9,1),(5,-4,2),(11,-6,1),(16,-3,1),(-9,-2,.7)]:
        c.poly("shadowspot",(x-r,y),(x-r+1,y-1),(x+r-.4,y-1),(x+r+1,y),(x+r,y+1),(x,y+1))
        c.line("cream",(x-r,y),(x-.4,y-1),(x+r-.3,y-1));c.dot("pale",x-1 if r>1 else x,y-1)
    c.map=straight

# Pelvis, shoulder and mask height offsets, elbow/palm pairs; planted roots
# hold the ground under load while passing feet lift in the slow walk.
def frame(action,i):
    c=Cell()
    default=((27,47),(27,34),(34,26),(14,44),(10,54),(39,42),(43,50),(19,71),(35,71))
    pose={
      "idle":[default,((27,47),(27,33),(34,25),(14,43),(10,53),(39,41),(43,49),(19,71),(35,71))],
      "walk":[((27,48),(28,35),(35,27),(14,45),(10,54),(40,43),(45,50),(14,71),(39,71)),
              ((27,46),(27,33),(34,25),(14,43),(12,52),(38,42),(41,51),(21,71),(32,67)),
              ((28,48),(27,35),(34,27),(16,47),(16,56),(38,43),(39,52),(33,71),(20,71)),
              ((27,46),(27,33),(34,25),(15,43),(14,53),(39,41),(44,47),(29,67),(25,71))],
      "spore_cloud":[((27,46),(26,32),(33,24),(14,38),(17,31),(41,36),(43,30),(18,71),(36,71)),
                     ((27,49),(27,36),(34,28),(12,38),(4,37),(43,34),(50,34),(16,71),(38,71))],
      "ground_burst":[((27,46),(26,33),(34,25),(12,37),(9,29),(40,35),(45,28),(17,71),(37,71)),
                      ((27,53),(28,44),(36,38),(15,54),(10,66),(42,54),(46,66),(16,71),(37,71))],
      "spit":[((26,47),(25,35),(31,26),(14,45),(12,54),(36,46),(41,51),(18,71),(35,71)),
              ((28,49),(31,36),(40,27),(17,45),(11,52),(41,46),(44,52),(17,71),(36,71))],
      "recover":[((27,50),(28,39),(35,31),(15,49),(12,59),(40,48),(43,54),(19,71),(35,71))],
      "asleep":[((26,52),(25,42),(31,36),(16,50),(21,56),(36,48),(34,56),(19,71),(34,71))]}[action][i]
    hip,sh,face,el,palm,fel,fp,near,far=pose
    hx,hy=hip;sx,sy=sh;fx,fy=face
    leg(c,(hx+3,hy),(far[0]+1,round((hy+far[1])/2)),far,True)
    arm(c,(sx+4,sy),fel,fp,True,action=="ground_burst" and i==1)
    leg(c,(hx-2,hy),(near[0]-1,round((hy+near[1])/2)),near,False)
    # Twisted, stipe-like torso with shelves growing directly from the flank.
    for offset,r in [(0,7),(-2,3),(2,2.7)]:
        strand(c,[(hx+offset,hy+3,r*.7),(hx+offset-1,hy-3,r*.8),(sx+offset+1,sy+6,r),(sx+offset,sy,r),(fx-4+offset,fy+2,r*.65)])
    c.line("jade",(sx+3,sy+1),(sx+2,sy+5),(sx+3,sy+8),(hx+1,hy-1))
    c.line("teal",(sx+2,sy+4),(sx+3,sy+7));shelf(c,hx+3,hy-2,3);shelf(c,sx-3,sy+2,4)
    arm(c,(sx-4,sy),el,palm,False,action=="ground_burst" and i==1)
    shelf(c,sx-7,sy-1,4);shelf(c,el[0],el[1]-1,2)
    # The face is set into the stem, its forward lip projects under the brim.
    c.map=lambda x,y:(fx+x,fy+y+(0 if action=="asleep" else 3))
    c.poly("deep",(-6,-3),(-2,-5),(3,-5),(6,-2),(6,1),(8,2),(7,5),(5,6),(4,9),(2,8),(0,10),(-1,6),(-4,7),(-3,4),(-6,5))
    c.poly("mauve",(-5,-3),(-1,-4),(3,-4),(5,-1),(5,1),(7,2),(6,4),(4,5),(3,7),(2,6),(0,8),(0,4),(-3,5),(-2,2),(-5,3))
    c.poly("lilac",(-3,-2),(0,-3),(3,-3),(5,0),(4,1),(2,0),(0,2),(-3,2))
    c.poly("deep",(-3,0),(-1,-1),(2,-1),(1,1),(-1,2),(-3,1));c.dot("deep",5,-1)
    if action!="asleep":
        c.line("teal",(-2,0),(-1,1),(1,0));c.line("aqua",(-1,0),(1,-1));c.dot("spark",0,0);c.dot("aqua",5,-1)
    c.line("lilac",(-4,-1),(-1,-2),(2,-2))
    spit=action=="spit"
    c.poly("deep",(3,3),(5,2),(7,2),(7,4),(4,5),(2,5))
    if spit:
        c.poly("jade",(3,3),(5,2),(7,2),(8+i,3),(8+i,5),(5,6),(3,5))
        c.line("teal",(4,3),(6,2),(8+i,3));c.line("deep",(5,4),(8+i,4))
        if i==1:c.line("aqua",(7,4),(10,4))
    else:c.dot("plum",5,4)
    c.map=straight
    w,h,dy,tilt={
      "idle":[(.95,1,0,-.02),(.97,1,0,-.02)],
      "walk":[(.96,1,0,.045),(.96,1,0,-.035),(.96,1,0,.025),(.96,1,0,-.04)],
      "spore_cloud":[(.94,1.25,2,-.03),(1.14,.73,-1,-.018)],
      "ground_burst":[(.94,1.02,0,-.05),(1.04,.81,0,.10)],
      "spit":[(.96,1.03,0,-.10),(.94,.94,-1,.05)],
      "recover":[(.96,.93,1,.06)],"asleep":[(.98,.85,2,.11)]}[action][i]
    cap(c,fx-7,fy-5+dy,w,h,tilt,action=="spore_cloud",action=="asleep")
    if action=="spore_cloud" and i==1:
        for cluster in SPORE_CLUSTERS:
            for x,y,col in cluster:c.dot(col,x,y)
    if action=="ground_burst" and i==1:
        for x,sign in [(palm[0],-1),(fp[0],1)]:
            strand(c,[(x,68,1.6),(x+3*sign,70,1.1),(x+6*sign,68,.8),(x+8*sign,65,.2)])
            c.line("teal",(x+3*sign,70),(x+5*sign,69))
    return c.end()
