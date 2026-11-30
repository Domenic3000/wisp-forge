"""Render registered ship art and a labeled deck plan from a generated layout."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


def render(out, seed=731):
    out=Path(out)
    def read(name): return json.loads((out/name).read_text(encoding="utf8"))
    def load(name): return Image.open(out/name).convert("RGBA")
    rooms=read("rooms/rooms.json")
    enemies={**read("enemies/enemies.json"),**read("aliens/aliens.json"),**read("bosses/bosses.json")}
    fixture_types=read("power_art.json")["props"]
    furniture=read("furniture.json")["props"]
    ship=read(f"layouts/ship_{seed}.json")
    W,H=ship["size"]
    canvas=Image.new("RGBA",(W,H),"#111924")
    for name,dx in [("starfield",0),("wreckage",53)]:
        art=load(f"parallax/{name}.png")
        for x in range(-dx,W,art.width):
            for y in range(-60,H,art.height):
                canvas.alpha_composite(art,(x,y))
    for r in ship["rooms"]:
        art=load(r["background"])
        for x,y,w,h in r["cutouts"]:art.paste((0,0,0,0),(x,y,x+w,y+h))
        canvas.alpha_composite(art,(r["x"],r["y"]))
    for item in ship["props"]:
        prop=furniture[item["asset"]]; ax,ay=prop["anchor"]
        canvas.alpha_composite(load(prop["file"]),(item["x"]-ax,item["y"]-ay))
    for c in ship["connectors"]:
        canvas.alpha_composite(load("connectors/"+c["asset"]+".png"),(c["x"],c["y"]))
    for f in ship["fixtures"]:
        spec=fixture_types[f["asset"]];ax,ay=spec["anchor"]
        canvas.alpha_composite(load(spec["states"][f["state"]]),(f["x"]-ax,f["y"]-ay))
    for e in ship["enemies"]:
        spec=enemies[e["asset"]];w,h=spec["frame_size"];ax,ay=spec["pivot"]
        room=next(r for r in ship["rooms"] if r["id"]==e["room"])
        key="zero_g_drift" if room["gravity"]==0 else "idle"
        sx,sy,w,h=spec["animations"][key]["frames"][0]["rect"]
        art=load(spec["sheet"]).crop((sx,sy,sx+w,sy+h))
        if e["facing"]=="left":art=ImageOps.mirror(art);ax=w-ax
        canvas.alpha_composite(art,(e["x"]-ax,e["y"]-ay))
    ax,ay=ship["player_spawn"];canvas.alpha_composite(load("mage_preview.png"),(ax-24,ay-40))
    dest=out/"previews";dest.mkdir(exist_ok=True)
    canvas.convert("RGB").save(dest/"assembled_ship.png")
    # The deck chart uses original horizontal proportions and explicitly marks traversal.
    k=min(1.0,1200/W)
    paper=Image.new("RGB",(round(W*k)+40,round(H*k)+145),"#101b24")
    pen=ImageDraw.Draw(paper)
    font=lambda size:ImageFont.load_default(size=size)
    pen.text((20,14),"DERELICT  /  DECK PLAN",fill="#e0e8e3",font=font(21))
    pen.text((20,44),f"Ship {seed}     |     {W} x {H} native pixels     |     16 px construction grid",fill="#95b4b5",font=font(14))
    def pos(x,y):return (20+round(x*k),75+round(y*k))
    for r in ship["rooms"]:
        x,y,w,h=r["bounds"];x1,y1=pos(x,y);x2,y2=pos(x+w,y+h)
        weightless=r["gravity"]==0
        pen.rectangle((x1+1,y1+1,x2-2,y2-2),fill="#202339" if weightless else "#263d3b",outline="#789597",width=2)
        label=rooms[r["asset"]]["name"]
        pen.text(((x1+x2)//2,(y1+y2)//2-7),label,anchor="mm",fill="#e4e9e3",font=font(12))
        status="0 G" if weightless else "POWERED"
        if any(q.get("boss") and q["room"]==r["id"] for q in ship["enemies"]):status+="  /  BOSS"
        pen.text(((x1+x2)//2,(y1+y2)//2+11),status,anchor="mm",fill="#b4add1" if weightless else "#96b3b0",font=font(11))
    for port in ship["ports"]:
        x,y,w,h=port["rect"];a,b=pos(x+w/2,y+h/2)
        if port["kind"]=="climb":
            pen.rectangle((a-5,b-8,a+5,b+8),fill="#273038",outline="#e3b075")
            for v in (-4,0,4):pen.line((a-4,b+v,a+4,b+v),fill="#e3b075")
        else:pen.line((a-3,b,a+3,b),width=4,fill="#8bd4c7")
    pen.text((20,paper.height-44),"Aquamarine marks a side passage.  Amber rungs mark the ladder between decks.",font=font(14),fill="#afc8c7")
    pen.text((20,paper.height-22),"Entry at the transfer lock.  Exit at the command bridge.",font=font(13),fill="#92a4ae")
    paper.save(dest/"deck_plan.png")
    # Native encounter close-up. Add the size reference to the opposing side of its foe.
    target=next((r for r in ship["rooms"] if r["asset"]=="boss_arena"),ship["rooms"][1])
    x,y,w,h=target["bounds"];look=canvas.crop((x,y,x+w,y+h))
    if target["gravity"]:
        look.alpha_composite(load("mage_preview.png"),(w//4-24,112-40))
    else:
        mage=read("mage_zero_g.json")
        look.alpha_composite(load(mage["sheet"]).crop((0,0,64,48)),(w//4-24,83-40))
    look.resize((w*3,h*3),Image.Resampling.NEAREST).save(dest/"encounter.png")
    # One read-through page showing empty room layouts at consistent native pixel scale.
    cw=max(r['size'][0] for r in rooms.values())+16
    atlas=Image.new("RGB",(3*cw,((len(rooms)+2)//3)*155),"#111b23");ad=ImageDraw.Draw(atlas)
    for i,spec in enumerate(rooms.values()):
        x=8+i%3*cw;y=4+i//3*155
        art=load(spec["file"]);back=load("parallax/starfield.png").crop((72,32,72+art.width,160))
        back.alpha_composite(art);atlas.paste(back,(x,y+19))
        ad.text((x,y),spec["name"],fill="#e0e8e3",font=font(13))
    atlas.save(dest/"room_catalog.png")
    # All furniture shown at the same enlargement as the mage.
    entries=[(key,load(rec["file"])) for key,rec in furniture.items()]
    cols=5;cw,ch=145,116
    board=Image.new("RGB",(cw*cols,ch*((len(entries)+cols-1)//cols)),"#18242f");bd=ImageDraw.Draw(board)
    for i,(name,spr) in enumerate(entries):
        x=i%cols*cw;y=i//cols*ch
        bd.line((x+6,y+88,x+cw-7,y+88),fill="#344956")
        spr=spr.resize((spr.width*2,spr.height*2),Image.Resampling.NEAREST)
        board.paste(spr,(x+(cw-spr.width)//2,y+88-spr.height),spr)
        bd.text((x+cw//2,y+103),name.replace("_"," "),anchor="mm",fill="#ccdbd6",font=font(13))
    board.save(dest/"furniture_catalog.png")
    # Compare the same observatory and same pump under each lighting condition.
    obs=rooms["observatory"]
    state_card=Image.new("RGB",(512,320),"#16232e");sd=ImageDraw.Draw(state_card)
    for i,(key,title) in enumerate([("file","Powered  /  1 g"),("unpowered_file","Unpowered  /  0 g")]):
        panel=load(obs[key]);base=load("parallax/starfield.png").crop((60,32,60+panel.width,160))
        base.alpha_composite(panel)
        pump=furniture["coolant_pump"];px,py=pump["anchor"]
        base.alpha_composite(load(pump["file"]),(37-px,112-py))
        if i:
            m=read("mage_zero_g.json");base.alpha_composite(load(m["sheet"]).crop((0,0,64,48)),(84,43))
        else:base.alpha_composite(load("mage_preview.png"),(84,72))
        x=8+i*252
        sd.text((x,8),title,font=font(16),fill="#e4e8da")
        state_card.paste(base,(x,34))
    pump_art=load(furniture["coolant_pump"]["file"]);big=pump_art.resize((140,120),Image.Resampling.NEAREST)
    state_card.paste(big,(15,184),big)
    sd.text((179,212),"Coolant pump",font=font(21),fill="#d8e5dc")
    sd.multiline_text((179,246),"Exposed impeller, finned motor,\nsight glass and shutoff valve.",font=font(14),spacing=4,fill="#aac2bf")
    state_card.save(dest/"power_and_pump.png")
