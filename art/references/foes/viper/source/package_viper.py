#!/usr/bin/env python3
"""Build the native Vine Viper art pack with exact simulation-tick metadata."""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys
import zipfile

from PIL import Image, ImageColor, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = HERE.parent if HERE.name == "source" else HERE.parent / "vine_viper"
COUNTS = {"idle":2,"crawl":4,"wind_up":2,"lunge":1,"spit":1,"sleep":1,"recover":1,"swallow":1}
BG, PANEL, PANEL_ALT = "#1c2425", "#293436", "#2d393b"
TEXT, MUTED, ACCENT = "#efe4c4", "#b4c1b8", "#b6ce83"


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

def component_sizes(alpha):
    points = {(x, y) for y in range(alpha.height) for x in range(alpha.width) if alpha.getpixel((x, y))}
    result = []
    while points:
        stack, count = [points.pop()], 0
        while stack:
            x, y = stack.pop()
            count += 1
            for point in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if point in points:
                    points.remove(point)
                    stack.append(point)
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


def make_gif(output, key, title, exposures, frames, records, note):
    """Create a review GIF without quantizing any native sprite colors."""
    # An exposure is (native pose ID, exact milliseconds, optional caption).
    merged = []
    for name, duration, caption in exposures:
        caption = caption or records[name]["phase"]
        if merged and merged[-1][0] == name and merged[-1][2] == caption:
            old = merged[-1]
            merged[-1] = (name, old[1] + Fraction(duration), caption)
        else:
            merged.append((name, Fraction(duration), caption))
    exact_ms = [item[1] for item in merged]
    durations = rounded_gif_durations(exact_ms)
    scale, sx, sy, size = 12, 32, 82, (352, 336)
    box = (sx, sy, sx + 288, sy + 192)
    pages = []
    for name, duration, caption in merged:
        page = Image.new("RGB", size, BG)
        d = ImageDraw.Draw(page)
        d.text((20, 16), title, font=font(18, True), fill=TEXT)
        d.text((20, 46), "VINE VIPER  /  24 × 16 NATIVE", font=font(12), fill=ACCENT)
        checker(page, box, 24)
        draw_sprite(page, frames[name], sx, sy, scale)
        d.line((sx, sy + 192, sx + 287, sy + 192), fill="#566658")
        d.text((20, 290), caption, font=font(13), fill=MUTED)
        d.text((20, 312), "12× preview · source PNGs are native size", font=font(10), fill=MUTED)
        pages.append(page)
    sample = Image.new("RGB", (size[0], size[1] * len(pages)))
    for index, page in enumerate(pages):
        sample.paste(page, (0, index * size[1]))
    adaptive = sample.quantize(colors=256, method=Image.Quantize.MEDIANCUT).getpalette()
    exact_colors = {(r, g, b) for name, _, _ in merged for r, g, b, a in pixels(frames[name]) if a}
    exact_colors.update(ImageColor.getrgb(color) for color in (BG, PANEL, PANEL_ALT, TEXT, MUTED, ACCENT, "#566658"))
    if len(exact_colors) > 256:
        raise ValueError("GIF native art colors exceed palette capacity")
    colors = sorted(exact_colors)
    for offset in range(0, len(adaptive), 3):
        color = tuple(adaptive[offset:offset + 3])
        if color not in colors and len(colors) < 256:
            colors.append(color)
    colors += [(0, 0, 0)] * (256 - len(colors))
    palette = Image.new("P", (1, 1))
    palette.putpalette([channel for color in colors for channel in color])
    indices = {color: index for index, color in enumerate(colors)}
    indexed = [page.quantize(palette=palette, dither=Image.Dither.NONE) for page in pages]
    # Explicit indices avoid approximate lookup in Pillow's palette cache.
    for index, page in enumerate(pages):
        src, dst = page.load(), indexed[index].load()
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                dst[x, y] = indices[src[x, y]]
    target = output / "previews" / f"vine_viper_{key}.gif"
    target.parent.mkdir(exist_ok=True)
    indexed[0].save(target, save_all=True, append_images=indexed[1:], duration=durations,
                    loop=0, disposal=2, optimize=False)
    with Image.open(target) as check:
        if check.n_frames != len(pages):
            raise RuntimeError(f"GIF frame count mismatch: {key}")
        saved_durations = []
        for index in range(check.n_frames):
            check.seek(index)
            saved_durations.append(check.info.get("duration", 0))
            if check.convert("RGB").crop(box).tobytes() != pages[index].crop(box).tobytes():
                raise RuntimeError(f"GIF native sprite colors changed: {key} frame {index}")
        if saved_durations != durations:
            raise RuntimeError(f"GIF timings changed: {key}")
    per_pose = {}
    for (name, exact, _), actual in zip(merged, durations):
        item = per_pose.setdefault(name, {"exact_total_ms": Fraction(0), "gif_total_ms": 0, "exposure_count": 0})
        item["exact_total_ms"] += exact
        item["gif_total_ms"] += actual
        item["exposure_count"] += 1
    for item in per_pose.values():
        item["exact_total_ms"] = str(item["exact_total_ms"])
    return {
        "file": target.relative_to(output).as_posix(), "sequence": [item[0] for item in merged],
        "gif_frame_count": len(merged), "frame_durations_ms": durations,
        "exact_exposure_ms_fractions": [str(value) for value in exact_ms],
        "total_duration_ms": sum(durations), "exact_total_ms_fraction": str(sum(exact_ms)),
        "per_pose_timing": per_pose, "native_sprite_colors_preserved": True,
        "static_held_pose": len(merged) == 1, "loops_for_review": len(merged) > 1, "note": note,
    }


def png_previews(output, frames, spec):
    records = {record["name"]: record for record in spec["frames"]}
    order = [
        ["idle_01", "idle_02", "sleep_01", "recover_01", "swallow_01"],
        ["crawl_01", "crawl_02", "crawl_03", "crawl_04", None],
        ["wind_up_01", "wind_up_02", "lunge_01", "spit_01", None],
    ]
    width, margin, cell_w, cell_h, gap = 1224, 24, 224, 198, 14
    contact = Image.new("RGB", (width, 768), BG)
    d = ImageDraw.Draw(contact)
    d.text((margin, 22), "VINE VIPER", font=font(27, True), fill=TEXT)
    d.text((margin, 61), "13 native poses  ·  24 × 16 pixels  ·  right-facing  ·  8× view", font=font(15), fill=MUTED)
    for row, names in enumerate(order):
        y = 104 + row * (cell_h + gap)
        for col, name in enumerate(names):
            if name is None:
                continue
            x = margin + col * (cell_w + gap)
            d.rounded_rectangle((x, y, x + cell_w - 1, y + cell_h - 1), radius=10, fill=PANEL)
            checker(contact, (x + 16, y + 12, x + 208, y + 140), 16)
            draw_sprite(contact, frames[name], x + 16, y + 12, 8)
            d.text((x + 14, y + 151), records[name]["phase"], font=font(15, True), fill=TEXT)
            d.text((x + 14, y + 175), name, font=font(11), fill=MUTED)
    d.text((margin, 749), "Crawl keeps the head level. Source PNGs are transparent and drawn at their native size.", font=font(11), fill=MUTED)
    contact_name = "vine_viper_animation_preview.png"
    contact.save(output / contact_name)
    idle = Image.new("RGB", (544, 446), BG)
    d = ImageDraw.Draw(idle)
    d.text((24, 18), "VINE VIPER", font=font(24, True), fill=TEXT)
    d.text((24, 54), "Native 24 × 16  /  shown at 20×", font=font(14), fill=MUTED)
    checker(idle, (32, 90, 512, 410), 40)
    draw_sprite(idle, frames["idle_01"], 32, 90, 20)
    idle_name = "vine_viper_idle_preview.png"
    idle.save(output / idle_name)
    frames["idle_01"].save(output / spec["asset_patterns"]["native_idle"])
    return {"contact": contact_name, "idle": idle_name, "native_idle": spec["asset_patterns"]["native_idle"]}


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vine Viper · Native animation preview</title>
<style>
:root{color-scheme:dark;--bg:#172122;--panel:#222e2e;--line:#42534b;--text:#efe4c4;--muted:#b4c1b8;--accent:#b6ce83}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1040px;margin:0 auto;padding:32px 24px 40px}.eyebrow{color:var(--accent);text-transform:uppercase;letter-spacing:.18em;font-size:11px;font-weight:750}h1{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:9px 0 10px}p{color:var(--muted);margin:0 0 22px}.top{display:flex;justify-content:space-between;gap:20px;align-items:flex-end}.badge{white-space:nowrap;border:1px solid var(--line);border-radius:99px;padding:8px 13px;color:var(--accent);font-size:12px;margin-bottom:22px}.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden}.controls{padding:18px 20px;display:flex;gap:12px;flex-wrap:wrap;align-items:end;border-bottom:1px solid var(--line)}label{display:grid;gap:5px;color:var(--muted);font-size:12px}.anim{flex:1;min-width:170px}.zoom{min-width:135px}button,select,a.action{font:inherit;min-height:39px;border:1px solid #54634f;border-radius:8px;color:var(--text);background:#2c3a33;padding:8px 12px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}select{width:100%}button:hover,a.action:hover{background:#3c4b3c}button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.primary{background:#b6ce83;color:#1a2a1c;border-color:#b6ce83;font-weight:650}.primary:hover{background:#ccdfa7}.stage-scroll{overflow:auto;background:#1b2525;max-height:570px}.stage-inner{width:max-content;min-width:100%;min-height:348px;padding:40px;display:flex;align-items:center;justify-content:center}.pixel-stage{background-color:#293436;background-image:conic-gradient(#2d393b 25%,transparent 0 50%,#2d393b 0 75%,transparent 0);background-size:32px 32px;border-bottom:1px solid #64715c;line-height:0}canvas{image-rendering:pixelated;image-rendering:crisp-edges;display:block}.inspector{padding:18px 20px;border-top:1px solid var(--line)}.frame-row{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap}.frame-title{font-weight:700}.time{font-variant-numeric:tabular-nums;color:var(--accent);font-size:13px}.timeline{display:flex;gap:12px;align-items:center;margin:14px 0 8px}.timeline input{flex:1;accent-color:var(--accent)}.timeline output{min-width:50px;text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;font-size:12px}.note{color:var(--muted);font-size:13px;min-height:40px}.review{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:20px}.review span{color:var(--muted);font-size:12px;margin-right:4px}.footer{margin-top:21px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}.footer .action{font-size:12px}.footnote{font-size:12px;margin-top:16px;max-width:760px}.hidden{display:none}@media(max-width:600px){main{padding:22px 14px}.top{display:block}.badge{display:inline-block;margin-bottom:18px}.controls{padding:16px}.stage-inner{padding:24px;min-height:280px}.inspector{padding:16px}}
</style>
</head>
<body><main>
<div class="top"><div><div class="eyebrow">Wisp Forge · Jungle predator</div><h1>Vine Viper</h1><p>Inspect the native poses, timing and body wave.</p></div><div class="badge">24 × 16 native · 13 poses</div></div>
<section class="card" aria-label="Animation viewer">
<div class="controls"><label class="anim">Animation<select id="animation"></select></label><button id="play" class="primary">Pause</button><button id="replay">Replay</button><button id="previous" aria-label="Previous pose">←</button><button id="next" aria-label="Next pose">→</button><label class="zoom">Zoom <select id="zoom"><option value="4">4×</option><option value="8">8×</option><option value="12" selected>12×</option><option value="16">16×</option><option value="24">24×</option></select></label></div>
<div class="stage-scroll"><div class="stage-inner"><div class="pixel-stage"><canvas id="sprite" width="24" height="16" aria-label="Native Vine Viper animation"></canvas></div></div></div>
<div class="inspector"><div class="frame-row"><div class="frame-title" id="frameName">Loading sprite…</div><div class="time" id="timing"></div></div><div class="timeline"><input type="range" id="frame" min="0" max="1" value="0" step="1" aria-label="Pose in animation"><output id="count">1 / 2</output></div><div class="note" id="note"></div></div>
</section>
<div class="review"><span>Sequence reviews</span><button id="attack">Wind-up → lunge</button><button id="spitReview">Wind-up → spit</button></div>
<div class="footer"><a id="downloadAtlas" class="action" download="vine_viper_sheet_96x128.png">Download native atlas</a><a id="downloadMetadata" class="action" download="animation_spec.json">Download timing metadata</a></div>
<p class="footnote">Timing uses simulation ticks at 60 Hz. Single-state previews hold their final pose for inspection. Lunge and sleep have no fixed duration. Sequence review alone limits the lunge display to 600 ms; the game supplies its actual landing or impact event. Movement, warning tint and venom are separate game effects.</p>
</main>
<script id="viper-data" type="application/json">__DATA__</script>
<script>
"use strict";
const DATA = JSON.parse(document.getElementById("viper-data").textContent);
const SPEC = DATA.spec, HZ = SPEC.timebase.simulation_ticks_per_second;
const RECORDS = Object.fromEntries(SPEC.frames.map(record => [record.name, record]));
const LABELS = {idle:"Idle",crawl:"Crawl",wind_up:"Wind-up",lunge:"Lunge · held",spit:"Spit",sleep:"Sleep · held",recover:"Recover",swallow:"Swallow"};
const $ = id => document.getElementById(id);
const canvas = $("sprite"), ctx = canvas.getContext("2d"), atlas = new Image();
const state = {clip:null,index:0,elapsedTicks:0,playing:true,complete:false,ready:false,scale:12};
function makeClip(key) {
  if (key === "attack_review") return {key,label:"Wind-up → lunge review",loop:false,review:true,sequence:["wind_up_01","wind_up_02","lunge_01","recover_01","idle_01","idle_02"],durations:[15,15,36,10,20,20]};
  if (key === "spit_review") return {key,label:"Wind-up → spit review",loop:false,review:true,sequence:["wind_up_01","wind_up_02","spit_01","recover_01"],durations:[15,15,10,10]};
  const anim = SPEC.animations[key];
  if (!anim) throw new Error("Unknown animation: " + key);
  return {key,label:LABELS[key],loop:anim.loop,review:false,sequence:[...anim.sequence],durations:[...anim.durations_ticks]};
}
function selectClip(key, play=true) {
  state.clip=makeClip(key);state.index=0;state.elapsedTicks=0;state.complete=false;state.playing=play;
  $("animation").value=key;
  draw();
}
function advanceTicks(ticks) {
  if (!state.playing || state.complete || !Number.isFinite(ticks) || ticks <= 0) return;
  state.elapsedTicks += ticks;
  let steps=0;
  while (steps++ < 10000) {
    const duration=state.clip.durations[state.index];
    if (duration === null) {state.elapsedTicks=0;return;}
    if (state.elapsedTicks + 1e-9 < duration) return;
    state.elapsedTicks=Math.max(0,state.elapsedTicks-duration);
    if (state.index+1 < state.clip.sequence.length) state.index++;
    else if (state.clip.loop) state.index=0;
    else {state.elapsedTicks=0;state.complete=true;state.playing=false;return;}
  }
  throw new Error("Animation advance exceeded expected limits");
}
function advanceMilliseconds(milliseconds) {advanceTicks(milliseconds*HZ/1000);}
function step(delta) {
  state.playing=false;state.complete=false;state.elapsedTicks=0;
  state.index=(state.index+delta+state.clip.sequence.length)%state.clip.sequence.length;
  draw();
}
function draw() {
  if (!state.clip) return;
  const name=state.clip.sequence[state.index], record=RECORDS[name], r=record.rect;
  if (state.ready) {ctx.clearRect(0,0,24,16);ctx.imageSmoothingEnabled=false;ctx.drawImage(atlas,r.x,r.y,r.w,r.h,0,0,24,16);}
  canvas.style.width=(24*state.scale)+"px";canvas.style.height=(16*state.scale)+"px";
  $("frameName").textContent=name+" · "+record.phase;
  const duration=state.clip.durations[state.index], reviewLunge=state.clip.review && name==="lunge_01";
  $("timing").textContent=duration===null?"Held · external state change":reviewLunge?"600 ms · review only":duration+" ticks · "+(duration*1000/HZ).toFixed(2)+" ms";
  $("frame").max=String(state.clip.sequence.length-1);$("frame").value=String(state.index);
  $("count").textContent=(state.index+1)+" / "+state.clip.sequence.length;
  $("play").textContent=state.complete?"Replay":state.playing?"Pause":"Play";
  let note=state.clip.review?"Sequence review reuses the native poses. It holds the final pose for inspection.":SPEC.animations[state.clip.key].loop?"Loops at the metadata’s exact tick rate.":"Single state: the final pose stays visible for inspection.";
  if (state.clip.key==="lunge") note="Held extended pose. The game’s landing or impact event changes to recovery; there is no fixed flight time.";
  if (state.clip.key==="sleep") note="Held sleeping pose. The game chooses when to wake the viper.";
  if (state.clip.key==="wind_up") note="30 ticks total. The game chooses lunge or spit and supplies any red warning tint.";
  if (reviewLunge) note="This review displays the lunge for 600 ms. Native lunge metadata remains an indefinite event-driven hold.";
  if (state.complete) note+=" Review complete — use Replay or step through the poses.";
  $("note").textContent=note;
}
$("animation").innerHTML=SPEC.row_order.map(key=>'<option value="'+key+'">'+LABELS[key]+'</option>').join("")+ '<option value="attack_review">Review: wind-up → lunge</option><option value="spit_review">Review: wind-up → spit</option>';
$("animation").addEventListener("change",()=>selectClip($("animation").value));
$("play").addEventListener("click",()=>{if(state.complete)selectClip(state.clip.key);else{state.playing=!state.playing;draw();}});
$("replay").addEventListener("click",()=>selectClip(state.clip.key));
$("previous").addEventListener("click",()=>step(-1));$("next").addEventListener("click",()=>step(1));
$("zoom").addEventListener("change",()=>{state.scale=Number($("zoom").value);draw();});
$("frame").addEventListener("input",()=>{state.index=Number($("frame").value);state.elapsedTicks=0;state.playing=false;state.complete=false;draw();});
$("attack").addEventListener("click",()=>selectClip("attack_review"));$("spitReview").addEventListener("click",()=>selectClip("spit_review"));
$("downloadAtlas").href=DATA.atlas;
$("downloadMetadata").href="data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(SPEC,null,2)+"\n");
atlas.onload=()=>{state.ready=true;draw();};atlas.src=DATA.atlas;
selectClip("idle");
let lastTime=null;
function tick(now){if(lastTime!==null && state.ready)advanceMilliseconds(Math.min(250,Math.max(0,now-lastTime)));lastTime=now;draw();requestAnimationFrame(tick);}
requestAnimationFrame(tick);
// Exposed only to permit deterministic checks without a browser dependency.
window.ViperPreview={state,makeClip,selectClip,advanceTicks,advanceMilliseconds,step,draw};
</script></body></html>'''


def make_html(output, spec):
    atlas_path = output / spec["atlas"]["image"]
    data = {"spec": spec, "atlas": "data:image/png;base64," + base64.b64encode(atlas_path.read_bytes()).decode("ascii")}
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    target = output / spec["asset_patterns"]["viewer"]
    target.write_text(HTML_TEMPLATE.replace("__DATA__", encoded), encoding="utf-8")
    return target.name


def crawl_checks(renderer, frames):
    anchors = [list(renderer.head_anchor("crawl", phase)) for phase in range(4)]
    head_crops = [frames[f"crawl_{phase + 1:02d}"].crop((16, 7, 22, 10)).tobytes() for phase in range(4)]
    eye_rgb = (*ImageColor.getrgb(renderer.PALETTE["eye"]), 255)
    eye_values = [frames[f"crawl_{phase + 1:02d}"].getpixel(renderer.CRAWL_EYE_ANCHOR) for phase in range(4)]
    curves = [renderer.crawl_centerline(phase) for phase in range(4)]
    offsets = [renderer.crawl_wave_offset(phase) for phase in range(5)]
    # The actual sampled untapered curve must shift 3.5 pixels toward the
    # tail each step, including phase3 -> phase0. 14 quarter-pixel samples
    # equals 3.5 pixels; samples x<=10.5 keep x+3.5 outside the pinned neck.
    residuals = [
        abs(curves[(phase + 1) % 4][sample][1] - curves[phase][sample + 14][1])
        for phase in range(4) for sample in range(35)
    ]
    result = {
        "head_anchors": anchors, "head_anchor_unchanged": all(value == [16, 7] for value in anchors),
        "upper_head_pixels_identical": len(set(head_crops)) == 1,
        "eye_anchor": list(renderer.CRAWL_EYE_ANCHOR), "eye_pixel_unchanged": all(value == eye_rgb for value in eye_values),
        "fore_neck_endpoints": [list(curve[-1]) for curve in curves],
        "fore_neck_pinned": all(math.dist(curve[-1], (17, 9.6)) < 1e-10 for curve in curves),
        "unwrapped_wave_offsets_px": offsets, "phase_displacement_px": -3.5,
        "full_cycle_displacement_px": -14.0, "direction": "leftward, toward the tail",
        "sampled_tailward_translation_max_error_px": max(residuals),
        "sampled_translation_includes_cycle_wrap": True,
        "sampled_translation_verified": max(residuals) < 1e-10,
    }
    checks = (result["head_anchor_unchanged"], result["upper_head_pixels_identical"], result["eye_pixel_unchanged"],
              result["fore_neck_pinned"], result["sampled_translation_verified"],
              all(math.isclose(value, -3.5 * phase, abs_tol=1e-10) for phase, value in enumerate(offsets)))
    result["status"] = "pass" if all(checks) else "fail"
    return result


def build(output, zip_path):
    sys.path.insert(0, str(HERE))
    import draw_viper as renderer
    W, H = renderer.W, renderer.H
    spec = json.loads((HERE / "animation_spec.json").read_text(encoding="utf-8"))
    if (W, H) != (24, 16) or spec["frame_size"] != [24, 16]:
        raise ValueError("Renderer and metadata must use native 24×16 cells")
    if spec["row_order"] != list(COUNTS) or len(spec["frames"]) != 13 or spec["atlas"]["size"] != [96, 128]:
        raise ValueError("Expected 13 poses in the 96×128 atlas")
    hz = spec["timebase"]["simulation_ticks_per_second"]
    if hz != 60:
        raise ValueError("The timing contract is 60 simulation ticks per second")
    output.mkdir(parents=True, exist_ok=True)
    frames, records, errors = {}, {record["name"]: record for record in spec["frames"]}, []
    atlas = Image.new("RGBA", (96, 128))
    report = {"status": "pending", "frame_size": [W, H], "native_frame_count": 13, "atlas_size": [96, 128],
              "overscan_padding": 16, "frames": {}, "animations": {}, "timing_unit": "simulation ticks at 60 Hz"}
    for animation, count in COUNTS.items():
        anim = spec["animations"][animation]
        if anim["frame_count"] != count or len(anim["sequence"]) != count or len(anim["durations_ticks"]) != count:
            raise ValueError(f"Wrong sequence length for {animation}")
        strip = Image.new("RGBA", (W * count, H))
        hashes = []
        for phase, name in enumerate(anim["sequence"]):
            ticks, milliseconds = anim["durations_ticks"][phase], anim["durations_ms"][phase]
            if ticks is None:
                if animation not in ("lunge", "sleep") or milliseconds is not None:
                    errors.append(f"{name}: unexpected held duration")
            elif not isinstance(ticks, int) or ticks <= 0 or not math.isclose(milliseconds, ticks * 1000 / hz, abs_tol=1e-9):
                errors.append(f"{name}: invalid tick-derived duration")
            im = renderer.render(animation, phase, padding=0)
            if im.mode != "RGBA" or im.size != (W, H):
                raise ValueError(f"{name}: expected RGBA 24×16")
            alpha = im.getchannel("A")
            alpha_values, components = sorted(set(alpha.tobytes())), component_sizes(alpha)
            if not set(alpha_values).issubset({0, 255}) or alpha.getbbox() is None:
                errors.append(f"{name}: nonbinary alpha or empty frame")
            if len(components) != 1:
                errors.append(f"{name}: expected one 4-connected animal")
            padding = 16
            padded = renderer.render(animation, phase, padding=padding)
            if padded.mode != "RGBA" or padded.size != (W + 2 * padding, H + 2 * padding):
                raise ValueError(f"{name}: overscan renderer contract mismatch")
            central_matches = padded.crop((padding, padding, padding + W, padding + H)).tobytes() == im.tobytes()
            outside = padded.getchannel("A").copy()
            ImageDraw.Draw(outside).rectangle((padding, padding, padding + W - 1, padding + H - 1), fill=0)
            overflow = outside.getbbox()
            if overflow is not None or not central_matches:
                errors.append(f"{name}: overscan clipping or shifted padding crop")
            record = records[name]
            rect = {"x": phase * W, "y": anim["row"] * H, "w": W, "h": H}
            if record["rect"] != rect or record["duration_ticks"] != ticks or record["duration_ms"] != milliseconds:
                errors.append(f"{name}: inconsistent rectangle or duration metadata")
            frame_path = output / record["file"]
            frame_path.parent.mkdir(parents=True, exist_ok=True)
            im.save(frame_path)
            frames[name] = im
            hashes.append(pixel_hash(im))
            atlas.paste(im, (rect["x"], rect["y"]))
            strip.paste(im, (phase * W, 0))
            report["frames"][name] = {
                "size": list(im.size), "mode": im.mode, "alpha_values": alpha_values,
                "opaque_bounds": list(alpha.getbbox()) if alpha.getbbox() else None,
                "opaque_pixel_count": sum(value > 0 for value in alpha.tobytes()),
                "component_sizes_4_connected": components, "overscan_clipping": overflow is not None,
                "padded_crop_matches": central_matches, "pixel_sha256": hashes[-1],
            }
        unique = len(set(hashes))
        report["animations"][animation] = {"frame_count": count, "unique_frame_count": unique,
                                           "durations_ticks": anim["durations_ticks"]}
        if unique != count:
            errors.append(f"{animation}: repeated native pose")
        strip_path = output / anim["strip"]
        strip_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(strip_path)
        if list(strip.size) != anim["strip_size"]:
            errors.append(f"{animation}: strip dimensions mismatch")
    atlas.save(output / spec["atlas"]["image"])
    with Image.open(output / spec["atlas"]["image"]) as saved_atlas:
        for animation, anim in spec["animations"].items():
            with Image.open(output / anim["strip"]) as saved_strip:
                for phase, name in enumerate(anim["sequence"]):
                    rect = records[name]["rect"]
                    atlas_crop = saved_atlas.crop((rect["x"], rect["y"], rect["x"] + W, rect["y"] + H))
                    strip_crop = saved_strip.crop((phase * W, 0, (phase + 1) * W, H))
                    with Image.open(output / records[name]["file"]) as saved_frame:
                        same = saved_frame.mode == "RGBA" and saved_frame.size == (W, H) and saved_frame.tobytes() == frames[name].tobytes()
                    if not same or atlas_crop.tobytes() != frames[name].tobytes() or strip_crop.tobytes() != frames[name].tobytes():
                        errors.append(f"{name}: written frame, strip or atlas differs")
        for cell in spec["unused_cells"]:
            x, y = cell["column"] * W, cell["row"] * H
            if saved_atlas.crop((x, y, x + W, y + H)).getchannel("A").getbbox() is not None:
                errors.append(f"Unexpected pixels in unused atlas cell: {cell}")
    unique_total = len({pixel_hash(im) for im in frames.values()})
    report["global_unique_pose_count"] = unique_total
    if unique_total != 13:
        errors.append(f"Expected 13 distinct poses, found {unique_total}")
    report["crawl_checks"] = crawl_checks(renderer, frames)
    if report["crawl_checks"]["status"] != "pass":
        errors.append("Crawl head registration or tailward wave check failed")
    mouth = list(renderer.mouth_anchor("spit", 0))
    report["mouth_attachment"] = {"renderer_position": mouth, "metadata_position": spec["attachments"]["mouth"]["position"]}
    if mouth != spec["attachments"]["mouth"]["position"]:
        errors.append("Spit mouth attachment differs from renderer")
    report["errors"] = errors
    report["status"] = "pass" if not errors else "fail"
    report["checks"] = ["Native RGBA 24×16", "Binary alpha", "One 4-connected animal per pose",
                        "No overscan clipping; native and padded crops identical", "Thirteen distinct poses",
                        "Exact saved frame/strip/atlas pixels", "Nineteen transparent unused atlas cells",
                        "Tick-authoritative timing with null state holds", "Level crawl head and actual sampled tailward wave",
                        "Renderer-defined mouth attachment matches metadata"]
    write_json(output / "validation.json", report)
    if errors:
        raise RuntimeError("Vine Viper validation failed:\n" + "\n".join(errors))
    write_json(output / "animation_spec.json", spec)
    write_json(output / "palette.json", renderer.PALETTE)
    preview_files = png_previews(output, frames, spec)
    gifs = {}
    def exposure(name, override=None, caption=None):
        ticks = records[name]["duration_ticks"]
        duration = Fraction(override) if override is not None else Fraction(ticks * 1000, hz)
        return name, duration, caption
    idle_sequence = [exposure(name) for name in spec["animations"]["idle"]["sequence"]] * 3
    crawl_sequence = [exposure(name) for name in spec["animations"]["crawl"]["sequence"]] * 3
    attack_sequence = [exposure("wind_up_01"), exposure("wind_up_02"), exposure("lunge_01", 600, "Extended lunge · review hold"), exposure("recover_01"), exposure("idle_01"), exposure("idle_02")] * 3
    spit_sequence = [exposure(name) for name in ("wind_up_01", "wind_up_02", "spit_01", "recover_01")] * 3
    swallow_sequence = [exposure(name) for name in ("idle_01", "swallow_01", "idle_01")] * 3
    definitions = {
        "idle": ("IDLE", idle_sequence, "Three cycles total exactly 2000 ms; each pose averages 20 ticks."),
        "crawl": ("CRAWL", crawl_sequence, "Three cycles total exactly 1600 ms; each pose averages 8 ticks."),
        "attack": ("WIND-UP → LUNGE", attack_sequence, "Three review sequences. Lunge is displayed for 600 ms only for review; game duration remains an event-driven hold. Recovery then idle provides a review pause."),
        "spit": ("WIND-UP → SPIT", spit_sequence, "Three review sequences; all finite exposures follow native tick timing. Does not add venom art or implement gameplay transitions."),
        "sleep": ("SLEEP", [exposure("sleep_01", 1600, "Coiled sleep · held pose")], "Static GIF with one held pose. Stored 1600 ms is a file-format display duration, not a game timer."),
        "swallow": ("SWALLOW", swallow_sequence, "Three reviews of idle → swallow → idle. Reuses the same idle pose before and after the meal bulge. Adjacent identical idle exposures are combined."),
    }
    for key, (title, sequence, note) in definitions.items():
        gifs[key] = make_gif(output, key, title, sequence, frames, records, note)
    expected_totals = {"idle": 2000, "crawl": 1600, "attack": 5800, "spit": 2500, "sleep": 1600, "swallow": 3500}
    for key, total in expected_totals.items():
        if gifs[key]["total_duration_ms"] != total:
            raise RuntimeError(f"Unexpected cumulative GIF duration for {key}")
    for key in ("idle", "crawl"):
        for name, timing in gifs[key]["per_pose_timing"].items():
            if Fraction(timing["exact_total_ms"]) != timing["gif_total_ms"]:
                raise RuntimeError(f"GIF cycle average differs from tick timing for {name}")
    html_name = make_html(output, spec)
    draft = HERE / "README_viper.txt"
    (output / "README.txt").write_text(draft.read_text(encoding="utf-8"), encoding="utf-8")
    source_dir = output / "source"
    source_dir.mkdir(exist_ok=True)
    for name in ("draw_viper.py", "package_viper.py", "animation_spec.json", "README_viper.txt", "generation_notes.txt", "native_art_validation.json", "pose_invariants.json"):
        source, target = HERE / name, source_dir / name
        if source.is_file() and source.resolve() != target.resolve():
            shutil.copy2(source, target)
    concept = next((candidate for candidate in (HERE / "viper_concept.png", HERE / "concept.png") if candidate.is_file()), None)
    if concept and concept.resolve() != (source_dir / "concept.png").resolve():
        shutil.copy2(concept, source_dir / "concept.png")
    (source_dir / "requirements.txt").write_text("Pillow>=10.1\n", encoding="utf-8")
    manifest = {
        "character": "Vine Viper", "frame_size": [W, H], "pose_count": 13, "animation_count": 8,
        "native_frame_count": 13, "atlas": spec["atlas"]["image"], "metadata": "animation_spec.json", "palette": "palette.json",
        "validation": "validation.json", "previews": preview_files, "gif_previews": gifs, "interactive_preview": html_name,
        "preview_notes": {
            "native_assets": "Transparent PNGs are already 24×16 native pixels. The native idle alias duplicates idle_01.",
            "png_previews": "Contact sheet enlarged 8×; idle preview 20×. Both use nearest-neighbor display only.",
            "gif_timing": "Cumulative nearest-centisecond rounding. Repeating three cycles preserves the exact average idle/crawl frame timing; full sequences retain exact total duration. Review hold duration is documented separately and does not replace null native durations.",
            "interactive_preview": "Eight native animation choices plus two finite sequence reviews. Reads exact tick durations at 60Hz. Nonlooping primary states hold their last pose for inspection; gameplay transition hints are not automatically executed. Lunge/sleep null holds remain indefinite. The lunge review uses 600ms; neither sequence implements world movement, effects, collision, AI or damage.",
        },
        "editable_source_files": sorted(path.relative_to(output).as_posix() for path in source_dir.iterdir() if path.is_file()),
        "rebuild": "Install source/requirements.txt, then run python source/package_viper.py. Output defaults to this package directory and its ZIP is created beside it.",
    }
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
            "zip_size_bytes": zip_path.stat().st_size, "native_frame_count": 13, "unique_pose_count": unique_total,
            "gif_totals_ms": {key: value["total_duration_ms"] for key, value in gifs.items()},
            "crawl_status": report["crawl_checks"]["status"], "previews": preview_files, "interactive_preview": html_name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT, help="Package output directory")
    parser.add_argument("--zip", type=Path, default=None, help="ZIP path; defaults beside output")
    args = parser.parse_args()
    output = args.out.resolve()
    zip_path = args.zip.resolve() if args.zip else output.parent / "vine_viper_24x16_assets.zip"
    print(json.dumps(build(output, zip_path), indent=2))


if __name__ == "__main__":
    main()
