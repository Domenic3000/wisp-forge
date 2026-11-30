"""Title-only mage acting and wind motion. Each pose uses a 48 by 32 native cell."""
import json
from math import cos, radians, sin
from pathlib import Path
from PIL import Image, ImageDraw
try:
    from . import mage_costume as art
except ImportError:
    import mage_costume as art

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"outputs/Wisp_Forge_Title/mage"
GROUPS=[
    ("waking",["Kneeling","Head lifts","Rising","Standing","Lifting the staff","Staff raised"],[700,400,250,250,200,300],[0,0,5,0,15,30]),
    ("channelling",["Ripple at collar","Ripple travels","Hem lifts","Hem settles"],[220]*4,[30]*4),
    ("gust",["Gust hits","Wind eases"],[150,200],[25,28]),
    ("glance",["Over the shoulder","Turning back"],[500,200],[30,30]),
    ("starting",["Drawing back","Casting down","Holding the cast"],[150,120,None],[-20,120,120])]

class Cell(art.Canvas):
    def __init__(self):
        self.im=art.indexed((64,48));self.d=ImageDraw.Draw(self.im)
    def finish(self):
        bbox=self.im.getbbox()
        if bbox:
            l,t,r,b=bbox
            assert 8<=l<r<=56 and 8<=t<b<=40,tuple(v-8 for v in bbox)
        return self.im.crop((8,8,56,40)).convert("RGBA")

# Neck, hood top-left, pelvis rake, free elbow and palm, staff elbow and fist.
K=[
 ((23,21),(19,13),-2,(28,24),(32,25),(26,22),(32,21)),
 ((23,20),(17,11),-1,(28,24),(32,25),(26,21),(32,21)),
 ((24,18),(17,9),-1,(28,21),(32,24),(28,20),(32,21)),
 ((24,16),(17,7),0,(29,21),(31,23),(27,20),(32,21)),
 ((24,16),(17,7),0,(31,19),(35,16),(28,17),(32,15)),
 ((24,16),(17,7),0,(32,16),(39,11),(29,15),(31,10)),
 ((24,16),(17,7),0,(32,16),(39,10),(29,15),(31,9)),
 ((24,15),(17,6),0,(32,15),(39,9),(29,14),(31,8)),
 ((24,15),(17,6),0,(32,15),(39,9),(29,14),(31,8)),
 ((24,16),(17,7),0,(32,16),(39,10),(29,15),(31,9)),
 ((23,17),(15,8),1,(32,10),(27,6),(28,16),(30,11)),
 ((24,16),(17,7),0,(32,14),(36,10),(29,15),(31,10)),
 ((24,16),(16,7),0,(32,16),(38,12),(29,15),(31,9)),
 ((24,16),(17,7),0,(32,16),(39,11),(29,15),(31,9)),
 ((21,18),(13,9),3,(28,21),(33,21),(19,15),(19,10)),
 ((28,18),(23,9),-4,(21,22),(17,23),(34,20),(39,22)),
 ((27,17),(22,8),-3,(20,22),(17,24),(33,20),(38,22)),
]
# Three stations from the shoulder to the trailing end. Each tuple is
# x, upper edge and lower edge. The four channel poses advance the crest.
CLOAK=[
 [(17,25,29),(12,27,30),(8,28,31)],[(18,24,29),(13,26,30),(7,28,31)],
 [(18,21,28),(12,24,29),(7,27,30)],[(18,19,25),(12,20,27),(6,23,28)],
 [(17,17,23),(10,19,25),(4,20,26)],[(16,15,22),(9,16,23),(3,18,23)],
 [(16,14,21),(9,16,24),(3,19,24)],[(16,16,23),(9,14,22),(3,17,23)],
 [(16,18,24),(9,16,22),(3,13,19)],[(16,16,23),(9,19,25),(3,18,22)],
 [(15,16,20),(8,15,21),(1,16,20)],[(16,17,22),(9,17,23),(3,17,23)],
 [(16,15,22),(10,18,25),(4,19,24)],[(16,16,23),(10,16,23),(3,17,22)],
 [(16,21,26),(11,24,29),(6,25,29)],[(23,20,25),(22,24,28),(28,26,30)],
 [(20,19,25),(15,22,27),(10,23,28)]]
TIP_OFF=[0,0,0,-1,-2,-3,-3,-2,-3,-2,-4,-3,-3,-2,-2,-1,-2]

def cloak(c,j,tx,ty):
    root=(tx-3,ty); a,b,z=CLOAK[j]
    def pt(t,f):return (t[0],round(t[1]+(t[2]-t[1])*f))
    hem=(z[0]+2,z[2]-1);low=(b[0]+1,b[2])
    silhouette=[root,pt(a,0),pt(b,0),pt(z,0),pt(z,.45),hem,low,pt(a,1),(tx+1,ty+7)]
    c.poly("s",*silhouette)
    c.poly("p",root,pt(a,0),pt(b,0),pt(z,0),pt(z,.32),pt(b,.38),pt(a,.29))
    c.poly("v",root,pt(a,.43),pt(b,.52),pt(z,.39),hem,pt(b,.78),pt(a,.67))
    c.ln("h",pt(a,.16),pt(b,.16),pt(z,.24))
    c.ln("i",*silhouette,root)
    c.ln("g",(z[0]+2,z[2]-2),(b[0]+1,b[2]-1),(a[0],a[2]-1))
    c.dot("G",z[0]+2,z[2]-2)

def head(c,j,x,y):
    if j==0:
        # Face and folded hood tip dip toward the planted staff.
        rows=["....iiiii.....","..iiphhhhi....",".ihhhppphi....","ihpssspphhi...",
              "iivsspphhGi...","..ivvspgGGii..","...ivvspgifii.","....ivpsifffii",
              ".....ivpsiffi.","......iiiifi.."]
    elif j==12:
        rows=[".....iiii.....","...iihhhhi....","..ihlhppphi...",".ihhpspppphi..",
              "ihigGGghpsphi.",".iiiffGgvsppi.","..ieifeGvsppi.","..iffffGvsphi.",
              "...iiiigvppii.","......iiiii..."]
    elif j==13:
        rows=[".....iiii.....","...iihhhhi....","..ihlhppphi...",".ihhpsppphGi..",
              "ihisvphgGGiii.",".i.ivsgGffffii","...ivsgieffei.","...ivsgifffii.",
              "....ivpsiiii..",".....iii......"]
    else:rows=art.HOOD
    tip=TIP_OFF[j]
    if tip:
        dy= -1 if j in (5,7,10,12) else 0
        c.poly("i",(x+5,y+1),(x+3,y+5),(x+tip,y+5+dy),(x+1,y+3+dy))
        c.ln("p",(x+tip+1,y+4+dy),(x+2,y+3),(x+4,y+2))
    c.stamp(rows,x,y)

def open_hand(c,h,shield=False):
    x,y=h
    c.stamp([".G..","BB.B","kbBi",".kk."] if not shield else [".BG.","BbbB",".kbk"],x-1,y-2)

def layer_set(j):
    (tx,ty),(hx,hy),bend,fe,fh,se,sh=K[j];back=Cell();front=Cell()
    cloak(back,j,tx,ty)
    if j<2:
        legs=(((17,29),(15,31)),((27,28),(23,31)))
    elif j==2:legs=(((18,29),(16,31)),((28,25),(29,31)))
    elif j>=14:legs=(((20,27),(17,31)),((30,27),(29,31)))
    else:legs=(((22,27),(20,31)),((27,27),(27,31)))
    for k,(knee,sole) in enumerate(legs):art.leg(back,(tx-2+bend+3*k,min(27,ty+7)),knee,sole,k==0)
    art.sleeve(back,(tx+2,ty+2),fe,fh,False)
    if j>=4:open_hand(back,fh,j==10)
    # The body hides the far upper arm; only the free forearm reaches into open air.
    art.torso(back,tx,ty,bend,folded=(j<2));head(back,j,hx,hy)
    art.sleeve(back,(tx-1,ty+2),se,sh,True)
    art.fist(front,sh,True)
    if j<=2:art.fist(front,fh,False)
    # The last cast throws the loose outer corner past his legs.
    if j==15:
        front.poly("i",(23,25),(28,26),(34,26),(32,28),(28,30),(25,28))
        front.poly("p",(24,26),(28,27),(32,27),(28,29),(26,28))
        front.ln("g",(27,28),(29,28),(32,27))
    return back.finish(),front.finish()

def compose_on_scene(scene,frame_index,feet_xy):
    b,f=layer_set(frame_index)
    x,y=feet_xy[0]-24,feet_xy[1]-32
    hand=K[frame_index][-1];anchor=(x+hand[0],y+hand[1])
    staff,mask,pivot=art.staff();staff=staff.convert("RGBA")
    angle=sum([r[3] for r in GROUPS],[])[frame_index]
    # Isolated padded tile covers the whole 7 x 32 equipment at every angle.
    tile=Image.new("RGBA",(67,67));tile.alpha_composite(staff,(33-pivot[0],33-pivot[1]))
    tile=tile.rotate(-angle,resample=Image.Resampling.NEAREST,center=(33.5,33.5))
    scene.alpha_composite(b,(x,y));scene.alpha_composite(tile,(anchor[0]-33,anchor[1]-33));scene.alpha_composite(f,(x,y))
    return scene

def export(out=OUT):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    sheet=Image.new("RGBA",(288,160));bs=sheet.copy();fs=sheet.copy()
    anims={};j=0;seen=set();preview=Image.new("RGB",(6*136,5*112),"#41414d");d=ImageDraw.Draw(preview)
    for ri,(action,labels,ms,angles) in enumerate(GROUPS):
        frames=[]
        for ci,(pose,duration,angle) in enumerate(zip(labels,ms,angles)):
            b,f=layer_set(j);body=Image.alpha_composite(b,f);rect=[ci*48,ri*32,48,32]
            assert body.getbbox()[3]==32 and body.tobytes() not in seen,(j,pose)
            seen.add(body.tobytes())
            for target,im in ((sheet,body),(bs,b),(fs,f)):target.paste(im,rect[:2])
            hand=K[j][-1];theta=radians(angle)
            frames.append(dict(index=j+1,pose=pose,rect=rect,duration_ms=duration,staff_degrees=angle,grip_pixel=hand,
                               grip_center=[n+.5 for n in hand],gem_center_body=[round(hand[0]+.5+17*sin(theta),3),round(hand[1]+.5-17*cos(theta),3)]))
            if j==1:frames[-1]["cue"]="wisp_arrives"
            if j==15:frames[-1]["cue"]="cast_bolt_from_gem"
            if j==16:frames[-1]["hold_until"]="fade_complete"
            board=Image.new("RGBA",(68,53));compose_on_scene(board,j,(30,49))
            big=board.resize((136,106),Image.Resampling.NEAREST);preview.paste(big,(ci*136,ri*112),big);d.text((ci*136+2,ri*112+1),str(j+1),fill="#f4ece1")
            j+=1
        anims[action]=dict(row=ri,playback={"waking":"once_then_channelling","channelling":"loop","gust":"once_then_channelling","glance":"once_then_channelling","starting":"once_then_hold"}[action],frames=frames)
    assert j==17
    for n,im in (("body",sheet),("back",bs),("front",fs)):im.save(out/(n+".png"))
    staff,mask,piv=art.staff();staff.convert("RGBA").save(out/"staff.png");mask.save(out/"gem_mask.png")
    for i in range(17):
        im=Image.new("RGBA",(80,80));compose_on_scene(im,i,(35,62));assert im.getbbox()
    meta=dict(frame_size=[48,32],origin_edge=[24,32],feet_logical=[77,126],feet_canvas=[109,126],atlas_size=[288,160],
        body="body.png",back="back.png",front="front.png",draw_order=["back","rotated_staff","front"],
        staff=dict(file="staff.png",size=[7,32],pivot_pixel=piv,pivot_center=[3.5,21.5],gem_emitter_pixel=[3,4],gem_emitter_center=[3.5,4.5],
            mask="gem_mask.png",angles="Clockwise from upright, screen Y down. Align the centers of grip and pivot pixels.",owning_arm="near arm after rise; both hands brace upright staff in kneeling poses."),
        animations=anims,triggers=dict(waking="title opens",gust="occasional",glance="approximately every 10 seconds",starting="save selected"),
        waking_total_ms=2100)
    (out/"mage.json").write_text(json.dumps(meta,indent=2)+"\n")
    preview.save(out/"pose_preview.png")
    return meta

if __name__=="__main__":export()
