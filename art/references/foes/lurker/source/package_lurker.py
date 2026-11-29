#!/usr/bin/env python3
"""Build the native Moss Lurker sprite and animation reference pack."""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile
from PIL import Image, ImageColor, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = HERE.parent if HERE.name == "source" else HERE.parent / "moss_lurker"
COUNTS = {"idle":2,"walk":4,"wind_up":1,"charge":4,"recover":1,"sleep":1,"leap":1}
SLOTS = {"outline":1,"shadow":2,"body":3,"belly":4,"moss":5,"eye":6,"spike":7}
BG, PANEL, PANEL_ALT = "#202921", "#344035", "#39473b"
TEXT, MUTED, ACCENT = "#ece8d6", "#bac7ae", "#c6db8a"
PHASE_LABELS = {"idle_01":"Idle A", "idle_02":"Idle B", "wind_up_01":"Wind-up",
    "recover_01":"Recover", "sleep_01":"Sleep", "leap_01":"Leap",
    **{f"walk_{i + 1:02}":f"Walk {chr(65 + i)}" for i in range(4)},
    **{f"charge_{i + 1:02}":f"Charge {chr(65 + i)}" for i in range(4)}}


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

def recolor_indices(indexed, palette):
    lookup = {0: (0, 0, 0, 0)}
    lookup.update({index: (*ImageColor.getrgb(palette[slot]), 255) for slot, index in SLOTS.items()})
    rgba = Image.new("RGBA", indexed.size)
    rgba.putdata([lookup[index] for index in pixels(indexed)])
    return rgba

def make_gif(output, animation, sequence, exact_durations, frames, records, review=False):
    durations = rounded_gif_durations(exact_durations)
    scale, sx, sy, size = 12, 32, 78, (364, 296)
    box = (sx, sy, sx + 300, sy + 168)
    pages = []
    title = "Slam review" if review else f"Moss lurker · {animation}"
    for name in sequence:
        page = Image.new("RGB", size, BG)
        d = ImageDraw.Draw(page)
        d.text((18, 14), title, font=font(17, True), fill=TEXT)
        subtitle = "Timing and holds for review only" if review else "180 ms per pose · preview only" if animation == "walk" else "4 ticks per pose · 60 Hz" if animation == "charge" else "25 × 14 native · 12× preview"
        d.text((18, 43), subtitle, font=font(12), fill=ACCENT)
        checker(page, box, 24)
        draw_sprite(page, frames[name], sx, sy, scale)
        caption = PHASE_LABELS[name]
        if review and name in ("wind_up_01", "leap_01"):
            caption += " · " + ("400" if name == "wind_up_01" else "500") + " ms review hold"
        d.text((18, 268), caption, font=font(13), fill=MUTED)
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
    target = output / "previews" / f"moss_lurker_{animation}.gif"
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
            "movement_timing_is_preview_only": animation == "walk", "review_sequence": review, "native_colors_preserved": True}


def png_previews(output, frames, spec):
    records = {record["name"]: record for record in spec["frames"]}
    order = [["idle_01", "idle_02", "wind_up_01", "recover_01", "sleep_01"],
             ["walk_01", "walk_02", "walk_03", "walk_04", "leap_01"],
             ["charge_01", "charge_02", "charge_03", "charge_04", None]]
    contact = Image.new("RGB", (1152, 676), BG)
    d = ImageDraw.Draw(contact)
    d.text((24, 20), "MOSS LURKER", font=font(27, True), fill=TEXT)
    d.text((24, 60), "25 × 14 native  ·  14 poses  ·  seven-color palette  ·  7× view", font=font(15), fill=MUTED)
    for row, names in enumerate(order):
        y = 105 + row * 176
        for col, name in enumerate(names):
            if not name:
                continue
            x = 24 + col * 224
            d.rounded_rectangle((x, y, x + 207, y + 159), radius=10, fill=PANEL)
            d.text((x + 12, y + 10), PHASE_LABELS[name], font=font(14, True), fill=TEXT)
            checker(contact, (x + 16, y + 39, x + 191, y + 137), 14)
            draw_sprite(contact, frames[name], x + 16, y + 39, 7)
            d.text((x + 12, y + 142), name, font=font(11), fill=MUTED)
    d.text((24, 649), "Native PNGs are transparent. Leap is a held airborne pose; the game supplies flight and landing.", font=font(11), fill=MUTED)
    contact_name = "moss_lurker_animation_preview.png"
    contact.save(output / contact_name)
    idle = Image.new("RGB", (414, 326), BG)
    d = ImageDraw.Draw(idle)
    d.text((24, 18), "MOSS LURKER", font=font(25, True), fill=TEXT)
    d.text((24, 54), "Native 25 × 14  /  shown at 14×", font=font(14), fill=MUTED)
    checker(idle, (32, 90, 382, 286), 28)
    draw_sprite(idle, frames["idle_01"], 32, 90, 14)
    idle_name = "moss_lurker_idle_preview.png"
    idle.save(output / idle_name)
    frames["idle_01"].save(output / spec["asset_patterns"]["native_idle"])
    return {"contact": contact_name, "idle": idle_name, "native_idle": spec["asset_patterns"]["native_idle"]}


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Moss Lurker · Animation preview</title>
<style>
:root{color-scheme:dark;--bg:#202921;--panel:#344035;--line:#526050;--text:#ece8d6;--muted:#bac7ae;--accent:#c6db8a}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1000px;margin:0 auto;padding:32px 24px}.eyebrow{color:var(--accent);text-transform:uppercase;letter-spacing:.17em;font-size:11px;font-weight:700}h1{font-size:38px;line-height:1.2;margin:8px 0 10px}p{color:var(--muted);margin:0 0 24px}.head{display:flex;justify-content:space-between;gap:20px;align-items:center}.badge{border:1px solid var(--line);border-radius:99px;padding:8px 13px;color:var(--accent);white-space:nowrap;font-size:12px}.card{border:1px solid var(--line);border-radius:16px;overflow:hidden;background:var(--panel)}.controls{display:flex;gap:12px;align-items:end;flex-wrap:wrap;padding:18px;border-bottom:1px solid var(--line)}label{font-size:12px;color:var(--muted);display:grid;gap:5px}.wide{flex:1;min-width:135px}button,select,a.action{font:inherit;min-height:38px;padding:8px 12px;border:1px solid #64715d;border-radius:8px;color:var(--text);background:#394637;cursor:pointer;text-decoration:none}button:hover,a.action:hover{background:#485641}button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.primary{background:var(--accent);color:#21301f;font-weight:700;border-color:var(--accent)}.primary:hover{background:#dce7bd}.stage-scroll{overflow:auto;background:#252f30;max-height:550px}.stage-inner{width:max-content;min-width:100%;display:flex;justify-content:center;align-items:center;min-height:300px;padding:42px}.stage{position:relative;line-height:0;border-bottom:1px solid #77816b;background:#303b3a;background-image:conic-gradient(#35403e 25%,transparent 0 50%,#35403e 0 75%,transparent 0);background-size:32px 32px}.stage.grid::after{content:"";position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(to right,#dce7bd30 1px,transparent 1px),linear-gradient(to bottom,#dce7bd30 1px,transparent 1px);background-size:var(--pixel) var(--pixel)}canvas{display:block;image-rendering:pixelated;image-rendering:crisp-edges}.details{padding:18px;border-top:1px solid var(--line)}.frame-row{display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}.frame-title{font-weight:700}.timing{font-size:13px;color:var(--accent);font-variant-numeric:tabular-nums}.timeline{display:flex;align-items:center;gap:12px;margin:13px 0}.timeline input{flex:1;accent-color:var(--accent)}output{min-width:42px;font-size:12px;color:var(--muted);text-align:right}.note{min-height:40px;color:var(--muted);font-size:13px}.lower{display:flex;gap:15px;align-items:center;flex-wrap:wrap;margin-top:18px}.check{display:flex;gap:7px;align-items:center;font-size:13px}.check input{accent-color:var(--accent)}.foot{font-size:12px;margin-top:18px;max-width:780px}.downloads{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}.action{font-size:12px!important;display:inline-flex;align-items:center}@media(max-width:600px){main{padding:24px 14px}.head{display:block}.badge{display:inline-block;margin:0 0 20px}h1{font-size:32px}.controls{padding:15px;gap:10px}.stage-inner{padding:25px;min-height:280px}.details{padding:15px}}
</style></head><body><main>
<div class="head"><div><div class="eyebrow">Wisp Forge · Forest enemy</div><h1>Moss Lurker</h1><p>Inspect the native poses and charge cycle.</p></div><div class="badge">25 × 14 native · 14 poses</div></div>
<section class="card" aria-label="Lurker animation viewer">
<div class="controls"><label class="wide">Animation<select id="animation"></select></label><button id="play" class="primary">Pause</button><button id="replay">Replay</button><button id="previous" aria-label="Previous pose">←</button><button id="next" aria-label="Next pose">→</button></div>
<div class="stage-scroll"><div class="stage-inner"><div class="stage" id="stage"><canvas id="sprite" width="25" height="14" aria-label="Native lurker animation"></canvas></div></div></div>
<div class="details"><div class="frame-row"><div class="frame-title" id="frameName"></div><div class="timing" id="timing"></div></div><div class="timeline"><input type="range" id="frame" min="0" max="1" value="0" step="1" aria-label="Animation pose"><output id="count">1 / 2</output></div><div class="note" id="note"></div></div></section>
<div class="lower"><label>Zoom<select id="zoom"><option value="4">4×</option><option value="8">8×</option><option value="12" selected>12×</option><option value="16">16×</option><option value="24">24×</option></select></label><label>Playback speed<select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label><label class="check"><input id="grid" type="checkbox">Pixel grid</label></div>
<div class="downloads"><a class="action" id="downloadAtlas" download>Download native atlas</a><a class="action" id="downloadMetadata" download="animation_spec.json">Download metadata</a></div>
<p class="foot">Idle, charge and recovery use the metadata’s 60 Hz tick timing. Walk playback is a preview; the game selects its poses from movement phase. Wind-up, sleep and leap are held states. The game supplies leap flight and landing. Native images are transparent, with no warning tint or hit effects baked in.</p>
</main><script id="lurker-data" type="application/json">__DATA__</script><script>
"use strict";
const DATA=JSON.parse(document.getElementById("lurker-data").textContent),SPEC=DATA.spec;
const HZ=SPEC.timebase.simulation_ticks_per_second;
const RECORDS=Object.fromEntries(SPEC.frames.map(record=>[record.name,record]));
const $=id=>document.getElementById(id);
const canvas=$("sprite"),ctx=canvas.getContext("2d"),atlas=new Image();
const state={animation:"idle",index:0,elapsed:0,playing:true,complete:false,scale:12,speed:1,ready:false};
const labels={idle:"Idle",walk:"Walk",wind_up:"Wind-up",charge:"Charge",recover:"Recover",sleep:"Sleep",leap:"Leap"};
function currentAnimation(){return SPEC.animations[state.animation];}
function duration(){const a=currentAnimation();return a.playback_type==="movement_phase"?a.preview_profiles.default.durations_ms[state.index]:a.durations_ticks[state.index]===null?null:a.durations_ticks[state.index]*1000/HZ;}
function selectAnimation(name){state.animation=name;state.index=0;state.elapsed=0;state.playing=true;state.complete=false;draw();}
function step(delta){const count=currentAnimation().sequence.length;state.index=(state.index+delta+count)%count;state.elapsed=0;state.playing=false;state.complete=false;draw();}
function advance(dt){if(!state.playing||state.complete||dt<=0||!Number.isFinite(dt))return;state.elapsed+=dt*state.speed;let guard=0;while(guard++<1000){const d=duration();if(d===null){state.elapsed=0;return;}if(state.elapsed+1e-8<d)return;state.elapsed=Math.max(0,state.elapsed-d);const a=currentAnimation();if(state.index+1<a.sequence.length)state.index++;else if(a.loop)state.index=0;else{state.elapsed=0;state.complete=true;state.playing=false;return;}}}
function draw(){const a=currentAnimation(),name=a.sequence[state.index],r=RECORDS[name],rect=r.rect;ctx.clearRect(0,0,25,14);ctx.imageSmoothingEnabled=false;if(state.ready)ctx.drawImage(atlas,rect.x,rect.y,rect.w,rect.h,0,0,25,14);canvas.style.width=(25*state.scale)+"px";canvas.style.height=(14*state.scale)+"px";$("stage").style.setProperty("--pixel",state.scale+"px");$("stage").classList.toggle("grid",$("grid").checked);$("frameName").textContent=name+" · "+r.phase;const d=duration();$("timing").textContent=a.playback_type==="movement_phase"?d+" ms per pose · preview only":d===null?"Held pose":a.durations_ticks[state.index]+" ticks · "+d.toFixed(2)+" ms";$("frame").max=String(a.sequence.length-1);$("frame").value=String(state.index);$("count").textContent=(state.index+1)+" / "+a.sequence.length;$("play").textContent=state.complete?"Replay":state.playing?"Pause":"Play";let note=a.playback_type==="movement_phase"?"Preview pace only. The game drives walk poses from its locomotion phase.":d===null?"This pose holds until the game changes state.":a.loop?"Loops at the native tick rate; playback speed only changes this preview.":"Recovery lasts 15 ticks, then returns to idle in the game. This viewer holds the final pose for inspection.";if(state.animation==="leap")note="Held airborne pose. The game supplies flight motion and switches to recovery on landing.";if(state.animation==="wind_up")note="The game holds this warning pose, then chooses a charge or a leap.";if(state.complete)note+=" Use Replay to view it again.";$("note").textContent=note;}
$("animation").innerHTML=SPEC.row_order.map(key=>'<option value="'+key+'">'+labels[key]+'</option>').join("");
$("animation").addEventListener("change",()=>selectAnimation($("animation").value));$("play").addEventListener("click",()=>{if(state.complete)selectAnimation(state.animation);else{state.playing=!state.playing;draw();}});$("replay").addEventListener("click",()=>selectAnimation(state.animation));$("previous").addEventListener("click",()=>step(-1));$("next").addEventListener("click",()=>step(1));$("frame").addEventListener("input",()=>{state.index=Number($("frame").value);state.elapsed=0;state.playing=false;state.complete=false;draw();});$("zoom").addEventListener("change",()=>{state.scale=Number($("zoom").value);draw();});$("speed").addEventListener("change",()=>{state.speed=Number($("speed").value);});$("grid").addEventListener("change",draw);
$("downloadAtlas").href=DATA.atlas;$("downloadAtlas").download="moss_lurker_sheet_100x98.png";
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
    import draw_lurker as renderer
    spec = json.loads((HERE / "animation_spec.json").read_text(encoding="utf-8"))
    W, H = renderer.W, renderer.H
    if (W, H) != (25, 14) or spec["frame_size"] != [25, 14]:
        raise ValueError("Expected native 25×14 lurker cells")
    if list(renderer.ANIMATIONS.items()) != list(COUNTS.items()) or spec["row_order"] != list(COUNTS):
        raise ValueError("Renderer and metadata animation rows disagree")
    if len(spec["frames"]) != 14 or spec["atlas"]["size"] != [100, 98]:
        raise ValueError("Expected fourteen poses in a 100×98 atlas")
    expected_unused = [{"row": row, "column": col}
        for row, count in enumerate(COUNTS.values()) for col in range(count, 4)]
    if spec["unused_cells"] != expected_unused or len(expected_unused) != 14:
        raise ValueError("Expected exactly fourteen unused atlas cells")
    if renderer.SLOTS != SLOTS or renderer.PALETTE != spec["palette"]:
        raise ValueError("Renderer and metadata palette/semantic slots disagree")
    hz = spec["timebase"]["simulation_ticks_per_second"]
    if hz != 60:
        raise ValueError("Expected a 60 Hz simulation timebase")
    overscan_padding = min(16, getattr(renderer, "MARGIN", 16))
    output.mkdir(parents=True, exist_ok=True)
    records = {record["name"]: record for record in spec["frames"]}
    frames, index_frames, errors = {}, {}, []
    atlas, index_atlas = Image.new("RGBA", (100, 98)), Image.new("L", (100, 98), 0)
    report = {"status": "pending", "native_frame_size": [W, H], "native_frame_count": 14,
              "atlas_size": [100, 98], "frames": {}, "indexed_mode": "L",
              "palette_ids": {"transparent": 0, **SLOTS}, "overscan_padding": overscan_padding}
    for animation, count in COUNTS.items():
        anim = spec["animations"][animation]
        if anim["frame_count"] != count or len(anim["sequence"]) != count:
            raise ValueError(f"Wrong number of poses in {animation}")
        strip = Image.new("RGBA", (W * count, H))
        for phase, name in enumerate(anim["sequence"]):
            record = records[name]
            rect = {"x": phase * W, "y": anim["row"] * H, "w": W, "h": H}
            if record["rect"] != rect or record["origin"] != [12, 14]:
                errors.append(f"{name}: inconsistent rectangle or origin")
            idx = renderer.render_indexed(animation, phase, padding=0)
            if idx.mode != "L" or idx.size != (W, H):
                raise ValueError(f"{name}: expected 25×14 grayscale semantic IDs")
            values = sorted(set(idx.tobytes()))
            if not set(values).issubset(set(range(8))) or not idx.getbbox():
                errors.append(f"{name}: invalid palette IDs or empty frame")
            components = component_sizes(idx)
            if len(components) != 1:
                errors.append(f"{name}: detached silhouette component")
            bounds = idx.getbbox()
            if animation != "leap" and bounds and bounds[3] != H:
                errors.append(f"{name}: grounded pose does not reach row 13")
            if animation == "leap" and bounds and bounds[3] != H - 2:
                errors.append(f"{name}: expected two transparent rows below the airborne pose")
            pose = renderer.pose_data(animation, phase)
            spikes = pose["spikes"]
            spike_pixels = {(x, y) for y in range(H) for x in range(W)
                            if idx.getpixel((x, y)) == SLOTS["spike"]}
            expected_spikes = {(x, y) for x, tip, base in spikes for y in range(tip, base)}
            spike_components = component_sizes(idx.point(lambda value: 255 if value == SLOTS["spike"] else 0))
            spike_cores_match = (len(spikes) == 3 and len({x for x, _, _ in spikes}) == 3
                and len(spike_components) == 3 and expected_spikes.issubset(spike_pixels)
                and all(any(abs(px - x) <= 1 and tip <= py < base for x, tip, base in spikes)
                        for px, py in spike_pixels))
            if not spike_cores_match:
                errors.append(f"{name}: three declared spike cores do not match the native pixels")
            eye_pixels = {(x, y) for y in range(H) for x in range(W)
                          if idx.getpixel((x, y)) == SLOTS["eye"]}
            if eye_pixels != set(map(tuple, pose["eye_pixels"])):
                errors.append(f"{name}: open eye pixels differ from the pose anchors")
            if animation == "sleep":
                if eye_pixels or len(pose["closed_eye_pixels"]) != 2 or any(
                    idx.getpixel(tuple(point)) != SLOTS["shadow"] for point in pose["closed_eye_pixels"]):
                    errors.append(f"{name}: sleeping eyes must use two closed shadow pixels")
            elif len(eye_pixels) != 2 or pose["closed_eye_pixels"]:
                errors.append(f"{name}: awake pose must retain its two connected eye pixels")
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
                raise ValueError(f"{name}: expected RGBA 25×14")
            alpha = im.getchannel("A")
            alpha_values = sorted(set(alpha.tobytes()))
            roundtrip = recolor_indices(idx, renderer.PALETTE)
            matches = im.tobytes() == roundtrip.tobytes()
            mask_matches = alpha.tobytes() == bytes(255 if value else 0 for value in idx.tobytes())
            color_count = len({(r, g, b) for r, g, b, a in pixels(im) if a})
            if not set(alpha_values).issubset({0, 255}) or not mask_matches or not matches or color_count > 7:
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
                "spike_core_anchors": spikes, "spike_core_component_sizes": spike_components,
                "spike_cores_match": spike_cores_match,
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
        if saved_atlas.size != (100, 98) or saved_atlas.mode != "RGBA" or saved_atlas.tobytes() != exact_atlas.tobytes():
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
    if report["unique_indexed_pose_count"] != 14 or report["unique_rgba_pose_count"] != 14:
        errors.append("Expected fourteen distinct poses")
    report["status"] = "pass" if not errors else "fail"
    report["errors"] = errors
    report["checks"] = ["14 native 25×14 RGBA frames with binary alpha and at most seven opaque colors",
        "14 distinct indexed poses", "Exact seven-slot indexed recolor for every frame and full atlas",
        "One connected silhouette per pose", "Grounded states align to row 13; leap has two clear rows below",
        "Three attached spike cores in every pose; sleep has closed shadow eyes", "No overscan clipping",
        "Exact saved frame, strip and atlas pixels", "100×98 atlases and fourteen empty padding cells"]
    write_json(output / "validation.json", report)
    if errors:
        raise RuntimeError("Moss Lurker validation failed:\n" + "\n".join(errors))
    write_json(output / "animation_spec.json", spec)
    write_json(output / "palette.json", renderer.PALETTE)
    previews = png_previews(output, frames, spec)
    gifs = {}
    for animation in ("idle", "walk", "charge"):
        anim = spec["animations"][animation]
        sequence = anim["sequence"][:]
        if anim["playback_type"] == "movement_phase":
            durations = [Fraction(value) for value in anim["preview_profiles"]["default"]["durations_ms"]]
        else:
            durations = [Fraction(ticks * 1000, hz) for ticks in anim["durations_ticks"]]
        if animation == "charge":
            sequence *= 3
            durations *= 3
        gifs[animation] = make_gif(output, animation, sequence, durations, frames, records)
    slam_sequence = ["wind_up_01", "leap_01", "recover_01", "idle_01"]
    slam_durations = [Fraction(400), Fraction(500), Fraction(15 * 1000, hz), Fraction(30 * 1000, hz)]
    gifs["slam_review"] = make_gif(output, "slam_review", slam_sequence, slam_durations, frames, records, review=True)
    for name in spec["animations"]["charge"]["sequence"]:
        total = sum(duration for pose, duration in zip(gifs["charge"]["sequence"], gifs["charge"]["durations_ms"]) if pose == name)
        if total != 200:
            raise RuntimeError(f"charge/{name}: GIF average differs from four native ticks")
    if gifs["charge"]["total_duration_ms"] != 800 or gifs["slam_review"]["total_duration_ms"] != 1650:
        raise RuntimeError("Unexpected charge or slam-review GIF total")
    html_name = make_html(output, spec)
    (output / "README.txt").write_text((HERE / "README_lurker.txt").read_text(encoding="utf-8"), encoding="utf-8")
    source_dir = output / "source"
    source_dir.mkdir(exist_ok=True)
    for name in ("draw_lurker.py", "package_lurker.py", "animation_spec.json", "README_lurker.txt",
                 "generation_notes.txt", "generation_notes.json", "native_art_validation.json", "pose_invariants.json"):
        source, target = HERE / name, source_dir / name
        if source.is_file() and source.resolve() != target.resolve():
            shutil.copy2(source, target)
    concept = next((path for path in (HERE / "lurker_concept.png", HERE / "moss_lurker_concept.png", HERE / "concept.png") if path.is_file()), None)
    if concept and concept.resolve() != (source_dir / "concept.png").resolve():
        shutil.copy2(concept, source_dir / "concept.png")
    (source_dir / "requirements.txt").write_text("Pillow>=10.1\n", encoding="utf-8")
    manifest = {"character": "Moss Lurker", "native_frame_size": [W, H], "pose_count": 14,
        "native_frame_count": 14, "animation_count": 7, "atlas": spec["atlas"]["image"],
        "indexed_atlas": spec["indexed_source"]["image"], "palette": "palette.json",
        "metadata": "animation_spec.json", "validation": "validation.json", "previews": previews,
        "gif_previews": gifs, "interactive_preview": html_name,
        "preview_notes": {
            "png": "Contact sheet 7×; idle preview 14×. Nearest-neighbor display only.",
            "gif": "Native colors are exact. Charge repeats three cycles with cumulative centisecond rounding, total 800 ms, preserving each pose’s average four-tick exposure. Walk 180 ms per pose is review-only. The slam review displays wind-up for 400 ms, leap for 500 ms, recovery for 250 ms and idle for 500 ms; total 1650 ms. The finite wind-up and leap display holds do not change game metadata or prescribe flight motion.",
            "viewer": "All seven states, integer zoom, optional pixel grid, stepping and preview speed. Walk uses explicitly labelled preview pacing. Wind-up, sleep and leap hold indefinitely. Recover stops after 15 ticks and stays visible for inspection; the metadata’s recover-to-idle transition remains unchanged. No movement or gameplay behavior is implemented."},
        "editable_source_files": sorted(path.relative_to(output).as_posix() for path in source_dir.iterdir() if path.is_file()),
        "rebuild": "Install source/requirements.txt, then run python source/package_lurker.py. Output defaults to this existing package directory and the ZIP is saved beside it."}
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
    return {"status": "pass", "output": str(output), "zip": str(zip_path), "zip_file_count": file_count,
            "zip_size_bytes": zip_path.stat().st_size, "native_frame_count": 14,
            "unique_poses": 14, "previews": previews, "interactive_preview": html_name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--zip", dest="zip_path", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    zip_path = (args.zip_path or output.parent / "moss_lurker_25x14_assets.zip").resolve()
    print(json.dumps(build(output, zip_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
