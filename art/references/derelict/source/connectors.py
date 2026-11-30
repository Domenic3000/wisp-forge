"""Native passage closures, hatch rims, and seamless maintenance ladder."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps


def export(out):
    base = Path(out) / "connectors"
    base.mkdir(parents=True, exist_ok=True)
    images = {}
    ink, dark, mid, lit = "#121c29", "#253443", "#435661", "#7e9597"
    rust, amber = "#9a634e", "#d49a5e"
    blank = lambda w,h: Image.new("RGBA",(w,h))
    cap = blank(8,96)
    d = ImageDraw.Draw(cap)
    d.rectangle((0,0,7,95),fill=ink)
    d.rectangle((1,0,5,95),fill=dark)
    for y in range(0,96,16):
        d.polygon([(1,y+1),(5,y+1),(6,y+3),(6,y+12),(4,y+14),(1,y+14)],fill=mid)
        d.line((1,y+1,4,y+1),fill=lit)
        d.line((1,y+6,4,y+3),fill=dark)
        d.point((4,y+11),fill=lit)
    d.rectangle((2,39,6,53),fill=ink)
    d.rectangle((3,41,5,44),fill=amber)
    d.line((3,48,5,48),fill=rust)
    images["cap_west"]=cap
    images["cap_east"]=ImageOps.mirror(cap)
    join=blank(4,8)
    d=ImageDraw.Draw(join)
    d.rectangle((0,0,3,7),fill=ink)
    d.line((1,0,1,7),fill=mid)
    d.line((2,0,2,6),fill=dark)
    d.point((1,2),fill=lit)
    images["join_strut"]=join
    # A rusty outer rail and a pale edge keep rungs visible over several room finishes.
    ladder = blank(48,16)
    d = ImageDraw.Draw(ladder)
    for x in (15,31):
        d.rectangle((x-2,0,x+2,15),fill=ink)
        d.rectangle((x-1,0,x+1,15),fill=mid)
        d.line((x-1,0,x-1,15),fill=rust)
    for y in (3,11):
        d.rectangle((15,y,32,y+2),fill=ink)
        d.line((16,y,31,y),fill=lit)
        d.line((19,y+1,27,y+1),fill=mid)
        d.point((29,y),fill=amber)
    images["ladder"]=ladder
    lip=blank(48,16);d=ImageDraw.Draw(lip)
    for flip in (False,True):
        def x(t):return 47-t if flip else t
        d.polygon([(x(0),0),(x(5),0),(x(5),3),(x(3),5),(x(3),14),(x(0),15)],fill=ink)
        d.line([(x(0),1),(x(4),1),(x(1),5),(x(1),12)],fill=mid)
        d.line((x(0),0,x(4),0),fill=lit)
        d.point((x(2),3),fill=amber)
    images["hatch_lip"]=lip
    images["hatch_header"]=ImageOps.flip(lip)
    manifest={}
    for key,img in images.items():
        img.save(base/f"{key}.png")
        manifest[key]={"file":f"connectors/{key}.png","size":list(img.size),"origin":[0,0]}
    (base/"connectors.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest
