"""Weightless mage poses. The three drawing passes keep the separate staff aimable."""
import json
from math import sin, cos, radians
from pathlib import Path
from PIL import Image, ImageDraw
import mage_costume as art

class Canvas(art.Canvas):
    def __init__(self):
        self.im=art.indexed((80,64));self.d=ImageDraw.Draw(self.im)
    def rgba(self):
        box=self.im.getbbox()
        assert not box or (box[0]>=8 and box[1]>=8 and box[2]<=72 and box[3]<=56),box
        return self.im.crop((8,8,72,56)).convert('RGBA')

# neck, pelvis rake, far knee/boot, near knee/boot, free elbow/hand,
# far staff elbow/grip, cloak trailing corner, staff angle, hold.
POSES={
'drift':[
 ((24,22),-1,(18,32),(14,30),(28,32),(25,36),(20,27),(16,24),(29,25),(32,20),(9,20),10,210),
 ((24,21),-1,(18,31),(14,28),(29,31),(26,35),(20,25),(16,22),(29,24),(32,19),(8,18),12,210),
 ((24,21),-2,(17,30),(13,27),(29,30),(26,34),(20,24),(16,21),(29,24),(31,19),(9,16),15,210),
 ((24,22),-1,(18,31),(13,29),(28,31),(25,35),(20,25),(16,22),(29,25),(32,20),(10,18),12,210)],
'thrust':[
 ((27,21),-4,(19,32),(13,33),(24,34),(21,37),(21,25),(17,24),(32,22),(35,18),(8,23),38,95),
 ((28,21),-5,(17,31),(10,30),(23,33),(18,35),(21,24),(16,22),(33,21),(36,18),(5,23),45,110),
 ((28,20),-5,(17,29),(10,28),(22,33),(16,33),(21,23),(16,21),(33,21),(36,18),(5,20),47,115)],
'brake':[
 ((23,22),2,(27,31),(32,32),(24,33),(29,36),(21,24),(17,20),(28,23),(31,18),(10,16),15,100),
 ((21,23),3,(28,29),(33,30),(26,32),(30,34),(19,22),(16,17),(27,23),(29,19),(15,12),4,150)],
'cast':[
 ((23,22),-2,(18,30),(14,29),(27,32),(24,35),(19,26),(16,24),(28,23),(30,19),(10,16),18,105),
 ((26,21),-3,(18,32),(13,31),(25,34),(23,36),(20,26),(15,25),(32,22),(36,22),(6,20),90,125)]}

def frame(p):
    neck,bend,fk,ff,nk,nf,el,hand,se,grip,tip,angle,ms=p
    x,y=neck;tx,ty=tip; far,near=Canvas(),Canvas()
    # An unsupported hem bends back on itself. Two folds follow its free corners.
    edge=[(x-2,y),(x-9,y-2),(tx+4,ty+1),tip,(tx+1,ty+5),(tx-1,ty+8),
          (tx+4,ty+7),(tx+6,ty+8),(x-5,y+9),(x+1,y+6)]
    far.poly('i',*edge)
    far.poly('s',(x-3,y+1),(x-9,y-1),(tx+4,ty+2),(tx+1,ty+1),(tx+2,ty+5),(tx+1,ty+7),(tx+5,ty+6),(x-5,y+8))
    far.ln('h',(tx+2,ty+2),(tx+6,ty+3),(x-4,y+1))
    far.ln('g',(tx+2,ty+6),(tx+6,ty+5),(x-5,y+6))
    art.leg(far,(x+bend,y+7),fk,ff,True)
    art.leg(far,(x+1+bend,y+7),nk,nf,False)
    art.sleeve(far,(x+2,y+1),se,grip,False)
    art.fist(near,grip,False)
    art.torso(near,x,y,bend)
    near.stamp(art.HOOD,x-6,y-9)
    art.sleeve(near,(x-2,y+2),el,hand,True)
    return far.rgba(),near.rgba()

def export(out):
    out=Path(out);folder=out/'mage_zero_g';folder.mkdir(parents=True,exist_ok=True)
    cols=4;w,h=64,48
    sheets={key:Image.new('RGBA',(w*cols,h*len(POSES))) for key in ['equipped','body','back','front']}
    staff,mask,pivot=art.staff();staff=staff.convert('RGBA');staff.save(folder/'staff.png');mask.save(folder/'gem_mask.png')
    spec=dict(sheet='mage_zero_g/equipped.png',file='mage_zero_g/equipped.png',body='mage_zero_g/body.png',
              back='mage_zero_g/back.png',front='mage_zero_g/front.png',staff='mage_zero_g/staff.png',gem_mask='mage_zero_g/gem_mask.png',
              staff_pivot=[3.5,21.5],staff_emitter=[3.5,4.5],frame_size=[w,h],origin=[24,40],animations={})
    for row,(key,poses) in enumerate(POSES.items()):
        frames=[];seen=set()
        for i,p in enumerate(poses):
            back,front=frame(p);grip=p[8];angle=p[-2];ms=p[-1];gx,gy=grip
            tile=Image.new('RGBA',(65,65));tile.alpha_composite(staff,(32-pivot[0],32-pivot[1]))
            tile=tile.rotate(-angle,Image.Resampling.NEAREST,center=(32.5,32.5))
            l,t,r,b=tile.getbbox();assert l+gx>=32 and t+gy>=32 and r+gx<=96 and b+gy<=80
            equipped=back.copy();equipped.alpha_composite(tile,(gx-32,gy-32));equipped.alpha_composite(front)
            assert equipped.tobytes() not in seen
            seen.add(equipped.tobytes())
            for k,im in [('back',back),('front',front),('body',Image.alpha_composite(back,front)),('equipped',equipped)]:
                sheets[k].paste(im,(i*w,row*h))
            theta=radians(angle)
            frames.append(dict(rect=[i*w,row*h,w,h],duration_ms=ms,grip_center=[gx+.5,gy+.5],staff_degrees=angle,
                               emitter_offset=[round(gx+.5+17*sin(theta)-24,2),round(gy+.5-17*cos(theta)-40,2)]))
        if key=='cast':frames[-1]['cue']='release'
        spec['animations'][key]=dict(row=row,frames=frames,loop=key in ('drift','thrust'))
    for k,im in sheets.items():im.save(folder/(k+'.png'))
    (out/'mage_zero_g.json').write_text(json.dumps(spec,indent=2))
    return spec
