"""Pixel-state fixtures for derelict circuits. Each state shares the same registration."""
import json
from pathlib import Path
from furniture import Pixel


def strip_light(p,glass,light,tip):
    p.poly("ink",(0,3),(3,0),(24,0),(27,3),(27,5),(24,6),(2,6),(0,5))
    p.poly("iron",(1,3),(4,1),(23,1),(26,3),(24,5),(3,5))
    p.line("edge",(3,1),(10,1));p.box(4,2,22,4,glass)
    p.line(light,(5,3),(21,3));p.line(tip,(5,2),(11,2))
    for i in [3,12,20,23]:p.line("shade",(i,2),(i+1,4))
    p.dot(1,4,"rust");p.dot(25,3,"edge")


def control_box(p,glass,light,tip):
    p.box(1,0,13,17,"ink");p.box(2,1,12,16,"shade");p.line("edge",(2,1),(9,1))
    p.inset(3,3,11,8);p.box(4,4,10,6,glass)
    p.line(light,(5,6),(7,6),(8,4),(10,4))
    p.box(3,10,7,14,"deep");p.line("rust",(4,12),(6,11),width=2)
    p.dot(10,10,tip);p.dot(10,13,"oxide");p.line("iron",(3,17),(3,19))
    p.line("oxide",(8,17),(9,18),(13,18),(14,17),(14,12))


def salvage_relay(p,glass,light,tip):
    for x in (2,14):p.foot(x,25)
    p.box(1,4,18,22,"ink");p.box(2,4,17,20,"shade")
    p.line("edge",(2,4),(12,4));p.line("iron",(2,5),(2,18))
    p.inset(3,6,15,17)
    for x in (5,8,11):
        p.box(x,8,x+1,15,"iron");p.box(x,10,x+1,12,glass);p.dot(x,11,tip)
        p.line("rust",(x,7),(x+1,6))
    p.box(2,18,17,20,"steel");p.line(light,(4,19),(8,19))
    p.line("steel",(4,3),(4,1),(8,1),(8,3),width=2)
    p.line("oxide",(10,3),(12,1),(15,1),(16,3));p.dot(16,21,"rust")


FIXTURES={"strip_light":(strip_light,(28,7),"wall"),
          "control_box":(control_box,(16,20),"wall"),
          "salvage_relay":(salvage_relay,(20,26),"floor")}
STATES={"unpowered":("deep","shade","iron"),"emergency":("oxide","rust","gold"),
        "powered":("water","aqua","white")}


def export(out):
    out=Path(out);sub=out/"power_art";sub.mkdir(parents=True,exist_ok=True)
    data={"states":list(STATES),"props":{}}
    for name,(draw,size,socket) in FIXTURES.items():
        files={};silhouette=None
        for state,colors in STATES.items():
            sprite=Pixel(size);draw(sprite,*colors)
            a=sprite.img.getchannel("A")
            if silhouette is None:silhouette=a.tobytes()
            assert a.tobytes()==silhouette
            path=sub/f"{name}_{state}.png";sprite.img.save(path);files[state]=path.relative_to(out).as_posix()
        data["props"][name]={"size":list(size),"anchor":[size[0]//2,size[1]],"socket":socket,
                             "collision":[],"states":files}
    (out/"power_art.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    return data
