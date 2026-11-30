"""Append vacuum maneuver poses to the original decks' robot sheets."""
from pathlib import Path
import json
from PIL import Image
from enemies import Pen,rod

ROWS=[('zero_g_drift',[190,220,200]),('zero_g_turn',[130,155]),('zero_g_attack',[95,140])]

def cutter(p,j):
    # The flexible wheel strut swings clear of the body while the two thrusters yaw.
    x,y=[(6,5),(7,4),(6,5),(7,5),(8,6),(7,5),(8,4)][j]
    cx,cy=[(16,16),(19,15),(20,14),(17,16),(14,17),(25,10),(26,13)][j]
    fold=[1,2,1,3,4,0,1][j]
    rod(p,[(x+7,y+6),(cx-4,cy+1),(cx,cy)],'steel')
    p.poly('shade',(x-3,y+2),(x+1,y+1),(x+4,y+4),(x+2,y+7),(x-3,y+7),outline='ink')
    p.line('mint',(x-2,y+3),(x-2,y+5));p.line('steel',(x-3,y+1),(x-4,y-fold))
    p.line('mint',(x-3,y+6),(x-4-fold,y+6+j%2))
    p.poly('orange',(x,y+2),(x+4,y),(x+10,y),(x+14,y+3),(x+14,y+6),
           (x+10,y+8),(x+3,y+7),(x,y+5),outline='ink')
    p.line('sun',(x+3,y+2),(x+5,y+1),(x+10,y+1))
    p.poly('shade',(x+2,y+4),(x+6,y+4),(x+8,y+6),(x+6,y+7),(x+3,y+6))
    p.line('steel',(x+3,y+5),(x+5,y+5))
    p.poly('ink',(x+8,y+2),(x+12,y+2),(x+14,y+4),(x+12,y+6),(x+8,y+6))
    p.line('ember' if j>4 else 'mint',(x+10,y+4),(x+13,y+4));p.dot('white',x+12,y+3)
    p.line('ink',(x+3,y+1),(x+3-fold,y-2),(x+3-fold,y-3));p.dot('mint',x+3-fold,y-3)
    outer=[(0,-3),(2,-2),(3,0),(2,2),(0,3),(-2,2),(-3,0),(-2,-2)]
    p.poly('steel',*((cx+i,cy+k) for i,k in outer),outline='seam')
    for dx,dy in outer[j%2::2]:p.dot('copper' if j<5 else 'sun',cx+dx,cy+dy)
    p.box('seam',cx-1,cy-1,3,3);p.dot('edge',cx,cy)
    if j>=5:p.line('sun',(cx+2,cy-2),(cx+4,cy-4))

def spool(p,j):
    x=5 if j<3 else 4 if j<5 else 7;y=6+(j in (1,3))
    # Four outriggers rotate about the rail; free cable curves with angular momentum.
    cable=[[(2,6),(1,4),(3,2)],[(3,6),(1,4),(1,1)],[(3,5),(4,2),(7,1)],
           [(4,5),(7,3),(9,3)],[(3,4),(5,1),(8,1)],[(3,8),(1,5),(2,4)],
           [(4,9),(1,8),(1,5)]][j]
    rod(p,[(x+1,y+2),*cable],'copper')
    toes=[[(1,13),(9,13),(15,15),(22,11)],[(3,12),(10,14),(16,14),(24,10)],
          [(3,11),(12,13),(18,13),(24,9)],[(4,13),(9,14),(17,12),(21,9)],
          [(4,11),(11,12),(18,11),(22,7)],[(2,13),(9,14),(18,15),(24,14)],
          [(1,11),(8,13),(18,14),(24,12)]][j]
    for k,(xx,yy) in enumerate(toes):
        h=x+2+k*4
        rod(p,[(h,y+4),(h+(-2 if k<2 else 2),y+6),(xx,yy)],'steel' if k%2==0 else 'shade')
        p.dot('face',xx,yy)
    p.poly('moss',(x,y+1),(x+3,y-2),(x+7,y-2),(x+9,y),(x+12,y-1),
           (x+15,y),(x+17,y+4),(x+12,y+6),(x+3,y+6),(x,y+4),outline='ink')
    p.box('seam',x+2,y,5,5);p.box('orange',x+3,y,3,4);p.line('copper',(x+3,y),(x+5,y))
    p.dot('ink',x+4,y+2);p.line('pea',(x+9,y),(x+12,y),(x+15,y+1))
    tip=x+15+(3 if j==5 else 5 if j==6 else 0)
    rod(p,[(x+13,y+3),(tip,y+3)],'copper')
    p.poly('shade',(tip-2,y+1),(tip+2,y),(tip+4,y+2),(tip+3,y+4),(tip-1,y+5),outline='ink')
    p.line('red',(tip,y+2),(tip+3,y+2));p.dot('ember',tip+2,y+2)
    gape=[2,1,2,3,2,4,1][j]
    p.line('face',(tip+2,y+1),(tip+5,y+1-gape),(tip+6,y+1-gape))
    p.line('steel',(tip+2,y+4),(tip+4,y+4+gape),(tip+6,y+3+gape))

def suit(p,j):
    tx,ty=[(14,15),(14,14),(15,13),(13,15),(14,15),(14,15),(15,14)][j]
    soles=[((6,24),(19,27)),((5,22),(20,25)),((6,20),(20,24)),((9,22),(17,24)),
           ((11,22),(20,23)),((4,24),(15,28)),((4,22),(17,26))][j]
    for k,(sx,sy) in enumerate(soles):
        knee=(tx-4+k*9,ty+9)
        rod(p,[(tx-1+k*3,ty+4),knee,(sx,sy-1)],'shade' if k==0 else 'suit',4)
        p.box('steel' if k==0 else 'ivory',knee[0]-1,knee[1]-1,3,2)
        p.line('ink',(sx-1,sy),(sx+2,sy));p.line('face',(sx,sy-1),(sx+2,sy-1))
    far=[(8,13),(7,15),(7,16),(12,11),(16,11),(7,14),(6,17)][j]
    rod(p,[(tx-2,ty+1),(tx-5,ty+1),far],'shade',3)
    p.box('face',*far,2,2)
    p.poly('steel',(tx-6,ty-3),(tx-3,ty-4),(tx-1,ty-1),(tx-2,ty+7),(tx-6,ty+6),outline='ink')
    p.line('copper',(tx-5,ty),(tx-5,ty+4))
    p.poly('suit',(tx-3,ty-1),(tx+3,ty-2),(tx+5,ty),(tx+4,ty+7),(tx+1,ty+8),(tx-4,ty+6),outline='ink')
    p.line('ivory',(tx-2,ty),(tx+2,ty-1),(tx+4,ty));p.line('copper',(tx-2,ty+1),(tx+2,ty+5))
    p.dot('mint',tx+2,ty+2);p.line('steel',(tx-2,ty+6),(tx+2,ty+6))
    p.drawmap(tx-4,ty-9,['..iiiII...','.iEEeeEi..','iEEeEEeEi.','iEeivvvvvi','iEivPPppvi',
        'ieivvvvpvi','.ieivvvvi.','..iieEEi..','...iiii...'],
        {'i':'ink','I':'shade','E':'ivory','e':'face','v':'visor','p':'pink','P':'light'})
    hand=[(23,14),(23,12),(24,11),(19,9),(19,8),(29,13),(30,17)][j]
    elbow=(tx+5,ty-1 if j in (3,4,5) else ty+2)
    rod(p,[(tx+2,ty+1),elbow,hand],'fold',4)
    p.line('ivory',(elbow[0],elbow[1]-1),(hand[0]-1,hand[1]-1))
    p.box('ink',hand[0]-1,hand[1]-1,3,3);p.dot('copper',hand[0],hand[1]-1)
    p.dot('face',hand[0]+1,hand[1]-2)

def extend(out):
    out=Path(out);directory=out/'enemies'
    specs=json.loads((directory/'enemies.json').read_text())
    for key,draw in [('hollow_eva',suit),('cutter_drone',cutter),('cable_crawler',spool)]:
        spec=specs[key];w,h=spec['frame_size'];old=Image.open(out/spec['sheet']).convert('RGBA')
        sheet=Image.new('RGBA',(w*4,h*9));sheet.paste(old.crop((0,0,w*4,h*6)))
        seen=set();j=0
        for ri,(row,times) in enumerate(ROWS,6):
            frames=[]
            for col,ms in enumerate(times):
                p=Pen((w,h));draw(p,j);im=p.done();j+=1
                assert im.tobytes() not in seen,(key,row,col)
                seen.add(im.tobytes());x,y=col*w,ri*h;sheet.paste(im,(x,y))
                f=dict(rect=[x,y,w,h],duration_ms=ms)
                if row=='zero_g_attack':
                    if col==0:f['cue']='attack_release'
                    f['attack_hitbox']={'hollow_eva':[[23,10,9,7],[24,14,8,7]],
                                        'cutter_drone':[[22,7,8,7],[23,10,8,7]],
                                        'cable_crawler':[[25,4,8,9],[26,6,8,7]]}[key][col]
                frames.append(f)
            spec['animations'][row]=dict(row=ri,loop=row=='zero_g_drift',frames=frames)
        assert sheet.crop((0,0,w*4,h*6)).tobytes()==old.crop((0,0,w*4,h*6)).tobytes()
        sheet.save(out/spec['sheet']);(directory/(key+'.json')).write_text(json.dumps(spec,indent=2))
    (directory/'enemies.json').write_text(json.dumps(specs,indent=2))
    return specs
