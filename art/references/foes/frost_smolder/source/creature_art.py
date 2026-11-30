"""Native pixel geometry for the Frostvein and Smoldering creatures."""
from PIL import Image, ImageDraw

COLORS = {
    "outline":"#182035", "deep":"#263751", "slate":"#405576", "blue":"#5A81A4",
    "ice":"#81B6CF", "frost":"#B5E4EA", "white":"#EDFAEC", "aqua":"#54D3D9",
    "membrane":"#51648A", "wing":"#748BAC", "fur":"#A4B7C8", "pink":"#BD9DA9",
    "soot":"#271F2A", "coal":"#38323D", "basalt":"#504852", "ash":"#726977",
    "glint":"#9B9096", "rust":"#973E31", "ember":"#E86C2B", "heat":"#FFA748",
    "ochre":"#B37A2D", "sulphur":"#EDBB3E", "lemon":"#FFE780", "eye":"#FDF0BB"
}
class Tile:
    def __init__(self,w,h):
        self.w,self.h=w,h
        self.img=Image.new("RGBA",(w+32,h+32))
        self.d=ImageDraw.Draw(self.img)
        self.transform=lambda x,y:(x,y)
    def points(self,ps):
        return [(16+round(x),16+round(y)) for x,y in [self.transform(*p) for p in ps]]
    def polygon(self,c,*ps): self.d.polygon(self.points(ps),fill=COLORS[c])
    def line(self,c,*ps): self.d.line(self.points(ps),fill=COLORS[c],width=1)
    def dot(self,c,*p): self.d.point(self.points([p]),fill=COLORS[c])
    def finish(self):
        box=self.img.getbbox()
        assert box and box[0]>=16 and box[1]>=16 and box[2]<=16+self.w and box[3]<=16+self.h,box
        return self.img.crop((16,16,16+self.w,16+self.h))

def crawler(action,i):
    t=Tile(26,11)
    # Hind/fore feet reach in counterphase; the tail flexes at the tip.
    stride={"walk":[-2,0,2,0],"charge":[-3,-1,3,1]}.get(action,[0]*4)[i%4]
    lift=action in ("walk","charge") and i in (1,3)
    head={"wind_up":-1,"asleep":2,"recover":1,"charge":1}.get(action,0)
    torso=(1 if action in ("wind_up","asleep") or (action=="idle" and i==1) else 0)
    tail={"walk":[0,1,0,-1],"charge":[-2,-1,1,0],"idle":[0,-1,0,0],"wind_up":[-2]*4,"asleep":[1]*4}.get(action,[0]*4)[i]
    def body(x,y):
        if action=="asleep":
            return x-max(0,x-16)//3,2+round(y*.78)+(1 if x>=18 else 0)
        if action=="wind_up":
            return x-max(0,x-15)//4,y+(torso if x<18 else head)
        return x,y+(torso if x<18 else head)
    def leg(x,dx,far,up):
        a,b=body(x,6); heel=9 if far or up else 10
        t.polygon("deep" if far else "outline",(a-1,b),(a+1,b),(x+dx+1,heel-1),(x+dx+2,heel),(x+dx-1,heel),(x+dx-1,heel-1))
        if not far:t.line("blue",(x,7+torso),(x+dx-1,heel-1))
    leg(11,-stride,True,False);leg(20,stride,True,False)
    t.polygon("deep",(0,6+tail),(3,6+tail),(7,7),(10,5+torso),(13,6+torso),(9,8+torso),(5,8),(2,7+tail))
    t.line("ice",(0,6+tail),(3,6+tail),(5,7),(7,7))
    t.transform=body
    t.polygon("outline",(6,7),(9,5),(12,4),(17,4),(19,5),(21,3),(23,3),(25,4),(25,6),(24,7),(19,7),(17,8),(10,8))
    t.polygon("blue",(7,7),(11,5),(15,4),(19,5),(20,5),(20,6),(16,7),(10,7))
    t.line("frost",(10,7),(13,7),(15,6),(17,7))
    for x,y,length in [(8,6,2),(11,5,3),(15,5,4),(18,5,3)]:
        t.polygon("slate",(x-1,y-length),(x+1,y-length+1),(x+3,y),(x,y))
        t.line("frost",(x-1,y-length),(x,y-length+1),(x+1,y-1))
        t.dot("white",x-1,y-length)
    t.polygon("ice",(18,6),(20,4),(22,3),(24,4),(25,4),(24,6),(21,6))
    t.line("frost",(20,4),(22,3),(24,4))
    t.line("deep",(22,5),(23,5))
    if action!="asleep":t.dot("aqua",22,4)
    t.dot("deep",25,5)
    t.transform=lambda x,y:(x,y)
    if action=="asleep":
        t.polygon("slate",(9,7),(12,7),(13,8),(12,9),(10,9),(9,10),(7,10),(8,9))
        t.line("blue",(10,7),(12,8),(10,9))
        t.line("deep",(17,8),(16,9),(17,10),(19,10))
    else:
        leg(10,stride,False,lift and i==1);leg(18,-stride,False,lift and i==3)
    return t.finish()

# Near-wing outlines, with outer wrist, wingtip and scalloped trailing edge.
WINGS=[
 [(11,7),(7,2),(3,0),(0,0),(2,2),(2,4),(4,3),(5,6),(7,5),(8,7)],
 [(11,7),(6,3),(2,3),(0,4),(3,5),(1,7),(5,6),(5,8),(8,7),(9,8)],
 [(11,6),(7,6),(4,8),(2,11),(5,10),(6,11),(8,9),(9,10),(11,8)],
 [(11,7),(8,3),(5,2),(3,3),(5,4),(4,6),(6,5),(7,8),(9,7)],
 [(11,6),(8,1),(5,0),(4,1),(5,4),(7,3),(8,6),(9,7)],
 [(11,6),(9,2),(6,1),(5,2),(7,5),(8,4),(9,7)],
 [(12,7),(8,4),(4,3),(0,2),(3,5),(6,6),(7,7),(10,8)],
 [(12,7),(8,5),(5,4),(1,4),(3,6),(7,7),(9,8),(11,8)]]
def bat(action,i):
    t=Tile(18,12)
    if action in ("hanging","asleep"):
        sleeping=action=="asleep"
        t.line("slate",(8,0),(8,2),(9,3));t.line("fur",(10,0),(10,2))
        t.polygon("outline",(8,2),(10,2),(12,4),(13,7),(12,9),(11,11),(10,9),(8,9),(7,11),(6,9),(5,7),(6,4))
        t.polygon("fur",(7,6),(11,6),(12,8),(11,10),(10,8),(8,8),(7,10))
        t.dot("pink",7,9);t.dot("pink",11,9)
        t.polygon("membrane",(8,2),(10,3),(12,5),(12,7+int(sleeping)),(9,7+i),(7,6),(6,7),(7,4))
        t.line("ice",(8,2),(7,4),(7,6));t.line("wing",(9+i,3),(10+i,5),(9,6+i))
        if not sleeping:t.dot("outline",11,8);t.dot("aqua",12,8)
        else:t.line("slate",(10,8),(11,8))
        return t.finish()
    k=i if action=="fly" else (4+i if action=="wind_up" else 6+i)
    dive=action=="dive"; dy=1 if dive else (-1 if action=="wind_up" else 0)
    t.polygon("deep",(11,6),(12,4),(13,2 if k in (0,4,5) else 4),(15,1 if k in (0,4,5) else 4),(14,5),(15,6),(12,8))
    t.transform=lambda x,y:(x,y+dy)
    t.polygon("outline",(6,8),(9,6),(12,5),(13,2),(14,3),(14,4),(16,2),(16,5),(17,6),(17,7),(15,8),(13,8),(11,9),(8,9),(6,10))
    t.polygon("slate",(7,9),(10,6),(13,5),(15,6),(14,8),(11,8),(9,9))
    t.polygon("fur",(12,6),(13,3),(14,5),(16,3),(15,5),(17,6),(16,7),(14,7),(12,8))
    t.dot("pink",13,4);t.dot("frost",16,6);t.dot("outline",15,6);t.dot("white",16,7)
    t.line("slate",(10,8),(9,10))
    t.transform=lambda x,y:(x,y)
    wing=WINGS[k];t.polygon("deep",*wing)
    a,b,c=wing[:3]
    t.polygon("membrane",a,b,c,wing[4],wing[5],wing[6],wing[-2])
    t.line("blue",b,wing[6]);t.line("wing",b,wing[4]);t.line("ice",a,b,c,wing[3]);t.dot("white",*b)
    return t.finish()

def slug(action,i):
    t=Tile(16,10)
    # A traveling contraction changes the hump and belly contact patch.
    curl={"crawl":[0,1,2,1],"wind_up":[1,2],"spit":[0],"asleep":[2]}.get(action,[0,0])[i]
    dx={"wind_up":[-1,-2],"spit":[1],"asleep":[-2],"recover":[-1],"crawl":[0,-1,0,1]}.get(action,[0,0])[i]
    dy={"wind_up":[0,-1],"spit":[1],"asleep":[2],"recover":[1],"idle":[0,1]}.get(action,[0]*4)[i]
    x0=(1 if action=="asleep" else 0)+(1 if action=="crawl" and i in (1,2) else 0)
    top=4-curl//2
    t.polygon("soot",(x0,8),(x0+3,7),(4+curl,top+1),(7+curl,top),(10,top),(12,6),(13+dx,4+dy),(14+dx,4+dy),(14+dx,7+dy),(12+dx,9),(x0+2,9))
    t.polygon("coal",(x0+2,8),(5+curl,top+2),(8,top+1),(11,top+1),(12,6),(13+dx,5+dy),(14+dx,5+dy),(13+dx,7+dy),(11,8))
    t.polygon("rust",(x0+1,8),(4,8),(7,7),(9,8),(12,7),(14+dx,6+dy),(12+dx,9),(x0+2,9))
    t.line("ember",(x0+2,8),(4+curl,8),(7+curl,7),(10,8),(13+dx,7+dy))
    t.dot("heat",7+curl,7);t.dot("heat",11,8)
    for x,y in [(3+curl,6),(5+curl,top+1),(8+curl//2,top),(10+curl//2,top+1)]:
        t.polygon("ochre",(x-1,y+1),(x,y-1),(x+1,y-1),(x+2,y),(x+1,y+1))
        t.line("sulphur",(x-1,y),(x,y-1),(x+1,y-1));t.dot("lemon",x,y-1)
    if action=="asleep":
        t.line("basalt",(11,7),(13,6));t.line("soot",(12,7),(13,7))
    else:
        end= max(0,1+dy)
        t.line("basalt",(12+dx,5+dy),(12+dx,3+dy),(13+dx,end))
        t.line("soot",(14+dx,4+dy),(14+dx,end+1));t.dot("heat",14+dx,end+1);t.dot("ember",13+dx,end)
        if action=="spit":
            t.line("heat",(13,6),(14,5),(15,5))
            t.line("soot",(14,6),(15,6))
            t.line("ember",(13,8),(14,7),(15,7))
        else:t.dot("eye",14+dx,5+dy)
    return t.finish()

def beetle(action,i):
    t=Tile(24,13)
    rear=action=="slam" and i==0
    impact=action=="slam" and i==1
    pitch= -0.27 if rear else (0.11 if action in ("wind_up","asleep") or impact else 0)
    down=1 if impact or action=="asleep" or (action=="wind_up" and i==1) else 0
    breath=1 if (action=="idle" and i or action=="recover") else 0
    def shell(x,y):
        # Rearing pivots the thorax around the planted rear legs.
        return (x-(max(0,x-2)//6 if rear else 0),y+round((x-5)*pitch)+down+breath+(2 if rear else 0))
    delta={"walk":[-2,0,2,0],"charge":[-3,-1,3,1]}.get(action,[0]*4)[i]
    def leg(x,dx,far,idx):
        start=shell(x,8); knee=(start[0]+(1 if idx else -1),start[1]+1)
        y=(11 if far else 12)-(1 if action in ("walk","charge") and i==1+2*(idx%2) else 0)
        if rear and idx:y-=3+idx
        foot=max(0,min(22,start[0]+dx+(-3 if idx==0 else 2)))
        ankle=(foot-1 if idx else foot+1,y-1)
        t.line("soot",start,knee,ankle,(foot,y),(foot+1,y))
        t.line("basalt" if far else "ash",(start[0],start[1]+1),knee,ankle)
    for n,x in enumerate((5,10,15)):leg(x,-delta if n%2==0 else delta,True,n)
    t.transform=shell
    t.polygon("soot",(0,7),(2,5),(4,3),(7,2),(11,2),(14,3),(16,5),(18,5),(20,6),(19,8),(17,9),(13,9),(10,10),(4,9),(1,9))
    t.polygon("basalt",(1,7),(4,4),(7,3),(11,3),(14,4),(15,5),(13,7),(9,8),(4,8),(1,8))
    t.polygon("ash",(2,6),(5,4),(7,3),(10,3),(8,4),(5,5))
    t.line("glint",(5,4),(7,3),(8,3))
    t.line("rust",(2,8),(5,6),(8,6),(10,4),(13,4))
    t.line("ember",(3,7),(5,6),(8,6),(10,4),(13,4))
    t.line("ember",(8,6),(7,4),(6,4));t.dot("heat",8,6)
    t.line("rust",(10,4),(10,3))
    t.line("coal",(10,8),(13,6),(14,4))
    t.polygon("coal",(13,7),(15,4),(17,4),(19,5),(19,7),(17,8),(15,8))
    t.line("ash",(14,6),(15,4),(17,4));t.dot("basalt",18,5)
    t.line("soot",(18,6),(20,5),(21,3),(23,3))
    t.line("ash",(19,5),(21,3),(22,3))
    t.line("soot",(18,7),(21,7),(23,5),(23,4));t.line("basalt",(20,7),(22,6),(23,5))
    t.dot("heat" if action!="asleep" else "basalt",18,6)
    t.transform=lambda x,y:(x,y)
    for n,x in enumerate((5,10,15)):leg(x,delta if n%2==0 else -delta,False,n)
    return t.finish()
