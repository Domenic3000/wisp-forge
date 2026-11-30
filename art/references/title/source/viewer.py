"""Build the portable, embedded title-scene preview from the game PNGs."""
import base64
import json
from pathlib import Path


HTML = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Wisp Forge · Title scene</title>
<style>
:root{color-scheme:dark;font:14px/1.35 system-ui,sans-serif;color:#ebe7eb;background:#111020;
 --left:max(6px,env(safe-area-inset-left));--right:max(6px,env(safe-area-inset-right));
 --top:max(6px,env(safe-area-inset-top));--bottom:max(6px,env(safe-area-inset-bottom))}
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden}
main{position:fixed;inset:0;background:#111020}canvas{display:block;width:100%;height:100%;image-rendering:pixelated}
details{position:absolute;right:var(--right);bottom:var(--bottom);max-width:calc(100% - var(--left) - var(--right));
 max-height:calc(100% - var(--top) - var(--bottom));overflow:auto;overscroll-behavior:contain;
 background:#201c2bed;border:1px solid #5c5064;border-radius:7px;color:#f4edef}
details[open]{width:21rem;background:#211d2cf7}
summary{position:sticky;top:0;cursor:pointer;padding:6px 11px;min-height:30px;z-index:1;user-select:none}
details[open] summary{background:#211d2c;border-bottom:1px solid #494052}
.panel{padding:10px;display:grid;gap:10px}.choose{display:grid;gap:3px;flex:1 1 8rem;min-width:0}
.line{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
select,button{font:inherit;min-width:0;max-width:100%;color:#f5ebeb;background:#322d3b;border:1px solid #675c72;padding:5px 7px;border-radius:4px}
select{width:100%}button{cursor:pointer}button:hover,select:hover{background:#413848}
:focus-visible{outline:2px solid #eccb87;outline-offset:-2px}
.opts{display:flex;flex-wrap:wrap;gap:2px 14px}.opts label{display:flex;gap:6px;align-items:center;min-height:28px}
input{accent-color:#cdb58b;margin:0}output{margin-left:auto;font-variant-numeric:tabular-nums;color:#c8bdca}
@media(max-height:180px){.panel{gap:4px;padding:5px}summary{min-height:23px;padding:2px 7px}}
</style>
<main id="stage"><canvas id="scene" width="1" height="1" aria-label="Wisp Forge title scene with the mage on a floating ledge overlooking Verdance"></canvas>
<details id="controls"><summary>Preview controls</summary><div class="panel">
<div class="line"><label class="choose">Framing<select id="camera"><option value="auto">Adaptive</option><option value="standard">320 × 180</option><option value="padded">384 × 180</option></select></label>
<label class="choose">Mage action<select id="action"></select></label></div>
<div class="line"><button id="play">Pause</button><button id="replay">Replay</button><button id="step">Next frame</button><output id="status"></output></div>
<div class="opts"><label><input type="checkbox" id="integer">Integer scaling</label><label><input type="checkbox" id="logo" checked>Wordmark</label><label><input type="checkbox" id="mage" checked>Mage</label><label><input type="checkbox" id="scenery" checked>Moving scenery</label></div>
<div><button id="fullscreen" hidden>Fullscreen</button></div></div></details>
</main>
<script>LAYOUT_MODULE</script>
<script>
const cfg=SCENE_DATA;
const $=id=>document.getElementById(id),cv=$('scene'),c=cv.getContext('2d',{alpha:false});
const full=document.createElement('canvas');full.width=720;full.height=180;const g=full.getContext('2d',{alpha:false});
const masked=document.createElement('canvas');masked.width=full.width;masked.height=full.height;const m=masked.getContext('2d');
const inset=document.createElement('canvas');inset.width=full.width;inset.height=full.height;
const imgs={},A=cfg.actions;
let action,frame=0,playing=true,ended=false,clock=0,local=0,last=null;
let layout=null,visualState='',requestId=0;
function pick(k){action=k;frame=0;local=0;ended=A[k].frames[0].ms===null;$('action').value=k}
function advance(){const row=A[action];
 if(ended)return;
 if(frame+1<row.frames.length){frame++;ended=row.frames[frame].ms===null;return}
 if(row.next){pick(row.next);return}
 if(row.loop){frame=0;return}
 ended=true
}
function mage(){
 const f=A[action].frames[frame], [x,y,w,h]=f.rect;
 const [ox,oy]=cfg.mageOrigin,[ax,ay]=cfg.mageAt;
 const dx=168+ax-ox,dy=ay-oy;
 const cut=key=>g.drawImage(imgs[key],x,y,w,h,dx,dy,w,h);
 cut('mageBack');
 if(f.equipped!==false){const [px,py]=cfg.staffPivot,[hx,hy]=f.grip;
   g.save();g.translate(dx+hx,dy+hy);g.rotate(f.angle*Math.PI/180);g.drawImage(imgs.staff,-px,-py);g.restore()}
 cut('mageFront')
}
function buildPlanetInset(){
 const w=inset.width,h=inset.height,ctx=inset.getContext('2d');
 ctx.drawImage(imgs[cfg.layers.planet],0,0);
 const source=ctx.getImageData(0,0,w,h),out=ctx.createImageData(w,h);
 const offsets=[[0,0],[-2,0],[2,0],[0,-2],[0,2],[-1,-1],[1,-1],[-1,1],[1,1]];
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   let alpha=255;
   for(const [dx,dy] of offsets){
     const sx=Math.min(w-1,Math.max(0,x+dx)),sy=Math.min(h-1,Math.max(0,y+dy));
     alpha=Math.min(alpha,source.data[4*(sy*w+sx)+3]);
   }
   out.data[4*(y*w+x)+3]=alpha;
 }
 ctx.putImageData(out,0,0)
}
function drawShifted(ctx,img,x){
 ctx.drawImage(img,x,0);
 if(x>0)ctx.drawImage(img,0,0,1,img.height,0,0,x,img.height)
}
function compose(tree,planetCloud,far,near,drawMage,drawLogo){
 const layer=key=>imgs[cfg.layers[key]];
 g.imageSmoothingEnabled=false;
 g.drawImage(layer('sky'),0,0);g.drawImage(layer('stars_moon'),0,0);g.drawImage(layer('planet'),0,0);
 m.clearRect(0,0,masked.width,masked.height);m.globalCompositeOperation='source-over';
 drawShifted(m,layer('planet_clouds'),planetCloud);
 m.globalCompositeOperation='destination-in';m.drawImage(inset,0,0);
 m.globalCompositeOperation='source-over';g.drawImage(masked,0,0);
 drawShifted(g,layer('cloud_far'),far);drawShifted(g,layer('cloud_near'),near);
 g.drawImage(layer('cliff'),0,0);g.drawImage(imgs[cfg.trees[tree]],0,0);
 if(drawMage)mage();
 if(drawLogo){const [x,y]=cfg.logoAt;g.drawImage(imgs.logo,168+x,y)}
}
function paint(force=false){
 if(!layout||!action)return;
 const sceneT=$('scenery').checked?clock:0;
 const drift=(amp,period)=>Math.round(amp*(1-Math.cos(sceneT*2*Math.PI/period))/2);
 const tree=Math.floor(sceneT/cfg.treesFrameMs)%cfg.trees.length;
 const cloud=drift(4,15500),far=drift(3,18700),near=drift(6,12200);
 const drawMage=$('mage').checked,drawLogo=$('logo').checked;
 const state=[tree,cloud,far,near,drawMage?action:'',drawMage?frame:'',drawLogo].join(',');
 const changed=state!==visualState;
 if(changed){compose(tree,cloud,far,near,drawMage,drawLogo);visualState=state}
 if(changed||force){
   const s=layout.panoramaSource,d=layout.destination;
   c.imageSmoothingEnabled=false;
   if(force){c.fillStyle='#111020';c.fillRect(0,0,cv.width,cv.height)}
   c.drawImage(full,s.x,s.y,s.width,s.height,d.x,d.y,d.width,d.height)
 }
 const status=(frame+1)+' / '+A[action].frames.length+(ended?' · held':'');
 if($('status').textContent!==status)$('status').textContent=status;
 const label=playing?'Pause':'Play';
 if($('play').textContent!==label)$('play').textContent=label
}
function resize(){
 const box=$('stage').getBoundingClientRect(),ratio=window.devicePixelRatio||1;
 const w=Math.max(1,Math.round(box.width*ratio)),h=Math.max(1,Math.round(box.height*ratio));
 if(cv.width!==w)cv.width=w;
 if(cv.height!==h)cv.height=h;
 layout=WispTitleLayout.fit(w,h,{integerScale:$('integer').checked,view:$('camera').value});
 paint(true)
}
function watchDpr(){
 if(!window.matchMedia)return;
 const mq=window.matchMedia('(resolution: '+window.devicePixelRatio+'dppx)');
 function change(){
   if(mq.removeEventListener)mq.removeEventListener('change',change);else mq.removeListener(change);
   resize();watchDpr()
 }
 if(mq.addEventListener)mq.addEventListener('change',change);else mq.addListener(change)
}
function schedule(){
 if(playing&&!requestId)requestId=requestAnimationFrame(animate)
}
function animate(t){
 requestId=0;if(!playing)return;
 const delta=last===null?0:Math.min(100,t-last);last=t;
 clock+=delta;
 const duration=A[action].frames[frame].ms;
 if(!ended&&duration!==null){local+=delta;if(local>=duration){const carry=local-duration;advance();local=carry}}
 paint();schedule()
}
async function init(){
 await Promise.all(Object.entries(cfg.images).map(([key,url])=>new Promise((ok,fail)=>{const img=new Image();img.onload=()=>{imgs[key]=img;ok()};img.onerror=()=>fail(new Error('Cannot load '+key));img.src=url})));
 buildPlanetInset();
 for(const [key,v] of Object.entries(A))$('action').add(new Option(v.label,key));
 pick(cfg.first);resize();
 $('action').onchange=()=>{pick($('action').value);paint()};
 $('play').onclick=()=>{playing=!playing;last=null;paint();schedule()};
 $('replay').onclick=()=>{pick(action);playing=true;last=null;paint();schedule()};
 $('step').onclick=()=>{playing=false;local=0;advance();paint()};
 for(const id of ['logo','mage','scenery'])$(id).onchange=()=>paint();
 for(const id of ['camera','integer'])$(id).onchange=resize;
 if(window.ResizeObserver)new ResizeObserver(resize).observe($('stage'));
 window.addEventListener('resize',resize);window.visualViewport?.addEventListener('resize',resize);
 watchDpr();
 if(document.fullscreenEnabled){
   const button=$('fullscreen');button.hidden=false;
   button.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();
                                else await $('stage').requestFullscreen()}catch(e){button.title=e.message}};
   document.addEventListener('fullscreenchange',()=>{button.textContent=document.fullscreenElement?'Exit fullscreen':'Fullscreen';resize()})
 }
 schedule()
}
init().catch(e=>{$('controls').open=true;$('status').textContent=e.message})
</script></html>"""


def build_viewer(out,scene_spec,mage_spec):
    out=Path(out)
    panorama=scene_spec["panorama"]
    layers=panorama["layers"]
    trees=panorama["trees"]
    logo=scene_spec["logo"]
    files={f:f for f in [*layers.values(),*trees]}
    files.update(logo=logo,mageBack="mage/"+mage_spec["back"],
                 mageFront="mage/"+mage_spec["front"],staff="mage/"+mage_spec["staff"]["file"])
    imgs={key:"data:image/png;base64,"+base64.b64encode((out/path).read_bytes()).decode("ascii")
          for key,path in files.items()}
    rows={}
    for name,row in mage_spec["animations"].items():
        rows[name]={"frames":[{"rect":f["rect"],"grip":f["grip_center"],"ms":f["duration_ms"],
                               "angle":f["staff_degrees"]} for f in row["frames"]],
                    "label":name.capitalize(),"loop":row["playback"]=="loop",
                    "next":"channelling" if row["playback"]=="once_then_channelling" else None}
    logo_pos=scene_spec.get("logo_origin",[102,18])
    cfg={"images":imgs,"layers":layers,"trees":trees,"treesFrameMs":scene_spec.get("trees_frame_ms",320),"mageOrigin":mage_spec["origin_edge"],
         "mageAt":mage_spec["feet_canvas"],"staffPivot":mage_spec["staff"]["pivot_center"],
         "actions":rows,"first":"waking","logoAt":logo_pos}
    module=Path(__file__).with_name("title-layout.js").read_text(encoding="utf-8")
    html=HTML.replace("LAYOUT_MODULE",module).replace("SCENE_DATA",json.dumps(cfg,separators=(",",":")))
    (out/"viewer.html").write_text(html,encoding="utf-8")
