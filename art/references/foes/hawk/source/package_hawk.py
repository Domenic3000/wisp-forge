#!/usr/bin/env python3
"""Build the native Crag Hawk sprite and animation reference pack."""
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
DEFAULT_OUTPUT = HERE.parent if HERE.name == "source" else HERE.parent / "crag_hawk"
COUNTS = {"fly":4,"wind_up":2,"dive":2,"perched":2,"sleep":2}
BG, PANEL, PANEL_ALT = "#242a32", "#37424e", "#3d4955"
TEXT, MUTED, ACCENT = "#f1f0e8", "#bcc8d2", "#d9c38d"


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
    """Resolve exact preview exposures without changing gameplay timing."""
    state = spec["animations"][animation]
    if state["playback_type"] == "external_tell_phase":
        return [Fraction(str(value)) for value in state["preview_profiles"]["default"]["durations_ms"]]
    hz = spec["timebase"]["simulation_ticks_per_second"]
    return [Fraction(ticks * 1000, hz) for ticks in state["durations_ticks"]]

def exact_gif_repeats(durations):
    """Repeat enough cycles to preserve every pose's exact 10 ms-grid average."""
    return lcm(*[(duration / 10).denominator for duration in durations])

def review_durations(spec, records):
    review = spec["preview_notes"]["attack_review"]
    if "exact_durations_ms_fractions" in review:
        values = [Fraction(value) for value in review["exact_durations_ms_fractions"]]
    else:
        values = []
        for name, stated_ms in zip(review["sequence"], review["durations_ms"]):
            state = records[name]["animation"]
            phase = spec["animations"][state]["sequence"].index(name)
            native_ms = animation_durations(spec, state)[phase]
            values.append(native_ms if abs(float(native_ms) - float(stated_ms)) < 1e-6
                          else Fraction(str(stated_ms)))
    if len(values) != len(review["sequence"]):
        raise ValueError("Attack review duration count differs from its sequence")
    if abs(float(sum(values)) - float(review["total_duration_ms"])) > 1e-6:
        raise ValueError("Attack review total differs from its exact exposures")
    return values

def recolor_indices(indexed, palette, slots):
    lookup = {0: (0, 0, 0, 0)}
    lookup.update({index: (*ImageColor.getrgb(palette[slot]), 255) for slot, index in slots.items()})
    rgba = Image.new("RGBA", indexed.size)
    rgba.putdata([lookup[index] for index in pixels(indexed)])
    return rgba

def make_gif(output, animation, sequence, exact_durations, frames, records, review=False):
    durations = rounded_gif_durations(exact_durations)
    scale, sx, sy, size = 12, 32, 78, (304, 308)
    box = (sx, sy, sx + 240, sy + 180)
    pages = []
    title = "Wind-up / dive review" if review else f"Crag hawk · {('asleep' if animation == 'sleep' else animation.replace('_', '-'))}"
    for name in sequence:
        page = Image.new("RGB", size, BG)
        d = ImageDraw.Draw(page)
        d.text((18, 14), title, font=font(17, True), fill=TEXT)
        subtitle = ("Timing and holds for review only" if review else
            "External tell · 200 ms preview" if animation == "wind_up" else
            f"{records[name]['duration_ticks']} ticks · adjustable default" if animation == "dive" else
            f"{records[name]['duration_ticks']} ticks per pose · 60 Hz")
        d.text((18, 43), subtitle, font=font(12), fill=ACCENT)
        checker(page, box, 24)
        draw_sprite(page, frames[name], sx, sy, scale)
        caption = records[name]["phase"]
        if review and name == "fly_01":
            caption += " · 400 ms review reset"
        d.text((18, 280), caption, font=font(13), fill=MUTED)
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
    target = output / "previews" / f"crag_hawk_{animation}.gif"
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
            "tell_timing_is_preview_only": animation == "wind_up", "review_sequence": review, "native_colors_preserved": True}


def png_previews(output, frames, spec):
    contact = Image.new("RGB", (1076, 844), BG)
    d = ImageDraw.Draw(contact)
    d.text((24, 20), "CRAG HAWK", font=font(27, True), fill=TEXT)
    d.text((24, 60), f"20 × 15 native  ·  12 poses  ·  {len(spec['palette'])}-color palette  ·  10× view", font=font(15), fill=MUTED)
    for index, record in enumerate(spec["frames"]):
        name = record["name"]
        x, y = 24 + (index % 4) * 262, 100 + (index // 4) * 240
        d.rounded_rectangle((x, y, x + 241, y + 219), radius=10, fill=PANEL)
        d.text((x + 16, y + 10), record["phase"], font=font(14, True), fill=TEXT)
        checker(contact, (x + 21, y + 35, x + 221, y + 185), 20)
        draw_sprite(contact, frames[name], x + 21, y + 35, 10)
        d.text((x + 16, y + 200), name, font=font(11), fill=MUTED)
    d.text((24, 817), "Native PNGs are transparent. Wind-up follows the game’s tell progress; preview timing is separate.", font=font(11), fill=MUTED)
    contact_name = "crag_hawk_animation_preview.png"
    contact.save(output / contact_name)
    perched = Image.new("RGB", (424, 400), BG)
    d = ImageDraw.Draw(perched)
    d.text((24, 18), "CRAG HAWK", font=font(25, True), fill=TEXT)
    d.text((24, 54), "Perched · native 20 × 15  /  shown at 18×", font=font(14), fill=MUTED)
    checker(perched, (32, 90, 392, 360), 36)
    draw_sprite(perched, frames["perched_01"], 32, 90, 18)
    perched_name = "crag_hawk_perched_preview.png"
    perched.save(output / perched_name)
    frames["perched_01"].save(output / spec["asset_patterns"]["native_perched"])
    return {"contact": contact_name, "perched": perched_name, "native_perched": spec["asset_patterns"]["native_perched"]}


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Crag Hawk · Animation preview</title>
<style>
:root{color-scheme:dark;--bg:#242a32;--panel:#37424e;--line:#586471;--text:#f1f0e8;--muted:#bcc8d2;--accent:#d9c38d}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1000px;margin:0 auto;padding:32px 24px}.eyebrow{color:var(--accent);text-transform:uppercase;letter-spacing:.17em;font-size:11px;font-weight:700}h1{font-size:38px;line-height:1.2;margin:8px 0 10px}p{color:var(--muted);margin:0 0 24px}.head{display:flex;justify-content:space-between;gap:20px;align-items:center}.badge{border:1px solid var(--line);border-radius:99px;padding:8px 13px;color:var(--accent);white-space:nowrap;font-size:12px}.card{border:1px solid var(--line);border-radius:16px;overflow:hidden;background:var(--panel)}.controls{display:flex;gap:12px;align-items:end;flex-wrap:wrap;padding:18px;border-bottom:1px solid var(--line)}label{font-size:12px;color:var(--muted);display:grid;gap:5px}.wide{flex:1;min-width:135px}button,select,a.action{font:inherit;min-height:38px;padding:8px 12px;border:1px solid #64715d;border-radius:8px;color:var(--text);background:#394637;cursor:pointer;text-decoration:none}button:hover,a.action:hover{background:#485641}button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.primary{background:var(--accent);color:#21301f;font-weight:700;border-color:var(--accent)}.primary:hover{background:#dce7bd}.stage-scroll{overflow:auto;background:#252f30;max-height:550px}.stage-inner{width:max-content;min-width:100%;display:flex;justify-content:center;align-items:center;min-height:300px;padding:42px}.stage{position:relative;line-height:0;border-bottom:1px solid #77816b;background:#303b3a;background-image:conic-gradient(#35403e 25%,transparent 0 50%,#35403e 0 75%,transparent 0);background-size:32px 32px}.stage.grid::after{content:"";position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(to right,#dce7bd30 1px,transparent 1px),linear-gradient(to bottom,#dce7bd30 1px,transparent 1px);background-size:var(--pixel) var(--pixel)}canvas{display:block;image-rendering:pixelated;image-rendering:crisp-edges}.details{padding:18px;border-top:1px solid var(--line)}.frame-row{display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}.frame-title{font-weight:700}.timing{font-size:13px;color:var(--accent);font-variant-numeric:tabular-nums}.timeline{display:flex;align-items:center;gap:12px;margin:13px 0}.timeline input{flex:1;accent-color:var(--accent)}output{min-width:42px;font-size:12px;color:var(--muted);text-align:right}.note{min-height:40px;color:var(--muted);font-size:13px}.lower{display:flex;gap:15px;align-items:center;flex-wrap:wrap;margin-top:18px}.check{display:flex;gap:7px;align-items:center;font-size:13px}.check input{accent-color:var(--accent)}.foot{font-size:12px;margin-top:18px;max-width:780px}.downloads{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}.action{font-size:12px!important;display:inline-flex;align-items:center}@media(max-width:600px){main{padding:24px 14px}.head{display:block}.badge{display:inline-block;margin:0 0 20px}h1{font-size:32px}.controls{padding:15px;gap:10px}.stage-inner{padding:25px;min-height:280px}.details{padding:15px}}
</style></head><body><main>
<div class="head"><div><div class="eyebrow">Wisp Forge · Creature atlas</div><h1>Crag Hawk</h1><p>Inspect the native wing cycle and resting poses.</p></div><div class="badge">20 × 15 native · 12 poses</div></div>
<section class="card" aria-label="Hawk animation viewer">
<div class="controls"><label class="wide">Animation<select id="animation"></select></label><button id="play" class="primary">Pause</button><button id="replay">Replay</button><button id="previous" aria-label="Previous pose">←</button><button id="next" aria-label="Next pose">→</button></div>
<div class="stage-scroll"><div class="stage-inner"><div class="stage" id="stage"><canvas id="sprite" width="20" height="15" aria-label="Native hawk animation"></canvas></div></div></div>
<div class="details"><div class="frame-row"><div class="frame-title" id="frameName"></div><div class="timing" id="timing"></div></div><div class="timeline"><input type="range" id="frame" min="0" max="1" value="0" step="1" aria-label="Animation pose"><output id="count">1 / 2</output></div><div class="note" id="note"></div></div></section>
<div class="lower"><label>Zoom<select id="zoom"><option value="4">4×</option><option value="8">8×</option><option value="12" selected>12×</option><option value="16">16×</option><option value="24">24×</option></select></label><label>Playback speed<select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label><label class="check"><input id="grid" type="checkbox">Pixel grid</label></div>
<div class="downloads"><a class="action" id="downloadAtlas" download>Download native atlas</a><a class="action" id="downloadMetadata" download="animation_spec.json">Download metadata</a></div>
<p class="foot">Flight, perched and asleep use the native 60 Hz timing. Dive uses an adjustable __DIVE_TICKS__-tick default. Wind-up playback previews an externally controlled tell; the game decides when to dive. Native sprites are transparent. Movement and attack effects remain under game control.</p>
</main><script id="hawk-data" type="application/json">__DATA__</script><script>
"use strict";
const DATA=JSON.parse(document.getElementById("hawk-data").textContent),SPEC=DATA.spec;
const HZ=SPEC.timebase.simulation_ticks_per_second;
const RECORDS=Object.fromEntries(SPEC.frames.map(record=>[record.name,record]));
const $=id=>document.getElementById(id);
const canvas=$("sprite"),ctx=canvas.getContext("2d"),atlas=new Image();
const state={animation:"fly",index:0,elapsed:0,playing:true,complete:false,scale:12,speed:1,ready:false};
const labels={fly:"Fly",wind_up:"Wind-up",dive:"Dive",perched:"Perched",sleep:"Asleep"};
function currentAnimation(){return SPEC.animations[state.animation];}
function usesPreview(){return currentAnimation().playback_type==="external_tell_phase";}
function duration(){const a=currentAnimation();return usesPreview()?a.preview_profiles.default.durations_ms[state.index]:a.durations_ticks[state.index]===null?null:a.durations_ticks[state.index]*1000/HZ;}
function selectAnimation(name){state.animation=name;state.index=0;state.elapsed=0;state.playing=true;state.complete=false;draw();}
function step(delta){const count=currentAnimation().sequence.length;state.index=(state.index+delta+count)%count;state.elapsed=0;state.playing=false;state.complete=false;draw();}
function advance(dt){if(!state.playing||state.complete||dt<=0||!Number.isFinite(dt))return;state.elapsed+=dt*state.speed;let guard=0;while(guard++<1000){const d=duration();if(d===null){state.elapsed=0;return;}if(state.elapsed+1e-8<d)return;state.elapsed=Math.max(0,state.elapsed-d);const a=currentAnimation();if(state.index+1<a.sequence.length)state.index++;else if(a.loop)state.index=0;else{state.elapsed=0;state.complete=true;state.playing=false;return;}}}
function draw(){
 const a=currentAnimation(),name=a.sequence[state.index],r=RECORDS[name],rect=r.rect;
 ctx.clearRect(0,0,20,15);ctx.imageSmoothingEnabled=false;
 if(state.ready)ctx.drawImage(atlas,rect.x,rect.y,rect.w,rect.h,0,0,20,15);
 canvas.style.width=(20*state.scale)+"px";canvas.style.height=(15*state.scale)+"px";
 $("stage").style.setProperty("--pixel",state.scale+"px");$("stage").classList.toggle("grid",$("grid").checked);
 $("frameName").textContent=name+" · "+r.phase;const d=duration();
 $("timing").textContent=usesPreview()?d+" ms per pose · preview only":d===null?"Held pose":a.durations_ticks[state.index]+" ticks · "+d.toFixed(2)+" ms"+(state.animation==="dive"?" · adjustable default":"");
 $("frame").max=String(a.sequence.length-1);$("frame").value=String(state.index);$("count").textContent=(state.index+1)+" / "+a.sequence.length;
 $("play").textContent=state.complete?"Replay":state.playing?"Pause":"Play";
 let note=usesPreview()?"The game selects these poses from tell progress and enters dive on tell completion. The 200 ms display pace is for inspection only.":state.animation==="dive"?"The "+a.durations_ticks[state.index]+"-tick dive default is adjustable. Movement and attack effects remain under game control.":"Loops at the native tick rate; playback speed only changes this preview.";
 if(state.complete)note+=" The last pose is held for inspection. Use Replay to view it again.";
 $("note").textContent=note;
}
$("animation").innerHTML=SPEC.row_order.map(key=>'<option value="'+key+'">'+labels[key]+'</option>').join("");
$("animation").addEventListener("change",()=>selectAnimation($("animation").value));$("play").addEventListener("click",()=>{if(state.complete)selectAnimation(state.animation);else{state.playing=!state.playing;draw();}});$("replay").addEventListener("click",()=>selectAnimation(state.animation));$("previous").addEventListener("click",()=>step(-1));$("next").addEventListener("click",()=>step(1));$("frame").addEventListener("input",()=>{state.index=Number($("frame").value);state.elapsed=0;state.playing=false;state.complete=false;draw();});$("zoom").addEventListener("change",()=>{state.scale=Number($("zoom").value);draw();});$("speed").addEventListener("change",()=>{state.speed=Number($("speed").value);});$("grid").addEventListener("change",draw);
$("downloadAtlas").href=DATA.atlas;$("downloadAtlas").download="crag_hawk_sheet_80x75.png";
$("downloadMetadata").href="data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(SPEC,null,2)+"\n");
atlas.onload=()=>{state.ready=true;draw();};atlas.src=DATA.atlas;
draw();let last=null;function tick(now){if(last!==null&&state.ready)advance(Math.min(250,Math.max(0,now-last)));last=now;draw();requestAnimationFrame(tick);}requestAnimationFrame(tick);
</script></body></html>'''


def make_html(output, spec):
    data = {"spec": spec, "atlas": "data:image/png;base64," + base64.b64encode(
        (output / spec["atlas"]["image"]).read_bytes()).decode("ascii")}
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    target = output / spec["asset_patterns"]["viewer"]
    html = HTML_TEMPLATE.replace("__DATA__", encoded).replace(
        "__DIVE_TICKS__", str(spec["animations"]["dive"]["durations_ticks"][0]))
    target.write_text(html, encoding="utf-8")
    return target.name


def build(output, zip_path):
    sys.path.insert(0, str(HERE))
    import draw_hawk as renderer
    spec = json.loads((HERE / "animation_spec.json").read_text(encoding="utf-8"))
    W, H = renderer.W, renderer.H
    if (W, H) != (20, 15) or spec["frame_size"] != [20, 15]:
        raise ValueError("Expected native 20×15 hawk cells")
    if list(renderer.ANIMATIONS.items()) != list(COUNTS.items()) or spec["row_order"] != list(COUNTS):
        raise ValueError("Renderer and metadata animation rows disagree")
    if len(spec["frames"]) != 12 or spec["atlas"]["size"] != [80, 75]:
        raise ValueError("Expected twelve poses in an 80×75 atlas")
    expected_unused = [{"row": row, "column": col}
        for row, count in enumerate(COUNTS.values()) for col in range(count, 4)]
    if spec["unused_cells"] != expected_unused or len(expected_unused) != 8:
        raise ValueError("Expected exactly eight unused atlas cells")
    slots = renderer.SLOTS
    if ({"transparent": 0, **slots} != spec["indexed_source"]["indices"]
            or renderer.PALETTE != spec["palette"] or set(slots) != set(renderer.PALETTE)
            or set(slots.values()) != set(range(1, len(slots) + 1))):
        raise ValueError("Renderer and metadata palette/semantic slots disagree")
    hz = spec["timebase"]["simulation_ticks_per_second"]
    if hz != 60:
        raise ValueError("Expected a 60 Hz simulation timebase")
    if list(renderer.BODY_REFERENCE_ANCHOR) != spec["body_reference_anchor"]["position"]:
        raise ValueError("Renderer and metadata body registration anchors disagree")
    overscan_padding = min(16, getattr(renderer, "MARGIN", 16))
    output.mkdir(parents=True, exist_ok=True)
    records = {record["name"]: record for record in spec["frames"]}
    frames, index_frames, errors = {}, {}, []
    atlas, index_atlas = Image.new("RGBA", (80, 75)), Image.new("L", (80, 75), 0)
    report = {"status": "pending", "native_frame_size": [W, H], "native_frame_count": 12,
              "atlas_size": [80, 75], "frames": {}, "indexed_mode": "L",
              "palette_ids": {"transparent": 0, **slots}, "overscan_padding": overscan_padding}
    flight_reference = {key: value for key, value in renderer.pose_data("fly", 0).items() if key != "wings"}
    perched_reference = renderer.pose_data("perched", 0)
    head_fields = {"head", "face", "beak", "beak_tip", "socket", "eyes", "closed_eyes", "crown", "eye_pixels", "closed_eye_pixels"}
    for animation, count in COUNTS.items():
        anim = spec["animations"][animation]
        if anim["frame_count"] != count or len(anim["sequence"]) != count:
            raise ValueError(f"Wrong number of poses in {animation}")
        strip = Image.new("RGBA", (W * count, H))
        for phase, name in enumerate(anim["sequence"]):
            record = records[name]
            rect = {"x": phase * W, "y": anim["row"] * H, "w": W, "h": H}
            if record["rect"] != rect or record["origin"] != [10, 15]:
                errors.append(f"{name}: inconsistent rectangle or origin")
            idx = renderer.render_indexed(animation, phase, padding=0)
            if idx.mode != "L" or idx.size != (W, H):
                raise ValueError(f"{name}: expected 20×15 grayscale semantic IDs")
            values = sorted(set(idx.tobytes()))
            if not set(values).issubset(set(range(len(slots) + 1))) or not idx.getbbox():
                errors.append(f"{name}: invalid palette IDs or empty frame")
            components = component_sizes(idx)
            if len(components) != 1:
                errors.append(f"{name}: detached silhouette component")
            bounds = idx.getbbox()
            if animation in ("perched", "sleep") and bounds and bounds[3] != H:
                errors.append(f"{name}: resting pose does not reach row 14")
            pose = renderer.pose_data(animation, phase)
            actual_eyes = {(x, y) for y in range(H) for x in range(W) if idx.getpixel((x, y)) == slots["eye"]}
            eye_matches = actual_eyes == set(map(tuple, pose["eye_pixels"]))
            closed_eye_matches = all(idx.getpixel(tuple(point)) == slots["deep"] for point in pose["closed_eye_pixels"])
            if not eye_matches or not closed_eye_matches:
                errors.append(f"{name}: a declared eye is obscured or has the wrong open/closed color")
            if animation == "sleep" and (actual_eyes or not pose["closed_eye_pixels"]):
                errors.append(f"{name}: asleep poses must retain closed eyes without the awake eye slot")
            if animation == "fly" and {key: value for key, value in pose.items() if key != "wings"} != flight_reference:
                errors.append(f"{name}: flight body, head or foot geometry changed with the wingbeat")
            if animation == "perched" and phase == 1:
                if {key: value for key, value in pose.items() if key not in head_fields} != {
                        key: value for key, value in perched_reference.items() if key not in head_fields}:
                    errors.append(f"{name}: head turn changed body, wing or foot geometry")
                if len(actual_eyes) != 2:
                    errors.append(f"{name}: camera-facing head turn must show both eyes")
            near_mask = Image.new("L", (W, H), 0)
            for wing in pose["wings"][1:]:
                ImageDraw.Draw(near_mask).polygon(wing["points"], fill=255)
            head_mask = Image.new("L", (W, H), 0)
            head_draw = ImageDraw.Draw(head_mask)
            for shape in (pose["head"], pose["beak"]):
                head_draw.polygon(shape, fill=255)
            for field in ("beak_tip", "socket", "eye_pixels", "closed_eye_pixels"):
                for point in pose.get(field, []):
                    head_draw.point(point, fill=255)
            foreground_points = [(x, y) for y in range(H) for x in range(W)
                                 if near_mask.getpixel((x, y)) and not head_mask.getpixel((x, y))]
            wing_colors = {slots[key] for key in ("outline", "plumage", "shadow", "gold", "light")}
            near_wing_in_front = all(idx.getpixel(point) in wing_colors for point in foreground_points)
            if not near_wing_in_front:
                errors.append(f"{name}: body or appendage pixels cover the near wing")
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
                raise ValueError(f"{name}: expected RGBA 20×15")
            alpha = im.getchannel("A")
            alpha_values = sorted(set(alpha.tobytes()))
            roundtrip = recolor_indices(idx, renderer.PALETTE, slots)
            matches = im.tobytes() == roundtrip.tobytes()
            mask_matches = alpha.tobytes() == bytes(255 if value else 0 for value in idx.tobytes())
            color_count = len({(r, g, b) for r, g, b, a in pixels(im) if a})
            if not set(alpha_values).issubset({0, 255}) or not mask_matches or not matches or color_count > len(slots):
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
                "eye_pixels": pose["eye_pixels"], "closed_eye_pixels": pose["closed_eye_pixels"],
                "eye_states_match": eye_matches and closed_eye_matches,
                "near_wing_foreground_matches": near_wing_in_front}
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
    exact_atlas = recolor_indices(index_atlas, renderer.PALETTE, slots)
    with Image.open(atlas_path) as saved_atlas:
        if saved_atlas.size != (80, 75) or saved_atlas.mode != "RGBA" or saved_atlas.tobytes() != exact_atlas.tobytes():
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
    if report["unique_indexed_pose_count"] != 12 or report["unique_rgba_pose_count"] != 12:
        errors.append("Expected twelve distinct poses")
    report["status"] = "pass" if not errors else "fail"
    report["errors"] = errors
    report["checks"] = ["12 native 20×15 RGBA frames with binary alpha and the exact renderer palette",
        "12 distinct indexed poses", "Exact semantic indexed recolor for every frame and full atlas",
        "One connected silhouette per pose", "Perched and asleep poses align to row 14",
        "Near wing remains in front of body and feet; open and closed eye anchors remain visible",
        "Flight body/head/feet stay fixed; perched head turn changes only head fields and shows both eyes",
        "No overscan clipping of any wing or body pixels",
        "Exact saved frame, strip and atlas pixels", "80×75 atlases and eight empty padding cells"]
    write_json(output / "validation.json", report)
    if errors:
        raise RuntimeError("Crag Hawk validation failed:\n" + "\n".join(errors))
    write_json(output / "animation_spec.json", spec)
    write_json(output / "palette.json", renderer.PALETTE)
    previews = png_previews(output, frames, spec)
    gifs = {}
    for animation in COUNTS:
        anim = spec["animations"][animation]
        sequence = anim["sequence"][:]
        durations = animation_durations(spec, animation)
        repeats = 1 if anim["playback_type"] == "external_tell_phase" else exact_gif_repeats(durations)
        declared_repeats = spec["preview_notes"].get("tick_loop_review_cycles", {}).get(animation, repeats)
        if repeats != declared_repeats:
            raise ValueError(f"{animation}: metadata GIF repeats differ from exact native averages")
        sequence *= repeats
        durations *= repeats
        gifs[animation] = make_gif(output, animation, sequence, durations, frames, records)
        gifs[animation]["review_cycle_repeats"] = repeats
        for name in anim["sequence"]:
            total = sum(duration for pose, duration in zip(gifs[animation]["sequence"], gifs[animation]["durations_ms"]) if pose == name)
            exact_total = sum(duration for pose, duration in zip(sequence, durations) if pose == name)
            if Fraction(total) != exact_total:
                raise RuntimeError(f"{animation}/{name}: GIF average differs from native ticks")
    review = spec["preview_notes"]["attack_review"]
    gifs["wind_up_dive_review"] = make_gif(output, "wind_up_dive_review", review["sequence"],
        review_durations(spec, records), frames, records, review=True)
    expected_gif_totals = dict(spec["preview_notes"]["tick_loop_review_totals_ms"])
    expected_gif_totals["wind_up"] = int(sum(animation_durations(spec, "wind_up")))
    expected_gif_totals["wind_up_dive_review"] = review["total_duration_ms"]
    if any(gifs[name]["total_duration_ms"] != value for name, value in expected_gif_totals.items()):
        raise RuntimeError("Unexpected hawk GIF duration total")
    html_name = make_html(output, spec)
    (output / "README.txt").write_text((HERE / "README_hawk.txt").read_text(encoding="utf-8"), encoding="utf-8")
    source_dir = output / "source"
    source_dir.mkdir(exist_ok=True)
    for name in ("draw_hawk.py", "package_hawk.py", "animation_spec.json", "README_hawk.txt",
                 "generation_notes.txt", "generation_notes.json", "native_art_validation.json", "pose_invariants.json"):
        source, target = HERE / name, source_dir / name
        if source.is_file() and source.resolve() != target.resolve():
            shutil.copy2(source, target)
    concept = next((path for path in (HERE / "hawk_concept.png", HERE / "crag_hawk_concept.png", HERE / "concept.png") if path.is_file()), None)
    if concept and concept.resolve() != (source_dir / "concept.png").resolve():
        shutil.copy2(concept, source_dir / "concept.png")
    (source_dir / "requirements.txt").write_text("Pillow>=10.1\n", encoding="utf-8")
    manifest = {"character": "Crag Hawk", "native_frame_size": [W, H], "pose_count": 12,
        "native_frame_count": 12, "animation_count": 5, "atlas": spec["atlas"]["image"],
        "indexed_atlas": spec["indexed_source"]["image"], "palette": "palette.json",
        "metadata": "animation_spec.json", "validation": "validation.json", "previews": previews,
        "gif_previews": gifs, "interactive_preview": html_name,
        "preview_notes": {
            "png": "Contact sheet 10×; perched preview 18×. Nearest-neighbor display only.",
            "gif": f"Native colors are exact. Timings and review repeat counts come from animation_spec.json. Flight totals {gifs['fly']['total_duration_ms']} ms; dive uses {gifs['dive']['review_cycle_repeats']} cycles totaling {gifs['dive']['total_duration_ms']} ms; perched totals {gifs['perched']['total_duration_ms']} ms and asleep {gifs['sleep']['total_duration_ms']} ms. Cumulative centisecond rounding preserves each timed pose's average native exposure. Wind-up and the final fly_01 reset hold are review-only. The combined review totals {gifs['wind_up_dive_review']['total_duration_ms']} ms and does not prescribe tell duration, world motion or AI.",
            "viewer": f"All five states, integer zoom, optional pixel grid, stepping and preview speed. Wind-up uses the labelled inspection pace then holds its final pose; actual tell progression and entry into dive are external. Dive displays its adjustable {spec['animations']['dive']['durations_ticks'][0]}-tick default. Native timed loops retain their 60 Hz timing. No movement or gameplay behavior is implemented."},
        "editable_source_files": sorted(path.relative_to(output).as_posix() for path in source_dir.iterdir() if path.is_file()),
        "rebuild": "Install source/requirements.txt, then run python source/package_hawk.py. Output defaults to this existing package directory and the ZIP is saved beside it."}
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
        output / previews["native_perched"], output / previews["contact"], output / previews["perched"],
        output / html_name, output / "animation_spec.json", output / "palette.json",
        *[output / entry["file"] for entry in gifs.values()]]
    if len(standalone) != 15 or any(not path.is_file() for path in standalone):
        raise RuntimeError("Expected fifteen standalone deliverables including six GIFs and the ZIP")
    return {"status": "pass", "output": str(output), "zip": str(zip_path), "zip_file_count": file_count,
            "zip_size_bytes": zip_path.stat().st_size, "native_frame_count": 12,
            "unique_poses": 12, "previews": previews, "interactive_preview": html_name,
            "standalone_delivery_files": [str(path) for path in standalone]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--zip", dest="zip_path", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    zip_path = (args.zip_path or output.parent / "crag_hawk_20x15_assets.zip").resolve()
    print(json.dumps(build(output, zip_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
