"""Rebuild the ship kit in-place after editing native artwork sources."""
import json
from pathlib import Path
import sys
import rooms, furniture, enemies, space, connectors, viewer, present
import aliens, bosses, robot_float, powerart, mage_float

def build(out):
    sys.path.insert(0,str(out.resolve()))
    import generator
    room=rooms.export(out);props=furniture.export(out);enemies.export(out)
    machines=robot_float.extend(out);organic=aliens.export(out);large=bosses.export(out)
    foes={**machines,**organic}
    powerart.export(out);mage=mage_float.export(out)
    space.export(out);connectors.export(out)
    (out/"layouts").mkdir(exist_ok=True)
    for seed in [731,*range(1001,1009)]:
        plan=generator.build(seed,room,props,foes,upper=seed!=1008,bosses=large)
        (out/"layouts"/f"ship_{seed}.json").write_text(json.dumps(plan,indent=2)+"\n")
    present.render(out)
    enemy_preview(out,machines)
    enemy_preview(out,organic,filename="aliens.gif")
    enemy_preview(out,large,filename="bosses.gif",bosses_at_scale=True)
    enemy_preview(out,{"mage":mage,**organic},filename="zero_g.gif",weightless=True)
    viewer.build(out)

def enemy_preview(out,foes,filename="enemies.gif",bosses_at_scale=False,weightless=False):
    from PIL import Image,ImageDraw,ImageFont
    timelines={}
    for key,foe in foes.items():
        sheet=Image.open(out/foe["sheet"]).convert("RGBA");frames=[];end=0
        if weightless:
            rows=("drift","thrust","brake","cast") if key=="mage" else ("zero_g_drift","zero_g_turn","zero_g_attack")
        else: rows=("idle","move","windup","attack","recover","death")
        for row in rows:
            for f in foe["animations"][row]["frames"]:
                x,y,w,h=f["rect"];end+=f["duration_ms"]
                frames.append((end,sheet.crop((x,y,x+w,y+h)),row))
        timelines[key]=frames
    duration=max(fs[-1][0] for fs in timelines.values())+250
    ends=sorted({0,duration}|{t for fs in timelines.values() for t,_,_ in fs})
    film=[]
    for t in ends[:-1]:
        cw=244 if bosses_at_scale else (168 if weightless else 144)
        height=180 if bosses_at_scale else (150 if weightless else 150)
        zoom=2 if bosses_at_scale or weightless else 3
        board=Image.new("RGB",(len(foes)*cw,height),"#18232e");pen=ImageDraw.Draw(board)
        for i,(key,fs) in enumerate(timelines.items()):
            _,art,action=next((v for v in fs if t<v[0]),fs[-1])
            art=art.resize((art.width*zoom,art.height*zoom),Image.Resampling.NEAREST)
            x=i*cw;y=height-45-art.height-(8 if key=="cutter_drone" else 0)
            board.paste(art,(x+(cw-art.width)//2+(16 if bosses_at_scale else 0),y),art)
            if bosses_at_scale:
                mage=Image.open(out/"mage_preview.png").convert("RGBA").crop((0,0,48,40))
                mage=mage.resize((96,80),Image.Resampling.NEAREST)
                board.paste(mage,(x-4,height-45-80),mage)
            pen.line((x+6,height-44,x+cw-7,height-44),fill="#374e57")
            pen.text((x+cw//2,height-31),key.replace("_"," ").title(),anchor="mm",fill="#dce6df",font=ImageFont.load_default(size=14))
            pen.text((x+cw//2,height-12),action.replace("_"," "),anchor="mm",fill="#85bcb6",font=ImageFont.load_default(size=12))
        film.append(board)
    film[0].save(out/"previews"/filename,save_all=True,append_images=film[1:],loop=0,
                 duration=[b-a for a,b in zip(ends,ends[1:])],disposal=2)

if __name__=="__main__":
    build(Path(__file__).resolve().parents[1])
