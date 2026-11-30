"""Authored native geometry. All coordinates are pixel centers; foreground faces right."""
from math import hypot
from PIL import Image, ImageDraw

P = dict(
    ink="#241C31", shadow="#332843", plum="#4B3659", violet="#725275",
    rose="#AA7388", blush="#DEA2A1", umber="#704C50", tawny="#A57263",
    socket="#302431", ivory="#F3E4BB", bone="#CABCA0", joint="#928788",
    iron="#3F465D", steel="#707E91", glint="#ADBDCA", edge="#E3E9DA",
    wine="#4D233B", crimson="#813044", red="#B54C54", coral="#DA786D",
    wood="#705146", bark="#AA7954", gold="#D6A56F", pink="#FF79B4",
    gelrim="#183F41", geldeep="#175547", gelmid="#277A49", leaf="#51A346",
    lime="#90CC54", zest="#BBE978", gleam="#EEFFD0", cream="#FFF4BF")

class Cell:
    def __init__(self,w,h):
        self.w,self.h=w,h
        self.image=Image.new("RGBA",(w+32,h+32))
        self.draw=ImageDraw.Draw(self.image)
        self.ox=self.oy=16
    def offset(self,x=0,y=0):
        self.ox,self.oy=x+16,y+16
    def pts(self,pts):
        return [(self.ox+round(x),self.oy+round(y)) for x,y in pts]
    def poly(self,c,*points):
        self.draw.polygon(self.pts(points),fill=P[c])
    def line(self,c,*points,width=1):
        self.draw.line(self.pts(points),fill=P[c],width=width)
    def pt(self,c,x,y):
        self.draw.point(self.pts([(x,y)])[0],fill=P[c])
    def stamp(self,x,y,rows,key):
        assert len({len(s) for s in rows})==1
        for yy,row in enumerate(rows):
            for xx,ch in enumerate(row):
                if ch!='.':self.pt(key[ch],x+xx,y+yy)
    def finish(self):
        l,t,r,b=self.image.getbbox()
        assert 16<=l<r<=self.w+16 and 16<=t<b<=self.h+16,(l,t,r,b)
        return self.image.crop((16,16,16+self.w,16+self.h))

def cave_bat(action,i):
    c=Cell(18,12)
    if action in ("hanging","asleep"):
        sleep=action=="asleep"
        c.line("joint",(8,0),(8,2),(9,3));c.line("steel",(10,0),(10,2))
        c.poly("ink",(8,2),(10,2),(12,4),(13,7),(12,9),(12,11),(10,9),(9,9),(7,11),(6,9),(5,8),(5,6))
        c.poly("umber",(6,7),(11,6),(12,8),(11,10),(10,8),(9,9),(7,10))
        c.pt("blush",7,9);c.pt("rose",11,9)
        c.poly("plum",(8,2),(10,3),(12,5),(12,7+int(sleep)),(10,7+i),(8,7),(6,8),(6,5))
        c.line("violet",(8,2),(7,4),(6,7))
        c.line("rose",(9,3),(10+i,5),(9+i,6));c.line("shadow",(10,4),(11,6),(10,7))
        if sleep:
            c.poly("plum",(7,4),(9,6),(12,7),(11,9),(8,8),(7,9),(6,8))
            c.line("violet",(7,4),(8,6),(10+i,7))
            c.line("ink",(10,8),(11,8))
        else:
            c.poly("shadow",(7,3),(6,6),(6,8),(3+i,9),(4+i,6))
            c.line("violet",(7,3),(5+i,5),(3+i,9))
            c.pt("pink",10,8);c.pt("ivory",12,8);c.pt("tawny",8,8)
        return c.finish()
    stage=i if action=="fly" else 4+i if action=="wind_up" else 6+i
    wings=[
        [(11,7),(7,2),(3,0),(0,0),(2,2),(1,4),(4,3),(5,6),(7,5),(8,7)],
        [(11,7),(6,4),(2,3),(0,4),(3,5),(1,7),(5,6),(6,8),(8,7),(9,8)],
        [(11,7),(7,7),(4,9),(2,11),(5,10),(6,11),(8,9),(9,10),(10,8)],
        [(11,7),(8,4),(5,3),(3,3),(5,5),(4,7),(6,6),(7,8),(9,7)],
        [(11,6),(8,1),(5,0),(4,0),(5,3),(5,5),(7,4),(8,6),(9,6)],
        [(11,6),(9,2),(6,1),(5,0),(6,3),(6,4),(8,4),(9,6),(10,6)],
        [(12,8),(8,4),(4,2),(0,0),(2,3),(4,5),(6,5),(8,7),(10,7)],
        [(12,8),(8,5),(5,3),(1,2),(3,5),(5,6),(7,6),(9,8),(10,8)]]
    rise=stage in (4,5); dive=stage in (6,7)
    c.poly("shadow",(10,6),(11,3),(13,1 if stage in (0,4) else 3),(15,1 if stage in (0,4) else 4),(13,5),(14,7),(12,8))
    c.offset(0,1 if dive else -1 if rise else 0)
    c.poly("ink",(6,9),(9,6),(11,5),(12,2),(14,4),(15,2),(16,3),(16,5),(17,6),(17,8),(15,8),(13,8),(11,9),(8,10))
    c.poly("plum",(7,9),(9,6),(12,5),(14,7),(12,8),(10,9))
    c.poly("umber",(11,6),(12,3),(14,5),(15,3),(16,5),(17,6),(16,7),(14,7),(12,8))
    c.line("rose",(12,3),(13,5));c.pt("blush",15,4);c.pt("pink",15,6);c.pt("ivory",16,8);c.pt("tawny",17,6)
    c.offset();wing=wings[stage];root,wrist=wing[:2]
    c.poly("ink",*wing);c.poly("violet",root,wrist,*wing[2:7],wing[-2])
    c.line("plum",wrist,wing[6]);c.line("plum",wrist,wing[4]);c.line("rose",root,wrist,wing[2]);c.pt("blush",*wrist)
    return c.finish()

# Scanline silhouettes for each pose. Each pair is an inclusive horizontal run.
GEL={
    "idle":[(3,[(6,9),(4,11),(3,12),(3,13),(2,13),(2,14),(1,14),(1,13),(2,12)]),
            (2,[(6,8),(5,10),(4,11),(3,12),(3,12),(2,13),(2,14),(1,13),(2,13),(3,11)])],
    "crouch":[(6,[(6,10),(3,12),(2,13),(1,14),(0,15),(2,13)])],
    "hop":[(0,[(7,9),(6,10),(6,11),(5,11),(5,11),(5,10),(5,10),(5,9),(6,9),(6,8),(7,8)]),
           (2,[(5,9),(3,11),(2,12),(2,13),(3,13),(4,12),(5,11),(7,10)])],
    "landing":[(8,[(3,4),(1,13),(0,15),(1,14)])],
    "wind_up":[(5,[(7,10),(5,12),(3,12),(2,13),(1,14),(1,14),(3,12)]),
               (7,[(4,10),(2,12),(1,13),(0,15),(1,14)])],
    "asleep":[(8,[(5,8),(2,11),(1,14),(2,13)]),(6,[(6,7),(5,8),(5,9),(2,11),(1,14),(2,13)])]}
def slime(action,i):
    c=Cell(16,12);top,runs=GEL[action][i];height=len(runs)
    for j,(a,b) in enumerate(runs):
        y=top+j
        c.line("gelrim",(a,y),(b,y))
        if b-a>=2:c.line("leaf" if j<2 else "gelmid",(a+1,y),(b-1,y))
        if b-a>=4 and j<height-1:
            c.line("lime",(a+1,y),(a+2,y))
            if j>2:c.line("geldeep",(a+3,y),(b-2,y))
        if j==height-1 and b-a>=5:c.line("leaf",(a+1,y),(b-2,y));c.pt("lime",a+2,y)
    if action=="asleep":
        c.line("geldeep",(7,10),(9,10));c.line("geldeep",(11,10),(12,10))
        c.pt("gleam",6,top);c.pt("zest",5,top+1)
    else:
        hy=top+1;hx=runs[1][0]+1
        c.line("gleam",(hx,hy),(hx+1,hy));c.pt("zest",max(1,hx-1),hy+1)
        ey=top+min(4,max(2,height//2));a,b=runs[ey-top]
        e1=min(b-4,a+max(3,(b-a)//2));e2=b-2
        c.line("cream",(e1,ey),(e1+1,ey+int(height>6)))
        c.pt("ivory",e2,ey)
        if height>6:c.pt("geldeep",e2+1,ey)
    return c.finish()

HELM=["....sss...","..sggggs..",".sggtttgs.",".gttstttss","sttsggggg.","stsbbiiib.","sstbpppib.","..sb.pbij.","...jbbbi..","....jijij."]
HOOD=["...wwww...","..wrrrww..",".wrrxxrrw.","wrrxxxrrrw","wrrxxwiib.","wrrwwppib.","wwrw.ppij.","wwrbjbbi..",".wwbjijij."]
HEAD={"s":"iron","g":"steel","t":"glint","b":"bone","i":"ivory","j":"joint","p":"socket","w":"wine","r":"crimson","x":"red"}
def limb(c,ps,near=True):
    c.line("ink",*ps,width=3);c.line("bone" if near else "joint",*ps,width=1)
def foot(c,hip,knee,heel,near):
    x,y=heel; kx,ky=knee
    limb(c,[hip,knee,(x,y-1)],near)
    c.line("steel" if near else "iron",knee,(x,y-1),width=2)
    c.line("glint" if near else "steel",(kx,ky),(kx,ky+1))
    c.line("ink",(x-1,y),(x+2,y));c.line("steel" if near else "iron",(x,y-1),(x+2,y-1))
def sword(c,hand,direction):
    x,y=hand;vx,vy=direction;n=hypot(vx,vy);ux,uy=vx/n,vy/n;px,py=-uy,ux
    def at(a,b=0):return (x+a*ux+b*px,y+a*uy+b*py)
    c.poly("iron",at(2,-1),at(12,-1),at(15),at(12,1),at(2,1))
    c.line("edge",at(3,-.8),at(12,-.8),at(15));c.line("steel",at(3),at(12))
    c.line("joint",at(-2),at(2));c.line("gold",at(2,-2),at(2,2));c.pt("bone",x,y)
def bow(c,grip,nock,low,with_arrow):
    x,y=grip
    top=(x-2,y-8) if not low else (x+2,y-8)
    bot=(x-3,y+8) if not low else (x-6,y+6)
    c.line("wood",top,(x+1,y-5),(x+1,y-2),grip,(x,y+3),(x-2 if not low else x-3,y+6),bot,width=2)
    c.line("bark",top,(x+1,y-5),(x+1,y-3));c.line("bark",(x,y+3),bot)
    c.line("joint",top,nock,bot);c.pt("glint",*top);c.pt("gold",*grip)
    if with_arrow:
        nx,ny=nock
        c.line("wood",(nx-1,ny),(nx+14,ny));c.line("gold",(nx+2,ny),(nx+12,ny))
        c.line("red",(nx-2,ny-1),(nx,ny));c.line("glint",(nx+12,ny-1),(nx+14,ny))
        c.pt("edge",nx+14,ny)

def skeleton(action,i,archer):
    w,h=(40,32) if archer else (40,36)
    c=Cell(w,h);bx,by=(6,8) if archer else (3,12)
    # Keep pelvis and feet registered while shifting the upper body for a tell or hit.
    shift=1 if action=="slash" else -1 if action=="wind_up" and i==1 else 0
    bob=int((action=="idle" and i==1) or (action=="walk" and i in (1,3)) or (action=="slash" and i==1) or action=="recover")
    x,y=bx+shift,by+bob
    c.offset(bx,by)
    if action=="walk":
        back=[(5,23),(8,22),(14,23),(10,23)][i]
        front=[(14,23),(11,23),(5,23),(8,21)][i]
        fk=[(12,19),(11,19),(9,19),(10,18)][i];bk=[(7,19),(7,18),(12,19),(10,19)][i]
    elif action=="slash":
        back,front,fk,bk=(4,23),(16,23),(15,20),(6,20)
    else:back,front,fk,bk=(7,23),(13,23),(12,19),(7,19)
    foot(c,(10+shift,15+bob),bk,back,False)
    c.offset(x,y)
    tail=(1 if action=="walk" and i in (0,1) else -1 if action in ("wind_up","slash") else 0)
    end=max(1-x,(1 if archer else -2)+tail)
    c.poly("wine",(8,8),(13,9),(10,14),(8,16),(8,18),(5,17),(3,19),(3,17),(end,19),(end+1,16),(end-1,17),(2,12))
    c.poly("crimson",(7,9),(10,9),(8,12),(5,15),(3,15),(end,17),(2,13))
    c.line("red",(7,10),(5,11),(3,13))
    if archer:
        c.line("wood",(5,12),(2,6),width=3);c.line("bark",(6,12),(3,6))
        c.line("joint",(3,8),(0,3));c.line("red",(0,3),(1,4),width=2)
        c.line("joint",(4,8),(2,2));c.pt("coral",2,2)
    c.poly("ink",(9,8),(13,9),(15,11),(13,15),(11,16),(8,14),(7,10))
    c.line("joint",(9,10),(10,14),(11,15))
    c.line("ivory",(10,10),(12,11),(14,10));c.line("bone",(9,12),(12,13),(14,12))
    c.line("bone",(10,14),(12,15),(13,14))
    c.line("wood",(8,15),(13,16),width=2);c.pt("gold",12,15)
    c.poly("wine",(9,16),(13,16),(14,19),(12,18),(11,20),(10,18),(8,19))
    c.line("red",(10,16),(11,18))
    c.offset(bx,by)
    foot(c,(12+shift,16+bob),fk,front,True)
    c.offset(x,y)
    if not archer:
        c.poly("wine",(12,2),(11,0),(7,0),(4,1),(2,3),(0,3),(1,4),(5,4),(4,5),(8,4),(9,2))
        c.line("red",(4,2),(7,0),(10,0))
    c.stamp(7,0 if archer else 1,HOOD if archer else HELM,HEAD)
    c.pt("pink",14,5 if archer else 7);c.pt("ivory",16,7 if archer else 8)
    c.line("crimson",(7,8 if archer else 9),(10,9 if archer else 10),(12,9 if archer else 10))
    shoulder=(9,10)
    if archer:
        if action in ("draw","shot"):
            grip=(19,11);nock=([(17,12),(14,11),(11,11)][i] if action=="draw" else (17,11))
            hand=nock if action=="draw" else (9,11);elbow=(hand[0]-4,13)
            low=False
        else:
            grip=(19,13 if action=="recover" else 14);nock=(17,14)
            hand=(12,15) if action!="recover" else (10,13);elbow=(8,14)
            low=True
        limb(c,[(12,10),(16,12),grip],False)
        limb(c,[shoulder,elbow,hand],True)
        bow(c,grip,nock,low,action=="draw")
        c.pt("ivory",*grip)
    else:
        if action=="wind_up":
            hand,elbow,direction=[((14,8),(13,11),(-4,-11)),((11,6),(9,10),(-12,-7))][i]
        elif action=="slash":
            hand,elbow,direction=[((18,8),(13,10),(10,-11)),((20,13),(16,13),(14,4))][i]
        elif action=="recover":hand,elbow,direction=(16,15),(12,14),(13,6)
        else:
            hand=(17+(1 if action=="walk" and i==2 else 0),13);elbow=(12,14)
            direction=(13,-5 if action=="walk" and i in (1,2) else -3)
        limb(c,[(13,10),(15,13),(14,15)],False)
        sword(c,hand,direction)
        limb(c,[shoulder,elbow,hand],True);c.pt("ivory",*hand)
    c.poly("iron",(7,9),(9,8),(11,9),(11,11),(9,12),(7,11));c.line("glint",(8,9),(10,9));c.pt("steel",8,10)
    return c.finish()
