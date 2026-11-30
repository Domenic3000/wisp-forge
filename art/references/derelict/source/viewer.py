"""Build an offline preview from the same room, connector, and enemy files used by the kit."""
import base64
import json
from pathlib import Path


PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Derelict ships · Wisp Forge</title>
<style>
:root{color-scheme:dark;background:#10171c;color:#e1e9e7;font:15px/1.45 system-ui,sans-serif}*{box-sizing:border-box}
body{margin:0}main{max-width:1500px;margin:auto;padding:clamp(12px,3vw,40px)}
header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:13px}
h1{font-family:Georgia,serif;font-weight:400;letter-spacing:.01em;font-size:clamp(26px,3vw,40px);margin:0}
.toolbar,.keys,.touch{display:flex;align-items:center;flex-wrap:wrap;gap:8px 14px}
label,.keys{font-size:13px;color:#c0cdcf}select,button{background:#202d33;border:1px solid #536569;color:#e0eceb;border-radius:5px;padding:5px 8px;font:inherit}
button{cursor:pointer}.field{display:flex;gap:6px;align-items:center}input{accent-color:#b0d5c7}
canvas{display:block;width:100%;image-rendering:pixelated;background:#111820}.frame{border:1px solid #414f55;overflow:hidden}
.frame:focus-within{outline:2px solid #b0d5c7}footer{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;margin-top:11px;gap:12px}
kbd{font-family:ui-monospace,monospace;color:#e0e7e7;background:#203038;border-radius:3px;padding:2px 5px}
.touch{display:none}output{font:13px ui-monospace,monospace;color:#c5dacf}
@media(pointer:coarse){.touch{display:flex}.touch button{min-width:45px;min-height:42px;touch-action:none}.keys{display:none}}
@media(max-width:520px){main{padding:10px}header{align-items:start}.toolbar{gap:6px 9px}}
</style><main><header><h1>Derelict ships</h1><div class="toolbar"><label class="field">Ship <select id="seed"></select></label>
<label class="field">Enemy pose <select id="poses"><option value="cycle">Cycle</option></select></label>
<label class="field">Visit <select id="visit"></select></label><button id="power">Cut room power</button>
<label><input type="checkbox" id="geometry"> Geometry</label><button id="restart">Restart</button></div></header>
<div class="frame"><canvas id="view" width="416" height="176" tabindex="0" aria-label="Walkable ship layout"></canvas></div>
<footer><div class="keys"><span><kbd>←</kbd> <kbd>→</kbd> move</span><span><kbd>Space</kbd> jump</span><span><kbd>↑</kbd> <kbd>↓</kbd> ladder</span><span><kbd>F</kbd> practice cast</span></div>
<div class="touch"><button data-key="left" aria-label="Move left">←</button><button data-key="right" aria-label="Move right">→</button><button data-key="up" aria-label="Climb up">↑</button><button data-key="down" aria-label="Climb down">↓</button><button data-key="jump">Jump</button><button data-key="cast">Cast</button></div>
<output id="location" aria-live="polite"></output></footer></main>
<script>
'use strict';
const D=DATA;
const $=id=>document.getElementById(id), $$=s=>document.querySelectorAll(s),view=$('view'), g=view.getContext('2d'), img={}, keys=new Set();
let world,instances=[],ply,cam={x:0,y:0},oldTime=0,elapsed=0,intentJump=false;
let bolts=[], struck=[], nextCast=0,castUntil=-1,ladderTops=[];
let hits=[], roomsById={},castStart=-1, pendingRelease=null;
const W=10,H=25;
const intersects=(a,b)=>a[0]<b[0]+b[2] && a[0]+a[2]>b[0] && a[1]<b[1]+b[3] && a[1]+a[3]>b[1];
const bounds=()=>[ply.x-W/2,ply.y-H,W,H];
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function load(i){
 world=D.plans[i]; elapsed=0; keys.clear();intentJump=false;bolts=[];struck=world.enemies.map(()=>-9);nextCast=0;castUntil=-1;
 hits=world.enemies.map(()=>0);pendingRelease=null;
 instances=world.rooms.map(r=>{
   const make=path=>{const art=img[path],layer=document.createElement('canvas');
     layer.width=art.width;layer.height=art.height;const c=layer.getContext('2d');
     c.drawImage(art,0,0);for(const q of r.cutouts)c.clearRect(...q);return layer};
   const base=D.rooms[r.asset],on=make(base.file),off=make(base.unpowered_file);
   return {...r,on,off,powered:r.gravity!==0};
 });
 roomsById=Object.fromEntries(instances.map(r=>[r.id,r]));
 $('visit').replaceChildren();
 for(const r of instances){const foe=world.enemies.find(e=>e.room===r.id&&e.boss);
   $('visit').add(new Option(D.rooms[r.asset].name+(foe?' · '+foe.asset.replaceAll('_',' '):''),r.id))}
 ladderTops=world.rooms.flatMap(r=>r.cutouts.filter(q=>q[1]+q[3]===r.size[1]).map(q=>[r.x+q[0],r.y+q[1],q[2]]));
 const [x,y]=world.player_spawn;ply={x,y,v:0,vx:0,ground:true,face:1,climb:false,zero:false,flight:'drift'};
 ply.walkTime=0;ply.moving=false;cam=target();render();
}
function target(){return {x:clamp(ply.x-view.width*.44,0,Math.max(0,world.size[0]-view.width)),y:clamp(ply.y-view.height*.66,-12,Math.max(-12,world.size[1]-view.height+12))}}
function swayPhase(e){return elapsed*.9+e.x*.013}
function facingLeft(e){return roomsById[e.room].powered?e.facing==='left':Math.cos(swayPhase(e))<0}
function currentRoom(){return instances.find(r=>ply.x>=r.x&&ply.x<r.x+r.size[0]&&ply.y-H/2>=r.y&&ply.y-H/2<r.y+r.size[1])}
function moveTo(id){const r=roomsById[id];
 ply.x=r.x+Math.min(38,r.size[0]/4);ply.y=r.y+112;ply.v=0;ply.vx=0;ply.ground=true;ply.climb=false;ply.zero=!r.powered;
 ply.flight='drift';ply.flightStart=elapsed;ply.moving=false;keys.clear();intentJump=false;pendingRelease=null;castUntil=-1;cam=target();render();view.focus()}
function actorPos(e){
 const room=roomsById[e.room],spec=D.enemies[e.asset];
 const airborne=['hover','fly','float','drift','air'].includes(spec.movement);
 const dockedY=room.y+112, centerY=room.y+64+spec.pivot[1]-spec.frame_size[1]/2;
 if(room.powered)return [e.x,room.gravity===1?e.y:airborne?centerY:dockedY];
 // Lift ground pivots by a few body heights and keep every hitbox inside its host room.
 const [x,y,w,h]=spec.hitbox,dx=x-spec.pivot[0];
 const angle=swayPhase(e),ox=Math.sin(angle)*(e.boss?6:11),oy=Math.sin(angle*1.3)*5;
 return [clamp(e.x+ox,room.x+12-dx,room.x+room.size[0]-12-dx-w),
   clamp((room.gravity===0?e.y:centerY)+oy,room.y+19-y+spec.pivot[1],room.y+109-y+spec.pivot[1]-h)];
}
function enemyBounds(e){const spec=D.enemies[e.asset],[x,y,w,h]=spec.hitbox,[ax,ay]=actorPos(e);
 const dx=x-spec.pivot[0];return [ax+(facingLeft(e)?-dx-w:dx),ay-spec.pivot[1]+y,w,h]}
function stepBolts(dt){
 if(keys.has('cast')&&elapsed>=nextCast){
    castStart=elapsed;nextCast=elapsed+.32;
    if(ply.zero){
      const frames=D.mageZero.animations.cast.frames,index=frames.findIndex(f=>f.cue==='release');
      const delay=frames.slice(0,index).reduce((s,f)=>s+f.duration_ms,0)/1000;
      castUntil=elapsed+frames.reduce((s,f)=>s+f.duration_ms,0)/1000;
      pendingRelease={at:elapsed+delay,offset:frames[index].emitter_offset,zero:true};
    }else{castUntil=elapsed+.1;pendingRelease={at:elapsed,offset:D.castOffset,zero:false}}
 }
 if(pendingRelease&&pendingRelease.zero!==ply.zero){pendingRelease=null;castUntil=-1}
 if(pendingRelease&&elapsed>=pendingRelease.at){
    const [x,y]=pendingRelease.offset;
    const tip=ply.x+x*ply.face,shaft=[Math.min(tip,ply.x),ply.y+y-1,Math.abs(x),2];
    if(!world.solids.some(s=>intersects(shaft,s)))bolts.push({x:tip,y:ply.y+y,dir:ply.face,ttl:1.0});
    pendingRelease=null;
 }
 bolts=bolts.filter(b=>{
    b.x+=230*b.dir*dt;b.ttl-=dt;
    const box=[b.x-2,b.y-1,4,2];
    if(b.ttl<=0||world.solids.some(s=>intersects(box,s)))return false;
    const i=world.enemies.findIndex((e,i)=>elapsed-struck[i]>=2.5&&intersects(box,enemyBounds(e)));
    if(i!==-1){hits[i]++;
      if(hits[i]>=(world.enemies[i].boss?3:1)){struck[i]=elapsed;hits[i]=0}
      return false}
    return true
 })
}
function update(dt){
 const dir=Number(keys.has('right'))-Number(keys.has('left')),vert=Number(keys.has('down'))-Number(keys.has('up'));
 const room=currentRoom(),zero=!!room&&!room.powered;
 if(zero!==ply.zero){ply.zero=zero;ply.v=clamp(ply.v,-100,100);ply.climb=false;ply.ground=false}
 if(dir)ply.face=dir;
 const ladder=world.ladders.find(l=>ply.x>=l[0]+3&&ply.x<=l[0]+l[2]-3&&ply.y>l[1]-3&&ply.y-H<l[1]+l[3]);
 if(!ladder||dir&&!vert||zero)ply.climb=false;
 if(vert&&ladder&&!zero)ply.climb=true;
 if(!zero&&intentJump&&(ply.ground||ply.climb)){ply.climb=false;ply.ground=false;ply.v=-196}
 intentJump=false;
 const ox=ply.x,oy=ply.y;
 if(zero){
   const braking=keys.has('jump'),damping=Math.exp(-dt*(braking?10:.24)),m=Math.hypot(dir,vert)||1;
   const motion=braking?'brake':dir||vert?'thrust':'drift';
   if(motion!==ply.flight||ply.flightStart===undefined){ply.flightStart=elapsed;ply.flight=motion}
   ply.vx=clamp(ply.vx*damping+(braking?0:dir/m*212*dt),-110,110);
   ply.v=clamp(ply.v*damping+(braking?0:vert/m*212*dt),-110,110);
 }else{
   ply.vx=dir*80;
   ply.v=ply.climb?vert*70:Math.min(300,ply.v+470*dt);
 }
 ply.x+=ply.vx*dt;
 for(const s of world.solids)if(intersects(bounds(),s)){ply.x=ply.vx>0?s[0]-W/2:ply.vx<0?s[0]+s[2]+W/2:ox;ply.vx=0}
 ply.y+=ply.v*dt;ply.ground=false;
 for(const s of world.solids){
   if(!intersects(bounds(),s))continue;
   if(ply.v>=0&&oy<=s[1]+.1){ply.y=s[1];ply.ground=true;ply.climb=false;ply.v=0}
   else if(ply.v<0&&oy-H>=s[1]+s[3]-.1){ply.y=s[1]+s[3]+H;ply.v=0}
 }
 if(ply.climb&&vert<0){
  for(const [left,top,width] of ladderTops)if(ply.x>=left&&ply.x<left+width&&oy>=top&&ply.y<=top){
   ply.y=top;ply.v=0;ply.ground=true;ply.climb=false}
 }
 // A flush ladder lip can be walked over or entered deliberately from above.
 if(!zero&&!ply.climb&&ply.v>=0&&!keys.has('down')){
  for(const l of ladderTops){const top=l[1];if(oy<=top+.1&&ply.y>=top&&ply.x+W/2>l[0]&&ply.x-W/2<l[0]+l[2]){
   ply.y=top;ply.v=0;ply.ground=true}}
 }
 if(ply.y>world.size[1]+32)load($('seed').selectedIndex);
 ply.moving=Math.abs(ply.x-ox)>.001&&ply.ground;
 if(ply.moving)ply.walkTime+=dt;else ply.walkTime=0;
 elapsed+=dt;stepBolts(dt);const aim=target(),follow=1-Math.exp(-dt*10);
 cam.x+=(aim.x-cam.x)*follow;cam.y+=(aim.y-cam.y)*follow;
}
function sequence(frames,t){const ds=frames.map(f=>Number(f.duration_ms)||160);let time=t%ds.reduce((a,b)=>a+b,0);for(let i=0;i<ds.length;i++){if(time<ds[i])return frames[i];time-=ds[i]}return frames[0]}
function render(){
 if(!world)return;
 const cx=Math.round(cam.x),cy=Math.round(cam.y);g.imageSmoothingEnabled=false;
 g.fillStyle='#111820';g.fillRect(0,0,view.width,view.height);
 for(const [file,k] of [['parallax/starfield.png',.09],['parallax/wreckage.png',.24]]){
   const im=img[file],dx=-((Math.round(cx*k)%im.width+im.width)%im.width);
   const dy=clamp(Math.round((view.height-im.height)/2-cy*k),view.height-im.height,0);
   for(let x=dx;x<view.width;x+=im.width)g.drawImage(im,x,dy);
 }
 g.save();g.translate(-cx,-cy);const visible=(x,w)=>x+w>=cx&&x<cx+view.width;
 for(const r of instances)if(visible(r.x,r.size[0]))g.drawImage(r.powered?r.on:r.off,r.x,r.y);
 for(const p of [...world.props,...world.fixtures]){const q=D.props[p.asset],room=roomsById[p.room];
  const im=img[q.states?q.states[room.powered?'powered':p.off_state]:q.file];
  if(visible(p.x-q.anchor[0],im.width))g.drawImage(im,p.x-q.anchor[0],p.y-q.anchor[1]);}
 for(const c of world.connectors){const im=img['connectors/'+c.asset+'.png'];if(visible(c.x,im.width))g.drawImage(im,c.x,c.y);}
 for(const [i,e] of world.enemies.entries()){if(!visible(e.x-40,80))continue;const spec=D.enemies[e.asset],an=spec.animations;
   const phase=(elapsed*1000+i*370)%3700, sel=$('poses').value;
   const age=(elapsed-struck[i])*1000,dropping=age<2500;
   if(dropping&&age>=an.death.frames.reduce((s,f)=>s+f.duration_ms,0))continue;
   const room=roomsById[e.room];
   const defaultKey=room.powered?(phase<750?'idle':phase<1900?'move':phase<2420?'windup':phase<2970?'attack':'recover'):
     (Math.abs(Math.cos(swayPhase(e)))<.19?'zero_g_turn':phase>=2420&&phase<3070?(an.zero_g_attack?'zero_g_attack':'attack'):'zero_g_drift');
   const chosen=dropping?'death':sel==='cycle'?defaultKey:sel;
   const key=an[chosen]?chosen:an[defaultKey]?defaultKey:'idle';
   const f=sequence(an[key].frames,dropping?age:elapsed*1000+i*154),[sx,sy,w,h]=f.rect;
   const [ax,ay]=actorPos(e);g.save();g.translate(Math.round(ax),Math.round(ay));if(facingLeft(e))g.scale(-1,1);
   g.drawImage(img[spec.sheet],sx,sy,w,h,-spec.pivot[0],-spec.pivot[1],w,h);g.restore();
   if(e.boss&&!dropping&&hits[i]){const [bx,by,bw]=enemyBounds(e);
    for(let n=0;n<3;n++){g.fillStyle=n<3-hits[i]?'#faaf81':'#4a3a39';g.fillRect(Math.round(bx+bw/2-7+n*5),Math.round(by-4),4,2)}}
 }
 g.save();g.translate(Math.round(ply.x),Math.round(ply.y));g.scale(ply.face,1);
 if(ply.zero){
   const a=D.mageZero,casting=elapsed<castUntil,key=casting?'cast':ply.flight;
   const frames=a.animations[key].frames,raw=((casting?elapsed-castStart:elapsed-(ply.flightStart??elapsed))*1000);
   const t=a.animations[key].loop?raw:Math.min(raw,frames.reduce((s,f)=>s+f.duration_ms,0)-.01);
   const f=sequence(frames,t);
   const [sx,sy,w,h]=f.rect;
   g.drawImage(img[a.sheet],sx,sy,w,h,-a.origin[0],-a.origin[1],w,h)
 }
 else if(elapsed<castUntil)g.drawImage(img['mage_cast.png'],-24,-40);
 else if(ply.moving){const col=Math.floor(ply.walkTime/.11)%6;g.drawImage(img['mage_walk.png'],col*48,0,48,48,-24,-40,48,48)}
 else g.drawImage(img[ply.climb||ply.ground?'mage_preview.png':ply.v<0?'mage_jump.png':'mage_fall.png'],-24,-40);
 g.restore();
 for(const b of bolts){const x=Math.round(b.x),y=Math.round(b.y);g.fillStyle='#955ade';g.fillRect(x-(b.dir>0?5:0),y,6,2);g.fillStyle='#b5fff2';g.fillRect(x-1,y,3,2)}
 if($('geometry').checked){g.lineWidth=1;for(const [boxes,color] of [[world.solids,'#eeaf84'],[world.ladders,'#6befd1'],[world.enemies.map(enemyBounds),'#e592af'],[[bounds()],'#dbeaf5']]){
   g.strokeStyle=color;for(const [x,y,w,h] of boxes)if(visible(x,w))g.strokeRect(Math.floor(x)+.5,Math.floor(y)+.5,w-1,h-1);
 }}
 g.restore();
 const room=currentRoom();
 if(room){
   const n=D.rooms[room.asset].name+' · '+(room.powered?'powered / 1 g':'unpowered / 0 g');
   if($('location').textContent!==n)$('location').textContent=n;
   $('power').textContent=room.powered?'Cut room power':'Restore room power';$('visit').value=room.id;
   const jumpLabel=room.powered?'jump':'brake',direction=room.powered?'ladder':'thrust';
   const k=$$('.keys span');k[1].lastChild.textContent=' '+jumpLabel;k[2].lastChild.textContent=' '+direction;
   document.querySelector('[data-key="jump"]').textContent=room.powered?'Jump':'Brake';
 }
}
function tick(t){if(oldTime){let rem=Math.min((t-oldTime)/1000,.08);while(rem>.000001){const step=Math.min(rem,.01);update(step);rem-=step}}oldTime=t;render();requestAnimationFrame(tick)}
const binds={ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',ArrowUp:'up',KeyW:'up',ArrowDown:'down',KeyS:'down',Space:'jump',KeyF:'cast'};
function press(k){if(k==='jump'&&!keys.has(k))intentJump=true;keys.add(k)}
document.addEventListener('keydown',e=>{if(!world||['SELECT','INPUT','BUTTON'].includes(e.target.tagName))return;const k=binds[e.code];if(k){e.preventDefault();press(k)}});
document.addEventListener('keyup',e=>keys.delete(binds[e.code]));
window.addEventListener('blur',()=>{keys.clear();intentJump=false});
for(const btn of document.querySelectorAll('[data-key]')){
 btn.onpointerdown=e=>{e.preventDefault();btn.setPointerCapture(e.pointerId);press(btn.dataset.key)};
 btn.onlostpointercapture=()=>keys.delete(btn.dataset.key);
}
async function start(){
 await Promise.all(Object.entries(D.images).map(([p,u])=>new Promise((ok,fail)=>{let im=new Image();im.onload=()=>{img[p]=im;ok()};im.onerror=fail;im.src=u})));
 for(const l of D.plans)$('seed').add(new Option(String(l.seed),$('seed').options.length));
 const poses=new Set(Object.values(D.enemies).flatMap(s=>Object.keys(s.animations)));
 for(const pose of poses)$('poses').add(new Option(pose[0].toUpperCase()+pose.slice(1).replaceAll('_',' '),pose));
 $('seed').onchange=()=>{load($('seed').selectedIndex);view.focus()};$('restart').onclick=()=>{load($('seed').selectedIndex);view.focus()};
 $('poses').onchange=() => view.focus();$('geometry').onchange=() => view.focus();
 $('power').onclick=()=>{const r=currentRoom();if(r)r.powered=!r.powered;update(.00001);render();view.focus()};
 $('visit').onchange=()=>moveTo($('visit').value);
 load(0);requestAnimationFrame(tick)
}
start().catch(e=>{$('location').textContent='Preview could not start.';console.error(e)});
</script></html>"""


def build(out):
    out = Path(out)
    read = lambda path: json.loads((out / path).read_text(encoding="utf-8"))
    plans = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((out / "layouts").glob("*.json"))]
    plans = sorted((p for p in plans if isinstance(p, dict) and "player_spawn" in p),key=lambda p:p["seed"])
    assert plans
    rooms = read("rooms/rooms.json")
    props_source = next(p for p in [out / "furniture.json", out / "furniture/furniture.json"] if p.exists())
    props = read(props_source.relative_to(out))["props"]
    prop_states = read("power_art.json")["props"]
    props = {**props, **prop_states}
    enemy = {}
    for folder in ["enemies", "aliens", "bosses"]:
        enemy.update(read(f"{folder}/{folder}.json"))
    files = {v[key] for v in rooms.values() for key in ["file","unpowered_file"]}
    files.update(v["file"] for v in props.values() if "file" in v)
    for v in prop_states.values():
        files.update(v["states"].values())
    files.update(v["sheet"] for v in enemy.values())
    mage_zero=read("mage_zero_g.json")
    files.add(mage_zero["sheet"])
    files.update(["mage_preview.png", "mage_walk.png", "mage_jump.png", "mage_fall.png", "mage_cast.png",
                  "parallax/starfield.png", "parallax/wreckage.png"])
    files.update("connectors/" + c["asset"] + ".png" for p in plans for c in p["connectors"])
    images = {p: "data:image/png;base64," + base64.b64encode((out / p).read_bytes()).decode("ascii") for p in sorted(files)}
    payload = dict(plans=plans, rooms=rooms, props=props, enemies=enemy, images=images,
                   castOffset=read("mage_cast.json")["offset"],mageZero=mage_zero)
    (out / "viewer.html").write_text(PAGE.replace("D=DATA;", "D="+json.dumps(payload,separators=(",",":"))+";"),encoding="utf-8")
