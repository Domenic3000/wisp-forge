#!/usr/bin/env python3
"""Build native guard loadout examples, recolor data, previews and editable source."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

from PIL import Image, ImageColor, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = HERE.parent if HERE.name == "source" else HERE.parent / "village_guard_npc"
COUNTS = {"stand":1,"breathe":1,"blink":1,"sleep":1,"walk":4,"talk":2,"wave":2,"work":2,"flee":4,"jab":1,"attack":4}
GROUPS = ["skin","hair","shirt","pants","accessory","leather"]
BG, PANEL, PANEL_ALT = "#211f27", "#2c2934", "#312d3a"
TEXT, MUTED, ACCENT = "#efdfc4", "#bdb2bf", "#acc7b9"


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


def make_gif(output, key, title, sequence, durations, frames, records, reset_card=False):
    scale, sx, sy, size = 12, 42, 70, (312, 384)
    box = (sx, sy, sx + 228, sy + 252)
    pages = []
    durations = [max(10, int(round(value / 10)) * 10) for value in durations]
    for name in sequence:
        page = Image.new("RGB", size, BG)
        d = ImageDraw.Draw(page)
        d.text((18, 15), title, font=font(16, True), fill=TEXT)
        d.text((18, 41), "GUARD · 19 × 21", font=font(11), fill=ACCENT)
        checker(page, box, 24)
        draw_sprite(page, frames[name], sx, sy, scale)
        d.line((sx, sy + 252, sx + 227, sy + 252), fill="#566658")
        d.text((18, 346), records[name]["phase"], font=font(13), fill=MUTED)
        pages.append(page)
    if reset_card:
        page = Image.new("RGB", size, BG)
        d = ImageDraw.Draw(page)
        d.text((18, 15), title, font=font(16, True), fill=TEXT)
        d.text((62, 165), "REVIEW RESTART", font=font(17, True), fill=TEXT)
        d.text((49, 196), "Preview loop · not a sprite frame", font=font(11), fill=MUTED)
        pages.append(page)
        durations.append(650)
    # Reserve every native art color. Only antialiased preview lettering may
    # be quantized; the enlarged sprite area is mapped to exact palette entries.
    sample = Image.new("RGB", (size[0], size[1] * len(pages)))
    for index, page in enumerate(pages):
        sample.paste(page, (0, index * size[1]))
    adaptive = sample.quantize(colors=256, method=Image.Quantize.MEDIANCUT).getpalette()
    exact = {(r, g, b) for name in sequence for r, g, b, a in pixels(frames[name]) if a}
    exact.update(ImageColor.getrgb(color) for color in (BG, PANEL, PANEL_ALT, TEXT, MUTED, ACCENT, "#566658"))
    if len(exact) > 256:
        raise ValueError("The GIF's native art colors exceed its palette capacity.")
    colors = sorted(exact)
    for offset in range(0, len(adaptive), 3):
        color = tuple(adaptive[offset:offset + 3])
        if color not in colors and len(colors) < 256:
            colors.append(color)
    colors += [(0, 0, 0)] * (256 - len(colors))
    palette = Image.new("P", (1, 1))
    palette.putpalette([channel for color in colors for channel in color])
    indices = {color: index for index, color in enumerate(colors)}
    indexed = [page.quantize(palette=palette, dither=Image.Dither.NONE) for page in pages]
    for index in range(len(sequence)):
        src, dst = pages[index].load(), indexed[index].load()
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                dst[x, y] = indices[src[x, y]]
    target = output / "previews" / f"guard_{key}.gif"
    target.parent.mkdir(exist_ok=True)
    indexed[0].save(target, save_all=True, append_images=indexed[1:], duration=durations,
                    loop=0, disposal=2, optimize=False)
    with Image.open(target) as check:
        if check.n_frames != len(pages):
            raise RuntimeError(f"GIF frame count mismatch: {target}")
        saved_durations = []
        for index in range(check.n_frames):
            check.seek(index)
            saved_durations.append(check.info.get("duration", 0))
            if index < len(sequence) and check.convert("RGB").crop(box).tobytes() != pages[index].crop(box).tobytes():
                raise RuntimeError(f"GIF sprite color mismatch: {target}, frame {index}")
        if saved_durations != durations:
            raise RuntimeError(f"GIF timing mismatch: {target}")
    return {"file": target.relative_to(output).as_posix(), "sequence": sequence,
            "sprite_frame_durations_ms": durations[:-1] if reset_card else durations,
            "reset_card_ms": 650 if reset_card else 0, "loops_for_review": True}


def gallery(output, filename, title, subtitle, entries, columns=3, scale=12):
    sprite_w, sprite_h = 19 * scale, 21 * scale
    tile_w, tile_h, gap, margin, top = sprite_w + 24, sprite_h + 56, 16, 24, 92
    rows = (len(entries) + columns - 1) // columns
    width = 2 * margin + columns * tile_w + (columns - 1) * gap
    height = top + rows * tile_h + (rows - 1) * gap + 44
    im = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(im)
    d.text((margin, 20), title, font=font(26, True), fill=TEXT)
    d.text((margin, 57), subtitle, font=font(14), fill=MUTED)
    for index, entry in enumerate(entries):
        if entry is None:
            continue
        x, y = margin + (index % columns) * (tile_w + gap), top + (index // columns) * (tile_h + gap)
        d.text((x + 2, y), entry["label"], font=font(12, True), fill=ACCENT)
        sx, sy = x + 12, y + 24
        checker(im, (sx, sy, sx + sprite_w, sy + sprite_h), scale * 2)
        draw_sprite(im, entry["image"], sx, sy, scale)
        d.line((sx, sy + sprite_h, sx + sprite_w - 1, sy + sprite_h), fill="#625968")
        d.text((sx, sy + sprite_h + 10), entry["caption"], font=font(12), fill=TEXT)
    d.text((margin, height - 27), f"{scale}× nearest-neighbor preview. Native frames remain 19 × 21 pixels with transparency.", font=font(12), fill=MUTED)
    im.save(output / filename)
    return filename


def decode_indexed(im, palette, palette_ids):
    lookup = {int(index): ImageColor.getrgb(palette[name]) for name, index in palette_ids.items()}
    output = Image.new("RGBA", im.size)
    decoded = []
    for red, green, blue, alpha in pixels(im):
        if green or blue or alpha not in (0, 255):
            raise ValueError("ID image must encode its ID in red, with G=B=0 and binary alpha")
        if alpha:
            if red not in lookup:
                raise ValueError(f"Unknown opaque palette ID: {red}")
            decoded.append((*lookup[red], 255))
        else:
            decoded.append((0, 0, 0, 0))
    output.putdata(decoded)
    return output


def viewer_palette_config(renderer):
    return {
        "palette_ids": renderer.PALETTE_IDS,
        "families": renderer.PALETTE_FAMILIES,
        "fixed_colors": renderer.FIXED_COLORS,
        "group_order": GROUPS,
        "zero_seed_fallback": 0x6D2B79F5,
    }


def exported_palette_schema(renderer):
    exporter = getattr(renderer, "palette_schema", None)
    if callable(exporter):
        return exporter()
    config = viewer_palette_config(renderer)
    return {
        "schema": "wisp-forge-villager-palette/1",
        "encoding": {"format": "RGBA8", "red": "palette ID", "green": 0, "blue": 0,
                     "alpha": [0, 255], "transparent_rgb": "ignore"},
        "slot_to_id": renderer.PALETTE_IDS,
        "id_to_slot": {str(value): name for name, value in renderer.PALETTE_IDS.items()},
        "families": renderer.PALETTE_FAMILIES,
        "fixed_colors": renderer.FIXED_COLORS,
        "group_order": GROUPS,
        "prng": {"algorithm": "xorshift32", "seed_type": "uint32", "zero_seed_fallback": 0x6D2B79F5,
                 "initialization": "state = seed & 0xffffffff; replace zero with zero_seed_fallback",
                 "next": ["state ^= (state << 13) & 0xffffffff", "state ^= state >> 17",
                          "state ^= (state << 5) & 0xffffffff", "state &= 0xffffffff"],
                 "choice": "For each group in group_order, choose family[next() % family.length].",
                 "shades": "Map choice.shadow/base/light to group_shadow/group/group_light."},
        "person_color_rule": "Resolve once from a persistent person seed, then reuse for every frame.",
        "viewer_configuration": config,
    }


PALETTE_JS = r'''
function paletteForSeed(seed){
  let x=Number(seed)>>>0;if(x===0)x=PALETTE_CONFIG.zero_seed_fallback>>>0;
  const next=()=>{x^=x<<13;x^=x>>>17;x^=x<<5;x>>>=0;return x;};
  const colors={...PALETTE_CONFIG.fixed_colors};
  for(const group of PALETTE_CONFIG.group_order){
    const options=PALETTE_CONFIG.families[group],choice=options[next()%options.length];
    colors[group+"_shadow"]=choice.shadow;colors[group]=choice.base;colors[group+"_light"]=choice.light;
  }
  return colors;
}
function recolorPixels(indexed,colors){
  const lookup=[];
  for(const [slot,id] of Object.entries(PALETTE_CONFIG.palette_ids)){
    const hex=colors[slot];lookup[id]=[parseInt(hex.slice(1,3),16),parseInt(hex.slice(3,5),16),parseInt(hex.slice(5,7),16)];
  }
  const output=new Uint8ClampedArray(indexed.length);
  for(let i=0;i<indexed.length;i+=4){
    if(indexed[i+1]!==0||indexed[i+2]!==0||(indexed[i+3]!==0&&indexed[i+3]!==255))throw new Error("Invalid indexed atlas channel data");
    if(indexed[i+3]===0)continue;
    const color=lookup[indexed[i]];if(!color)throw new Error("Unknown palette ID "+indexed[i]);
    output[i]=color[0];output[i+1]=color[1];output[i+2]=color[2];output[i+3]=255;
  }
  return output;
}
'''


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Village guard · Native sprite preview</title>
<style>
:root{color-scheme:dark;--bg:#1c1b22;--card:#28252f;--edge:#45404c;--text:#efdfc4;--muted:#bdb2bf;--accent:#acc7b9}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}main{max-width:1120px;margin:0 auto;padding:30px 24px}.eyebrow{font-size:11px;letter-spacing:.16em;font-weight:750;color:var(--accent);margin:0 0 6px}h1{font-size:clamp(28px,4vw,41px);line-height:1.14;letter-spacing:-.04em;margin:0 0 10px}.sub{color:var(--muted);margin:0 0 24px}.layout{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(320px,.9fr);gap:20px}.card{background:var(--card);border:1px solid var(--edge);border-radius:16px;overflow:hidden}.stage{background:#211e28;overflow:auto}.stage-inner{display:flex;width:max-content;min-width:100%;min-height:440px;align-items:center;justify-content:center;padding:22px}canvas{display:block;flex:none;image-rendering:pixelated;image-rendering:crisp-edges}.readout{padding:17px 20px;border-top:1px solid var(--edge)}h2{font-size:17px;margin:0 0 3px}.readout p{margin:0;color:var(--muted);font-size:12px}.status{font-size:10px;letter-spacing:.08em;color:var(--accent);text-transform:uppercase;margin-left:8px}.controls{padding:20px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:11px}label,.label{display:block;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:700;margin:0 0 7px}select,input[type=number],button{font:inherit;background:#332e3a;border:1px solid var(--edge);border-radius:8px;color:var(--text);min-height:38px;padding:7px 10px}select,input[type=number]{width:100%}button{font-size:12px;cursor:pointer}button:hover{background:#41394a}button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.transport,.step,.actions{display:flex;gap:8px}.transport{margin:17px 0 8px}.transport button,.step button,.actions button{flex:1}.seed-block{border-top:1px solid var(--edge);margin-top:19px;padding-top:18px}.seed-line{display:grid;grid-template-columns:1fr auto;gap:8px}.actions{margin-top:9px}.primary{border-color:#78968a;color:#d4eddc}.hint{font-size:11px;color:var(--muted);line-height:1.6;margin:10px 0 0}.swatches{display:grid;grid-template-columns:repeat(3,1fr);gap:6px 10px;margin-top:12px}.swatch{font-size:10px;color:var(--muted);display:flex;gap:6px;align-items:center}.swatch i{display:inline-block;width:13px;height:13px;border:1px solid #766b7c;border-radius:3px}.range{display:grid;grid-template-columns:1fr auto;gap:6px;margin-top:17px;font-size:12px;letter-spacing:0;text-transform:none;font-weight:500;color:var(--text)}input[type=range]{width:100%;grid-column:1/-1;accent-color:var(--accent)}output{font-variant-numeric:tabular-nums;color:var(--muted)}.downloads{border-top:1px solid var(--edge);padding-top:15px;margin-top:17px}.error{color:#ffbd9b;font-size:12px;min-height:0}.error:empty{display:none}.footer{font-size:11px;line-height:1.7;color:#a99daf;margin-top:19px}kbd{border:1px solid #5b5163;border-radius:3px;padding:1px 4px;font:10px ui-monospace,monospace}@media(max-width:800px){main{padding:23px 14px}.layout{grid-template-columns:1fr}.stage-inner{min-height:360px}}
</style></head><body><main><p class="eyebrow">WISP FORGE / CHARACTER ATLAS</p><h1>Village guard</h1><p class="sub">Two weapon loadouts · 23 poses each · 19 × 21 native frames with 15 × 21 main bodies</p>
<div class="layout"><section class="card" aria-label="Animation preview"><div class="stage"><div class="stage-inner"><canvas id="stage" width="372" height="396" aria-label="Village guard sprite animation"></canvas></div></div><div class="readout"><h2><span id="title">Loading…</span><span class="status" id="status"></span></h2><p id="detail"></p></div></section>
<section class="card controls" aria-label="Playback and palette controls"><div class="pair"><div><label for="loadout">Loadout</label><select id="loadout"></select></div><div><label for="animation">Animation</label><select id="animation"></select></div></div><div class="transport"><button id="play" type="button">Pause</button><button id="replay" type="button">Replay</button></div><div class="step"><button id="prev" type="button">← Previous frame</button><button id="next" type="button">Next frame →</button></div>
<div class="seed-block"><label for="seed">Person color seed</label><div class="seed-line"><input id="seed" type="number" min="0" max="4294967295" step="1" value="7731"><button id="applySeed" type="button">Apply</button></div><div class="actions"><button id="randomize" type="button" class="primary">Randomize colors</button><button id="example" type="button">Loadout example</button></div><p id="seedError" class="error" role="status"></p><div id="swatches" class="swatches"></div><p class="hint">One seed keeps skin, hair and clothing consistent across every pose. Changing animation never changes the colors.</p></div>
<label class="range">Frame<output id="frameValue"></output><input id="frame" type="range" min="0" max="2" step="1" value="0" aria-label="Inspect animation frame"></label><label class="range">Display scale<output id="scaleValue">12×</output><input id="scale" type="range" min="6" max="20" step="1" value="12" aria-label="Integer display scale"></label><div class="actions downloads"><button id="saveAtlas" type="button">Save native atlas</button><button id="savePalette" type="button">Save palette</button></div>
</section></div><p class="footer">All images and palette choices are embedded; this preview works offline. Stand, breathe and sleep hold their pose. Timed actions hold their final pose for inspection; the game can return Attack to Stand. Switching weapons preserves the guard’s seed and playback progress.<br><kbd>Space</kbd> play/pause · <kbd>R</kbd> replay · <kbd>←</kbd> / <kbd>→</kbd> step. The game supplies movement, hit detection and guard behavior.</p>
</main><script>
"use strict";
const SPEC=__SPEC_JSON__;
const PALETTE_CONFIG=__PALETTE_CONFIG__;
const INDEX_ATLASES=__INDEX_ATLASES__;
const EXAMPLE_SEEDS=__SEEDS_JSON__;
__PALETTE_LOGIC__
const $=id=>document.getElementById(id),canvas=$("stage"),ctx=canvas.getContext("2d");
const frames=Object.fromEntries(SPEC.frames.map(frame=>[frame.name,frame]));
const clips={...(SPEC.animation_aliases||{}),...SPEC.animations};
const indexPixels={};
const state={loadout:"spear_shield",animation:clips.idle?"idle":"stand",seed:EXAMPLE_SEEDS.spear_shield,index:0,elapsed:0,playing:true,complete:false,scale:12,lastTime:0,ready:false,colors:null,atlas:null};
$("seed").value=String(state.seed);
const title=name=>name.split("_").map(part=>part[0].toUpperCase()+part.slice(1)).join(" ");
function current(){return clips[state.animation];}
function currentFrame(){return frames[current().sequence[state.index]];}
function updateUI(){
  const clip=current(),record=currentFrame(),duration=clip.durations_ms[state.index];
  $("loadout").value=state.loadout;$("animation").value=state.animation;
  $("title").textContent=SPEC.loadout_labels[state.loadout]+" · "+title(state.animation);
  $("detail").textContent=record.name+" · "+record.phase+" · "+(duration===null?"Held pose":duration+" ms")+" · Seed "+state.seed;
  $("status").textContent=duration===null?"Held":state.complete?"Finished":state.playing?"Playing":"Paused";
  $("play").textContent=state.complete?"Replay":state.playing?"Pause":"Play";
  $("frame").max=clip.sequence.length-1;$("frame").value=state.index;
  $("frameValue").textContent=(state.index+1)+" / "+clip.sequence.length;$("scaleValue").textContent=state.scale+"×";
}
function recolor(){
  state.colors=paletteForSeed(state.seed);
  if(!indexPixels[state.loadout])return;
  const surface=document.createElement("canvas");surface.width=76;surface.height=231;
  const context=surface.getContext("2d"),data=context.createImageData(76,231);
  data.data.set(recolorPixels(indexPixels[state.loadout],state.colors));context.putImageData(data,0,0);state.atlas=surface;
  for(const group of PALETTE_CONFIG.group_order){const chip=$("swatch-"+group);if(chip)chip.style.backgroundColor=state.colors[group];}
}
function draw(){
  const s=state.scale,w=31*s,h=33*s;if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
  ctx.imageSmoothingEnabled=false;
  for(let y=0;y<33;y+=2)for(let x=0;x<31;x+=2){ctx.fillStyle=((x/2+y/2)%2===0)?"#2c2934":"#312d3a";ctx.fillRect(x*s,y*s,2*s,2*s);}
  ctx.fillStyle="#625968";ctx.fillRect(4*s,27*s,23*s,1);
  if(!state.atlas)return;
  const {x,y,w:fw,h:fh}=currentFrame().rect;ctx.drawImage(state.atlas,x,y,fw,fh,6*s,6*s,fw*s,fh*s);
}
function applySeed(value){
  const parsed=Number(value);
  if(String(value).trim()===""||!Number.isFinite(parsed)||!Number.isInteger(parsed)||parsed<0||parsed>4294967295){$("seedError").textContent="Use a whole number from 0 to 4,294,967,295.";return false;}
  $("seedError").textContent="";state.seed=parsed>>>0;$("seed").value=String(state.seed);recolor();updateUI();draw();return true;
}
function reset(animation=state.animation){state.animation=animation;state.index=0;state.elapsed=0;state.playing=true;state.complete=false;updateUI();draw();}
function togglePlay(){if(state.complete)reset();else{state.playing=!state.playing;updateUI();}}
function inspect(index){state.index=Math.min(current().sequence.length-1,Math.max(0,index));state.elapsed=0;state.playing=false;state.complete=false;updateUI();draw();}
function advance(dt){
  if(!state.playing||state.complete)return;let remainingTime=dt;
  for(let guard=0;guard<100;guard++){
    const clip=current(),duration=clip.durations_ms[state.index];if(duration===null){state.elapsed=0;break;}
    const remaining=duration-state.elapsed;if(remainingTime<remaining){state.elapsed+=remainingTime;break;}
    remainingTime-=remaining;state.elapsed=0;
    if(state.index<clip.sequence.length-1)state.index++;
    else if(clip.loop)state.index=0;
    else{state.complete=true;state.playing=false;break;}
    if(remainingTime<=0)break;
  }
}
function tick(timestamp){const dt=state.lastTime?Math.min(250,Math.max(0,timestamp-state.lastTime)):0;state.lastTime=timestamp;advance(dt);updateUI();draw();requestAnimationFrame(tick);}
function download(href,filename){const link=document.createElement("a");link.href=href;link.download=filename;link.click();}
for(const loadout of SPEC.loadouts){const option=document.createElement("option");option.value=loadout;option.textContent=SPEC.loadout_labels[loadout];$("loadout").appendChild(option);}
for(const animation of Object.keys(clips)){const option=document.createElement("option");option.value=animation;option.textContent=title(animation);$("animation").appendChild(option);}
for(const group of PALETTE_CONFIG.group_order){const label=document.createElement("span"),chip=document.createElement("i");label.className="swatch";chip.id="swatch-"+group;label.appendChild(chip);label.appendChild(document.createTextNode(title(group)));$("swatches").appendChild(label);}
$("loadout").addEventListener("change",event=>{state.loadout=event.target.value;applySeed(state.seed);});
$("animation").addEventListener("change",event=>reset(event.target.value));
$("play").addEventListener("click",togglePlay);$("replay").addEventListener("click",()=>reset());
$("prev").addEventListener("click",()=>inspect(state.index-1));$("next").addEventListener("click",()=>inspect(state.index+1));
$("applySeed").addEventListener("click",()=>applySeed($("seed").value));$("seed").addEventListener("keydown",event=>{if(event.key==="Enter")applySeed($("seed").value);});
$("example").addEventListener("click",()=>applySeed(EXAMPLE_SEEDS[state.loadout]));
$("randomize").addEventListener("click",()=>{const value=globalThis.crypto?.getRandomValues?globalThis.crypto.getRandomValues(new Uint32Array(1))[0]:Math.floor(Math.random()*4294967296);applySeed(value);});
$("frame").addEventListener("input",event=>inspect(Number(event.target.value)));$("scale").addEventListener("input",event=>{state.scale=Number(event.target.value);updateUI();draw();});
$("saveAtlas").addEventListener("click",()=>{if(state.atlas)download(state.atlas.toDataURL("image/png"),"guard_"+state.loadout+"_seed_"+state.seed+"_76x231.png");});
$("savePalette").addEventListener("click",()=>{if(!state.colors)state.colors=paletteForSeed(state.seed);const blob=new Blob([JSON.stringify({seed:state.seed,colors:state.colors},null,2)+"\n"],{type:"application/json"}),url=URL.createObjectURL(blob);download(url,"guard_"+state.loadout+"_seed_"+state.seed+"_palette.json");setTimeout(()=>URL.revokeObjectURL(url),1000);});
document.addEventListener("keydown",event=>{if(["INPUT","SELECT","BUTTON","TEXTAREA"].includes(event.target.tagName))return;if(event.code==="Space"){event.preventDefault();togglePlay();}if(event.key.toLowerCase()==="r")reset();if(event.key==="ArrowLeft"){event.preventDefault();inspect(state.index-1);}if(event.key==="ArrowRight"){event.preventDefault();inspect(state.index+1);}});
document.addEventListener("visibilitychange",()=>{state.lastTime=0;});
Promise.all(Object.entries(INDEX_ATLASES).map(([loadout,src])=>new Promise((resolve,reject)=>{const image=new Image();image.onload=()=>{const surface=document.createElement("canvas");surface.width=76;surface.height=231;const context=surface.getContext("2d",{willReadFrequently:true});context.imageSmoothingEnabled=false;context.drawImage(image,0,0);indexPixels[loadout]=context.getImageData(0,0,76,231).data;resolve();};image.onerror=()=>reject(new Error("Could not decode indexed atlas: "+loadout));image.src=src;}))).then(()=>{state.ready=true;applySeed(state.seed);requestAnimationFrame(tick);}).catch(error=>{$("title").textContent="Preview could not load";$("detail").textContent=error.message;});
</script></body></html>'''


def make_html(output, spec, renderer):
    config = viewer_palette_config(renderer)
    indexed = {loadout: "data:image/png;base64," + base64.b64encode(
        (output / spec["asset_patterns"]["palette_ids_atlas"].format(loadout=loadout)).read_bytes()).decode("ascii")
        for loadout in renderer.LOADOUTS}
    html = HTML_TEMPLATE
    for token, value in (("__SPEC_JSON__", spec), ("__PALETTE_CONFIG__", config),
                         ("__INDEX_ATLASES__", indexed), ("__SEEDS_JSON__", renderer.SEEDS)):
        html = html.replace(token, json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    html = html.replace("__PALETTE_LOGIC__", PALETTE_JS)
    name = "guard_interactive_preview.html"
    (output / name).write_text(html, encoding="utf-8")
    return name


def coalesce_exposures(sequence, durations):
    names, times = [], []
    for name, duration in zip(sequence, durations):
        if names and names[-1] == name:
            times[-1] += duration
        else:
            names.append(name)
            times.append(duration)
    return names, times


def build(output, zip_path):
    sys.path.insert(0, str(HERE))
    import draw_guard as renderer

    W, H = renderer.W, renderer.H
    spec = json.loads((HERE / "animation_spec.json").read_text(encoding="utf-8"))
    if (W, H) != (19, 21) or spec["frame_size"] != [19, 21]:
        raise ValueError("Renderer and metadata must use native 19×21 cells.")
    if tuple(renderer.BODY_RECT) != (2, 0, 15, 21) or spec["body_rect"] != {"x": 2, "y": 0, "w": 15, "h": 21}:
        raise ValueError("Unexpected main-body rectangle.")
    if list(renderer.LOADOUTS) != spec["loadouts"] or spec["row_order"] != list(COUNTS):
        raise ValueError("Loadout or animation order mismatch.")
    if len(spec["frames"]) != 23 or spec["atlas"]["size"] != [76, 231]:
        raise ValueError("Expected 23 poses in a 76×231 atlas.")
    if dict(renderer.SEEDS) != spec["palette_randomization"]["example_loadout_seeds"]:
        raise ValueError("Example color seeds differ from metadata.")
    if list(renderer.FAMILY_ORDER) != GROUPS:
        raise ValueError("Palette randomization group order mismatch.")
    ids = renderer.PALETTE_IDS
    if len(set(ids.values())) != len(ids) or any(not isinstance(value, int) or not 0 <= value <= 255 for value in ids.values()):
        raise ValueError("Palette IDs must be distinct uint8 values.")
    output.mkdir(parents=True, exist_ok=True)
    records = {record["name"]: record for record in spec["frames"]}
    all_frames, indexed_frames, palettes, errors = {}, {}, {}, []
    report = {
        "status": "pending", "frame_size": [W, H], "body_rect": list(renderer.BODY_RECT),
        "loadout_count": 2, "native_frame_count": 46, "atlas_size": [76, 231],
        "overscan_padding": 16, "loadouts": {}, "palette_roundtrip": {},
    }
    for loadout in renderer.LOADOUTS:
        seed = renderer.SEEDS[loadout]
        palette = palettes[loadout] = renderer.make_palette(seed)
        if set(palette) != set(ids) or palette != renderer.make_palette(seed):
            raise ValueError(f"{loadout}: palette keys differ from IDs, or seed is nondeterministic")
        frames = all_frames[loadout] = {}
        id_frames = indexed_frames[loadout] = {}
        colored_atlas, id_atlas = Image.new("RGBA", (76, 231)), Image.new("RGBA", (76, 231))
        loadout_report = report["loadouts"][loadout] = {"seed": seed, "frames": {}, "animations": {}}
        for animation, count in COUNTS.items():
            anim = spec["animations"][animation]
            if anim["frame_count"] != count or len(anim["sequence"]) != count or len(anim["durations_ms"]) != count:
                raise ValueError(f"{animation}: inconsistent sequence length")
            if any(value is not None and (not isinstance(value, (int, float)) or value <= 0) for value in anim["durations_ms"]):
                raise ValueError(f"{animation}: invalid duration")
            strip = Image.new("RGBA", (W * count, H))
            hashes = []
            for phase, name in enumerate(anim["sequence"]):
                im = renderer.render(animation, phase, loadout=loadout, seed=seed, padding=0)
                indexed = renderer.render_indexed(animation, phase, loadout=loadout, padding=0)
                if im.mode != "RGBA" or indexed.mode != "RGBA" or im.size != (W, H) or indexed.size != (W, H):
                    raise ValueError(f"{loadout}/{name}: expected native RGBA 19×21 for color and ID frames")
                alpha = im.getchannel("A")
                alpha_values = sorted(set(alpha.tobytes()))
                components = component_sizes(alpha)
                if not set(alpha_values).issubset({0, 255}) or alpha.getbbox() is None:
                    errors.append(f"{loadout}/{name}: nonbinary alpha or empty frame")
                if len(components) != 1:
                    errors.append(f"{loadout}/{name}: {len(components)} disconnected opaque components")
                decoded = decode_indexed(indexed, palette, ids)
                exact_recolor = decoded.tobytes() == im.tobytes()
                if not exact_recolor:
                    errors.append(f"{loadout}/{name}: palette-ID recolor does not reproduce native pixels")
                padding = 16
                padded = renderer.render(animation, phase, loadout=loadout, seed=seed, padding=padding)
                id_padded = renderer.render_indexed(animation, phase, loadout=loadout, padding=padding)
                if padded.size != (W + 2 * padding, H + 2 * padding) or id_padded.size != padded.size:
                    raise ValueError(f"{loadout}/{name}: padded renderer dimensions mismatch")
                box = (padding, padding, padding + W, padding + H)
                central_matches = padded.crop(box).tobytes() == im.tobytes() and id_padded.crop(box).tobytes() == indexed.tobytes()
                outside = padded.getchannel("A").copy()
                id_outside = id_padded.getchannel("A").copy()
                for mask in (outside, id_outside):
                    ImageDraw.Draw(mask).rectangle((padding, padding, padding + W - 1, padding + H - 1), fill=0)
                overflow = outside.getbbox() is not None or id_outside.getbbox() is not None
                if overflow or not central_matches:
                    errors.append(f"{loadout}/{name}: overscan clipping or padded crop mismatch")
                expected_rect = {"x": phase * W, "y": anim["row"] * H, "w": W, "h": H}
                record = records[name]
                if record["rect"] != expected_rect or record["duration_ms"] != anim["durations_ms"][phase]:
                    errors.append(f"{loadout}/{name}: metadata rectangle/timing mismatch")
                frame_path = output / record["file_pattern"].format(loadout=loadout)
                frame_path.parent.mkdir(parents=True, exist_ok=True)
                im.save(frame_path)
                frames[name], id_frames[name] = im, indexed
                hashes.append(pixel_hash(im))
                position = (expected_rect["x"], expected_rect["y"])
                colored_atlas.paste(im, position)
                id_atlas.paste(indexed, position)
                strip.paste(im, (phase * W, 0))
                loadout_report["frames"][name] = {
                    "size": list(im.size), "alpha_values": alpha_values,
                    "opaque_bounds": list(alpha.getbbox()) if alpha.getbbox() else None,
                    "component_sizes_4_connected": components, "overscan_clipping": overflow,
                    "padded_crop_matches": central_matches, "indexed_recolor_matches": exact_recolor,
                    "pixel_sha256": hashes[-1], "indexed_pixel_sha256": pixel_hash(indexed),
                }
            unique = len(set(hashes))
            loadout_report["animations"][animation] = {"frame_count": count, "unique_frame_count": unique}
            if unique != count:
                errors.append(f"{loadout}/{animation}: repeated frames within animation")
            strip_path = output / anim["strip_pattern"].format(loadout=loadout)
            strip_path.parent.mkdir(parents=True, exist_ok=True)
            strip.save(strip_path)
            if list(strip.size) != anim["strip_size"]:
                errors.append(f"{loadout}/{animation}: strip size mismatch")
        atlas_path = output / spec["asset_patterns"]["atlas"].format(loadout=loadout)
        index_path = output / spec["asset_patterns"]["palette_ids_atlas"].format(loadout=loadout)
        index_path.parent.mkdir(parents=True, exist_ok=True)
        colored_atlas.save(atlas_path)
        id_atlas.save(index_path)
        write_json(output / spec["asset_patterns"]["example_palette"].format(loadout=loadout), {"seed": seed, "colors": palette})
        with Image.open(atlas_path) as saved_atlas, Image.open(index_path) as saved_ids:
            if saved_atlas.mode != "RGBA" or saved_ids.mode != "RGBA" or saved_atlas.size != (76, 231) or saved_ids.size != (76, 231):
                errors.append(f"{loadout}: written color/ID atlas mode or size mismatch")
            for animation, anim in spec["animations"].items():
                with Image.open(output / anim["strip_pattern"].format(loadout=loadout)) as saved_strip:
                    for phase, name in enumerate(anim["sequence"]):
                        rect = records[name]["rect"]
                        box = (rect["x"], rect["y"], rect["x"] + W, rect["y"] + H)
                        matches = saved_atlas.crop(box).tobytes() == frames[name].tobytes()
                        matches &= saved_ids.crop(box).tobytes() == id_frames[name].tobytes()
                        matches &= saved_strip.crop((phase * W, 0, (phase + 1) * W, H)).tobytes() == frames[name].tobytes()
                        with Image.open(output / records[name]["file_pattern"].format(loadout=loadout)) as saved_frame:
                            matches &= saved_frame.mode == "RGBA" and saved_frame.size == (W, H) and saved_frame.tobytes() == frames[name].tobytes()
                        if not matches:
                            errors.append(f"{loadout}/{name}: written frame/strip/atlas pixels differ")
            for cell in spec["unused_cells"]:
                x, y = cell["column"] * W, cell["row"] * H
                box = (x, y, x + W, y + H)
                if saved_atlas.crop(box).getchannel("A").getbbox() is not None or saved_ids.crop(box).getchannel("A").getbbox() is not None:
                    errors.append(f"{loadout}: nontransparent unused atlas cell {cell}")
            roundtrip = decode_indexed(saved_ids, palette, ids).tobytes() == saved_atlas.tobytes()
            report["palette_roundtrip"][loadout] = roundtrip
            if not roundtrip:
                errors.append(f"{loadout}: complete written ID-atlas recolor differs from colored atlas")
        loadout_report["global_unique_pose_count"] = len({pixel_hash(im) for im in frames.values()})
    report["status"], report["errors"] = ("pass" if not errors else "fail"), errors
    report["checks"] = ["46 native RGBA 19×21 frames", "Binary alpha and one connected body per frame",
                        "No clipping in 16px overscan; color and ID crop match native rendering",
                        "Unique frames within each animation", "Exact written frame/strip/atlas coordinates",
                        "Matching indexed geometry and exact recolor round-trip for every frame and full atlas",
                        "Transparent unused cells in colored and indexed atlases"]
    write_json(output / "validation.json", report)
    if errors:
        raise RuntimeError("Guard validation failed:\n" + "\n".join(errors))

    write_json(output / "animation_spec.json", spec)
    write_json(output / "palette_ids.json", ids)
    write_json(output / "palette_schema.json", exported_palette_schema(renderer))
    base = all_frames["spear_shield"]
    contact_entries = [{"label": record["name"].replace("_", " ").upper(), "caption": record["phase"], "image": base[record["name"]]} for record in spec["frames"]]
    contact_entries.insert(19, None)  # Keep all four attack phases on one preview row.
    contact = gallery(output, "guard_animation_preview.png", "VILLAGE GUARD / ANIMATION POSES",
                      f"Spear + shield · Seed {renderer.SEEDS['spear_shield']} · 23 poses · Native 19 × 21",
                      contact_entries,
                      columns=5, scale=8)
    lineup = gallery(output, "guard_loadout_lineup_preview.png", "VILLAGE GUARD / TWO LOADOUTS",
                     "Matching 19 × 21 frames · Right-facing · Separate loadout artwork",
                     [{"label": spec["loadout_labels"][loadout].upper(), "caption": f"Same guard / seed {renderer.SEEDS[loadout]}", "image": all_frames[loadout]["stand_01"]} for loadout in renderer.LOADOUTS], columns=2, scale=16)
    sample_entries, sample_manifest = [], []
    sample_seeds = list(dict.fromkeys([*renderer.SEEDS.values(), 1101, 2202, 3303, 4404, 5505, 6606]))[:6]
    for seed in sample_seeds:
        palette = renderer.make_palette(seed)
        im = renderer.render("stand", 0, loadout="spear_shield", seed=seed, padding=0)
        if decode_indexed(indexed_frames["spear_shield"]["stand_01"], palette, ids).tobytes() != im.tobytes():
            raise RuntimeError(f"Palette sample seed {seed} does not recolor consistently")
        folder = output / "palette_samples"
        folder.mkdir(exist_ok=True)
        im.save(folder / f"guard_seed_{seed}_19x21.png")
        write_json(folder / f"palette_seed_{seed}.json", {"seed": seed, "colors": palette})
        sample_entries.append({"label": f"SEED {seed}", "caption": "Same spear + shield pose", "image": im})
        sample_manifest.append({"loadout": "spear_shield", "pose": "stand_01", "seed": seed,
                                "image": f"palette_samples/guard_seed_{seed}_19x21.png", "palette": f"palette_samples/palette_seed_{seed}.json"})
    sample_preview = gallery(output, "guard_palette_samples_preview.png", "VILLAGE GUARD / SEEDED COLORS",
                             "One identical pose · Six seeds · Colors stay consistent across animations", sample_entries)
    gifs = {}
    idle = spec["animation_aliases"]["idle"]
    sequence, durations = coalesce_exposures(idle["sequence"], idle["durations_ms"])
    for loadout in renderer.LOADOUTS:
        loadout_frames = all_frames[loadout]
        label = spec["loadout_labels"][loadout].upper()
        gifs[f"{loadout}_idle"] = make_gif(output, f"{loadout}_idle", f"{label} / IDLE", sequence, durations, loadout_frames, records)
        for animation in ("walk", "wave", "flee"):
            anim = spec["animations"][animation]
            gifs[f"{loadout}_{animation}"] = make_gif(output, f"{loadout}_{animation}", f"{label} / {animation.upper()}",
                                                     anim["sequence"], anim["durations_ms"], loadout_frames, records)
        attack = spec["animations"]["attack"]
        gifs[f"{loadout}_attack"] = make_gif(output, f"{loadout}_attack", f"{label} / ATTACK",
                                             ["stand_01"] + attack["sequence"] + ["stand_01"],
                                             [400] + attack["durations_ms"] + [650], loadout_frames, records)
        gifs[f"{loadout}_sleep"] = make_gif(output, f"{loadout}_sleep", f"{label} / SLEEP", ["sleep_01"], [1600], loadout_frames, records)
    html_name = make_html(output, spec, renderer)
    draft = HERE / "README_draft.txt"
    (output / "README.txt").write_text(draft.read_text(encoding="utf-8"), encoding="utf-8")
    source_dir = output / "source"
    source_dir.mkdir(exist_ok=True)
    for name in ("draw_guard.py", "villager_base.py", "generate_guard.py", "package_guard.py", "animation_spec.json", "README_draft.txt",
                 "generation_notes.txt", "native_art_validation.json", "pose_invariants.json"):
        source, target = HERE / name, source_dir / name
        if source.is_file() and source.resolve() != target.resolve():
            shutil.copy2(source, target)
    concept = HERE / "guard_equipment_concept.png"
    if concept.is_file():
        shutil.copy2(concept, source_dir / "concept.png")
    (source_dir / "requirements.txt").write_text("Pillow>=10.1\n", encoding="utf-8")
    manifest = {
        "character": "Village guard", "frame_size": [W, H], "body_rect": list(renderer.BODY_RECT),
        "pose_count_per_loadout": 23, "loadout_count": 2, "native_frame_count": 46,
        "loadout_examples": {loadout: {"seed": renderer.SEEDS[loadout], "atlas": spec["asset_patterns"]["atlas"].format(loadout=loadout),
                                  "indexed_atlas": spec["asset_patterns"]["palette_ids_atlas"].format(loadout=loadout),
                                  "palette": spec["asset_patterns"]["example_palette"].format(loadout=loadout)} for loadout in renderer.LOADOUTS},
        "metadata": "animation_spec.json", "palette_schema": "palette_schema.json", "palette_ids": "palette_ids.json", "validation": "validation.json",
        "previews": {"contact": contact, "loadout_lineup": lineup, "palette_samples": sample_preview},
        "palette_samples": sample_manifest, "gif_previews": gifs, "interactive_preview": html_name,
        "preview_notes": {
            "native_assets": "Core deliverables contain 46 loadout pose files. The six additional palette samples reuse one spear/shield pose with other seeds.",
            "gif_idle": "Consecutive identical stand exposures are combined as 1300ms followed by breathe650ms, preserving the optional idle alias timing.",
            "gif_attack": "Review shows stand400ms, all four attack poses at their metadata durations, then stand650ms. It adds no new pose or native frame.",
            "gif_sleep": "The one sleep pose is displayed as a static held GIF; its metadata duration remains null.",
            "interactive_preview": "All primary animations and the idle alias can be inspected. Null states hold; timed actions hold their final pose for inspection. Skin/hair/clothing use matching seeded xorshift32 randomization and indexed recoloring. Changing seed or weapons preserves playback progress; switching weapons also preserves the seed. Loadout example explicitly restores the selected example seed.",
            "downloads": "Viewer downloads are native 76×231 RGBA atlases and matching {seed,colors} palette JSONs.",
        },
        "editable_source_files": sorted(path.relative_to(output).as_posix() for path in source_dir.iterdir() if path.is_file()),
        "generate_example": "python source/generate_guard.py --loadout spear_shield --seed 123 --count 6 --out generated_guards",
        "rebuild": "Install source/requirements.txt, then run python source/package_guard.py. Output defaults to this package directory.",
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
            "zip_size_bytes": zip_path.stat().st_size, "native_frame_count": 46,
            "unique_pose_counts": {loadout: report["loadouts"][loadout]["global_unique_pose_count"] for loadout in renderer.LOADOUTS},
            "previews": manifest["previews"], "interactive_preview": html_name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--zip", dest="zip_path", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    zip_path = (args.zip_path or output.parent / "village_guard_19x21_assets.zip").resolve()
    print(json.dumps(build(output, zip_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
