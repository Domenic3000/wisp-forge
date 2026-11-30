"""Native animated enemies for the derelict deck. All points are native pixels."""
from pathlib import Path
from PIL import Image, ImageDraw
import json


PAL = {
    'ink':'#141c2a','seam':'#293341','shade':'#3b4a56','steel':'#596f79',
    'face':'#859b9e','edge':'#bbc4b4','ice':'#deede2',
    'brown':'#613f36','orange':'#ad6650','copper':'#da9763','sun':'#f3ca82',
    'mint':'#63d5bd','white':'#c6ffe4','red':'#dd585e','ember':'#ffa76c',
    'suit':'#494156','fold':'#736272','ivory':'#cabda8','pink':'#e18daa',
    'visor':'#422e49','light':'#ffd6cf','moss':'#51655e','pea':'#889281',
}
COLS = {c:i+1 for i,c in enumerate(PAL)}
RGB = [0,0,0] + [int(v[j:j+2],16) for v in PAL.values() for j in (1,3,5)]
ROWS = [('idle',[330,330]),('move',[110,100,110,100]),('windup',[180,160]),
        ('attack',[85,130]),('recover',[200]),('death',[130,180,300])]


class Pen:
    def __init__(self, size):
        self.size=size
        self.canvas=Image.new('P',(size[0]+20,size[1]+20))
        self.canvas.putpalette(RGB)
        self.canvas.info['transparency']=0
        self.d=ImageDraw.Draw(self.canvas)
    def pts(self,coords):
        return [(10+x,10+y) for x,y in coords]
    def line(self,c,*pts,width=1):
        self.d.line(self.pts(pts),fill=COLS[c],width=width)
    def poly(self,c,*pts,outline=None):
        self.d.polygon(self.pts(pts),fill=COLS[c],outline=COLS[outline] if outline else None)
    def dot(self,c,x,y):
        self.d.point((x+10,y+10),fill=COLS[c])
    def box(self,c,x,y,w,h):
        self.d.rectangle((x+10,y+10,x+w+9,y+h+9),fill=COLS[c])
    def drawmap(self,x,y,pattern,pal):
        for j,row in enumerate(pattern):
            for i,c in enumerate(row):
                if c!='.': self.dot(pal[c],x+i,y+j)
    def done(self):
        x0,y0,x1,y1=self.canvas.getbbox()
        w,h=self.size
        assert 10<=x0<x1<=10+w and 10<=y0<y1<=10+h,(self.size,(x0-10,y0-10,x1-10,y1-10))
        return self.canvas.crop((10,10,10+w,10+h)).convert('RGBA')


def rod(p,pts,metal='steel',width=3):
    p.line('ink',*pts,width=width)
    p.line(metal,*pts,width=max(1,width-2))


def drone(p,a,k):
    # A forward cyclops lamp, ochre flight housing and toothed rescue cutter.
    xs={'idle':[0,0],'move':[0,1,2,1],'windup':[-1,-2],'attack':[1,2],
        'recover':[0],'death':[0,-1,-2]}[a]
    ys={'idle':[0,1],'move':[1,0,-1,0],'windup':[0,-1],'attack':[0,1],
        'recover':[2],'death':[2,5,6]}[a]
    x,y=6+xs[k],5+ys[k]
    if a=='death' and k==2:
        # Crushed wing, lamp dark, blade folded beneath the chassis.
        p.poly('shade',(2,17),(6,16),(13,16),(18,19),(15,21),(5,21),outline='ink')
        p.line('orange',(4,18),(11,17),(14,19));p.line('steel',(8,20),(14,20))
        p.box('seam',4,19,3,2); p.line('face',(16,19),(20,18),(22,20))
        p.line('ink',(18,20),(25,21));p.dot('edge',19,18);return
    p.line('ink',(x+4,y+2),(x+2,y-1),(x+2,y-3))
    p.dot('mint' if a!='death' else 'orange',x+2,y-3)
    # Exhaust cowl and chevrons are fixed to the back.
    p.poly('steel',(x-3,y+2),(x+3,y+3),(x+3,y+7),(x-3,y+8),outline='ink')
    p.line('mint' if a!='death' else 'brown',(x-2,y+4),(x-2,y+6))
    p.poly('orange',(x,y+3),(x+4,y),(x+10,y),(x+15,y+3),(x+14,y+7),
           (x+9,y+9),(x+3,y+8),(x,y+6),outline='ink')
    p.line('sun',(x+3,y+2),(x+7,y+1),(x+10,y+1))
    p.poly('shade',(x+2,y+5),(x+7,y+4),(x+9,y+7),(x+5,y+8),(x+2,y+7))
    p.line('steel',(x+3,y+6),(x+6,y+6));p.dot('edge',x+6,y+5)
    p.poly('ink',(x+8,y+2),(x+13,y+2),(x+15,y+4),(x+13,y+6),(x+9,y+6))
    p.box('red' if a in ('windup','attack') else 'mint',x+11,y+3,3,2)
    p.dot('white' if a!='death' else 'orange',x+12,y+3)
    axle={'idle':[(18,15),(19,16)],'move':[(17,16),(18,15),(19,14),(18,14)],
          'windup':[(14,14),(12,12)],'attack':[(25,11),(26,14)],
          'recover':[(20,17)],'death':[(17,18),(18,19)]}[a][k]
    cx,cy=axle;rod(p,[(x+7,y+8),((cx+x+7)//2,cy),(cx,cy)],'steel')
    teeth=[(0,-3),(2,-2),(3,0),(2,2),(0,3),(-2,2),(-3,0),(-2,-2)]
    p.poly('steel',*((cx+i,cy+j) for i,j in teeth),outline='seam')
    for i,j in teeth[k%2::2]: p.dot('sun' if a=='attack' else 'edge',cx+i,cy+j)
    p.line('face',(cx-1,cy-2),(cx+1,cy-2),(cx+2,cy-1))
    p.box('ink',cx-1,cy-1,3,3);p.dot('ember' if a=='attack' else 'copper',cx,cy)
    if a=='attack':
        spark=[(cx+1,cy-2),(cx+2,cy-3),(cx+3,cy-3),(cx+4,cy-4)] if k==0 else [(cx+2,cy+2),(cx+3,cy+3),(cx+4,cy+3)]
        p.line('copper',*spark);p.dot('white',*spark[0])


def crawler(p,a,k):
    # A spool of copper cable travels behind four low, jointed outriggers.
    x={'idle':6,'move':6,'windup':5-k,'attack':7+k,'recover':5,'death':5}[a]
    y={'idle':5+k,'move':5+(k%2),'windup':5+k,'attack':4+k,
       'recover':7,'death':7+min(k,1)}[a]
    tail={'idle':[2,3],'move':[3,1,2,4],'windup':[2,0],'attack':[1,3],
          'recover':[4],'death':[5,7,9]}[a][k]
    rod(p,[(x+2,y+3),(x-1,y+2),(x-3,tail+2),(max(1,x-5),tail+1)],'copper')
    if a=='death' and k==2:
        p.poly('shade',(3,11),(11,9),(21,11),(25,13),(23,16),(7,16),(3,14),outline='ink')
        p.line('orange',(5,12),(10,11),(14,12));p.line('pea',(12,12),(16,11),(21,12))
        p.line('steel',(6,15),(8,14),(10,15)); p.line('steel',(21,15),(25,14),(29,16))
        p.dot('brown',22,13);return
    phase=(k if a=='move' else 0)
    for j,(hip,shift) in enumerate([(3,0),(7,2),(11,0),(14,2)]):
        step=[-2,0,2,0][(phase+shift)%4] if a=='move' else (-1 if j%2==0 else 1)
        knee=x+hip+(2 if j%2 else -2); foot=knee+step+(-1 if j<2 else 1)
        fy=16-(1 if a=='move' and (phase+shift)%4==1 else 0)
        rod(p,[(x+hip,y+3),(knee,y+5),(foot,fy)],'shade' if j%2 else 'steel')
        p.line('face' if j%2==0 else 'steel',(foot,fy),(foot+1,fy))
    p.poly('moss',(x,y+1),(x+3,y-2),(x+7,y-2),(x+9,y),(x+12,y-1),
           (x+15,y),(x+17,y+4),(x+12,y+6),(x+3,y+6),(x,y+4),outline='ink')
    p.line('pea',(x+9,y+1),(x+12,y),(x+15,y+1))
    p.box('seam',x+2,y,5,5);p.box('orange',x+3,y,3,4)
    p.line('copper',(x+3,y),(x+5,y));p.dot('ink',x+4,y+2)
    p.line('edge',(x+8,y+3),(x+10,y+3))
    front=x+15
    if a=='attack':
        front=25+k*2
        rod(p,[(x+13,y+3),(front,y+2)],'copper')
    gap=3 if a=='windup' or a=='attack' and k==0 else 1
    p.poly('shade',(front-2,y+1),(front+1,y),(front+3,y+1),(front+3,y+4),(front-1,y+5),outline='ink')
    p.line('red',(front,y+2),(front+2,y+2));p.dot('ember',front+2,y+2)
    p.line('face',(front+2,y+1),(front+4,y+1-gap),(front+5,y+1-gap))
    p.line('steel',(front+2,y+4),(front+4,y+4+gap),(front+5,y+3+gap))


def eva(p,a,k):
    # Deep violet pressure suit, old environmental pack, opaque split visor.
    tx={'idle':[13,13],'move':[13,13,14,13],'windup':[12,11],
        'attack':[14,15],'recover':[13],'death':[12,11,12]}[a][k]
    ty={'idle':[14,15],'move':[14,13,14,15],'windup':[15,16],
        'attack':[15,16],'recover':[17],'death':[16,20,22]}[a][k]
    if a=='death' and k==2:
        p.poly('suit',(2,27),(6,25),(12,26),(15,24),(21,25),(23,29),
               (20,31),(4,31),outline='ink')
        p.line('steel',(3,28),(8,27),(11,28));p.box('copper',14,26,2,3)
        p.poly('ivory',(19,26),(21,23),(25,23),(28,26),(28,29),(25,31),
               (20,30),outline='ink')
        p.poly('visor',(22,26),(27,26),(27,28),(25,30),(22,29))
        p.line('shade',(23,26),(26,26));p.line('steel',(12,30),(17,29),(20,30));return
    knees=[(tx-3,27),(tx+2,27)]
    soles=[(tx-5,31),(tx+3,31)]
    if a=='move':
        gait=[((-4,27,-7,31),(3,26,6,31)),((-2,26,1,29),(1,27,2,31)),
              ((3,26,6,31),(-4,27,-7,31)),((0,27,2,31),(-2,26,1,29))][k]
        knees=[(tx+v[0],v[1]) for v in gait];soles=[(tx+v[2],v[3]) for v in gait]
    if a in ('windup','attack'):soles=[(tx-7,31),(tx+5,31)]
    if a=='death' and k==1:knees=[(tx-4,30),(tx+5,30)];soles=[(tx-8,31),(tx+1,31)]
    for j in (0,1):
        rod(p,[(tx-1+3*j,ty+6),(knees[j][0],min(knees[j][1],29)),(soles[j][0],soles[j][1]-2)],'shade' if j==0 else 'suit',5)
        kx,ky=knees[j];p.box('steel' if j==0 else 'ivory',kx-1,ky-1,3,2)
        sx,sy=soles[j];p.line('ink',(sx-1,sy),(sx+3,sy));p.line('steel',(sx,sy-1),(sx+2,sy-1))
    p.poly('steel',(tx-6,ty-3),(tx-3,ty-4),(tx-1,ty-1),(tx-2,ty+8),
           (tx-6,ty+7),outline='ink');p.line('copper',(tx-5,ty),(tx-5,ty+4))
    p.poly('suit',(tx-3,ty-1),(tx+3,ty-2),(tx+5,ty),(tx+4,ty+7),
           (tx+2,ty+9),(tx-3,ty+8),(tx-4,ty+4),outline='ink')
    p.line('ivory',(tx-2,ty),(tx+2,ty-1),(tx+4,ty));p.line('copper',(tx-2,ty+1),(tx+2,ty+5))
    p.line('steel',(tx-2,ty+6),(tx+3,ty+6));p.dot('mint',tx+2,ty+2)
    hx=tx+(1 if a in ('attack','death') else 0);hy=ty-9
    p.drawmap(hx-4,hy,[
        '..iiiII...','.iEEeeEi..','iEEeEEeEi.','iEeivvvvvi','iEivPPppvi',
        'ieivvvvpvi','.ieivvvvi.','..iieEEi..','...iiii...'],
        {'i':'ink','I':'shade','E':'ivory','e':'face','v':'visor','p':'pink' if a!='death' else 'fold','P':'light' if a in ('windup','attack') else 'fold'})
    p.dot('red',hx-4,hy+4)
    elbow,hand={
      'idle':[((tx+4,ty+5),(tx+7,ty+7)),((tx+4,ty+5),(tx+7,ty+6))],
      'move':[((tx+5,ty+4),(tx+8,ty+4)),((tx+3,ty+5),(tx+5,ty+8)),
              ((tx-2,ty+4),(tx-4,ty+7)),((tx+2,ty+5),(tx+5,ty+6))],
      'windup':[((tx+5,ty+1),(tx+4,ty-4)),((tx,ty-3),(tx+1,ty-8))],
      'attack':[((tx+8,ty-3),(tx+14,ty-4)),((tx+8,ty+2),(tx+14,ty+4))],
      'recover':[((tx+4,ty+5),(tx+8,ty+8))],
      'death':[((tx+4,ty-1),(tx+6,ty-3)),((tx+3,ty+5),(tx+8,ty+8))]}[a][k]
    rod(p,[(tx+2,ty+1),elbow,hand],'fold',4)
    p.line('ivory',(elbow[0],elbow[1]-1),(hand[0],hand[1]-1))
    dx,dy=hand;p.box('ink',dx-1,dy-1,3,3);p.dot('copper',dx,dy-1)
    p.line('face',(dx+1,dy-1),(dx+2,dy-2));p.dot('steel',dx+2,dy+1)


ENEMIES={
'cutter_drone':(drone,(31,23),[14,11],[7,6,14,8],'hover','mint optic / amber cutting wheel'),
'cable_crawler':(crawler,(34,18),[15,17],[6,5,16,8],'ground','red optic / exposed copper cable'),
'hollow_eva':(eva,(33,32),[14,32],[9,7,12,24],'ground','pale helmet / rose visor')}


def export(out):
    out=Path(out);d=out/'enemies';d.mkdir(parents=True,exist_ok=True);entries={}
    for name,(draw,size,pivot,hit,movement,accent) in ENEMIES.items():
        w,h=size;sheet=Image.new('RGBA',(w*4,h*6))
        spec=dict(id=name,sheet=f'enemies/{name}.png',frame_size=list(size),pivot=pivot,hitbox=hit,
                  facing='right',movement=movement,accent=accent,animations={})
        for ri,(row,times) in enumerate(ROWS):
            record={'row':ri,'loop':row in ('idle','move'),'frames':[]};spec['animations'][row]=record
            seen=set()
            for i,ms in enumerate(times):
                p=Pen(size);draw(p,row,i);im=p.done();assert im.tobytes() not in seen,(name,row,i)
                seen.add(im.tobytes());sheet.paste(im,(i*w,ri*h))
                rec=dict(rect=[i*w,ri*h,w,h],duration_ms=ms)
                if row=='attack' and i==0:rec['cue']='attack_release'
                if row=='attack':
                    rec['attack_hitbox']={
                        'cutter_drone':[[22,8,8,7],[23,11,8,7]],
                        'cable_crawler':[[24,4,7,7],[26,5,7,7]],
                        'hollow_eva':[[22,9,9,5],[24,18,8,5]]
                    }[name][i]
                record['frames'].append(rec)
        sheet.save(out/spec['sheet']);entries[name]=spec
        (d/(name+'.json')).write_text(json.dumps(spec,indent=2),encoding='utf-8')
    (d/'enemies.json').write_text(json.dumps(entries,indent=2),encoding='utf-8')
    return entries
