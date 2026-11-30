"""Generate a complete recolored NPC from the native palette-ID atlases."""
import argparse,json,secrets
from pathlib import Path
from PIL import Image,ImageColor

def read(p):return json.loads(p.read_text(encoding="utf-8"))
def dump(p,data):p.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
def palette(schema,seed):
    n=(seed & 0xffffffff) or schema["prng"]["zero_seed_fallback"]
    colors=dict(schema["fixed_colors"])
    for group in schema["group_order"]:
        n^=(n<<13)&0xffffffff;n^=n>>17;n^=(n<<5)&0xffffffff
        family=schema["families"][group];shade=family[n%len(family)]
        for suffix,key in [("_shadow","shadow"),("","base"),("_light","light")]:colors[group+suffix]=shade[key]
    return colors
def colorize(ids,schema,colors):
    lut={v:(*ImageColor.getrgb(colors[k]),255) for k,v in schema["slot_to_id"].items()}
    result=Image.new("RGBA",ids.size);result.putdata([lut[r] if a else (0,0,0,0) for r,g,b,a in ids.getdata()])
    return result
def generate_person(selected,seed,output):
    root=Path(__file__).resolve().parent.parent
    schema=read(root/"palette_schema.json");spec=read(root/"animation_spec.json")
    guard="loadouts" in spec;seed=int(seed)&0xffffffff
    selection=spec["loadouts"] if selected=="both" else [selected]
    directory=Path(output)/(("guard" if selected=="both" else selected)+"_"+str(seed))
    colors=palette(schema,seed);patterns=spec["asset_patterns"]
    for role in selection:
        def path(k):return patterns[k].format(role=role,loadout=role)
        colored={}
        for kind,src,dst in [("base","palette_ids_atlas","atlas")]+([("attack","attack_palette_ids_atlas","attack_atlas")] if guard else []):
            ids=Image.open(root/path(src)).convert("RGBA");colored[kind]=colorize(ids,schema,colors)
            for rel,im in [(path(src),ids),(path(dst),colored[kind])]:
                p=directory/rel;p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
        dump(directory/path("example_palette"),{"seed":seed,"colors":colors})
        for key,entry in spec["animations"].items():
            w,h=entry["cell_size"];strip=Image.new("RGBA",(w*entry["frame_count"],h))
            for i,name in enumerate(entry["sequence"]):
                y=entry["row"]*h;fr=colored[entry["sheet"]].crop((i*w,y,(i+1)*w,y+h));strip.paste(fr,(i*w,0))
                p=directory/patterns["frame"].format(role=role,loadout=role,pose=name);p.parent.mkdir(parents=True,exist_ok=True);fr.save(p)
            p=directory/entry["strip_pattern"].format(role=role,loadout=role,animation=key);p.parent.mkdir(parents=True,exist_ok=True);strip.save(p)
    for fname in ("palette_schema.json","palette_ids.json","animation_spec.json"):
        (directory/fname).write_bytes((root/fname).read_bytes())
    return directory
if __name__=="__main__":
    spec=read(Path(__file__).resolve().parent.parent/"animation_spec.json");is_guard="loadouts" in spec
    parser=argparse.ArgumentParser(description=__doc__)
    roles=spec["loadouts"]+["both"] if is_guard else spec["roles"]
    parser.add_argument("--loadout" if is_guard else "--role",dest="selection",choices=roles,default="both" if is_guard else roles[0])
    parser.add_argument("--seed",type=lambda s:int(s,0),default=None)
    parser.add_argument("--count",type=int,default=1);parser.add_argument("--out","--output",type=Path,default=Path("generated"))
    args=parser.parse_args()
    if args.count<1:parser.error("count must be positive")
    seed=secrets.randbits(32) if args.seed is None else args.seed
    for i in range(args.count):print(generate_person(args.selection,seed+i,args.out))
