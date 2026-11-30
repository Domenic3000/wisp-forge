#!/usr/bin/env python3
"""Package Forest Foliage batch 1 from its exact native indexed renderers."""

from __future__ import annotations

import argparse
import base64
from collections import deque
import importlib.util
import json
from pathlib import Path
import shutil
import zipfile

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = HERE.parent / "forest_foliage_batch_1" if HERE.name != "source" else HERE.parent
GUTTER = 2
ATLAS_WIDTH_LIMIT = 128


def read_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def font(size, bold=False):
    root = Path("/usr/share/fonts/truetype/dejavu")
    return ImageFont.truetype(str(root / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def palette_entries(module):
    entries = [{"id": 0, "name": "transparent", "rgba": [0, 0, 0, 0]}]
    for name, slot in sorted(module.SLOTS.items(), key=lambda pair: pair[1]):
        value = module.PALETTE[name]
        rgb = [int(value.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
        entries.append({"id": slot, "name": name, "hex": value.lower(), "rgba": rgb + [255]})
    assert [entry["id"] for entry in entries] == list(range(16)), "Shared palette must have IDs0–15"
    assert len({tuple(entry["rgba"]) for entry in entries}) == 16, "Palette entries must be distinct"
    return entries


def decode(indexed, entries):
    rgba = Image.new("RGBA", indexed.size)
    rgba.putdata([tuple(entries[value]["rgba"]) for value in indexed.getdata()])
    return rgba


def components(indexed):
    points = {(x, y) for y in range(indexed.height) for x in range(indexed.width) if indexed.getpixel((x, y))}
    groups = []
    while points:
        first = min(points, key=lambda point: (point[1], point[0]))
        points.remove(first)
        queue, found = deque([first]), {first}
        while queue:
            x, y = queue.popleft()
            for point in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1),
                          (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1), (x + 1, y + 1)):
                if point in points:
                    points.remove(point)
                    found.add(point)
                    queue.append(point)
        groups.append(found)
    return groups


def normalize_sources(cells, specials):
    """Convert the two deliberately small renderer APIs to one export record."""
    records = []
    for asset_id, item in cells.ASSETS.items():
        size = list(item["size"])
        records.append({"id": asset_id, "display_name": item["display_name"], "kind": "cell_still",
                        "category": item.get("category", "Cell plant"), "size": size,
                        "root_pixel": list(item["root_pixel"]), "phase_names": ["Still"],
                        "indexed_frames": [cells.render_indexed(asset_id)], "animation": None})
    for asset_id, item in specials.ANIMATIONS.items():
        size = list(item["size"])
        count = item.get("frame_count", item.get("count", 4))
        phases = item.get("phase_names", item.get("phases"))
        records.append({"id": asset_id, "display_name": item["display_name"], "kind": "animated",
                        "category": "Animated plant", "size": size, "root_pixel": list(item["root_pixel"]),
                        "phase_names": list(phases), "indexed_frames": [specials.render_frame(asset_id, phase) for phase in range(count)],
                        "animation": dict(item)})
    assert len(records) == 20 and sum(len(record["indexed_frames"]) for record in records) == 29
    assert len({record["id"] for record in records}) == 20
    return records


def animation_metadata(record):
    """Return art playback semantics and explicitly separate inspection timing."""
    asset_id = record["id"]
    names = [frame["id"] for frame in record["frames"]]
    durations = list(record["animation"]["preview_durations_ms"])
    assert len(durations) == 4 and all(value > 0 for value in durations)
    if asset_id == "daybloom":
        return {"playback": "reversible", "forward_sequence": names, "reverse_sequence": names[::-1],
                "hold_endpoints": True, "automatic_transition": False,
                "inspection_durations_ms": durations,
                "gif": {"sequence_indices": [0, 1, 2, 3, 2, 1], "durations_ms": durations + durations[1:3][::-1], "loop": True},
                "notes": "Open and Close move through the same four poses in opposite directions and hold the endpoint. The game chooses when to start."}
    if asset_id == "dandelion":
        return {"playback": "one_shot", "sequence": names, "hold_last": True, "automatic_regrowth": False,
                "inspection_durations_ms": durations,
                "gif": {"sequence_indices": [0, 1, 2, 3], "durations_ms": durations, "loop": False},
                "notes": "Release plays once and holds the spent head. Replay is an inspection control; it does not imply automatic regrowth."}
    if asset_id == "glow_bellflower":
        return {"playback": "loop", "sequence": names, "inspection_durations_ms": durations,
                "gif": {"sequence_indices": [0, 1, 2, 3], "durations_ms": durations, "loop": True},
                "notes": "Four-pose bell pulse loop in daylight colors."}
    raise ValueError(f"Unknown animated plant: {asset_id}")


def atlas_positions(records):
    x, y, row_height, max_right = GUTTER, GUTTER, 0, 0
    for record in records:
        w, h = record["size"]
        group_width = len(record["frames"]) * w + (len(record["frames"]) - 1) * GUTTER
        if x > GUTTER and x + group_width + GUTTER > ATLAS_WIDTH_LIMIT:
            x, y, row_height = GUTTER, y + row_height + GUTTER, 0
        for frame in record["frames"]:
            frame["rect"] = {"x": x, "y": y, "w": w, "h": h}
            x += w + GUTTER
        max_right = max(max_right, x)
        row_height = max(row_height, h)
    return [max_right, y + row_height + GUTTER]


def checker(size, block=8):
    result = Image.new("RGBA", size, "#303b35")
    draw = ImageDraw.Draw(result)
    for y in range(0, size[1], block):
        for x in range(0, size[0], block):
            if (x // block + y // block) % 2:
                draw.rectangle((x, y, x + block - 1, y + block - 1), fill="#35413a")
    return result


def centered_text(draw, x, y, text, face, fill):
    width = draw.textbbox((0, 0), text, font=face)[2]
    draw.text((round(x - width / 2), y), text, font=face, fill=fill)


def contact_preview(records, output):
    stills = [record for record in records if record["kind"] == "cell_still"]
    animated = [record for record in records if record["kind"] == "animated"]
    scale, pad, cols = 8, 24, 5
    cw = max(194, max(record["size"][0] for record in stills) * scale + 30)
    ch = max(record["size"][1] for record in stills) * scale + 70
    rows = (len(stills) + cols - 1) // cols
    special_h = max(record["size"][1] for record in animated) * scale + 70
    width = pad * 2 + cw * cols
    header, section_gap = 110, 50
    height = header + rows * ch + section_gap + len(animated) * special_h + 36
    result = Image.new("RGBA", (width, height), "#f3f5eb")
    draw = ImageDraw.Draw(result)
    draw.text((pad, 20), "Forest Foliage · Batch 1", font=font(28, True), fill="#2d4130")
    draw.text((pad, 57), "17 Cell still plants · 3 animated plants · 29 native PNGs · 8× inspection view", font=font(15), fill="#54664b")
    draw.text((pad, 86), "CELL STILL PLANTS", font=font(14, True), fill="#42673b")
    for index, record in enumerate(stills):
        x, y = pad + index % cols * cw, header + index // cols * ch
        w, h = record["size"]
        tile = checker((cw - 12, ch - 60), 8)
        art = record["rgba_frames"][0].resize((w * scale, h * scale), Image.Resampling.NEAREST)
        tile.alpha_composite(art, ((tile.width - art.width) // 2, tile.height - art.height - 10))
        result.alpha_composite(tile, (x, y))
        name_face = font(14, True)
        if draw.textbbox((0, 0), record["display_name"], font=name_face)[2] > cw - 14:
            name_face = font(12, True)
        draw.text((x + 4, y + ch - 52), record["display_name"], font=name_face, fill="#2d4130")
        draw.text((x + 4, y + ch - 29), f"{w} × {h} px · still", font=font(12), fill="#5b6c52")
    start = header + rows * ch + section_gap
    draw.text((pad, start - 30), "ANIMATED PLANTS · ALL FOUR NATIVE POSES", font=font(14, True), fill="#42673b")
    label_width = 200
    frame_width = (width - 2 * pad - label_width) // 4
    for row, record in enumerate(animated):
        y = start + row * special_h
        draw.text((pad, y + 15), record["display_name"], font=font(16, True), fill="#2d4130")
        draw.text((pad, y + 41), f"{record['size'][0]} × {record['size'][1]} px", font=font(13), fill="#5b6c52")
        label = {"reversible": "Open / close · hold ends", "one_shot": "Release once · hold spent", "loop": "Pulse loop"}[record["playback"]["playback"]]
        draw.text((pad, y + 67), label, font=font(12), fill="#5b6c52")
        for phase, frame in enumerate(record["frames"]):
            x = pad + label_width + phase * frame_width
            tile = checker((frame_width - 12, special_h - 45), 8)
            art = record["rgba_frames"][phase]
            art = art.resize((art.width * scale, art.height * scale), Image.Resampling.NEAREST)
            tile.alpha_composite(art, ((tile.width - art.width) // 2, tile.height - art.height - 10))
            result.alpha_composite(tile, (x, y))
            centered_text(draw, x + (frame_width - 12) / 2, y + special_h - 35, f"{phase + 1}. {frame['phase']}", font(11), "#2d4130")
    draw.text((pad, height - 25), "Native assets use one shared 15-color palette plus transparency. Backgrounds and labels are inspection-only.", font=font(12), fill="#5b6c52")
    path = output / "forest_foliage_preview.png"
    result.save(path)
    return path.name


def gif_preview(record, entries, output):
    gif = record["playback"]["gif"]
    ui = [(48, 59, 53), (53, 65, 58), (45, 65, 48), (87, 107, 79), (247, 250, 239)]
    colors = [tuple(entry["rgba"][:3]) for entry in entries] + ui
    palette = [component for color in colors for component in color]
    palette += [0] * (768 - len(palette))
    frames, scale = [], 12
    for phase in gif["sequence_indices"]:
        frame = Image.new("P", (328, 294), 20)
        frame.putpalette(palette)
        draw = ImageDraw.Draw(frame)
        draw.text((18, 16), record["display_name"], font=font(19, True), fill=18)
        draw.text((18, 46), f"{record['size'][0]} × {record['size'][1]} native · 12× view", font=font(12), fill=19)
        for y in range(76, 252, 12):
            for x in range(20, 308, 12):
                draw.rectangle((x, y, min(307, x + 11), min(251, y + 11)), fill=16 + ((x // 12 + y // 12) % 2))
        indexed = record["indexed_frames"][phase]
        art = indexed.resize((indexed.width * scale, indexed.height * scale), Image.Resampling.NEAREST)
        px, py = (frame.width - art.width) // 2, 240 - art.height
        frame.paste(art, (px, py), art.point(lambda value: 255 if value else 0))
        label = f"{phase + 1} / 4 · {record['frames'][phase]['phase']}"
        draw.text((18, 264), label, font=font(13), fill=18)
        frames.append(frame)
    path = output / "previews" / f"{record['id']}.gif"
    options = {"save_all": True, "append_images": frames[1:], "duration": gif["durations_ms"], "disposal": 2, "optimize": False}
    if gif["loop"]:
        options["loop"] = 0
    frames[0].save(path, **options)
    with Image.open(path) as saved:
        assert saved.n_frames == len(frames)
        assert ("loop" in saved.info) == gif["loop"]
        for index, expected in enumerate(frames):
            saved.seek(index)
            assert saved.info["duration"] == gif["durations_ms"][index]
            assert saved.convert("RGB").tobytes() == expected.convert("RGB").tobytes()
    return {"file": path.relative_to(output).as_posix(), **gif,
            "total_duration_ms": sum(gif["durations_ms"]), "timing_is_inspection_only": True, "native_colors_preserved": True}


HTML = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Forest Foliage · Batch 1</title><style>
:root{font-family:system-ui,sans-serif;color:#2d4130;background:#f2f5e9}*{box-sizing:border-box}body{margin:0}main{max-width:1140px;margin:30px auto;padding:0 20px}h1{font-size:30px;margin:0 0 8px}p{line-height:1.5}.sub{color:#596b52;margin:0 0 24px}.layout{display:grid;grid-template-columns:300px 1fr;gap:20px}.panel{background:#fffef8;border:1px solid #d8dfc9;border-radius:16px;padding:20px}.kind{font-size:11px;letter-spacing:.08em;text-transform:uppercase;font-weight:750;color:#52733e;margin:18px 0 9px}.kind:first-child{margin-top:0}.plant-list{display:grid;grid-template-columns:1fr 1fr;gap:6px}.plant{border:1px solid transparent;text-align:left;padding:9px 8px;background:#f0f4e7;color:inherit;border-radius:8px;cursor:pointer;font:inherit;font-size:12px;min-height:46px}.plant.selected{background:#dcebc9;border-color:#79a454;font-weight:700}.header{display:flex;gap:16px;justify-content:space-between;align-items:start}h2{font-size:25px;margin:0 0 7px}.badge{white-space:nowrap;font-size:12px;padding:6px 10px;border-radius:20px;background:#edf3e3;color:#4f6a40}.stage{height:326px;overflow:auto;display:flex;align-items:center;justify-content:center;margin:22px 0;background:conic-gradient(#303b35 25%,#35413a 0 50%,#303b35 0 75%,#35413a 0) 0 0/24px 24px;border-radius:10px;border:1px solid #dce4cc}.stage canvas{image-rendering:pixelated;image-rendering:crisp-edges;flex-shrink:0}.controls{display:flex;gap:8px;flex-wrap:wrap;align-items:center}button,select{font:inherit}button.action,select{border:1px solid #bfcfac;border-radius:8px;background:#fffef8;padding:8px 12px;color:#354e2a;cursor:pointer}button.action.primary{background:#426d34;color:white;border-color:#426d34}button:disabled{opacity:.4;cursor:default}[hidden]{display:none!important}.phase{font-size:14px;font-weight:650;margin:16px 0 6px}.note{font-size:13px;color:#607153;min-height:42px}.fine{font-size:12px;color:#6c795f}.slider{display:flex;align-items:center;gap:14px;margin:18px 0 8px}.slider input{width:100%;accent-color:#557f41}.links{display:flex;gap:18px;flex-wrap:wrap;margin:22px 0}a{color:#426d34}.footer{font-size:12px;color:#66765a;margin-top:20px}@media(max-width:760px){main{margin:20px auto}.layout{grid-template-columns:1fr}.plant-list{grid-template-columns:repeat(3,1fr)}.header{flex-wrap:wrap}.stage{height:300px}}
</style></head><body><main><h1>Forest Foliage · Batch 1</h1><p class="sub">17 Cell still plants and 3 animated plants. Exact native pixels in daylight colors.</p><div class="layout"><aside class="panel"><div class="kind">Cell still plants</div><div id="stills" class="plant-list"></div><div class="kind">Animated plants · 4 poses each</div><div id="animated" class="plant-list"></div></aside><section class="panel"><div class="header"><div><h2 id="name"></h2><div id="size" class="fine"></div></div><span id="kind" class="badge"></span></div><div class="stage"><canvas id="sprite" width="1" height="1"></canvas></div><div class="controls"><button id="play" class="action primary">Play</button><button id="replay" class="action">Replay</button><button id="open" class="action">Open</button><button id="close" class="action">Close</button><label>Zoom <select id="zoom"><option value="8">8×</option><option value="12">12×</option><option value="16" selected>16×</option><option value="20">20×</option></select></label><label id="speedLabel">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label></div><div class="slider" id="slider"><input type="range" id="phase" min="0" max="3" value="0" step="1" aria-label="Animation pose"><span id="count"></span></div><p id="phaseName" class="phase"></p><p id="note" class="note"></p><p id="anchor" class="fine"></p><div class="links"><a id="native" download>Download this native PNG</a><a id="atlas" download="forest_foliage_atlas.png">Download atlas</a><a id="metadata" download="assets.json">Download asset metadata</a></div></section></div><p class="footer">Native pixel previews. Playback speed is adjustable; game logic selects plant states.</p></main><script id="foliage-data" type="application/json">__DATA__</script><script>
"use strict";
const DATA=JSON.parse(document.getElementById("foliage-data").textContent),ASSETS=DATA.assets.assets;
const $=id=>document.getElementById(id),canvas=$("sprite"),ctx=canvas.getContext("2d"),atlasImage=new Image();
const state={asset:ASSETS[0].id,index:0,direction:1,playing:false,complete:false,elapsed:0,scale:16,speed:1,ready:false};let lastDrawKey="";
function selected(){return ASSETS.find(asset=>asset.id===state.asset)}
function animation(){return DATA.animations.animations[state.asset]||null}
function duration(){const a=animation();return a?a.inspection_durations_ms[state.index]:null}
function selectAsset(id){state.asset=id;state.index=0;state.direction=1;state.elapsed=0;state.complete=false;state.playing=animation()?.playback==="loop";draw()}
function replay(){state.index=0;state.direction=1;state.elapsed=0;state.complete=false;state.playing=!!animation();draw()}
function transition(direction){state.direction=direction;state.elapsed=0;state.complete=false;state.playing=direction>0?state.index<3:state.index>0;draw()}
function advance(dt){if(!state.playing||!state.ready||dt<=0||!Number.isFinite(dt))return;state.elapsed+=dt*state.speed;for(let guard=0;guard<100;guard++){const d=duration();if(d===null){state.playing=false;state.complete=true;state.elapsed=0;return}if(state.elapsed+1e-8<d)return;state.elapsed-=d;const a=animation();if(a.playback==="loop"){state.index=(state.index+1)%4;continue}const next=state.index+state.direction;if(next<0||next>3){state.playing=false;state.complete=true;state.elapsed=0;return}state.index=next;if(a.playback==="reversible"&&((state.direction>0&&state.index===3)||(state.direction<0&&state.index===0))){state.playing=false;state.complete=true;state.elapsed=0;return}if(a.playback==="one_shot"&&state.index===3){state.playing=false;state.complete=true;state.elapsed=0;return}}}
function draw(){const key=[state.asset,state.index,state.scale,state.playing,state.complete,state.ready].join("|");if(key===lastDrawKey)return;lastDrawKey=key;const asset=selected(),a=animation(),frame=asset.frames[state.index],r=frame.rect;canvas.width=asset.size[0];canvas.height=asset.size[1];canvas.style.width=canvas.width*state.scale+"px";canvas.style.height=canvas.height*state.scale+"px";ctx.imageSmoothingEnabled=false;ctx.clearRect(0,0,canvas.width,canvas.height);if(state.ready)ctx.drawImage(atlasImage,r.x,r.y,r.w,r.h,0,0,r.w,r.h);$("name").textContent=asset.display_name;$("size").textContent=asset.size.join(" × ")+" native pixels";$("kind").textContent=a?"Animated · 4 poses":"Cell · still plant";$("play").hidden=!a;$("replay").hidden=!a;$("speedLabel").hidden=!a;$("slider").hidden=!a;$("open").hidden=a?.playback!=="reversible";$("close").hidden=a?.playback!=="reversible";$("play").textContent=state.playing?"Pause":state.complete?"Replay":a?.playback==="one_shot"?"Release":"Play";$("phase").value=String(state.index);$("count").textContent=(state.index+1)+" / 4";$("phaseName").textContent=a?(state.index+1)+". "+frame.phase:"Single native still";$("note").textContent=a?a.notes:"A single Cell plant sprite. It has no animation frames.";$("anchor").textContent="Ground root pixel: ["+asset.ground_anchor_pixel.join(", ")+"] · x/y pixel indices";document.querySelectorAll(".plant").forEach(button=>button.classList.toggle("selected",button.dataset.id===asset.id));if(state.ready){const png=document.createElement("canvas");png.width=r.w;png.height=r.h;png.getContext("2d").drawImage(atlasImage,r.x,r.y,r.w,r.h,0,0,r.w,r.h);$("native").href=png.toDataURL("image/png");$("native").download=frame.file.split("/").pop()}}
for(const asset of ASSETS){const button=document.createElement("button");button.className="plant";button.dataset.id=asset.id;button.textContent=asset.display_name;button.addEventListener("click",()=>selectAsset(asset.id));$(asset.kind==="animated"?"animated":"stills").appendChild(button)}
$("play").addEventListener("click",()=>{if(state.complete)replay();else{state.playing=!state.playing;draw()}});$("replay").addEventListener("click",replay);$("open").addEventListener("click",()=>transition(1));$("close").addEventListener("click",()=>transition(-1));$("phase").addEventListener("input",()=>{state.index=Number($("phase").value);state.elapsed=0;state.playing=false;state.complete=false;draw()});$("zoom").addEventListener("change",()=>{state.scale=Number($("zoom").value);draw()});$("speed").addEventListener("change",()=>{state.speed=Number($("speed").value)});$("atlas").href=DATA.atlas;$("metadata").href="data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(DATA.assets,null,2)+"\n");atlasImage.onload=()=>{state.ready=true;draw()};atlasImage.src=DATA.atlas;draw();let last=null;function tick(now){if(last!==null)advance(Math.min(250,Math.max(0,now-last)));last=now;draw();requestAnimationFrame(tick)}requestAnimationFrame(tick);
</script></body></html>'''


def main_build(output, zip_path):
    cells, specials = read_module("foliage_cells", "draw_cells.py"), read_module("foliage_specials", "draw_specials.py")
    entries = palette_entries(cells)
    assert entries == palette_entries(specials), "Renderer palettes differ"
    records = normalize_sources(cells, specials)
    output.mkdir(parents=True, exist_ok=True)
    for name in ("stills", "animations", "strips", "indexed", "previews", "source"):
        (output / name).mkdir(exist_ok=True)
    validation = {"status": "pass", "native_png_count": 29, "asset_count": 20, "still_count": 17,
                  "animated_count": 3, "palette_entries_including_transparency": 16, "frames": {}}
    union_ids = set()
    for record in records:
        w, h = record["size"]
        root = tuple(record["root_pixel"])
        assert 0 <= root[0] < w and root[1] == h - 1
        record["frames"], record["rgba_frames"] = [], []
        root_values = []
        for phase, indexed in enumerate(record["indexed_frames"]):
            assert indexed.mode == "L" and indexed.size == (w, h)
            ids = set(indexed.getdata())
            assert ids <= set(range(16)) and ids - {0}
            union_ids |= ids
            assert indexed.getpixel(root) != 0, f"Missing planted root: {record['id']} phase{phase}"
            root_values.append(indexed.getpixel(root))
            groups = components(indexed)
            allowed_seeds = []
            if record["id"] != "dandelion" or phase not in (1, 2):
                assert len(groups) == 1, f"Unexpected detached component: {record['id']} phase{phase}"
            else:
                assert any(root in group for group in groups)
                allowed_seeds = specials.SEED_COMPONENTS["dandelion"][phase]
                actual_seeds = {frozenset(group) for group in groups if root not in group}
                expected_seeds = {frozenset(tuple(point) for point in group) for group in allowed_seeds}
                assert actual_seeds == expected_seeds, f"Unexpected dandelion seed pixels in phase{phase}"
            rgba = decode(indexed, entries)
            assert set(rgba.getchannel("A").getdata()) <= {0, 255}
            frame_id = record["id"] if record["kind"] == "cell_still" else f"{record['id']}_{phase + 1:02d}"
            filename = f"stills/{frame_id}.png" if record["kind"] == "cell_still" else f"animations/{record['id']}/{frame_id}.png"
            path = output / filename
            path.parent.mkdir(exist_ok=True)
            rgba.save(path)
            assert Image.open(path).convert("RGBA").tobytes() == rgba.tobytes()
            record["rgba_frames"].append(rgba)
            record["frames"].append({"id": frame_id, "file": filename, "phase": record["phase_names"][phase],
                                     "ground_anchor_pixel": list(root), "ground_anchor_edge": [root[0] + .5, h],
                                     "intentional_seed_components": allowed_seeds})
            validation["frames"][frame_id] = {"size": [w, h], "palette_ids": sorted(ids),
                "alpha_values": sorted(set(rgba.getchannel("A").getdata())), "ground_anchor_pixel": list(root),
                "ground_root_opaque": True, "bounds": list(indexed.getbbox()),
                "component_connectivity": 8, "component_sizes": sorted([len(group) for group in groups], reverse=True),
                "detached_seed_components_allowed": record["id"] == "dandelion" and phase in (1, 2)}
        assert len(set(root_values)) == 1, f"Animated root pixel color changes: {record['id']}"
        if record["kind"] == "animated":
            assert len({indexed.tobytes() for indexed in record["indexed_frames"]}) == 4
            record["playback"] = animation_metadata(record)
            strip = Image.new("RGBA", (w * 4, h))
            for phase, rgba in enumerate(record["rgba_frames"]):
                strip.paste(rgba, (phase * w, 0))
            strip_name = f"strips/{record['id']}.png"
            strip.save(output / strip_name)
            assert Image.open(output / strip_name).convert("RGBA").tobytes() == strip.tobytes()
            record["strip"] = strip_name
    assert len(union_ids - {0}) <= 15
    atlas_size = atlas_positions(records)
    atlas_ids = Image.new("L", tuple(atlas_size), 0)
    used = Image.new("L", tuple(atlas_size), 0)
    used_draw = ImageDraw.Draw(used)
    for record in records:
        for phase, frame in enumerate(record["frames"]):
            r = frame["rect"]
            assert not used.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])).getbbox()
            used_draw.rectangle((r["x"], r["y"], r["x"] + r["w"] - 1, r["y"] + r["h"] - 1), fill=255)
            atlas_ids.paste(record["indexed_frames"][phase], (r["x"], r["y"]))
    atlas = decode(atlas_ids, entries)
    atlas.save(output / "forest_foliage_atlas.png")
    atlas_ids.save(output / "indexed/forest_foliage_palette_ids.png")
    assert Image.open(output / "forest_foliage_atlas.png").convert("RGBA").tobytes() == atlas.tobytes()
    assert Image.open(output / "indexed/forest_foliage_palette_ids.png").tobytes() == atlas_ids.tobytes()
    for record in records:
        for phase, frame in enumerate(record["frames"]):
            r = frame["rect"]
            bounds = (r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])
            assert atlas.crop(bounds).tobytes() == record["rgba_frames"][phase].tobytes()
            assert atlas_ids.crop(bounds).tobytes() == record["indexed_frames"][phase].tobytes()
    asset_records = []
    animations = {}
    gifs = {}
    for record in records:
        exported = {key: record[key] for key in ("id", "display_name", "kind", "category", "size", "frames")}
        exported["ground_anchor_pixel"] = record["root_pixel"]
        exported["ground_anchor_edge"] = [record["root_pixel"][0] + .5, record["size"][1]]
        if record["kind"] == "animated":
            exported["strip"] = record["strip"]
            animations[record["id"]] = {"asset_id": record["id"], "frame_count": 4,
                                        "timing_source": "adjustable_inspection_default", **record["playback"]}
            gifs[record["id"]] = gif_preview(record, entries, output)
        asset_records.append(exported)
    assets = {"schema_version": 1, "name": "Forest Foliage · Batch 1", "asset_count": 20,
              "still_count": 17, "animated_count": 3, "native_png_count": 29, "palette_file": "palette.json",
              "atlas": {"image": "forest_foliage_atlas.png", "indexed_image": "indexed/forest_foliage_palette_ids.png",
                        "size": atlas_size, "transparent_gutter_pixels": GUTTER},
              "coordinates": {"rect": "x/y/w/h in atlas pixel units; x/y refer to the top-left pixel",
                  "ground_anchor_pixel": "x/y pixel indices in the native frame; the actual root pixel on the bottom row",
                  "ground_anchor_edge": "pixel-edge coordinates at the root pixel bottom center: [root_x+0.5, frame_height]"},
              "assets": asset_records}
    animation_spec = {"schema_version": 1, "animations": animations,
                      "notes": "Artwork playback only. Timings are adjustable inspection defaults. No automatic day/night state, regrowth, physics or game integration is supplied."}
    palette = {"name": "Forest foliage daylight palette", "transparent_id": 0, "opaque_color_count": 15,
               "indexed_image_mode": "L", "entries": entries}
    write_json(output / "assets.json", assets)
    write_json(output / "animation_spec.json", animation_spec)
    write_json(output / "palette.json", palette)
    preview = contact_preview(records, output)
    data = {"assets": assets, "animations": animation_spec,
            "atlas": "data:image/png;base64," + base64.b64encode((output / "forest_foliage_atlas.png").read_bytes()).decode("ascii")}
    viewer = "forest_foliage_interactive_preview.html"
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (output / viewer).write_text(HTML.replace("__DATA__", encoded), encoding="utf-8")
    lines = ["FOREST FOLIAGE · BATCH 1", "", "17 Cell still plants + 3 animated plants; 29 individual native frame PNGs.",
             "All native art uses the same 15 opaque colors plus transparent ID0. Nearest-neighbor scaling only.", "",
             "FILES", "stills/: one native PNG per Cell plant.", "animations/: four native PNGs for each animated plant.",
             "strips/: four frames in left-to-right order, no padding.",
             "forest_foliage_atlas.png: RGBA atlas with transparent gutters; exact rectangles are in assets.json.",
             "indexed/forest_foliage_palette_ids.png: identical geometry as mode-L palette IDs0–15.",
             "palette.json: exact shared colors and slot IDs. assets.json: dimensions, frames, rectangles and root anchors.",
             "animation_spec.json: reversible, one-shot and loop playback semantics with adjustable inspection timing.",
             "forest_foliage_interactive_preview.html: self-contained viewer for all 20 plants.",
             "previews/: three enlarged inspection GIFs. Dandelion plays once and holds its final frame.", "",
             "ANCHORS", "ground_anchor_pixel uses zero-based x/y pixel indices and identifies the actual root on the bottom row.",
             "ground_anchor_edge is [root_x+0.5, frame_height], the same root pixel's bottom center in pixel-edge units.",
             "All four frames of an animated plant share their size and root anchor.", "", "PLANTS"]
    for record in records:
        lines.append(f"{record['id']}: {record['display_name']} — {record['size'][0]}×{record['size'][1]}, {'4 poses' if record['kind']=='animated' else 'still'}, root pixel {record['root_pixel']}")
    lines += ["", "PLAYBACK", "Daybloom: open forward or close backward through four poses, then hold the endpoint. No automatic day/night behavior.",
              "Dandelion: release once and hold the spent head. Replay is for inspection, not an automatic regrowth rule.",
              "Glow bellflower: four-pose pulse loop. All colors are shown in daylight; no additive glow or lighting layer.",
              "Timing values are adjustable inspection defaults. The game chooses state changes and movement.",
              "Dandelion release/drift art intentionally includes detached seed clusters; other silhouettes remain attached.",
              "", "REBUILD", "Install Pillow, then run python source/package_foliage.py. Source art is authored on exact native grids.", ""]
    (output / "README.txt").write_text("\n".join(lines), encoding="utf-8")
    for filename in ("draw_cells.py", "draw_specials.py", "package_foliage.py", "special_animation_spec.json", "README_specials_draft.txt", "generation_notes.json"):
        source = HERE / filename
        destination = output / "source" / filename
        if source.is_file() and source.resolve() != destination.resolve():
            shutil.copy2(source, destination)
    (output / "source/requirements.txt").write_text("Pillow>=10.1\n", encoding="utf-8")
    validation.update({"atlas_size": atlas_size, "union_opaque_palette_ids": sorted(union_ids - {0}),
                       "exact_atlas_frame_pixels": True, "exact_saved_native_pixels": True,
                       "constant_animated_root_pixels": True, "gif_previews": gifs})
    write_json(output / "validation.json", validation)
    manifest = {"name": assets["name"], "asset_count": 20, "native_png_count": 29, "still_count": 17, "animated_count": 3,
                "atlas": assets["atlas"], "metadata": "assets.json", "animation_metadata": "animation_spec.json", "palette": "palette.json",
                "preview": preview, "viewer": viewer, "gif_previews": gifs,
                "native_files": [frame["file"] for record in records for frame in record["frames"]],
                "strips": [record["strip"] for record in records if record["kind"] == "animated"],
                "source_files": sorted(path.relative_to(output).as_posix() for path in (output / "source").iterdir() if path.is_file())}
    write_json(output / "package_manifest.json", manifest)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(output.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                archive.write(path, (Path(output.name) / path.relative_to(output)).as_posix())
    with zipfile.ZipFile(zip_path) as archive:
        assert archive.testzip() is None
        file_count = len(archive.namelist())
    result = {"status": "pass", "output": str(output), "zip": str(zip_path), "zip_file_count": file_count,
              "zip_size_bytes": zip_path.stat().st_size, "native_png_count": 29, "asset_count": 20,
              "atlas_size": atlas_size, "manifest": str(output / "package_manifest.json"),
              "preview": str(output / preview), "viewer": str(output / viewer),
              "gif_previews": [str(output / entry["file"]) for entry in gifs.values()]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--zip", dest="zip_path", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    zip_path = (args.zip_path or output.parent / "forest_foliage_batch_1_assets.zip").resolve()
    print(json.dumps(main_build(output, zip_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
