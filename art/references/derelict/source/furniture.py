"""Furnishings for the derelict decks. Geometry is authored at the game pixel scale."""
import json
from pathlib import Path
from PIL import Image, ImageDraw


PALETTE = {
    "ink":"#131e29", "deep":"#1b2934", "steel":"#263644", "shade":"#344b56",
    "iron":"#455b65", "edge":"#75969c", "glint":"#a3b5ad", "glass":"#1e404a",
    "water":"#285962", "aqua":"#39838a", "led":"#75c6bd", "white":"#c2e1cf",
    "rust":"#9e624b", "oxide":"#694541", "amber":"#d79a5d", "gold":"#ebbe82",
    "clay":"#ad7157", "cloth":"#425661", "pale":"#829594", "purple":"#6c6480",
}


class Pixel:
    def __init__(self,size):
        self.img=Image.new("RGBA", size)
        self.d=ImageDraw.Draw(self.img)
    def box(self,x,y,X,Y,c):self.d.rectangle((x,y,X,Y),fill=PALETTE[c])
    def line(self,c,*pts,width=1):self.d.line(pts,fill=PALETTE[c],width=width)
    def poly(self,c,*pts):self.d.polygon(pts,fill=PALETTE[c])
    def dot(self,x,y,c):self.d.point((x,y),fill=PALETTE[c])
    def inset(self,x,y,X,Y):
        self.box(x,y,X,Y,"ink");self.line("shade",(x,Y),(X,Y),(X,y))
    def foot(self,x,y):
        self.box(x+1,y-3,x+3,y-1,"steel");self.box(x,y-1,x+4,y,"ink");self.box(x,y-1,x+2,y-1,"iron")
    def rivets(self,coords):
        for x,y in coords:self.dot(x,y,"edge")


def crates(p,kind,w,h):
    y=2
    body,bright,band=("oxide","clay","rust") if kind=="cargo_crate" else ("shade","edge","iron")
    p.poly("ink",(0,4),(3,1),(w-4,1),(w-1,3),(w-1,h-3),(w-3,h-1),(1,h-1),(0,h-3))
    p.poly(body,(1,4),(3,2),(w-4,2),(w-2,4),(w-2,h-3),(2,h-3))
    p.line(bright,(2,4),(4,2),(w-5,2));p.box(2,5,w-3,6,"ink")
    p.box(2,h-4,w-3,h-3,band)
    for x in [3,w-7]:
        p.box(x,3,x+2,h-3,"ink");p.box(x,3,x+1,h-4,band);p.dot(x,3,bright)
    if kind=="cargo_crate":
        p.line("rust",(7,h-5),(9,9),(14,9));p.box(w-12,7,w-9,9,"amber");p.line("oxide",(w-12,9),(w-10,7))
    elif kind=="supply_case":
        p.box(8,7,13,10,"deep");p.line("glint",(10,7),(10,10));p.line("glint",(8,9),(12,9))
    else:
        p.box(8,6,13,8,"deep");p.line("edge",(9,7),(12,7))


def bunk(p):
    for x in [1,31]:
        p.box(x,1,x+2,27,"ink");p.line("iron",(x,1),(x,26));p.foot(x-1,27)
    p.line("iron",(2,2),(32,2))
    for y in [9,21]:
        p.box(3,y-2,30,y,"steel");p.box(3,y,32,y+2,"ink");p.line("edge",(3,y),(30,y))
        p.poly("cloth",(11,y-4),(25,y-4),(29,y-2),(28,y-1),(8,y-1))
        p.line("iron",(12,y-4),(23,y-4));p.line("shade",(23,y-2),(25,y-3))
        p.poly("pale",(4,y-3),(6,y-5),(9,y-4),(10,y-2),(4,y-2))
    p.line("iron",(27,13),(27,26));p.line("shade",(30,12),(30,27))
    for y in [15,18,21,24]:p.line("edge",(27,y),(30,y))


def pod(p):
    for x in [2,25]:p.foot(x,17)
    p.poly("ink",(0,10),(4,6),(8,2),(20,1),(26,3),(29,8),(31,9),(31,14),(28,16),(3,16))
    p.poly("glass",(3,10),(9,3),(20,2),(25,4),(28,9),(26,11),(5,11))
    p.poly("water",(5,9),(10,4),(17,3),(12,9))
    p.line("led",(7,7),(10,4),(15,3));p.line("aqua",(20,3),(24,5),(26,8))
    p.line("steel",(19,4),(17,6),(19,6),(16,10))
    p.box(3,11,29,14,"iron");p.box(5,13,16,14,"shade")
    p.box(22,12,27,13,"ink");p.dot(24,12,"led");p.dot(26,12,"rust")
    p.line("edge",(3,11),(14,11));p.line("pale",(2,10),(6,6))


def locker(p,suits=False):
    p.box(1,0,16,31,"ink");p.box(2,1,15,29,"iron");p.box(3,2,14,28,"steel")
    p.line("edge",(2,1),(15,1));p.line("shade",(3,27),(13,27),(13,3))
    if suits:
        p.box(4,4,12,25,"deep")
        p.poly("pale",(7,5),(10,5),(11,6),(11,9),(7,10),(6,8))
        p.box(7,7,11,8,"glass");p.line("aqua",(7,7),(9,7))
        p.poly("oxide",(6,11),(11,10),(13,13),(13,19),(11,17),(11,23),(9,24),(8,19),(7,24),(5,24),(6,16),(4,18),(4,14))
        p.box(6,11,10,13,"rust");p.box(6,15,10,15,"iron");p.dot(10,11,"gold")
    else:
        for y in [4,6,8,23,25]:p.box(5,y,11,y,"deep");p.dot(11,y,"shade")
        p.box(11,12,13,16,"ink");p.line("edge",(12,13),(12,15));p.box(5,11,8,12,"amber")
        p.line("oxide",(3,20),(6,17),(8,17))
    p.foot(1,31);p.foot(12,31)


def seat(p):
    p.poly("ink",(4,1),(10,0),(13,3),(11,8),(12,14),(18,15),(18,20),(10,21),(10,24),(15,25),(15,27),(3,27),(3,25),(7,24),(6,19),(4,16),(2,5))
    p.poly("shade",(4,3),(9,2),(11,3),(9,7),(10,14),(7,16),(5,13))
    p.line("edge",(4,3),(8,2));p.poly("iron",(4,5),(8,4),(9,6),(5,7))
    p.box(7,16,16,18,"cloth");p.line("edge",(8,15),(13,15));p.box(9,20,10,24,"iron")
    p.line("rust",(5,11),(6,14),(8,14));p.box(4,25,12,25,"iron")


def console(p,diag=False):
    p.foot(2,23);p.foot(18,23)
    p.poly("ink",(2,3),(16,2),(20,4),(19,11),(23,14),(23,18),(20,20),(20,22),(3,22),(3,17),(0,16),(0,13),(3,11))
    p.poly("iron",(3,4),(16,3),(18,5),(17,11),(3,11));p.box(4,5,16,10,"glass")
    if diag:
        p.line("led",(5,8),(7,8),(8,6),(9,9),(10,7),(12,8),(15,8))
    else:
        p.line("aqua",(5,9),(8,7),(9,8),(12,5));p.box(13,6,15,6,"pale");p.dot(15,8,"aqua")
    p.poly("shade",(3,12),(17,12),(21,15),(1,15));p.line("edge",(1,15),(21,15))
    for x in [5,7,9,12]:p.dot(x,13,"pale")
    p.dot(17,14,"amber");p.box(4,17,18,20,"steel");p.box(7,18,12,18,"iron")


def cylinders(p,oxygen=False):
    p.box(1,25,22,27,"ink");p.box(2,24,21,25,"iron")
    for i,x in enumerate([3,11]):
        y=4 if i==0 else 7
        p.box(x+2,y-3,x+4,y-1,"iron");p.line("rust",(x+1,y-3),(x+5,y-3))
        p.poly("ink",(x,y+3),(x+2,y),(x+5,y),(x+7,y+3),(x+7,23),(x+5,25),(x+1,25),(x,23))
        p.box(x+1,y+4,x+5,22,"shade");p.line("edge",(x+1,y+5),(x+1,18))
        p.box(x+1,y+5,x+6,y+7,"rust" if oxygen else "water");p.dot(x+2,y+5,"gold")
    p.line("iron",(1,20),(20,20));p.line("shade",(21,13),(22,23))


def pump(p):
    # Cast-iron plinth and independent bolted motor/pump shoes.
    p.box(2,21,26,22,"ink");p.line("iron",(3,21),(25,21))
    p.box(3,22,6,23,"steel");p.box(23,22,26,23,"steel")
    p.box(7,18,10,20,"iron");p.box(20,17,23,20,"shade")
    # Raised pressure outlet with a copper elbow and a red shutoff handwheel.
    p.line("ink",(11,10),(11,5),(14,3),(19,3),width=4)
    p.line("rust",(11,9),(11,5),(14,3),(19,3),width=2)
    p.line("amber",(11,5),(14,2),(17,2))
    p.box(18,1,19,5,"shade");p.line("edge",(18,1),(18,4))
    p.box(6,4,7,10,"iron");p.line("rust",(4,3),(9,3));p.dot(4,2,"clay");p.dot(9,2,"clay")
    # Cylindrical motor on the horizontal drive shaft. End cap carries a sight glass.
    p.box(12,11,18,16,"steel");p.box(15,12,17,15,"edge")
    p.poly("ink",(16,9),(19,7),(24,7),(27,10),(27,16),(24,19),(18,19),(16,16))
    p.poly("shade",(17,10),(20,8),(24,8),(26,10),(26,16),(24,17),(18,17),(17,15))
    for y in (10,13,16):
        p.line("edge" if y==10 else "iron",(18,y),(23,y));p.line("deep",(18,y+1),(23,y+1))
    p.box(25,11,26,15,"deep");p.box(25,12,25,14,"aqua");p.dot(25,12,"led")
    # Asymmetric volute narrows into the upper outlet; exposed vanes wrap around the hub.
    p.poly("ink",(2,12),(4,9),(7,7),(11,7),(13,6),(15,7),(15,11),(16,13),
           (16,16),(13,19),(10,20),(7,20),(3,17))
    p.poly("iron",(3,12),(6,9),(10,8),(14,7),(14,11),(15,13),(15,16),
           (12,18),(8,19),(5,17),(3,15))
    p.line("edge",(3,12),(6,9),(10,8),(13,8))
    p.poly("deep",(5,12),(7,10),(11,10),(13,12),(13,15),(11,17),(7,17),(5,15))
    p.line("rust",(6,13),(7,11),(10,11));p.line("edge",(10,16),(12,15),(12,13))
    p.line("iron",(6,14),(7,16),(9,16));p.box(8,13,10,14,"iron");p.dot(8,13,"glint")
    p.dot(14,15,"rust");p.dot(5,17,"oxide")
    p.box(0,12,3,15,"shade");p.line("edge",(0,12),(3,12));p.box(1,11,2,16,"iron")


def coil(p):
    p.box(1,29,22,31,"ink");p.box(2,28,21,29,"iron")
    p.box(5,5,18,27,"ink");p.box(8,4,15,27,"water");p.box(10,4,11,26,"aqua")
    for y in [7,12,17,22]:
        p.poly("shade",(4,y+1),(6,y-1),(18,y-1),(20,y+1),(18,y+3),(6,y+3))
        p.line("edge",(5,y),(17,y));p.line("led",(8,y+3),(13,y+3))
    p.box(4,3,19,4,"iron");p.box(7,1,16,2,"steel");p.line("rust",(5,27),(3,25),(3,18))


def tank(p,broken):
    p.foot(2,31);p.foot(17,31)
    p.poly("ink",(3,2),(6,0),(16,0),(20,3),(20,23),(22,26),(22,29),(1,29),(1,26),(3,23))
    p.box(4,4,18,23,"glass");p.box(5,6,16,21,"water");p.line("aqua",(5,5),(5,20))
    if broken:
        p.poly("deep",(8,7),(13,4),(13,8),(17,9),(13,13),(14,18),(9,16),(7,12))
        p.line("pale",(13,4),(11,8),(13,9),(10,13));p.line("aqua",(10,13),(8,17))
        p.line("oxide",(14,22),(16,20),(17,16))
    else:
        p.poly("purple",(9,8),(12,7),(15,9),(14,12),(11,12),(10,15),(13,18),(12,20),(9,17),(8,13))
        p.dot(12,9,"led");p.line("aqua",(6,9),(7,7));p.dot(15,16,"led")
    p.box(3,3,19,4,"iron");p.line("edge",(5,2),(16,2));p.box(3,23,19,26,"shade")
    p.box(4,27,19,28,"iron");p.box(7,24,13,25,"deep");p.dot(8,24,"amber")


def bench(p):
    for x in [1,24]:
        p.box(x,11,x+3,20,"steel");p.foot(x-1,21)
    p.box(1,9,28,12,"ink");p.box(1,9,27,10,"iron");p.line("edge",(2,9),(16,9))
    p.box(16,12,25,18,"shade");p.inset(18,14,23,15)
    p.box(3,5,9,8,"oxide");p.box(3,4,5,5,"edge");p.box(8,4,10,5,"iron")
    p.line("pale",(12,8),(17,6));p.dot(18,6,"iron");p.box(22,4,25,8,"water");p.box(23,2,24,3,"aqua")


def cart(p):
    p.line("iron",(3,18),(3,5),(6,5));p.box(5,7,17,13,"ink");p.box(6,8,16,11,"pale")
    p.box(8,9,13,9,"iron");p.box(5,13,16,17,"shade");p.line("edge",(5,16),(16,16))
    p.box(3,18,17,19,"steel");p.box(3,20,5,21,"ink");p.box(15,20,17,21,"ink")
    p.box(8,4,10,6,"aqua");p.box(12,2,14,6,"iron");p.dot(13,1,"glint")


def wall(p,name):
    if name=="warning_lamp":
        p.poly("ink",(1,5),(3,2),(10,2),(13,5),(13,9),(1,9))
        p.box(2,7,12,8,"iron");p.poly("rust",(3,6),(4,3),(9,3),(11,6))
        p.box(5,3,8,4,"gold");p.line("shade",(6,2),(6,7))
    elif name=="dangling_cable":
        p.box(2,0,12,2,"iron");p.box(4,2,11,3,"steel")
        p.line("ink",(5,3),(5,8),(3,13),(3,16),(6,20),(6,24),width=2)
        p.line("rust",(5,3),(5,8),(3,13),(3,16),(6,20),(6,23))
        p.line("iron",(10,3),(10,11),(8,14),(9,17),(9,19));p.line("amber",(6,24),(5,26))
    else:
        p.line("iron",(12,11),(12,14),(10,16),(10,18))
        p.poly("ink",(1,1),(19,0),(21,2),(21,12),(2,14),(0,12))
        p.poly("iron",(2,2),(19,1),(19,11),(2,12));p.poly("glass",(3,3),(18,2),(18,9),(3,10))
        p.line("aqua",(3,4),(12,3));p.line("deep",(15,2),(13,5),(15,6),(12,10))
        p.dot(18,11,"amber")


CATALOG=[
    ("bunk",(36,28),"floor","berth"),("medpod",(32,18),"floor","medical"),
    ("cargo_crate",(24,16),"floor","case"),("low_crate",(24,16),"floor","case"),
    ("supply_case",(24,16),"floor","case"),("locker",(18,32),"floor","tall_storage"),
    ("suit_rack",(18,32),"floor","tall_storage"),("pilot_seat",(20,28),"floor","seat"),
    ("helm_console",(24,24),"floor","console"),("diagnostic_console",(24,24),"floor","console"),
    ("coolant_pump",(28,24),"floor","machinery"),("reactor_coil",(24,32),"floor","tall_machine"),
    ("specimen_tank",(24,32),"floor","tall_machine"),("quarantine_tank",(24,32),"floor","tall_machine"),
    ("oxygen_rack",(24,28),"floor","gas_rack"),("workbench",(30,22),"floor","bench"),
    ("instrument_cart",(20,22),"floor","medical_cart"),("dangling_cable",(16,28),"ceiling","hanging"),
    ("warning_lamp",(15,10),"wall","indicator"),("broken_monitor",(22,19),"wall","screen")]


def export(out):
    out=Path(out);dest=out/"furniture";dest.mkdir(parents=True,exist_ok=True)
    props={}
    for name,size,socket,group in CATALOG:
        p=Pixel(size)
        if group=="case":crates(p,name,*size)
        elif group=="tall_storage":locker(p,name=="suit_rack")
        elif group=="console":console(p,name=="diagnostic_console")
        elif name in ("specimen_tank","quarantine_tank"):tank(p,name=="quarantine_tank")
        elif socket!="floor":wall(p,name)
        else:
            {"bunk":bunk,"medpod":pod,"pilot_seat":seat,"coolant_pump":pump,"reactor_coil":coil,
             "oxygen_rack":lambda q:cylinders(q,True),"workbench":bench,"instrument_cart":cart}[name](p)
        x,y,X,Y=p.img.getbbox()
        props[name]={"file":f"furniture/{name}.png","size":list(size),"anchor":[size[0]//2,size[1]],
            "bounds":[x,y,X-x,Y-y],"socket":socket,"group":group,"collision":[]}
        p.img.save(dest/(name+".png"))
    data={"props":props,"placement":"All anchors are bottom-center in edge coordinates. For ceiling placement set the anchor y to ceiling y plus sprite height. Furnishings draw behind actors."}
    (out/"furniture.json").write_text(json.dumps(data,indent=2),encoding="utf8")
    return data
