"""Generate an assembled derelict deck from the shipped art manifests (Python 3.8+).

python generator.py --seed 642 --out layouts/new_wreck.json
"""
import argparse
import json
import random
from pathlib import Path


ROOM_PROPS = {
    "airlock": ["suit_rack","oxygen_rack","locker","supply_case"],
    "bunks": ["bunk","locker","supply_case","low_crate"],
    "medbay": ["medpod","instrument_cart","supply_case","diagnostic_console"],
    "cargo": ["cargo_crate","low_crate","supply_case","oxygen_rack"],
    "reactor": ["reactor_coil","coolant_pump","diagnostic_console","oxygen_rack"],
    "engineering": ["workbench","coolant_pump","supply_case","diagnostic_console"],
    "containment": ["specimen_tank","quarantine_tank","instrument_cart","diagnostic_console"],
    "bridge": ["helm_console","pilot_seat","diagnostic_console"],
    "junction": ["low_crate","locker","cargo_crate","suit_rack"],
    "engine_nacelle": ["coolant_pump","workbench","reactor_coil","supply_case"],
    "service_well": ["oxygen_rack","low_crate","instrument_cart","tool_locker"],
    "observatory": ["pilot_seat","diagnostic_console","broken_monitor","helm_console"],
    "boss_arena": ["coolant_pump","specimen_tank","cargo_crate","oxygen_rack"]
}

def intersects(a,b):
    x,y,w,h=a
    u,v,m,n=b
    return x<u+m and x+w>u and y<v+n and y+h>v


def assign_power(rng,rooms,trunk,upper_nodes,hub,junction):
    """A failed circuit silences a contiguous run of main rooms; a branch inherits its feed."""
    start=rng.randint(1,len(trunk)-2)
    stop=rng.randint(start,len(trunk)-2)
    states={node["id"]: not(start<=i<=stop) for i,node in enumerate(trunk)}
    # If the outage spans a single module, favour attaching a neighbour to it.
    if stop==start and start>1:
        states[trunk[start-1]["id"]]=False
    for node in upper_nodes:
        state=states[junction["id"]]
        if node is not hub and rng.randrange(4)==0:
            state=not state
        states[node["id"]]=state
    def set_zone(node,zone):
        on=states[node["id"]]
        spec=rooms[node["asset"]]
        node.update(power="powered" if on else "unpowered",gravity=int(on),power_zone=zone,
                    background=spec["file"] if on else spec.get("unpowered_file",spec["file"]))
    zone=0
    for i,node in enumerate(trunk):
        if i and states[node["id"]]!=states[trunk[i-1]["id"]]:
            zone+=1
        set_zone(node,zone)
    for node in upper_nodes:
        uplink=states[node["id"]]==states[junction["id"]]
        set_zone(node,junction["power_zone"] if uplink else zone+1)


def build(seed, rooms, furniture, enemies, upper=True, bosses=None):
    """Return JSON-compatible world coordinates; room image cutouts are local."""
    rng = random.Random(seed)
    props = furniture["props"]
    plan = {"version":2,"seed":seed,"tile_size":16,"rooms":[],"props":[],"fixtures":[],"enemies":[],
            "connectors":[],"solids":[],"ladders":[],"ports":[],"units":"native pixels, x right, y down"}
    def place(asset,x,y,deck):
        w,h = rooms[asset]["size"]
        row = {"id":f"{deck}_{len(plan['rooms']):02d}","asset":asset,"deck":deck,"x":x,"y":y,
               "size":[w,h],"bounds":[x,y,w,h],"cutouts":[]}
        plan["rooms"].append(row)
        return row
    def connector(asset,x,y):
        plan["connectors"].append({"asset":asset,"x":x,"y":y})
    def side_links(group):
        for left,right in zip(group,group[1:]):
            join_x,join_y=right["x"],right["y"]
            plan["ports"].append({"a":left["id"],"b":right["id"],"kind":"walk",
                                  "rect":[join_x,join_y+64,0,48]})
            def roof_at(node,column):
                return min(y+h for x,y,w,h in rooms[node["asset"]]["solids"] if x<=column<x+w)
            roof_left=roof_at(left,left["size"][0]-1)
            roof_right=roof_at(right,0)
            if roof_left!=roof_right:
                # Close the vertical join between differently shaped roofs. Otherwise
                # a drifting mage can slip from the high room over the low room's hull.
                start=min(roof_left,roof_right)-1
                for y in range(start,max(roof_left,roof_right),8):
                    connector("join_strut",join_x-2,join_y+y)
                    plan["solids"].append([join_x-2,join_y+y,4,8])
        for node,side,offset in [(group[0],"west",0),(group[-1],"east",group[-1]["size"][0]-8)]:
            x,y=node["x"]+offset,node["y"]+16
            connector("cap_"+side,x,y)
            plan["solids"].append([x,y,8,96])
    standard = ["bunks","medbay","cargo","reactor","engineering","containment"]
    shaped = [k for k in ("engine_nacelle","service_well","observatory") if k in rooms]
    primary = standard+shaped
    rng.shuffle(primary)
    count = rng.randint(4,8)
    main = primary[:count-3]
    if shaped and not any(k in shaped for k in main):
        main[0]=rng.choice(shaped)
    main.insert(rng.randint(0,len(main)),"junction")
    if bosses:
        main.append("boss_arena")
    sequence = ["airlock",*main,"bridge"]
    y = 128 if upper else 0
    trunk=[];x=0
    for key in sequence:
        node=place(key,x,y,"main")
        trunk.append(node);x+=node["size"][0]
    side_links(trunk)
    plan["size"]=[x,y+128]
    plan["player_spawn"]=[22,y+112]
    plan["exit"]=[x-24,y+112]
    junction=next(n for n in trunk if n["asset"]=="junction")
    shaft_x=junction["x"]+junction["size"][0]//2
    hatch_width=48
    branch=[];hub=None
    if upper:
        unused=[key for key in standard if key not in main] or standard
        upper_type=rng.choice(unused)
        upper_w=rooms[upper_type]["size"][0]
        hub=place(upper_type,shaft_x-upper_w//2,0,"upper")
        branch=[hub]
        if rng.random()<.77:
            candidates=[key for key in primary if key!=upper_type]
            rng.shuffle(candidates)
            for key in candidates:
                w=rooms[key]["size"][0]
                locs=[a for a in [hub["x"]-w,hub["x"]+upper_w] if 0<=a and a+w<=x]
                if locs:
                    branch.append(place(key,rng.choice(locs),0,"upper"))
                    branch.sort(key=lambda n:n["x"])
                    break
        side_links(branch)
        left=shaft_x-hatch_width//2
        hub["cutouts"].append([left-hub["x"],112,hatch_width,16])
        junction["cutouts"].append([left-junction["x"],0,hatch_width,16])
        plan["ladders"].append([left,80,hatch_width,160])
        plan["ports"].append({"a":junction["id"],"b":hub["id"],"kind":"climb",
                              "rect":[left,112,hatch_width,32]})
        for rung_y in range(80,240,16):
            connector("ladder",left,rung_y)
        connector("hatch_lip",left,112)
        connector("hatch_header",left,128)
    assign_power(rng,rooms,trunk,branch,hub,junction)
    deck_bag=[]
    for node in plan["rooms"]:
        key=node["asset"];rx,ry=node["x"],node["y"];w=node["size"][0]
        for sx,sy,sw,sh in rooms[key]["solids"]:
            span=[(sx,sx+sw)]
            for cx,cy,cw,ch in node["cutouts"]:
                if cy==sy and ch==sh:
                    span=[part for a,b in span for part in ((a,min(b,cx)),(max(a,cx+cw),b)) if part[1]>part[0]]
            plan["solids"].extend([rx+a,ry+sy,b-a,sh] for a,b in span)
        fixture="control_box" if key in ("airlock","boss_arena") else "strip_light"
        fx=rx+w-55
        fy=ry+(75 if fixture=="control_box" else 49)
        off="emergency" if fixture=="control_box" or key in ("junction","medbay") else "unpowered"
        def mount(kind,px,py,off_state):
            plan["fixtures"].append({"asset":kind,"x":px,"y":py,"room":node["id"],
                                     "state":"powered" if node["gravity"] else off_state,"off_state":off_state})
        mount(fixture,fx,fy,off)
        if key=="junction":
            mount("salvage_relay",rx+36,ry+112,"emergency")
        used=set()
        for socket in rooms[key]["furniture_sockets"]:
            xx,yy=socket["xy"];mw,mh=socket["max_size"]
            # Leave the entrance and exit silhouettes free.
            if (key in ("airlock","junction") and xx<w//2) or (key=="bridge" and xx>w//2):
                continue
            choices=[k for k in ROOM_PROPS[key] if k in props and k not in used and props[k]["socket"]=="floor"
                     and props[k]["size"][0]<=mw and props[k]["size"][1]<=mh]
            if choices:
                prop=rng.choice(choices);used.add(prop)
                plan["props"].append({"asset":prop,"room":node["id"],"x":rx+xx,"y":ry+yy})
        # Overhead mounting leaves the full two-sided combat corridor below y64 clear.
        if rng.random()<.75:
            prop=rng.choice(["warning_lamp","broken_monitor","dangling_cable"])
            if prop in props:
                xx=rng.choice([27,w-26]);wp,hp=props[prop]["size"]
                # Find the local ceiling profile so suspended hardware touches the hull.
                for top in range(16,62-hp):
                    bb=[rx+xx-wp//2,ry+top,wp,hp]
                    if any(intersects(bb,s) for s in plan["solids"]):
                        continue
                    plan["props"].append({"asset":prop,"room":node["id"],"x":rx+xx,"y":ry+top+hp})
                    break
        if key in ("airlock","junction") or node["cutouts"]:
            continue
        zx,zy,zw,zh=rooms[key]["enemy_zone"]
        is_boss=key=="boss_arena"
        if rng.random()<.18 and key not in ("bridge","boss_arena"):
            continue
        if is_boss:
            kind=rng.choice(sorted(bosses));enemy=bosses[kind]
        else:
            if not deck_bag:
                deck_bag=sorted(enemies)
                rng.shuffle(deck_bag)
            if not deck_bag:
                continue
            kind=deck_bag.pop();enemy=enemies[kind]
        mid=rx+zx+zw//2
        px,py=enemy["pivot"]
        xl=max(px,enemy["frame_size"][0]-px)
        airborne=node["gravity"]==0 or enemy["movement"] in ("hover","fly","float","drift","air")
        if airborne:
            # Gravity-disabled floor creatures keep their feet-origin pivot; offset by
            # it when suspending their sprite to leave air above and below the body.
            half_h=enemy["frame_size"][1]//2
            ys=[ry+cy+py-half_h for cy in range(50,80,3)]
            rng.shuffle(ys)
        else:
            ys=[ry+112]
        choices=[(xx,yy) for xx in range(mid-12,mid+13,4) for yy in ys]
        rng.shuffle(choices)
        # Dedicated arenas guarantee a legal clear volume. Runtime spawns may mirror art.
        for xx,yy in choices:
            box=[xx-xl,yy-py,2*xl,enemy["frame_size"][1]]
            # Some floor pivots occupy a final pixel row inside the painted deck lip.
            if not airborne:box[3]=py
            if any(intersects(box,s) for s in plan["solids"]+plan["ladders"]):
                continue
            plan["enemies"].append({"asset":kind,"room":node["id"],"x":xx,"y":yy,
                                    "initial_action":"zero_g_drift" if not node["gravity"] and
                                      "zero_g_drift" in enemy.get("animations",{}) else "idle",
                                    "boss":is_boss,"facing":rng.choice(["left","right"])})
            break
        else:
            if is_boss:
                raise ValueError(f"No safe spawn volume for {kind} in {key}")
    return plan


def main():
    parser=argparse.ArgumentParser(description="Generate a modular derelict ship.")
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--no-upper",action="store_true",help="Generate a single deck")
    bosses=parser.add_mutually_exclusive_group()
    bosses.add_argument("--no-boss",action="store_true",help="Generate a wreck without a boss chamber")
    bosses.add_argument("--boss",metavar="ID",help="Pick a boss by manifest ID")
    parser.add_argument("--pack",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--out",type=Path,help="Destination JSON; defaults to stdout")
    args=parser.parse_args()
    def read(path):
        return json.loads((args.pack/path).read_text(encoding="utf-8"))
    foes=read("enemies/enemies.json")
    if (args.pack/"aliens/aliens.json").is_file():
        foes.update(read("aliens/aliens.json"))
    bosses={}
    if not args.no_boss and (args.pack/"bosses/bosses.json").is_file():
        bosses=read("bosses/bosses.json")
    if args.boss:
        if args.boss not in bosses:
            parser.error("Unknown boss ID. Available: "+", ".join(sorted(bosses)))
        bosses={args.boss:bosses[args.boss]}
    plan=build(args.seed,read("rooms/rooms.json"),read("furniture.json"),foes,not args.no_upper,bosses)
    data=json.dumps(plan,indent=2)+"\n"
    if args.out:
        args.out.parent.mkdir(exist_ok=True,parents=True)
        args.out.write_text(data,encoding="utf-8")
    else:
        print(data,end="")


if __name__=="__main__":
    main()
