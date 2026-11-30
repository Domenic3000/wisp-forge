"""Right-facing village sprites. Values are semantic IDs in the original palette."""
from math import cos,sin,radians
from PIL import Image, ImageDraw

ROLES=("townsfolk","shopkeeper","smith","farmer","trader","outpost","spear_shield","sword_shield")
ROWS=dict(stand=1,breathe=1,blink=1,sleep=1,walk=4,talk=2,wave=2,work=2,flee=4,jab=1)
GLYPHS=".123456789abcdefghijklmno"

class Ink:
    def __init__(self,w):
        self.w=w;self.im=Image.new("L",(w+16,40));self.d=ImageDraw.Draw(self.im)
    def pts(self,xy):return [(x+8,y+8) for x,y in xy]
    def p(self,col,*pts,edge=None):self.d.polygon(self.pts(pts),fill=col,outline=edge)
    def l(self,col,*pts,w=1):self.d.line(self.pts(pts),fill=col,width=w)
    def pt(self,col,x,y):self.d.point((x+8,y+8),fill=col)
    def stamp(self,x,y,rows):
        for j,row in enumerate(rows):
            for i,k in enumerate(row):
                if k!=".":self.pt(GLYPHS.index(k),x+i,y+j)
    def finish(self):
        l,t,r,b=self.im.getbbox()
        assert 8<=l<r<=self.w+8 and 8<=t<b<=32,(l-8,t-8,r-8,b-8)
        return self.im.crop((8,8,8+self.w,32))

def face(c,x,y,role,blink,mouth):
    # Single visible eye, stepped brow, projecting nose, chin and exposed neck.
    c.stamp(x,y,["..11111...",".1677661..","166666661.","156563441.","1553234n1.","1153433441",".15333331.","..1223o31.","...12331.."])
    if blink:c.l(2,(x+6,y+4),(x+7,y+4))
    if mouth:c.l(24,(x+6,y+6),(x+8,y+6));c.pt(1,x+7,y+7)
    if role=="smith":
        c.l(5,(x+2,y+5),(x+4,y+7),(x+7,y+7));c.l(6,(x+3,y+6),(x+5,y+7));c.pt(7,x+4,y+6)
    if role=="trader":
        c.stamp(x-2,y+3,[".15","165","161",".11"])
    if role=="farmer":
        c.stamp(x-2,y,["....11111.....","...1ggfff1....","...1feeeef1...","11gggggffffff1"])
    if role=="outpost":
        c.l(14,(x,y+3),(x+4,y+2),(x+7,y+2));c.l(16,(x+1,y+3),(x+3,y+3))
    if role.endswith("shield"):
        c.stamp(x-1,y,["...11111...",".1lmmllk1..","1klllklkk1.","1kmmlllllk1",".1k1......."])

def foot(c,pos,near):
    x,y=pos;c.stamp(x-1,y-2,["1ih.","1jj1","1111"] if near else ["1hh.","1ii1","1111"])
def leg(c,hip,knee,heel,near):
    end=heel[0],heel[1]-2
    c.l(1,hip,knee,end,w=4);c.l(12 if near else 11,hip,knee,end,w=2)
    if near:c.l(13,(knee[0],knee[1]-1),knee)
    foot(c,heel,near)
def hand(c,pt,glove=False,far=False):
    x,y=pt;c.stamp(x-1,y-1,[".11","jii",".11"] if glove else [".11","432",".11"] if not far else [".11","321",".11"])
def arm(c,shoulder,elbow,wrist,near,glove=False):
    c.l(1,shoulder,elbow,wrist,w=4)
    c.l(2 if not near else 3,elbow,wrist,w=2)
    c.l(8 if not near else 9,shoulder,elbow,w=3)
    if near:c.l(10,shoulder,(round((shoulder[0]+elbow[0])/2),round((shoulder[1]+elbow[1])/2)))
    hand(c,wrist,glove,not near)

def shield(c,x,y):
    c.stamp(x-3,y-4,[".11111.","1mlllkl","1lgfff1","1lfeef1","1lfmlf1","1lffef1",".klffk1","..klk1.","...11.."])

def weapon(c,role,grip,angle):
    x,y=grip;co=cos(radians(angle));si=sin(radians(angle))
    def q(d,n=0):return x+round(co*d-si*n),y+round(si*d+co*n)
    if role=="spear_shield":
        c.l(17,q(-9),q(8),w=2);c.l(19,q(-8),q(8))
        c.p(21,q(11),q(8,-1),q(6),q(8,1),edge=1)
        c.l(22,q(8),q(10));c.pt(20,*q(6))
    else:
        c.l(17,q(-2),q(2),w=2);c.pt(21,*q(-2))
        c.p(20,q(2,-1),q(8,-1),q(11),q(8,1),q(2,1),edge=1)
        c.l(22,q(2),q(10));c.l(21,q(3,1),q(7,1));c.l(19,q(1,-2),q(1,2))

def pose(a,i,role):
    p=dict(dx=0,dy=0,ne=(10,14),nh=(13,16),fe=(15,13),fh=(16,15),nk=(12,19),nf=(13,23),fk=(9,19),ff=(8,23))
    if a=="breathe":p.update(dy=1,ne=(10,15),nh=(13,17),fe=(15,14),fh=(16,16))
    if a in ("walk","flee"):
        rush=a=="flee";p["dx"]=int(rush);p["dy"]=(i%2) if not rush else 1-(i%2)
        motion=[
            ((14,18),(15,23),(8,19),(5,23),(8,14),(7,16),(16,12),(17,11)),
            ((11,19),(11,23),(7,17),(7,20),(9,15),(11,17),(15,13),(17,13)),
            ((8,19),(6,23),(14,18),(15,23),(13,13),(16,12),(9,14),(8,16)),
            ((14,17),(13,20),(11,19),(11,23),(13,14),(15,15),(10,15),(10,17))]
        if rush:motion=[
            ((15,18),(16,23),(8,18),(5,21),(7,13),(5,11),(17,12),(19,9)),
            ((13,19),(12,23),(7,16),(5,17),(9,15),(7,16),(16,11),(17,8)),
            ((8,18),(5,21),(15,18),(16,23),(16,12),(19,9),(7,13),(5,11)),
            ((15,16),(13,19),(11,19),(11,23),(15,13),(17,10),(9,15),(7,16))]
        p.update(zip(("nk","nf","fk","ff","ne","nh","fe","fh"),motion[i]))
    if a=="talk":p.update(ne=(13,15-i),nh=(16+i,14-3*i))
    if a=="wave":p.update(ne=(16,10),nh=[(18,5),(20,6)][i])
    if a=="jab":p.update(dx=1,dy=1,ne=(16,12),nh=(21,12),fe=(11,14),fh=(10,15),nf=(15,23),ff=(7,23))
    if a=="work":
        wrists={"smith":[(16,7),(18,15)],"farmer":[(16,10),(17,15)],
                "townsfolk":[(15,16),(15,12)],"shopkeeper":[(17,14),(16,14)],
                "trader":[(14,16),(17,13)],"outpost":[(15,9),(17,13)]}
        p.update(nh=wrists.get(role,[(17,14),(16,14)])[i],ne=(13,12+i),
                 dy=i if role in ("smith","farmer","trader") else 0)
    return p

def work(c,role,i,h):
    x,y=h
    if role=="smith":
        top=[(17,3),(21,18)][i];c.l(17,h,top,w=2);c.l(19,h,top)
        tx,ty=top;c.stamp(tx-2,ty-1,["1ll1","kmmk","1kk1"])
    elif role=="farmer":
        end=[(20,15),(19,21)][i];c.l(17,(x-2,y-3),end,w=2);c.l(19,(x-2,y-3),end)
        xx,yy=end;c.l(20,(xx-1,yy),(xx+2,yy));c.l(22,(xx,yy),(xx+2,yy));c.pt(21,xx+2,yy+1)
    elif role=="townsfolk":
        c.stamp(x-2,y-2,[".1111111","1gggffg1","1fffeff1","1eefgef1",".1111111"])
    elif role=="trader":
        c.stamp(x,y-2,[".hh1","hjjh","ihhi",".11."] if i==0 else [".11111","1fggef","1ffegf",".11111"])
    elif role=="outpost":
        c.l(17,h,(x+4,y-1),w=3);c.l(21,h,(x+4,y-1));c.l(22,(x+4,y-2),(x+4,y))
    else:
        c.stamp(x-1,y-2,["11111","1ggf1","1fef1","1ggf1","11111"] if i==0 else
                [".11.11.","1mmlgg1","1mmlfg1","1lllfg1",".11h11."])
    hand(c,h,role=="smith")

def sleeper(c,role):
    g=role.endswith("shield")
    if g:weapon(c,role,(10,21),0)
    c.stamp(3,18,[".11111111","1bbcccdd1","1hbbbcc11","1ij1bcdd1","1hh111111","1111....."])
    c.p(9,(7,19),(10,16),(14,16),(17,20),(16,22),(9,23),(6,21),edge=1)
    c.l(10,(8,19),(10,17),(12,17))
    if role in ("smith","shopkeeper","farmer"):c.l(18 if role=="smith" else 15,(9,20),(12,21),(15,20),w=2)
    if role in ("outpost","trader"):c.stamp(7,15,[".111.","1jji1","1iih1",".111."])
    # Horizontal cheek on folded hand; brow and closed lid face right.
    c.stamp(12,15,["..11111.",".1677661","16533441","15332231",".1233o31","..11111."])
    if role=="farmer":c.l(15,(11,17),(19,17));c.l(16,(13,16),(17,16))
    if g:c.l(20,(14,16),(18,16),w=2);c.l(22,(15,16),(17,16));shield(c,9,19)
    c.l(1,(11,19),(13,21),(17,21),w=3);c.l(3,(11,19),(13,21),(17,21));c.pt(4,17,21)

def render(role,a,i):
    g=role.endswith("shield");w=31 if a=="attack" else 23;c=Ink(w)
    if a=="sleep":sleeper(c,role);return c.finish()
    p=pose(a,i,role);stow=g and a in ("wave","work")
    if g and not stow:
        bob=p["dy"];p.update(ne=(14,13+bob),nh=(18,12+bob),fe=(12,12),fh=(13,14+bob))
        angle=-88 if role=="spear_shield" else -69
        if a=="talk":p.update(nh=(17+i,12+i),fh=(13,14-i));angle+=2*i
        if a=="jab":p.update(nh=(6,12),ne=(8,13),fh=(19,13));angle=-90
        if a=="attack":
            # Only shoulders and knees follow the blow; planted soles match stand.
            p.update(dx=[-1,1,1,0][i],dy=[0,1,1,0][i],nk=[(11,19),(14,18),(14,19),(12,19)][i],
                     fh=[(12,14),(14,13),(14,14),(13,14)][i])
            poses=([((10,14),(11,13),-55),((16,12),(19,12),0),((16,14),(19,14),8),((14,14),(16,13),-60)]
                   if role=="spear_shield" else [((12,12),(14,11),-108),((16,12),(19,12),-9),((17,14),(19,15),27),((14,14),(16,14),-59)])
            p["ne"],p["nh"],angle=poses[i]
    dx,dy=p["dx"],p["dy"];sx,sy=10+dx,10+dy
    if stow:weapon(c,role,(7,12),-105)
    leg(c,(12+dx,16+dy),p["fk"],p["ff"],False)
    arm(c,(13+dx,sy),p["fe"],p["fh"],False)
    leg(c,(10+dx,16+dy),p["nk"],p["nf"],True)
    if role=="trader":c.stamp(4+dx,8+dy,[".1111","1jjji","1ihhi","1jihi","1ihhi","1ihhi",".1111"])
    if role=="outpost":c.stamp(5+dx,8+dy,[".111","1gff","1fee","1eff",".1ef"])
    c.stamp(7+dx,8+dy,["...1231..","..189981.",".1899aa91",".18999a91","189999a91","189999a81","189999981","18hhilh81",".19988981","..111111."])
    x,y=7+dx,8+dy
    if role in ("shopkeeper","smith","farmer"):
        material=18 if role=="smith" else 15
        c.l(material+1,(x+4,y+1),(x+5,y+4));c.p(material,(x+4,y+3),(x+7,y+3),(x+7,y+9+(role=="smith")),(x+3,y+9+(role=="smith")),(x+3,y+6),edge=material-1)
        c.l(material+1,(x+5,y+4),(x+6,y+4))
    elif role=="trader":c.l(19,(x+3,y+1),(x+6,y+6));c.stamp(x+5,y+6,["jji","ihi","hhh"])
    elif role=="outpost":c.l(15,(x+2,y+1),(x+5,y+2),(x+7,y+1),w=2);c.l(16,(x+6,y+2),(x+7,y+4))
    elif g:c.stamp(x+4,y+2,["kllk","klmk",".klk",".kk."])
    if g:shield(c,6,14) if a=="work" else shield(c,*p["fh"])
    face(c,7+dx,1+dy,role,a=="blink",(a=="talk" and i==1) or a=="flee" or a=="attack" and i in (1,2))
    arm(c,(sx,sy+1),p["ne"],p["nh"],True,role=="smith")
    if g:
        c.l(21,(sx-1,sy+1),(sx+1,sy+1));c.pt(22,sx,sy)
        if not stow:weapon(c,role,p["nh"],angle);hand(c,p["nh"])
    if a=="work":work(c,role,i,p["nh"])
    return c.finish()

