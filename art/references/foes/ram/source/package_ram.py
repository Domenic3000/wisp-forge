#!/usr/bin/env python3
"""Build the native Rock Ram sprite and animation reference pack."""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import shutil
import sys
import zipfile
from PIL import Image, ImageColor, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = HERE.parent if HERE.name == "source" else HERE.parent / "rock_ram"
COUNTS = {"idle":2,"walk":4,"graze":2,"wind_up":2,"charge":4,"slam":2,"recover":1,"sleep":2}
SLOTS = {"outline":1,"coat":2,"light":3,"shadow":4,"belly":5,"horn":6,"horn_light":7,"eye":8}
PREVIEW_PHASE_TYPES = {"movement_phase", "external_tell_phase", "external_attack_phase"}
BG, PANEL, PANEL_ALT = "#26282d", "#3b3e43", "#42464c"
TEXT, MUTED, ACCENT = "#eee8da", "#c5c5c0", "#ddbd83"


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def font(size=16, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(str(Path("/usr/share/fonts/truetype/dejavu") / name), size)
    except OSError:
        return ImageFont.load_default(size=size)

def pixels(im):
    getter = getattr(im, "get_flattened_data", None)
    return getter() if getter is not None else im.getdata()

def pixel_hash(im):
    return hashlib.sha256(im.tobytes()).hexdigest()

def component_sizes(indexed):
    points = {(x, y) for y in range(indexed.height) for x in range(indexed.width) if indexed.getpixel((x, y))}
    result = []
    while points:
        queue, count = [points.pop()], 0
        while queue:
            x, y = queue.pop()
            count += 1
            for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if point in points:
                    points.remove(point)
                    queue.append(point)
        result.append(count)
    return sorted(result, reverse=True)

def checker(im, box, block):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    for y in range(y0, y1, block):
        for x in range(x0, x1, block):
            color = PANEL if (((x - x0) // block + (y - y0) // block) % 2 == 0) else PANEL_ALT
            d.rectangle((x, y, min(x + block - 1, x1 - 1), min(y + block - 1, y1 - 1)), fill=color)

def draw_sprite(im, sprite, x, y, scale):
    large = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)
    im.paste(large, (x, y), large)

def rounded_gif_durations(exact_ms):
    """Round cumulative time, retaining cycle averages at GIF's 10 ms grid."""
    cumulative, previous, result = Fraction(0), 0, []
    for value in exact_ms:
        cumulative += Fraction(value)
        centiseconds = int(cumulative / 10 + Fraction(1, 2))
        result.append((centiseconds - previous) * 10)
        previous = centiseconds
    if any(value <= 0 for value in result):
        raise ValueError("GIF exposure rounded to a nonpositive duration")
    return result

def animation_durations(spec, animation):
    state = spec["animations"][animation]
    if state["playback_type"] in PREVIEW_PHASE_TYPES:
        return [Fraction(str(value)) for value in state["preview_profiles"]["default"]["durations_ms"]]
    hz = spec["timebase"]["simulation_ticks_per_second"]
    return [Fraction(ticks * 1000, hz) for ticks in state["durations_ticks"]]

def exact_gif_repeats(durations):
    return lcm(*[(duration / 10).denominator for duration in durations])

def review_durations(spec, records, review):
    if "exact_durations_ms_fractions" in review:
        values = [Fraction(value) for value in review["exact_durations_ms_fractions"]]
    else:
        values = []
        for name, stated_ms in zip(review["sequence"], review["durations_ms"]):
            state = records[name]["animation"]
            phase = spec["animations"][state]["sequence"].index(name)
            base = animation_durations(spec, state)[phase]
            values.append(base if abs(float(base)-float(stated_ms))<1e-6 else Fraction(str(stated_ms)))
    if len(values) != len(review["sequence"]) or abs(float(sum(values))-float(review["total_duration_ms"]))>1e-6:
        raise ValueError("Attack review sequence/timing total disagrees with metadata")
    return values

def recolor_indices(indexed, palette):
    lookup = {0: (0, 0, 0, 0)}
    lookup.update({index: (*ImageColor.getrgb(palette[slot]), 255) for slot, index in SLOTS.items()})
    rgba = Image.new("RGBA", indexed.size)
    rgba.putdata([lookup[index] for index in pixels(indexed)])
    return rgba

def make_gif(output, animation, sequence, exact_durations, frames, records, spec, review=False):
    durations = rounded_gif_durations(exact_durations)
    scale, sx, sy, size = 12, 32, 78, (376, 368)
    box = (sx, sy, sx + 312, sy + 240)
    pages = []
    title = animation.replace("_review", "").replace("_", " ").title() + " · review" if review else f"Rock ram · {spec['animations'][animation]['display_name']}"
    for index, name in enumerate(sequence):
        page = Image.new("RGB", size, BG)
        d = ImageDraw.Draw(page)
        d.text((18, 14), title, font=font(17, True), fill=TEXT)
        playback = records[name]["duration_mode"]
        subtitle = ("Timing and holds for review only" if review else
            "Movement phase · preview timing" if playback == "movement_phase" else
            "External phase · preview timing" if playback in PREVIEW_PHASE_TYPES else
            f"{records[name]['duration_ticks']} ticks per pose · adjustable default")
        d.text((18, 43), subtitle, font=font(12), fill=ACCENT)
        checker(page, box, 24)
        draw_sprite(page, frames[name], sx, sy, scale)
        caption = records[name]["phase"]
        if review:
            caption += f" · {float(exact_durations[index]):g} ms review"
        d.text((18, 338), caption, font=font(13), fill=MUTED)
        pages.append(page)
    sample = Image.new("RGB", (size[0], size[1] * len(pages)))
    for index, page in enumerate(pages):
        sample.paste(page, (0, index * size[1]))
    adaptive = sample.quantize(colors=256, method=Image.Quantize.MEDIANCUT).getpalette()
    colors = sorted({(r, g, b) for name in sequence for r, g, b, a in pixels(frames[name]) if a}
                    | {ImageColor.getrgb(c) for c in (BG, PANEL, PANEL_ALT, TEXT, MUTED, ACCENT)})
    for offset in range(0, len(adaptive), 3):
        color = tuple(adaptive[offset:offset + 3])
        if color not in colors and len(colors) < 256:
            colors.append(color)
    colors += [(0, 0, 0)] * (256 - len(colors))
    palette = Image.new("P", (1, 1))
    palette.putpalette([channel for color in colors for channel in color])
    indices = {color: index for index, color in enumerate(colors)}
    indexed = [page.quantize(palette=palette, dither=Image.Dither.NONE) for page in pages]
    for index, page in enumerate(pages):
        src, dst = page.load(), indexed[index].load()
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                dst[x, y] = indices[src[x, y]]
    target = output / "previews" / f"rock_ram_{animation}.gif"
    target.parent.mkdir(exist_ok=True)
    indexed[0].save(target, save_all=True, append_images=indexed[1:], duration=durations,
                    loop=0, disposal=2, optimize=False)
    with Image.open(target) as check:
        if check.n_frames != len(pages):
            raise RuntimeError(f"Unexpected GIF frame count: {animation}")
        for index, page in enumerate(pages):
            check.seek(index)
            if check.info.get("duration") != durations[index]:
                raise RuntimeError(f"GIF timing differs: {animation}")
            if check.convert("RGB").crop(box).tobytes() != page.crop(box).tobytes():
                raise RuntimeError(f"GIF native colors changed: {animation}")
    return {"file": target.relative_to(output).as_posix(), "sequence": sequence,
            "durations_ms": durations, "exact_durations_ms_fractions": [str(value) for value in exact_durations],
            "total_duration_ms": sum(durations), "loops_for_review": True,
            "movement_timing_is_preview_only": animation in ("walk", "charge"),
            "external_phase_timing_is_preview_only": animation in ("wind_up", "slam"),
            "review_sequence": review, "native_colors_preserved": True}


def png_previews(output, frames, spec):
    rows = (len(spec["frames"]) + 3) // 4
    contact = Image.new("RGB", (1088, 124 + rows * 244), BG)
    d = ImageDraw.Draw(contact)
    d.text((24, 20), "ROCK RAM", font=font(27, True), fill=TEXT)
    d.text((24, 60), "26 × 20 native  ·  19 poses  ·  eight-color palette  ·  8× view", font=font(15), fill=MUTED)
    for index, record in enumerate(spec["frames"]):
        name = record["name"]
        x, y = 24 + (index % 4) * 264, 100 + (index // 4) * 244
        d.rounded_rectangle((x, y, x + 247, y + 230), radius=10, fill=PANEL)
        d.text((x + 16, y + 10), record["phase"], font=font(14, True), fill=TEXT)
        checker(contact, (x + 20, y + 38, x + 228, y + 198), 16)
        draw_sprite(contact, frames[name], x + 20, y + 38, 8)
        d.text((x + 16, y + 211), name, font=font(11), fill=MUTED)
    d.text((24, contact.height - 27), "Native PNGs are transparent. Movement, tell and attack phases remain under game control.", font=font(11), fill=MUTED)
    contact_name = "rock_ram_animation_preview.png"
    contact.save(output / contact_name)
    idle = Image.new("RGB", (428, 410), BG)
    d = ImageDraw.Draw(idle)
    d.text((24, 18), "ROCK RAM", font=font(25, True), fill=TEXT)
    d.text((24, 54), "Native 26 × 20  /  shown at 14×", font=font(14), fill=MUTED)
    checker(idle, (32, 90, 396, 370), 28)
    draw_sprite(idle, frames["idle_01"], 32, 90, 14)
    idle_name = "rock_ram_idle_preview.png"
    idle.save(output / idle_name)
    frames["idle_01"].save(output / spec["asset_patterns"]["native_idle"])
    return {"contact": contact_name, "idle": idle_name, "native_idle": spec["asset_patterns"]["native_idle"]}


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Rock Ram · Animation preview</title>
<style>
:root{color-scheme:dark;--bg:#26282d;--panel:#3b3e43;--line:#66676b;--text:#eee8da;--muted:#c5c5c0;--accent:#ddbd83}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1000px;margin:0 auto;padding:32px 24px}.eyebrow{color:var(--accent);text-transform:uppercase;letter-spacing:.17em;font-size:11px;font-weight:700}h1{font-size:38px;line-height:1.2;margin:8px 0 10px}p{color:var(--muted);margin:0 0 24px}.head{display:flex;justify-content:space-between;gap:20px;align-items:center}.badge{border:1px solid var(--line);border-radius:99px;padding:8px 13px;color:var(--accent);white-space:nowrap;font-size:12px}.card{border:1px solid var(--line);border-radius:16px;overflow:hidden;background:var(--panel)}.controls{display:flex;gap:12px;align-items:end;flex-wrap:wrap;padding:18px;border-bottom:1px solid var(--line)}label{font-size:12px;color:var(--muted);display:grid;gap:5px}.wide{flex:1;min-width:135px}button,select,a.action{font:inherit;min-height:38px;padding:8px 12px;border:1px solid #64715d;border-radius:8px;color:var(--text);background:#394637;cursor:pointer;text-decoration:none}button:hover,a.action:hover{background:#485641}button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.primary{background:var(--accent);color:#21301f;font-weight:700;border-color:var(--accent)}.primary:hover{background:#dce7bd}.stage-scroll{overflow:auto;background:#252f30;max-height:550px}.stage-inner{width:max-content;min-width:100%;display:flex;justify-content:center;align-items:center;min-height:300px;padding:42px}.stage{position:relative;line-height:0;border-bottom:1px solid #77816b;background:#303b3a;background-image:conic-gradient(#35403e 25%,transparent 0 50%,#35403e 0 75%,transparent 0);background-size:32px 32px}.stage.grid::after{content:"";position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(to right,#dce7bd30 1px,transparent 1px),linear-gradient(to bottom,#dce7bd30 1px,transparent 1px);background-size:var(--pixel) var(--pixel)}canvas{display:block;image-rendering:pixelated;image-rendering:crisp-edges}.details{padding:18px;border-top:1px solid var(--line)}.frame-row{display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}.frame-title{font-weight:700}.timing{font-size:13px;color:var(--accent);font-variant-numeric:tabular-nums}.timeline{display:flex;align-items:center;gap:12px;margin:13px 0}.timeline input{flex:1;accent-color:var(--accent)}output{min-width:42px;font-size:12px;color:var(--muted);text-align:right}.note{min-height:40px;color:var(--muted);font-size:13px}.lower{display:flex;gap:15px;align-items:center;flex-wrap:wrap;margin-top:18px}.check{display:flex;gap:7px;align-items:center;font-size:13px}.check input{accent-color:var(--accent)}.foot{font-size:12px;margin-top:18px;max-width:780px}.downloads{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}.action{font-size:12px!important;display:inline-flex;align-items:center}@media(max-width:600px){main{padding:24px 14px}.head{display:block}.badge{display:inline-block;margin:0 0 20px}h1{font-size:32px}.controls{padding:15px;gap:10px}.stage-inner{padding:25px;min-height:280px}.details{padding:15px}}
</style></head><body><main>
<div class="head"><div><div class="eyebrow">Wisp Forge · Mountain creature</div><h1>Rock Ram</h1><p>Inspect the native poses and charge cycle.</p></div><div class="badge">26 × 20 native · 19 poses</div></div>
<section class="card" aria-label="Ram animation viewer">
<div class="controls"><label class="wide">Animation<select id="animation"></select></label><button id="play" class="primary">Pause</button><button id="replay">Replay</button><button id="previous" aria-label="Previous pose">←</button><button id="next" aria-label="Next pose">→</button></div>
<div class="stage-scroll"><div class="stage-inner"><div class="stage" id="stage"><canvas id="sprite" width="26" height="20" aria-label="Native ram animation"></canvas></div></div></div>
<div class="details"><div class="frame-row"><div class="frame-title" id="frameName"></div><div class="timing" id="timing"></div></div><div class="timeline"><input type="range" id="frame" min="0" max="1" value="0" step="1" aria-label="Animation pose"><output id="count">1 / 2</output></div><div class="note" id="note"></div></div></section>
<div class="lower"><label>Zoom<select id="zoom"><option value="4">4×</option><option value="8">8×</option><option value="12" selected>12×</option><option value="16">16×</option><option value="24">24×</option></select></label><label>Playback speed<select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label><label class="check"><input id="grid" type="checkbox">Pixel grid</label></div>
<div class="downloads"><a class="action" id="downloadAtlas" download>Download native atlas</a><a class="action" id="downloadMetadata" download="animation_spec.json">Download metadata</a></div>
<p class="foot">Idle, graze, rest and recovery use adjustable native tick defaults. Walk and charge are driven by movement phase; wind-up and slam are driven by external tell or attack progress. Timed previews here are for inspection. The game controls movement, impacts and state changes.</p>
</main><script id="ram-data" type="application/json">__DATA__</script><script>
"use strict";
const DATA=JSON.parse(document.getElementById("ram-data").textContent),SPEC=DATA.spec;
const HZ=SPEC.timebase.simulation_ticks_per_second;
const RECORDS=Object.fromEntries(SPEC.frames.map(record=>[record.name,record]));
const $=id=>document.getElementById(id);
const canvas=$("sprite"),ctx=canvas.getContext("2d"),atlas=new Image();
const state={animation:SPEC.preview_notes.initial_state||"idle",index:0,elapsed:0,playing:true,complete:false,scale:12,speed:1,ready:false};
const [W,H]=SPEC.frame_size;canvas.width=W;canvas.height=H;
const PREVIEW_TYPES=new Set(["movement_phase","external_tell_phase","external_attack_phase"]);
function currentAnimation(){return SPEC.animations[state.animation];}
function usesPreview(){return PREVIEW_TYPES.has(currentAnimation().playback_type);}
function duration(){const a=currentAnimation();return usesPreview()?a.preview_profiles.default.durations_ms[state.index]:a.durations_ticks[state.index]===null?null:a.durations_ticks[state.index]*1000/HZ;}
function loops(){const a=currentAnimation();return usesPreview()?Boolean(a.preview_profiles.default.loop):Boolean(a.loop);}
function selectAnimation(name){state.animation=name;state.index=0;state.elapsed=0;state.playing=true;state.complete=false;$("animation").value=name;draw();}
function step(delta){const count=currentAnimation().sequence.length;state.index=(state.index+delta+count)%count;state.elapsed=0;state.playing=false;state.complete=false;draw();}
function advance(dt){if(!state.playing||state.complete||dt<=0||!Number.isFinite(dt))return;state.elapsed+=dt*state.speed;let guard=0;while(guard++<1000){const d=duration();if(d===null){state.elapsed=0;return;}if(state.elapsed+1e-8<d)return;state.elapsed=Math.max(0,state.elapsed-d);const a=currentAnimation();if(state.index+1<a.sequence.length)state.index++;else if(loops())state.index=0;else{state.elapsed=0;state.complete=true;state.playing=false;return;}}}
function draw(){
 const a=currentAnimation(),name=a.sequence[state.index],r=RECORDS[name],rect=r.rect;
 ctx.clearRect(0,0,W,H);ctx.imageSmoothingEnabled=false;
 if(state.ready)ctx.drawImage(atlas,rect.x,rect.y,rect.w,rect.h,0,0,W,H);
 canvas.style.width=(W*state.scale)+"px";canvas.style.height=(H*state.scale)+"px";
 $("stage").style.setProperty("--pixel",state.scale+"px");$("stage").classList.toggle("grid",$("grid").checked);
 $("frameName").textContent=name+" · "+r.phase;const d=duration();
 $("timing").textContent=usesPreview()?d+" ms per pose · preview only":d===null?"Held pose":a.durations_ticks[state.index]+" ticks · "+d.toFixed(2)+" ms"+(a.adjustable_default?" · adjustable default":"");
 $("frame").max=String(a.sequence.length-1);$("frame").value=String(state.index);$("count").textContent=(state.index+1)+" / "+a.sequence.length;
 $("play").textContent=state.complete?"Replay":state.playing?"Pause":"Play";
 let note=a.playback_type==="movement_phase"?"Inspection pace only. The game selects these poses from movement phase.":a.playback_type==="external_tell_phase"?"The game selects these poses from tell progress. This timed inspection ends on the final pose without choosing an attack.":a.playback_type==="external_attack_phase"?"The game selects these poses from attack progress. This timed inspection does not schedule an impact or choose the next state.":d===null?"This pose holds until the game changes state.":a.loop?"Loops at the native tick rate; playback speed changes only this preview.":"Recovery uses its native tick default, then stays visible for inspection. The game selects the next state.";
 if(state.complete)note+=" Use Replay to view it again.";
 $("note").textContent=note;
}
$("animation").innerHTML=SPEC.row_order.map(key=>'<option value="'+key+'">'+SPEC.animations[key].display_name+'</option>').join("");
$("animation").value=state.animation;
$("animation").addEventListener("change",()=>selectAnimation($("animation").value));$("play").addEventListener("click",()=>{if(state.complete)selectAnimation(state.animation);else{state.playing=!state.playing;draw();}});$("replay").addEventListener("click",()=>selectAnimation(state.animation));$("previous").addEventListener("click",()=>step(-1));$("next").addEventListener("click",()=>step(1));$("frame").addEventListener("input",()=>{state.index=Number($("frame").value);state.elapsed=0;state.playing=false;state.complete=false;draw();});$("zoom").addEventListener("change",()=>{state.scale=Number($("zoom").value);draw();});$("speed").addEventListener("change",()=>{state.speed=Number($("speed").value);});$("grid").addEventListener("change",draw);
$("downloadAtlas").href=DATA.atlas;$("downloadAtlas").download=SPEC.atlas.image;
$("downloadMetadata").href="data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(SPEC,null,2)+"\n");
atlas.onload=()=>{state.ready=true;draw();};atlas.src=DATA.atlas;
draw();let last=null;function tick(now){if(last!==null&&state.ready)advance(Math.min(250,Math.max(0,now-last)));last=now;draw();requestAnimationFrame(tick);}requestAnimationFrame(tick);
</script></body></html>'''


def make_html(output, spec):
    data = {"spec": spec, "atlas": "data:image/png;base64," + base64.b64encode(
        (output / spec["atlas"]["image"]).read_bytes()).decode("ascii")}
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    target = output / spec["asset_patterns"]["viewer"]
    target.write_text(HTML_TEMPLATE.replace("__DATA__", encoded), encoding="utf-8")
    return target.name


def build(output, zip_path):
    sys.path.insert(0, str(HERE))
    import draw_ram as renderer
    spec = json.loads((HERE / "animation_spec.json").read_text(encoding="utf-8"))
    W, H = renderer.W, renderer.H
    if (W, H) != (26, 20) or spec["frame_size"] != [26, 20]:
        raise ValueError("Expected native 26×20 ram cells")
    if list(renderer.ANIMATIONS.items()) != list(COUNTS.items()) or spec["row_order"] != list(COUNTS):
        raise ValueError("Renderer and metadata animation rows disagree")
    if len(spec["frames"]) != 19 or spec["atlas"]["size"] != [104, 160]:
        raise ValueError("Expected nineteen poses in a 104×160 atlas")
    expected_unused = [{"row": row, "column": col}
        for row, count in enumerate(COUNTS.values()) for col in range(count, 4)]
    if spec["unused_cells"] != expected_unused or len(expected_unused) != 13:
        raise ValueError("Expected exactly thirteen unused atlas cells")
    if renderer.SLOTS != SLOTS or renderer.PALETTE != spec["palette"] or spec["indexed_source"]["indices"] != {"transparent":0, **SLOTS}:
        raise ValueError("Renderer and metadata palette/semantic slots disagree")
    if list(renderer.BODY_REFERENCE_ANCHOR) != [13,10] or spec["body_reference_anchor"]["position"] != [13,10] or spec["origin"] != [13,20]:
        raise ValueError("Renderer and metadata native registration anchors disagree")
    hz = spec["timebase"]["simulation_ticks_per_second"]
    if hz != 60:
        raise ValueError("Expected a 60 Hz simulation timebase")
    overscan_padding = min(16, getattr(renderer, "MARGIN", 16))
    output.mkdir(parents=True, exist_ok=True)
    records = {record["name"]: record for record in spec["frames"]}
    frames, index_frames, errors = {}, {}, []
    atlas, index_atlas = Image.new("RGBA", (104, 160)), Image.new("L", (104, 160), 0)
    report = {"status": "pending", "native_frame_size": [W, H], "native_frame_count": 19,
              "atlas_size": [104, 160], "frames": {}, "indexed_mode": "L",
              "palette_ids": {"transparent": 0, **SLOTS}, "overscan_padding": overscan_padding}
    for animation, count in COUNTS.items():
        anim = spec["animations"][animation]
        if anim["frame_count"] != count or len(anim["sequence"]) != count:
            raise ValueError(f"Wrong number of poses in {animation}")
        strip = Image.new("RGBA", (W * count, H))
        for phase, name in enumerate(anim["sequence"]):
            record = records[name]
            rect = {"x": phase * W, "y": anim["row"] * H, "w": W, "h": H}
            if record["rect"] != rect or record["origin"] != [13, 20]:
                errors.append(f"{name}: inconsistent rectangle or origin")
            idx = renderer.render_indexed(animation, phase, padding=0)
            if idx.mode != "L" or idx.size != (W, H):
                raise ValueError(f"{name}: expected 26×20 grayscale semantic IDs")
            values = sorted(set(idx.tobytes()))
            if not set(values).issubset(set(range(9))) or not idx.getbbox():
                errors.append(f"{name}: invalid palette IDs or empty frame")
            components = component_sizes(idx)
            if len(components) != 1:
                errors.append(f"{name}: detached silhouette component")
            bounds = idx.getbbox()
            if bounds and bounds[3] != H:
                errors.append(f"{name}: grounded pose does not reach row 19")
            pose = renderer.pose_data(animation, phase)
            horn_x, horn_y = pose["horn_origin"]
            horn_points = [(horn_x+x,horn_y+y,int(value)) for y,row in enumerate(renderer.HORN_PIXELS)
                           for x,value in enumerate(row) if value != "."]
            horn_in_bounds = all(0<=x<W and 0<=y<H for x,y,value in horn_points)
            horn_matches = horn_in_bounds and all(idx.getpixel((x,y))==value for x,y,value in horn_points)
            if not horn_matches:
                errors.append(f"{name}: horn is clipped or differs from the native curl reference")
            actual_eyes = {(x,y) for y in range(H) for x in range(W) if idx.getpixel((x,y))==SLOTS["eye"]}
            eye_matches = actual_eyes == set(map(tuple,pose["eye_pixels"]))
            closed_eye_matches = all(idx.getpixel(tuple(point))==SLOTS["outline"] for point in pose["closed_eye_pixels"])
            if not eye_matches or not closed_eye_matches:
                errors.append(f"{name}: eye or closed-eye anchor is obscured")
            if animation == "sleep":
                if pose["eye_pixels"] or len(pose["closed_eye_pixels"]) != 2:
                    errors.append(f"{name}: sleep must use the two-pixel closed-eye stroke")
            elif len(pose["eye_pixels"]) != 1 or pose["closed_eye_pixels"]:
                errors.append(f"{name}: awake pose must retain its visible eye")
            hooves_attached = all(all(idx.getpixel((x + dx, y)) for dx in (-1, 0, 1))
                                  for x, y in pose["feet"].values())
            if not hooves_attached:
                errors.append(f"{name}: a three-pixel hoof is incomplete")
            hoof_rows = {key:[idx.getpixel((x+dx,y)) for dx in (-1,0,1)] for key,(x,y) in pose["feet"].items()}
            hoof_shading = all(row==[SLOTS["outline"],SLOTS["shadow"],SLOTS["outline"]]
                for key,row in hoof_rows.items() if not (animation=="sleep" and key.startswith("far")))
            if not hoof_shading:
                errors.append(f"{name}: an exposed hoof lost its shaded cloven center")
            if pose.get("rearing") and not (all(pose["feet"][key][1]==H-1 for key in ("near_hind","far_hind"))
                    and all(pose["feet"][key][1]<H-1 for key in ("near_fore","far_fore"))):
                errors.append(f"{name}: rearing pose must lift both forehooves above grounded hindhooves")
            if pose.get("horn_ground_contact") and not any(y==H-1 for x,y,value in horn_points):
                errors.append(f"{name}: slam horn does not reach the ground row")
            pad = overscan_padding
            padded = renderer.render_indexed(animation, phase, padding=pad)
            if padded.mode != "L" or padded.size != (W + pad * 2, H + pad * 2):
                raise ValueError(f"{name}: indexed overscan renderer contract mismatch")
            crop_matches = padded.crop((pad, pad, pad + W, pad + H)).tobytes() == idx.tobytes()
            outside = padded.copy()
            ImageDraw.Draw(outside).rectangle((pad, pad, pad + W - 1, pad + H - 1), fill=0)
            overflow = outside.getbbox()
            if overflow or not crop_matches:
                errors.append(f"{name}: clipped geometry or shifted padded crop")
            index_frames[name] = idx
            index_atlas.paste(idx, (rect["x"], rect["y"]))
            im = renderer.render(animation, phase, padding=0)
            if im.mode != "RGBA" or im.size != (W, H):
                raise ValueError(f"{name}: expected RGBA 26×20")
            alpha = im.getchannel("A")
            alpha_values = sorted(set(alpha.tobytes()))
            roundtrip = recolor_indices(idx, renderer.PALETTE)
            matches = im.tobytes() == roundtrip.tobytes()
            mask_matches = alpha.tobytes() == bytes(255 if value else 0 for value in idx.tobytes())
            color_count = len({(r, g, b) for r, g, b, a in pixels(im) if a})
            if not set(alpha_values).issubset({0, 255}) or not mask_matches or not matches or color_count > 8:
                errors.append(f"{name}: transparency or exact indexed recolor differs")
            frames[name] = im
            path = output / record["file"]
            path.parent.mkdir(parents=True, exist_ok=True)
            im.save(path)
            atlas.paste(im, (rect["x"], rect["y"]))
            strip.paste(im, (phase * W, 0))
            report["frames"][name] = {"indexed_values": values, "indexed_bounds": list(bounds) if bounds else None,
                "indexed_pixel_sha256": pixel_hash(idx), "rgba_pixel_sha256": pixel_hash(im),
                "overscan_clipping": bool(overflow), "padded_crop_matches": crop_matches,
                "components_4_connected": components, "lowest_opaque_row": bounds[3] - 1 if bounds else None,
                "alpha_values": alpha_values, "opaque_color_count": color_count,
                "matches_indexed_geometry": mask_matches, "exact_indexed_recolor_matches": matches,
                "horn_origin": list(pose["horn_origin"]), "horn_inside_frame": horn_in_bounds,
                "translated_horn_matches": horn_matches,
                "three_pixel_hooves_present": hooves_attached, "hoof_rows":hoof_rows,
                "exposed_hoof_shading_matches":hoof_shading, "eye_states_match":eye_matches and closed_eye_matches,
                "eye_pixels": pose["eye_pixels"], "closed_eye_pixels": pose["closed_eye_pixels"]}
        strip_path = output / anim["strip"]
        strip_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(strip_path)
        if list(strip.size) != anim["strip_size"]:
            errors.append(f"{animation}: wrong strip dimensions")
    index_path = output / spec["indexed_source"]["image"]
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_atlas.save(index_path)
    with Image.open(index_path) as saved_index:
        if saved_index.mode != "L" or saved_index.tobytes() != index_atlas.tobytes():
            errors.append("Written indexed atlas changed mode or IDs")
        for cell in spec["unused_cells"]:
            x, y = cell["column"] * W, cell["row"] * H
            if saved_index.crop((x, y, x + W, y + H)).getbbox():
                errors.append(f"Indexed padding cell is occupied: {cell}")
    atlas_path = output / spec["atlas"]["image"]
    atlas.save(atlas_path)
    exact_atlas = recolor_indices(index_atlas, renderer.PALETTE)
    with Image.open(atlas_path) as saved_atlas:
        if saved_atlas.size != (104, 160) or saved_atlas.mode != "RGBA" or saved_atlas.tobytes() != exact_atlas.tobytes():
            errors.append("Atlas differs from the indexed source")
        for animation, anim in spec["animations"].items():
            with Image.open(output / anim["strip"]) as strip:
                for phase, name in enumerate(anim["sequence"]):
                    r = records[name]["rect"]
                    native = frames[name]
                    atlas_crop = saved_atlas.crop((r["x"], r["y"], r["x"] + W, r["y"] + H))
                    strip_crop = strip.crop((phase * W, 0, (phase + 1) * W, H))
                    with Image.open(output / records[name]["file"]) as file:
                        if file.mode != "RGBA" or file.size != (W, H) or file.tobytes() != native.tobytes():
                            errors.append(f"{name}: saved frame differs")
                    if atlas_crop.tobytes() != native.tobytes() or strip_crop.tobytes() != native.tobytes():
                        errors.append(f"{name}: saved atlas or strip crop differs")
    report["unique_indexed_pose_count"] = len({pixel_hash(image) for image in index_frames.values()})
    report["unique_rgba_pose_count"] = len({pixel_hash(image) for image in frames.values()})
    if report["unique_indexed_pose_count"] != 19 or report["unique_rgba_pose_count"] != 19:
        errors.append("Expected nineteen distinct poses")
    report["status"] = "pass" if not errors else "fail"
    report["errors"] = errors
    report["checks"] = ["19 native 26×20 RGBA frames with binary alpha and the exact eight-color palette",
        "19 distinct indexed poses", "Exact eight-slot indexed recolor for every frame and full atlas",
        "One connected silhouette per pose", "Grounded states align to row19, with raised forehooves in the rear pose",
        "One invariant attached horn curl inside each frame; slam horn reaches ground row19",
        "Visible awake or closed eyes and connected shaded cloven hooves", "No overscan clipping",
        "Exact saved frame, strip and atlas pixels", "104×160 atlases and thirteen empty padding cells"]
    write_json(output / "validation.json", report)
    if errors:
        raise RuntimeError("Rock Ram validation failed:\n" + "\n".join(errors))
    write_json(output / "animation_spec.json", spec)
    write_json(output / "palette.json", renderer.PALETTE)
    previews = png_previews(output, frames, spec)
    gifs = {}
    for animation in (key for key in COUNTS if key != "recover"):
        anim = spec["animations"][animation]
        durations = animation_durations(spec, animation)
        repeats = 1 if anim["playback_type"] in PREVIEW_PHASE_TYPES else exact_gif_repeats(durations)
        if repeats != spec["preview_notes"]["standalone_review_cycles"][animation]:
            raise ValueError(f"{animation}: preview repeats differ from exact timing averages")
        sequence = anim["sequence"][:] * repeats
        durations *= repeats
        gifs[animation] = make_gif(output, animation, sequence, durations, frames, records, spec)
        gifs[animation]["review_cycle_repeats"] = repeats
        for name in anim["sequence"]:
            actual = sum(value for pose,value in zip(sequence,gifs[animation]["durations_ms"]) if pose == name)
            expected = sum(value for pose,value in zip(sequence,durations) if pose == name)
            if Fraction(actual) != expected:
                raise RuntimeError(f"{animation}/{name}: GIF average differs from the declared timing")
    reviews = spec["preview_notes"]["review_sequences"]
    if set(reviews) != {"charge_attack_review", "slam_attack_review"}:
        raise ValueError("Expected charge and slam attack reviews")
    for key, review in reviews.items():
        gifs[key] = make_gif(output, key, review["sequence"], review_durations(spec, records, review),
                             frames, records, spec, review=True)
    expected_totals = {**spec["preview_notes"]["standalone_review_totals_ms"],
                       **{key:value["total_duration_ms"] for key,value in reviews.items()}}
    if set(gifs) != set(expected_totals) or any(gifs[key]["total_duration_ms"] != value for key,value in expected_totals.items()):
        raise RuntimeError("GIF timing totals differ from metadata")
    html_name = make_html(output, spec)
    (output / "README.txt").write_text((HERE / "README_ram.txt").read_text(encoding="utf-8"), encoding="utf-8")
    source_dir = output / "source"
    source_dir.mkdir(exist_ok=True)
    for name in ("draw_ram.py", "package_ram.py", "animation_spec.json", "README_ram.txt",
                 "generation_notes.txt", "generation_notes.json", "native_art_validation.json", "pose_invariants.json"):
        source, target = HERE / name, source_dir / name
        if source.is_file() and source.resolve() != target.resolve():
            shutil.copy2(source, target)
    concept = next((path for path in (HERE / "rock_ram_revised_concept.png", HERE / "concept.png") if path.is_file()), None)
    if concept and concept.resolve() != (source_dir / "concept.png").resolve():
        shutil.copy2(concept, source_dir / "concept.png")
    (source_dir / "requirements.txt").write_text("Pillow>=10.1\n", encoding="utf-8")
    obsolete = ["frames/leap_01.png", "strips/leap.png", "previews/rock_ram_leap_review.gif",
                "rock_ram_idle_26x21.png", "rock_ram_sheet_104x147.png", "indexed/rock_ram_palette_ids_104x147.png"]
    for name in obsolete:
        path = output / name
        if path.is_file():
            path.unlink()
    if sorted(path.name for path in (output / "frames").glob("*.png")) != sorted(Path(record["file"]).name for record in spec["frames"]):
        raise RuntimeError("Unexpected stale native frame remains in the revised package")
    if sorted(path.name for path in (output / "strips").glob("*.png")) != sorted(Path(state["strip"]).name for state in spec["animations"].values()):
        raise RuntimeError("Unexpected stale animation strip remains in the revised package")
    if sorted(path.name for path in (output / "previews").glob("*.gif")) != sorted(Path(entry["file"]).name for entry in gifs.values()):
        raise RuntimeError("Unexpected stale GIF remains in the revised package")
    manifest = {"character": "Rock Ram", "native_frame_size": [W, H], "pose_count": 19,
        "native_frame_count": 19, "animation_count": 8, "atlas": spec["atlas"]["image"],
        "indexed_atlas": spec["indexed_source"]["image"], "palette": "palette.json",
        "metadata": "animation_spec.json", "validation": "validation.json", "previews": previews,
        "gif_previews": gifs, "interactive_preview": html_name,
        "preview_notes": {
            "png": "Contact sheet8× and idle preview14×; nearest-neighbor display only.",
            "gif": "Nine inspection GIFs use the explicit profiles and review sequences in animation_spec.json. Native colors are exact. Sleep repeats three cycles to preserve the average50-tick exposure on GIF's centisecond grid. Walk/charge elapsed times and wind-up/slam phase timings are review-only; the game supplies phase progression. Attack montages do not schedule impacts or choose gameplay states.",
            "viewer": "All eight requested states, integer zoom, pixel grid, stepping and preview speed. Walk/charge use movement-phase inspection profiles. Wind-up/slam play their two-pose external-phase profiles and hold the last pose. Recovery displays its15-tick default and then remains visible for inspection. No AI, world movement or attack logic is implemented."},
        "editable_source_files": sorted(path.relative_to(output).as_posix() for path in source_dir.iterdir() if path.is_file()),
        "rebuild": "Install source/requirements.txt, then run python source/package_ram.py. Output defaults to this existing package directory and the ZIP is saved beside it."}
    write_json(output / "package_manifest.json", manifest)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(output.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc" and path.resolve() != zip_path.resolve():
                archive.write(path, (Path(output.name) / path.relative_to(output)).as_posix())
    with zipfile.ZipFile(zip_path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("ZIP integrity check failed")
        file_count = len(archive.namelist())
    standalone = [zip_path, output / spec["atlas"]["image"], output / spec["indexed_source"]["image"],
        output / previews["native_idle"], output / previews["contact"], output / previews["idle"],
        output / html_name, output / "animation_spec.json", output / "palette.json",
        *[output / entry["file"] for entry in gifs.values()]]
    if len(standalone) != 18 or any(not path.is_file() for path in standalone):
        raise RuntimeError("Expected eighteen standalone exports including nine GIFs and the ZIP")
    return {"status": "pass", "output": str(output), "zip": str(zip_path), "zip_file_count": file_count,
            "zip_size_bytes": zip_path.stat().st_size, "native_frame_count": 19,
            "unique_poses": 19, "previews": previews, "interactive_preview": html_name,
            "standalone_delivery_files": [str(path) for path in standalone]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--zip", dest="zip_path", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    zip_path = (args.zip_path or output.parent / "rock_ram_26x20_assets.zip").resolve()
    print(json.dumps(build(output, zip_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
