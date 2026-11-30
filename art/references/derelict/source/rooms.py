"""Native side-elevation hull rooms. Dimensions and anchors are pixel edges."""
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

INK="#101822"; DARK="#172330"; SEAM="#1b2b37"; WALL="#253641"; STEEL="#30434c"; RIM="#445964"
LIGHT="#637980"; ICE="#91a6a0"; DARKTEAL="#254248"; SEA="#3d6667"; SIGNAL="#87b4a2"
OXIDE="#503938"; RUST="#744b3e"; BRASS="#9a6f49"; AMBER="#e2ab62"; EMPTY=(0,0,0,0)
SPECS = {
    "airlock":("Transfer lock",160,"09",("utility","storage")),
    "bunks":("Crew berths",192,"12",("crew","storage")),
    "medbay":("Sickbay",192,"04",("medical","crew")),
    "cargo":("Freight hold",256,"27",("cargo","storage")),
    "reactor":("Reactor hall",256,"01",("reactor","utility")),
    "bridge":("Command bridge",224,"02",("bridge","console")),
    "engineering":("Engine shop",224,"06",("engineering","utility")),
    "containment":("Specimen vault",224,"18",("containment","medical")),
    "junction":("Transfer junction",160,"03",("utility","console")),
    "engine_nacelle":("Aft engine nacelle",224,"07",("engineering","utility")),
    "service_well":("Split-level service well",224,"14",("cargo","storage")),
    "observatory":("Observation cupola",240,"11",("bridge","console")),
    "boss_arena":("Breached launch hangar",384,"00",("cargo","containment")),
}

NUMBERS=["111101101101111","010110010010111","111001111100111","111001011001111","101101111001001",
         "111100111001111","111100111101111","111001010010010","111101111101111","111101111001111"]

class Paint:
    def __init__(self,w):
        self.im=Image.new("RGBA",(w,128),WALL)
        self.d=ImageDraw.Draw(self.im)
    def rect(self,box,c):self.d.rectangle(box,fill=c)
    def line(self,pts,c,width=1):self.d.line(pts,fill=c,width=width)
    def poly(self,pts,c):self.d.polygon(pts,fill=c)
    def oval(self,box,c):self.d.ellipse(box,fill=c)
    def dot(self,x,y,c):self.d.point((x,y),fill=c)
    def cut(self,x,y,w,h,n,c):
        n=min(n,(h-1)//2,(w-1)//2)
        self.poly([(x+n,y),(x+w-n-1,y),(x+w-1,y+n),(x+w-1,y+h-n-1),
                   (x+w-n-1,y+h-1),(x+n,y+h-1),(x,y+h-n-1),(x,y+n)],c)
    def panel(self,x,y,w,h,c=SEAM,n=3):
        self.cut(x,y,w,h,n,INK);self.cut(x+1,y+1,w-2,h-2,n,RIM)
        self.cut(x+2,y+3,w-4,h-5,max(1,n-1),c)
        self.line([(x+n+2,y+1),(x+w//2,y+1)],LIGHT)
    def window(self,x,y,w,h,n=5):
        self.panel(x,y,w,h,INK,n);self.cut(x+4,y+4,w-8,h-9,max(1,n-2),EMPTY)
        self.line([(x+4,y+h-7),(x+7,y+h-5),(x+w-9,y+h-5)],DARKTEAL)
    def vent(self,x,y,w,h):
        self.panel(x,y,w,h,DARK,2)
        for xx in range(x+4,x+w-4,4):
            self.line([(xx+1,y+4),(xx-1,y+h-4)],STEEL)
    def number(self,x,y,s,color=STEEL,k=1):
        for a,ch in enumerate(s):
            for i,v in enumerate(NUMBERS[int(ch)]):
                if v=="1":
                    x1=x+k*(4*a+i%3);y1=y+k*(i//3)
                    self.rect((x1,y1,x1+k-1,y1+k-1),color)
    def tube(self,pts,w=4,metal=RIM):
        self.line(pts,INK,w+2);self.line(pts,metal,w);self.line([(x,y-1) for x,y in pts],STEEL,1)
    def screws(self,x,y):
        self.rect((x,y,x+1,y+1),INK);self.dot(x,y,RIM)

def hull(p,w,seed):
    # Interrupted, broad face plates allow moving actors to stand out at game scale.
    rnd=random.Random(seed)
    p.rect((0,16,w-1,38),SEAM)
    p.rect((0,99,w-1,111),SEAM)
    for x in range(0,w,48):
        p.line([(x,17),(x,30),(x+8,38),(x+8,93),(x+14,99)],DARK)
        p.line([(x+1,19),(x+1,29),(x+9,37)],STEEL)
        p.line([(x+16,96),(x+36,96),(x+40,92)],STEEL)
        for xx,yy in [(x+12,41),(x+39,91)]:p.screws(xx,yy)
        p.rect((x+6,102,x+36,106),DARK)
    for _ in range(w//7):
        x=rnd.randrange(w);y=rnd.randint(21,103)
        p.line([(x,y),(x+rnd.choice([1,2,3]),y)],rnd.choice([SEAM,STEEL]))
    # The overhead truss and deck repeat on a 16 pixel grid across any seam.
    p.rect((0,0,w-1,15),INK)
    for x in range(0,w,32):
        p.poly([(x,2),(x+27,2),(x+30,5),(x+26,11),(x+6,11)],STEEL)
        p.poly([(x+4,3),(x+23,3),(x+17,8),(x+9,8)],SEAM)
        p.line([(x+3,2),(x+24,2)],RIM);p.rect((x+27,9,x+31,12),DARK)
        p.screws(x+1,12)
    for x in (0,w-9):
        p.poly([(x,16),(x+8,16),(x+8,40),(x+5,45),(x+5,59),(x+2,62),(x,61)],SEAM)
        p.line([(x+1,18),(x+1,42),(x+3,45),(x+3,56)],RIM)
    p.rect((0,112,w-1,127),DARK)
    for x in range(0,w,16):
        p.rect((x,112,x+14,113),LIGHT);p.rect((x+1,114,x+15,115),RIM)
        p.line([(x,116),(x+15,116)],INK)
        p.line([(x+1,119),(x+3,123),(x+12,123),(x+15,119)],STEEL)
        p.line([(x+2,119),(x+12,119)],SEAM)
        p.screws(x+1,125)

def stencilled(p,x,y,num):
    p.rect((x,y,x+14,y+8),DARK);p.rect((x+1,y+1,x+2,y+7),BRASS)
    p.number(x+5,y+2,num,LIGHT)

def lock(p,w):
    cx=80
    p.panel(cx-36,26,72,76,DARK,11)
    p.cut(cx-31,30,62,65,10,STEEL)
    p.cut(cx-26,34,52,56,9,DARK)
    p.cut(cx-23,37,46,50,8,RIM)
    p.cut(cx-21,39,42,46,6,STEEL)
    p.line([(cx,40),(cx,54),(cx+4,58),(cx+4,66),(cx-1,70),(cx-1,84)],INK,2)
    for a in [-1,1]:
        xx=cx+13*a;p.rect((xx-3,49,xx+3,53),DARK)
        p.rect((xx-2,50,xx+2,51),SEA)
    p.cut(cx-8,71,16,6,2,DARK);p.rect((cx-4,73,cx+3,74),BRASS)
    for x in (22,126):
        p.window(x,38,14,24,4);p.vent(x,67,14,18)
    p.rect((54,22,104,25),DARK)
    for x in range(55,104,7):p.line([(x,25),(x+3,22)],BRASS,2)

def bunks(p,w):
    for x in (18,70):
        for y in (29,54):
            p.panel(x,y,46,21,DARK,4)
            p.rect((x+4,y+15,x+40,y+17),STEEL)
            p.line([(x+5,y+15),(x+10,y+12),(x+17,y+12),(x+18,y+15)],RIM)
            p.poly([(x+22,y+12),(x+27,y+11),(x+33,y+11),(x+38,y+13),(x+39,y+15),(x+21,y+15)],DARKTEAL)
            p.rect((x+4,y+5,x+12,y+5),SEA)
    p.window(129,29,43,43,8)
    p.line([(148,31),(148,66)],STEEL,2)
    p.tube([(24,81),(99,81),(105,87),(127,87)],2)
    p.number(134,81,"12",STEEL,2)

def medbay(p,w):
    p.panel(18,28,60,41,DARKTEAL,4)
    p.rect((25,34,68,60),DARK)
    for x in range(28,66,6):p.line([(x,36),(x,57)],SEAM)
    p.line([(26,49),(35,49),(39,45),(42,51),(46,37),(49,55),(53,47),(58,47),(60,45),(66,45)],SEA)
    p.line([(27,63),(47,63)],SEA)
    p.panel(83,30,28,34,STEEL,4)
    p.rect((94,38,98,54),SEA);p.rect((88,44,104,48),SEA)
    for x in (120,148):
        p.window(x,30,24,38,6)
        p.panel(x+1,74,22,14,DARK,2)
        p.line([(x+5,78),(x+14,78)],RIM)
    p.tube([(21,77),(67,77),(74,84),(104,84)],2)

def cargo(p,w):
    p.rect((18,23,w-20,28),INK);p.line([(18,24),(w-20,24)],RIM)
    for x in range(23,w-20,9):p.rect((x,27,x+2,29),STEEL)
    for x in (34,67,171,204):
        p.line([(x,35),(x+21,77)],STEEL,3);p.line([(x+20,35),(x+1,78)],SEAM,3)
    p.number(104,48,"27",RIM,4)
    p.panel(162,24,18,8,SEAM,2)
    p.line([(168,31),(168,48)],INK);p.line([(171,31),(171,48)],RIM)
    p.line([(168,49),(171,52),(172,58),(169,62),(165,61),(164,58)],RIM,2)
    p.window(19,49,21,26);p.window(218,49,21,26)

def reactor(p,w):
    for sx in (37,68,160,191):
        p.tube([(sx,18),(sx,38),(sx+7,45),(sx+7,72),(sx,79),(sx,93)],4,STEEL)
    cx=w//2
    p.panel(cx-32,21,64,75,SEAM,12)
    p.oval((cx-24,34,cx+24,82),INK);p.oval((cx-22,36,cx+22,80),RIM)
    p.oval((cx-20,38,cx+20,78),STEEL);p.oval((cx-17,41,cx+17,75),DARK)
    for i in range(8):
        a=i*math.pi/4
        p.line([(cx+round(r*math.cos(a)),58+round(r*math.sin(a))) for r in (10,16)],SEA,2)
    p.cut(cx-8,49,17,19,5,DARKTEAL);p.cut(cx-5,52,11,13,3,SEA)
    p.line([(cx-2,54),(cx+2,54)],SIGNAL)
    for x in (17,w-35):p.window(x,38,18,38)
    for x in (66,169):p.vent(x,77,24,13)

def bridge(p,w):
    # Segmented panoramic glazing with a beveled visor and angled mullions.
    p.panel(15,22,w-30,51,INK,10)
    p.cut(20,27,w-40,39,7,EMPTY)
    for x,shift in [(49,9),(89,4),(133,-4),(174,-9)]:
        p.line([(x+shift,25),(x,67)],INK,5)
        p.line([(x+shift-1,25),(x-1,67)],STEEL,2)
    p.line([(28,68),(w-29,68)],SEA)
    for x in (24,70,119,166):
        p.panel(x,76,34,12,DARK,2)
        p.line([(x+4,80),(x+11,80)],SEA);p.line([(x+19,80),(x+27,80)],STEEL)

def engineering(p,w):
    for x,yy,r in [(57,54,23),(106,64,16)]:
        p.oval((x-r-3,yy-r-3,x+r+3,yy+r+3),INK)
        p.oval((x-r-1,yy-r-1,x+r+1,yy+r+1),RIM)
        p.oval((x-r,yy-r,x+r,yy+r),SEAM)
        for i in range(7):
            def v(radius,ang):
                return (x+round(radius*math.cos(ang)), yy+round(radius*math.sin(ang)))
            a=i*2*math.pi/7
            p.poly([v(4,a),v(r-3,a+.35),v(r-4,a+.66),v(r//2,a+.62)],STEEL)
            p.line([v(5,a),v(r-3,a+.35)],RIM)
        p.oval((x-4,yy-4,x+4,yy+4),DARK);p.rect((x-1,yy-1,x+1,yy+1),RIM)
    for n in (0,7,14):
        p.tube([(132+n,77),(132+n,46),(145+n,33),(183,33-n//2),(190+n,25-n//2)],3)
    p.window(164,47,36,24);p.vent(153,78,46,15)

def containment(p,w):
    for i,x in enumerate((22,70,118)):
        p.panel(x,28,43,51,INK,6)
        p.cut(x+5,33,33,38,4,DARKTEAL)
        for xx in range(x+8,x+36,7):p.line([(xx,34),(xx,68)],STEEL)
        p.oval((x+17,41+i*2,x+26,63),SEAM)
        if i==1:p.line([(x+8,34),(x+18,42),(x+15,45),(x+23,53),(x+22,60)],RIM)
        p.line([(x+7,73),(x+21,73)],SEA)
    p.window(171,30,31,44,6);p.vent(168,80,35,12)

def junction(p,w):
    p.panel(49,33,62,56,SEAM,8)
    p.oval((59,40,101,82),INK);p.oval((61,42,99,80),STEEL)
    p.oval((65,46,95,76),DARK);p.oval((68,49,92,73),WALL)
    p.rect((77,51,82,71),STEEL);p.rect((71,58,88,63),STEEL)
    p.screws(79,59)
    p.window(19,41,22,28);p.window(119,41,22,28)
    for x in [20,118]:
        p.line([(x,86),(x+12,86),(x+17,81)],SEA)
        p.line([(x+3,85),(x,82)],SEA)

DRAW=dict(airlock=lock,bunks=bunks,medbay=medbay,cargo=cargo,reactor=reactor,bridge=bridge,
          engineering=engineering,containment=containment,junction=junction)

def wreckage(p,key):
    if key=="airlock":
        # The split hydraulic umbilical drained oil down the right door jamb.
        p.poly([(94,33),(103,34),(107,40),(105,48),(108,52),(104,68),(102,68),(103,48),
                (100,45),(99,59),(96,59),(98,44),(93,40)],OXIDE)
        p.line([(92,33),(98,35),(99,38),(103,40)],RUST,2)
        p.line([(106,40),(110,44),(110,51),(113,54)],INK,3)
        p.line([(107,40),(111,44),(111,48)],RIM)
    elif key=="bunks":
        # Upper right berth has been cannibalised. Its mattress hangs loose.
        p.poly([(73,40),(78,38),(87,40),(92,36),(101,38),(109,36),(111,44),
                (101,45),(92,43),(87,47),(81,46),(75,44)],INK)
        p.poly([(76,42),(87,44),(93,41),(102,43),(109,41),(107,48),(102,50),
                (100,47),(95,53),(90,50),(89,47),(83,49),(78,46)],"#4b4752")
        p.line([(77,42),(86,45),(94,42),(101,44)],"#67606a")
        p.line([(94,44),(91,47),(91,49)],"#595462")
    elif key=="medbay":
        # A wall service panel peeled open; distinguish the aperture from a window.
        p.poly([(78,65),(88,62),(103,64),(105,68),(103,80),(94,82),(79,79)],INK)
        p.tube([(83,66),(85,70),(94,70),(98,74),(99,81)],2,SEA)
        p.line([(79,72),(87,72),(93,78),(101,79)],RUST,2)
        p.poly([(83,66),(96,64),(102,61),(109,63),(99,67),(89,70),(82,70)],RIM)
        p.line([(83,67),(95,65),(102,62)],LIGHT)
    elif key=="cargo":
        # A fallen section of gantry rail dangles from the last bracket.
        p.rect((63,23,96,30),SEAM)
        p.poly([(61,23),(65,24),(74,31),(91,38),(93,42),(90,43),
                (71,34),(62,28)],INK)
        p.line([(63,24),(74,32),(91,39)],RIM,2)
        p.line([(67,29),(74,34),(90,41)],BRASS)
        p.line([(89,43),(86,50),(87,54),(90,56)],INK,2)
        p.line([(97,24),(94,26),(96,27)],LIGHT)
        p.poly([(104,53),(110,53),(116,51),(121,52),(118,54),(111,55),(104,55)],WALL)
    elif key=="reactor":
        # Heat plume climbing from a ruptured ring coupling.
        p.poly([(145,42),(141,35),(140,31),(136,26),(138,27),(137,19),(141,23),
                (145,30),(148,32),(145,24),(147,23),(151,30),(154,34),(160,36),
                (162,41),(158,44),(151,41)],"#3c3234")
        p.poly([(146,38),(143,29),(146,32),(149,37),(154,38),(156,41),(150,40)],OXIDE)
        p.line([(148,42),(152,39),(154,40),(158,38)],RUST,2)
        p.line([(150,42),(153,40)],BRASS)
    elif key=="bridge":
        # Severed diagonal mullion and spidering fracture through three panes.
        p.poly([(87,47),(93,47),(91,61),(84,62)],EMPTY)
        p.line([(89,46),(92,49),(92,52),(99,57),(107,58)],INK,4)
        p.line([(91,48),(93,51),(99,56),(105,57)],RIM)
        p.line([(105,57),(113,53),(120,53),(126,48),(136,47)],STEEL)
        p.line([(115,53),(118,60),(124,65)],STEEL)
        p.line([(121,52),(123,43),(128,37),(127,33)],RIM)
        p.line([(125,47),(132,45),(138,38),(146,37)],SEAM)
    elif key=="engineering":
        # An actual missing pipe section with split ends and an unraveled lead.
        p.poly([(138,45),(144,43),(149,46),(148,56),(144,61),(137,58)],WALL)
        p.line([(144,42),(147,44),(144,47)],BRASS,2)
        p.line([(138,58),(142,57),(145,60)],RUST,2)
        p.line([(143,45),(140,49),(143,51),(142,55)],SEA)
        p.line([(147,55),(149,53),(151,53)],AMBER)
        p.dot(146,50,SIGNAL)
    elif key=="containment":
        # A missing wedge of containment glass with frame and bars buckled outward.
        p.poly([(78,43),(85,41),(86,46),(93,42),(96,47),(101,47),
                (99,53),(104,56),(97,62),(90,62),(87,66),(84,60),(79,59),(81,53)],INK)
        p.line([(77,35),(79,43),(84,46),(81,53),(77,54)],SEA)
        p.line([(91,35),(90,39),(84,46)],RIM)
        p.line([(99,68),(96,62),(102,57),(107,57)],SEA)
        p.line([(85,62),(84,67),(86,71)],RIM)
        p.dot(99,54,SEA)
    else:
        # Torn routing placard; a broken cable lies over the hub like a dead vine.
        p.poly([(42,18),(53,19),(54,30),(51,33),(53,36),(45,34),(43,29)],RUST)
        p.line([(44,20),(51,21)],BRASS)
        p.line([(52,16),(54,22),(54,33),(60,38),(62,47),(69,50),(70,55)],INK,3)
        p.line([(53,17),(55,22),(55,32),(61,38),(63,46),(69,49)],RIM)
        p.line([(69,53),(73,56),(73,58)],RUST)

def engine_nacelle(p,w):
    # Section through the vector bell: broad compression throat, then a ring train.
    p.poly([(23,70),(64,54),(88,45),(143,45),(166,56),(201,65),(201,79),
            (166,86),(142,94),(91,94),(61,85),(23,77)],INK)
    p.poly([(27,70),(66,57),(91,49),(142,49),(166,59),(196,66),(196,76),
            (165,81),(142,89),(91,89),(65,82),(27,76)],STEEL)
    p.poly([(34,71),(84,60),(147,60),(183,68),(181,75),(148,80),(84,79),(34,75)],DARKTEAL)
    p.line([(48,72),(85,65),(151,65),(171,69)],SEA,2)
    for x,top,btm in [(58,59,81),(72,54,85),(89,48,90),(105,47,91),(122,47,91),(139,47,91),(157,54,85)]:
        p.line([(x,top),(x+5,top+9),(x+5,btm-9),(x,btm)],SEAM,4)
        p.line([(x,top),(x+4,top+8),(x+4,top+11)],RIM,2)
    p.poly([(112,45),(120,47),(118,53),(122,58),(116,63),(112,58),(107,61),(109,53)],INK)
    p.line([(111,46),(117,51),(114,56),(119,59)],RUST,2)
    p.window(167,32,24,19,4)

def service_well(p,w):
    for x in (33,w-53):
        p.panel(x,33,20,57,DARK,3)
        for y in (40,49,58,67,76):p.line([(x+4,y),(x+14,y)],STEEL,2)
    p.panel(72,21,80,13,SEAM,3);p.rect((78,25,143,27),DARK)
    p.rect((100,23,111,30),RIM);p.line([(103,30),(103,52)],INK);p.line([(106,30),(106,52)],RIM)
    p.line([(103,53),(106,55),(106,58),(103,61),(100,61),(98,58)],LIGHT,2)
    p.window(73,68,77,24,4)
    for x in (91,111,131):p.line([(x+4,69),(x,90)],STEEL,3)
    # Two walkable side galleries with broken outer rails facing the open central well.
    for x in (12,w-62):
        p.rect((x,52,x+49,57),INK);p.rect((x,52,x+49,53),LIGHT)
        p.line([(x+3,51),(x+3,41),(x+33,41),(x+37,45)],RIM,2)
        for dx in (14,26):p.line([(x+dx,42),(x+dx,51)],STEEL)
        for dx in range(2,48,6):p.line([(x+dx,55),(x+dx+2,55)],BRASS)
    p.poly([(137,24),(145,22),(153,20),(153,24),(145,28),(139,28)],OXIDE)

def observatory(p,w):
    # Tall curved bank of real viewing glass; staggered ribs follow the dome.
    pts=[(22,75),(30,56),(49,38),(72,26),(101,19),(138,19),
         (168,26),(192,39),(212,57),(220,75)]
    p.poly(pts+[(214,83),(28,83)],INK)
    pane=[(27,74),(35,58),(52,42),(74,30),(103,23),(137,23),
          (166,30),(190,43),(207,59),(215,74),(210,78),(31,78)]
    p.poly(pane,EMPTY)
    for x,top in [(50,42),(73,30),(102,23),(138,23),(168,31),(190,43)]:
        shift=(120-x)//9
        p.line([(x,top),(x-shift,77)],INK,3)
        p.line([(x+1,top),(x-shift+1,77)],STEEL)
    p.line([(144,23),(148,32),(154,34),(153,42),(157,48)],RIM)
    p.line([(154,34),(160,30),(164,31)],STEEL)
    p.line([(30,81),(208,81)],SEA);p.panel(90,86,61,12,DARK,2)
    for x in (98,110,122):p.rect((x,90,x+5,91),SEA)

def boss_arena(p,w):
    # Gigantic landing shutter with one broken leaf exposing the void behind it.
    p.panel(79,19,226,76,SEAM,8)
    for y in range(30,87,8):
        p.line([(89,y),(292,y)],DARK,3);p.line([(89,y-2),(292,y-2)],STEEL)
    p.poly([(177,23),(193,27),(199,36),(213,39),(204,48),(213,58),(202,65),(204,75),
            (190,78),(186,89),(175,89),(179,77),(172,67),(177,59),(169,51),(177,43),(170,34)],INK)
    p.poly([(179,25),(191,29),(196,37),(208,40),(201,47),(208,57),(198,64),(200,73),
            (187,75),(182,85),(178,86),(182,76),(175,66),(180,58),(173,51),(180,43),(174,34)],EMPTY)
    p.line([(197,38),(207,40),(201,47),(208,57)],LIGHT)
    p.line([(182,76),(176,67),(181,58),(175,51)],RUST)
    p.line([(192,28),(188,39),(189,47),(185,57)],SEAM,2)
    for x in (35,323):
        p.window(x,51,27,23,4)
        p.vent(x-3,83,35,12)
    p.number(109,46,"00",RIM,3)
    for x in (91,266):
        p.rect((x,88,x+24,90),INK)
        for k in range(2,23,6):p.line([(x+k,90),(x+k+2,88)],BRASS)

NEW = {"engine_nacelle":engine_nacelle,"service_well":service_well,
       "observatory":observatory,"boss_arena":boss_arena}
PROFILES = {
    "engine_nacelle":[(0,38),(16,30),(32,23),(48,18),(64,13),(80,10),(96,8),(120,7),
                      (144,5),(168,3),(192,0),(208,0),(224,0)],
    "service_well":[(0,29),(16,21),(32,13),(48,6),(64,0),(160,6),(176,13),(192,21),(208,29),(224,29)],
    "observatory":[(0,46),(8,39),(16,32),(24,26),(32,21),(40,17),(48,13),(56,10),(64,7),
                   (72,5),(80,3),(88,1),(96,0),(144,1),(152,3),(160,5),(168,7),(176,10),
                   (184,13),(192,17),(200,21),(208,26),(216,32),(224,39),(232,46),(240,46)],
    "boss_arena":[(0,42),(16,33),(32,25),(48,17),(64,9),(80,3),(96,0),(288,3),
                  (304,9),(320,17),(336,25),(352,33),(368,42),(384,42)],
}

def shell_data(key,w):
    if key not in NEW:return [[0,0,w,16],[0,112,w,16]]
    roof=[[a,y,b-a,9] for (a,y),(b,_) in zip(PROFILES[key],PROFILES[key][1:])]
    floor=[[0,112,w,16]]
    galleries=[[12,52,50,6],[w-62,52,50,6]] if key=="service_well" else []
    return roof+floor+galleries

def shaped_room(key,w,code):
    p=Paint(w);hull(p,w,int(code))
    NEW[key](p,w)
    for (x,y),(b,_) in zip(PROFILES[key],PROFILES[key][1:]):
        if y:p.rect((x,0,b-1,y-1),EMPTY)
        p.rect((x,y,b-1,y+8),INK)
        p.rect((x,y+1,b-1,y+5),STEEL);p.line([(x,y+1),(b-1,y+1)],RIM)
        for xx in range(x+2,b-3,7):p.line([(xx,y+6),(xx+2,y+4)],DARK)
    stencilled(p,15,90,code)
    return p.im

def power_out(im,key):
    from PIL import ImageColor
    def rgba(value):return ImageColor.getcolor(value,"RGBA")
    # Two distinct cold ramps keep pale hull hardware and the traversable deck separated.
    swaps={INK:"#101927",DARK:"#15202f",SEAM:"#192737",WALL:"#203040",
        STEEL:"#293a4b",RIM:"#34495c",LIGHT:"#465d6c",ICE:"#607280",DARKTEAL:"#192a37",
        SEA:"#273b49",SIGNAL:"#243442",OXIDE:"#302b35",RUST:"#44363b",BRASS:"#4a4147",AMBER:"#39343a"}
    palette={rgba(src):rgba(dest) for src,dest in swaps.items()}
    dark=Image.new("RGBA",im.size)
    dark.putdata([palette.get(c,(int(c[0]*.60),int(c[1]*.65),int(c[2]*.75),c[3])) for c in im.getdata()])
    # Sparse emergency markers on surviving battery circuits. Adjacent sections stay unlit.
    d=ImageDraw.Draw(dark);w=im.width;code=int(SPECS[key][2])
    x=18+(code*11)%(w-50)
    for xx in (x,w-19):
        d.rectangle((xx,102,xx+8,105),fill=INK)
        d.line([(xx+1,103),(xx+4,103)],fill=BRASS);d.point((xx+2,103),fill=AMBER)
        d.line([(xx,106),(xx+5,106)],fill="#544440")
    return dark

def render(key):
    name,w,code,tags=SPECS[key];p=Paint(w);hull(p,w,int(code))
    if key in NEW:return shaped_room(key,w,code)
    DRAW[key](p,w)
    stencilled(p,11,17,code)
    # Localized rust leaks and one loose bundle lend each card a different age.
    x=int(code)*17%(w-56)+30
    if key=="bridge": x=w-13
    for dx,h in [(0,6),(2,3),(3,9),(4,5)]:
        p.line([(x+dx,15),(x+dx,15+h)],OXIDE)
    p.line([(x-13,15),(x-10,19),(x-6,20),(x-2,19),(x+1,16)],INK)
    # One working fixture among the dead ones indicates the room's old function.
    # Contact area is small, preserving dark adaptation and contrast for enemies.
    x,y,tone={
        "airlock":(26,63,AMBER),"bunks":(25,34,SIGNAL),"medbay":(31,49,SIGNAL),
        "cargo":(166,27,BRASS),"reactor":(126,54,SIGNAL),"engineering":(142,83,BRASS),
        "bridge":(73,80,SIGNAL),"containment":(124,73,AMBER),"junction":(121,86,SIGNAL)
    }[key]
    p.line([(x,y),(x+3,y)],tone)
    wreckage(p,key)
    # Chip and scuff just a few shell edges. Damage is baked into each unique module.
    rnd=random.Random(510+int(code))
    for i in range(4):
        x=rnd.randrange(13,w-20);y=rnd.choice([14,97,108,117]);span=rnd.randrange(3,9)
        p.line([(x,y),(x+span//2,y),(x+span//2+2,y-1),(x+span,y-1)],OXIDE)
        p.line([(x+2,y-1),(x+span//2,y-1)],RUST)
    return p.im

def export(out):
    out=Path(out);d=out/"rooms";d.mkdir(parents=True,exist_ok=True);manifest={}
    for key,(name,w,code,tags) in SPECS.items():
        im=render(key);im.save(d/(key+".png"))
        power_out(im,key).save(d/(key+"_unpowered.png"))
        manifest[key]=dict(id=key,name=name,file=f"rooms/{key}.png",size=[w,128],
            unpowered_file=f"rooms/{key}_unpowered.png",
            ports={"west":[0,64,0,48],"east":[w,64,0,48]},
            solids=shell_data(key,w),
            furniture_sockets=[dict(id="port",xy=[36,112],max_size=[42,44],tags=list(tags)),
                               dict(id="starboard",xy=[w-36,112],max_size=[42,44],tags=list(tags))],
            enemy_zone=[60,38,w-120,74],enemy_spawn=[w//2,112])
    (d/"rooms.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest
