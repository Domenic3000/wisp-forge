"""Native articulated biological ship bosses. Geometry lives on an indexed pixel grid."""
from pathlib import Path
from math import sin, cos, pi
import json
from PIL import Image, ImageDraw

COLORS = {
 'ink':'#211e32','wine':'#4e2d44','plum':'#733a54','brick':'#ad5059','coral':'#df7965','peach':'#f5ac82',
 'bone':'#d9cca0','light':'#ffe9bb','root':'#52404d','olive':'#6c705d','leaf':'#899c71',
 'deep':'#203b47','teal':'#385d68','blue':'#4a8990','aqua':'#73b4ad','milk':'#c4e0c4',
 'pupil':'#172d3b','amber':'#f9bd50','gold':'#d49244','purple':'#524164','lilac':'#ad76a0',
 'pink':'#f3a2b4','cyan':'#84f3cd','shadow':'#3b3445','pale':'#fce5d7'}
ID={key:i+1 for i,key in enumerate(COLORS)}
RGB=[0,0,0]+[int(v[j:j+2],16) for v in COLORS.values() for j in (1,3,5)]
ROWS={'idle':[360,400],'move':[150,130,150,130],'windup':[260,210],'attack':[110,90,170],
      'recover':[300],'death':[170,210,550],'zero_g_drift':[230,230,230],'zero_g_turn':[180,200]}

class Art:
    """Draw on overscan and validate the exact uncropped result."""
    def __init__(self,size):
        self.size=size; self.im=Image.new('P',(size[0]+24,size[1]+24))
        self.im.putpalette(RGB);self.im.info['transparency']=0;self.d=ImageDraw.Draw(self.im)
    def points(self,pts):return [(round(x)+12,round(y)+12) for x,y in pts]
    def poly(self,c,pts,edge='ink'):
        self.d.polygon(self.points(pts), fill=ID[c],outline=ID[edge] if edge else None)
    def line(self,c,pts,w=1):self.d.line(self.points(pts),fill=ID[c],width=w)
    def dot(self,c,x,y):self.d.point(self.points([(x,y)])[0],fill=ID[c])
    def final(self):
        b=self.im.getbbox();w,h=self.size
        assert 12<=b[0]<b[2]<=w+12 and 12<=b[1]<b[3]<=h+12,(w,h,b)
        return self.im.crop((12,12,12+w,12+h)).convert('RGBA')

def segment(p,start,knee,tip,thick,main,lit):
    """Tapered hooked appendage, broad at the root and one pixel at the tip."""
    ax,ay=start;bx,by=knee;cx,cy=tip
    dx,dy=bx-ax,by-ay; mag=max((dx*dx+dy*dy)**.5,1);nx,ny=-dy/mag,dx/mag
    p.poly(main,[(ax+nx*thick,ay+ny*thick),(bx+nx*thick*.65,by+ny*thick*.65),
        (cx,cy),(bx-nx*thick*.4,by-ny*thick*.4),(ax-nx*thick,ay-ny*thick)])
    p.line(lit,[(ax,ay-1),(bx,by-1),(bx+(cx-bx)*.42,by+(cy-by)*.42)])

def shape(p,c,x,y,pts,edge='ink',sx=1,sy=1):
    p.poly(c,[(x+dx*sx,y+dy*sy) for dx,dy in pts],edge)

def phase(row,k):return (k*2*pi/len(ROWS[row]))+{'idle':.6,'move':0,'windup':1,'attack':3,
      'recover':2.1,'death':4.7,'zero_g_drift':1,'zero_g_turn':-.8}[row]

def reaver(p,row,k):
    # The raptorial forearm folds against the brow and springs forward in the attack.
    ground=row not in ('zero_g_drift','zero_g_turn')
    death=k+1 if row=='death' else 0;f=phase(row,k)
    pos={'idle':[(28,27),(28,26)],'move':[(27,27),(29,26),(28,28),(27,26)],
         'windup':[(27,28),(25,29)],'attack':[(29,26),(32,26),(31,28)],'recover':[(28,29)],
         'death':[(28,29),(26,33),(24,39)],'zero_g_drift':[(29,23),(29,21),(28,23)],
         'zero_g_turn':[(29,24),(26,22)]}
    x,y=pos[row][k];collapse=[1,.83,.64,.35][death]
    for j in range(4):
        hip=x-12+j*6; stagger=round(sin(f+j*1.8)*(3 if row=='move' else 1.7))
        ty=46 if ground else y+11+round(sin(f+j)*3)
        if row=='move' and (j+k)%3==0:ty-=3
        knee=(hip-6+stagger,y+3);tip=(max(1,hip-10+stagger*2),ty)
        segment(p,(hip,y+2),knee,tip,2,'wine','brick')
    # Abdomen is a ridged dome with four overlapping plates and chitinous spines.
    shape(p,'plum',x,y,[(-23,1),(-20,-6),(-15,-10),(-8,-13),(1,-14),(7,-12),
      (13,-7),(14,-2),(9,4),(0,6),(-12,5),(-19,4)],sy=collapse)
    for idx,(px,py) in enumerate([(-17,-5),(-10,-9),(-2,-11),(6,-9)]):
        shape(p,'brick',x+px,y+py*collapse,[(-5,5),(-2,0),(2,-2),(5,0),(6,5),(0,9),(-4,8)],sy=collapse)
        p.line('coral',[(x+px-2,y+(py+1)*collapse),(x+px+1,y+(py-1)*collapse),(x+px+3,y+py*collapse)])
        p.dot('peach',x+px+1,y+(py+2)*collapse)
        p.line('wine',[(x+px+3,y+(py+3)*collapse),(x+px+1,y+(py+6)*collapse)])
        shape(p,'bone',x+px,y+(py-1)*collapse,[(-2,0),(-5,-5-idx%2),(0,-2),(2,0)],sy=collapse)
    for j in range(3):
        hip=x-13+j*8;stride=round(sin(f+j*2.2)*(4 if row=='move' else 2))
        ty=46 if ground else y+12+round(3*sin(f+j))
        if row=='move' and (j+k)%2:ty-=3
        knee=(hip+4+stride,y-1);tip=(hip+8+stride,ty)
        segment(p,(hip,y+4),knee,tip,2.8,'brick','coral')
    hx=x+12;hy=y-5*collapse
    shape(p,'brick',hx,hy,[(-5,-2),(-3,-7),(2,-10),(9,-8),(14,-3),(15,0),
         (12,4),(4,7),(-2,5)],sy=collapse)
    shape(p,'coral',hx,hy,[(-2,-5),(2,-8),(7,-7),(11,-4),(5,-4),(0,-1)],None,sy=collapse)
    p.line('ink',[(hx+6,hy-2),(hx+12,hy-2)],3)
    p.line('amber' if death<2 else 'wine',[(hx+7,hy-2),(hx+10,hy-2)])
    if death<2:p.dot('light',hx+10,hy-2)
    p.dot('amber' if death<2 else 'wine',hx+6,hy-4)
    p.line('bone',[(hx+11,hy+2),(hx+14,hy+4),(hx+15,hy+1)])
    swing={'idle':[(52,28,48,36),(52,27,48,34)],'move':[(51,25,49,34),(54,26,51,32),(53,27,49,36),(53,25,48,33)],
           'windup':[(48,15,42,8),(44,11,38,5)],'attack':[(58,14,64,6),(64,20,70,24),(62,31,67,36)],
           'recover':[(50,32,47,40)],'death':[(49,33,48,39),(45,38,50,44),(44,44,53,45)],
           'zero_g_drift':[(52,24,48,29),(52,22,48,26),(52,26,47,33)],'zero_g_turn':[(46,17,43,10),(45,20,40,14)]}[row][k]
    ex,ey,tx,ty=swing
    segment(p,(hx-1,hy+3),(ex,ey),(tx,ty),3.2,'brick','coral')
    shape(p,'bone',ex,ey,[(0,0),(3,-1),(tx-ex,ty-ey),(tx-ex-2,ty-ey+2),(-1,3)])
    p.dot('peach',ex,ey)

def matron(p,row,k):
    # Directional cuttlefish mantle with a longitudinal fin, one large glassy eye
    # and six tapered arms. Curled tips feed into the lower silhouette.
    death=k+1 if row=='death' else 0;f=phase(row,k)
    x={'idle':29,'move':[27,29,31,28][k%4],'windup':26-k,'attack':29+k,
       'recover':27,'death':27-k,'zero_g_drift':28+k,'zero_g_turn':29-k*2}[row]
    y={'idle':20+k,'move':20+(k%2),'windup':21+k,'attack':19+k,'recover':25,
       'death':24+7*k,'zero_g_drift':19+round(2*sin(f)),'zero_g_turn':18+2*k}[row]
    sy=[1,.88,.68,.43][death]
    breadth=1-(.18+.19*k if row=='zero_g_turn' else 0)
    breathe=2 if row=='windup' else int(row=='idle' and k==1)
    for j in range(6):
        start=(x+4+j*.6,y+(4+j*.6)*sy)
        if row=='attack':
            ex=43+j*2+k*2;ey=25+(j-2)*3+k*2
            tx=min(69,52+j*2+k*5);ty=20+j*3+k*3+sin(j)*2
        elif row=='windup':
            ex=x+13+j*1.4;ey=y+10+j*1.4;tx=ex-8+k*3;ty=ey-4-j*.7
        elif death:
            ex=x+6+j*3;ey=y+6+j*.8;tx=ex+6+sin(j)*3;ty=min(54,ey-4+death*2)
        else:
            ex=x-6+j*3+5*sin(f+j*.78);ey=y+12+(j%3)*2
            tx=ex-6+j*.6+6*cos(f+j);ty=ey+6+4*sin(f*.8+j)
        curve=[start,((start[0]+ex)*.5+2,(start[1]+ey)*.5),(ex,ey),
            ((ex+tx)*.5+(2 if j%2 else -2),(ey+ty)*.5+2),(tx,ty)]
        p.line('ink',curve,5 if j in (1,4) else 4)
        p.line('blue' if j%2 else 'teal',curve[:4],3 if j in (1,4) else 2)
        p.line('aqua' if j%2 else 'blue',curve[3:],1)
        p.dot('milk',ex,ey-1)
    # Mantle rises diagonally left from the head, diamond glints follow the muscle.
    shape(p,'teal',x,y,[(-25,-8),(-22,-14),(-24,-17),(-16,-14),(-10,-14-breathe),
       (-3,-12-breathe),(4,-9),(10,-3),(12,3),(8,10),(2,12),(-5,9),(-9,4),
       (-17,1),(-23,-4)],sx=breadth,sy=sy)
    shape(p,'blue',x,y,[(-23,-12),(-17,-13),(-10,-13-breathe),(-4,-11-breathe),
       (3,-7),(6,-4),(0,-4),(-6,-6),(-14,-7),(-20,-9)],None,sx=breadth,sy=sy)
    shape(p,'aqua',x,y,[(-19,-12),(-13,-13),(-7,-12-breathe),(-3,-10-breathe),
       (-9,-10),(-14,-11)],None,sx=breadth,sy=sy)
    for j in range(4):
        bx=x+(-15+j*4)*breadth;by=y+(-7+j*.8)*sy
        p.line('deep',[(bx,by),(bx-2,by+3*sy)])
        p.line('aqua',[(bx+1,by-1*sy),(bx+2,by-2*sy)])
        p.dot('milk',bx+2,by-3*sy)
    shape(p,'purple',x,y,[(-18,-6),(-12,-5),(-8,-1),(-4,3),(1,7),
       (-5,6),(-10,3),(-13,0),(-17,-1)],sx=breadth,sy=sy)
    p.line('lilac',[(x-16*breadth,y-4*sy),(x-12*breadth,y-2*sy),(x-7*breadth,y+3*sy)])
    shape(p,'blue',x+6,y+2,[(-5,-2),(-1,-5),(4,-5),(8,-1),(8,4),(5,8),
       (0,9),(-4,6)],sy=sy)
    shape(p,'ink',x+8,y+1,[(-3,0),(0,-2),(4,-2),(6,0),(5,4),(2,5),(-2,3)],sy=sy)
    p.line('gold' if death<2 else 'teal',[(x+7,y+2),(x+11,y+1),(x+12,y+2)],3)
    p.dot('pupil',x+10,y+2);p.dot('light' if death<2 else 'deep',x+12,y+1)
    shape(p,'milk',x+12,y+6,[(0,0),(4,-1),(8,0),(4,3),(0,2)],sy=sy)

def bloom(p,row,k):
    # Reversible pressure-parasite: contractile roots, pleated stem and fleshy crown.
    death=k+1 if row=='death' else 0;floating=row.startswith('zero_g')
    f=phase(row,k);cx=30+round(sin(f)*2);cy={'idle':20+k,'move':22+(k%2),
        'windup':17-2*k,'attack':19+3*k,'recover':25,'death':29+8*k,
        'zero_g_drift':18+round(2*sin(f)),'zero_g_turn':19+k}[row]
    bx=30+(2 if row=='attack' else 0);by=44 if not floating else 38+round(sin(f)*2)
    for j in range(7):
        side=-1 if j<3 else 1;dist=[23,15,9,3,10,17,24][j]
        x=bx+side*(dist+round(sin(f+j)*2));y=56 if not floating else 45+round(4*sin(f+j))
        if row=='move' and (j+k)%3==0:y-=4
        knee=((x+bx)*.5+side*2,by+(y-by)*.35)
        segment(p,(bx+(j-3)*1.1,by),knee,(x,y),2.6,'root','leaf' if j%2 else 'olive')
        if floating:p.line('leaf',[(x,y),(x+side*2,y-2)])
    for j in range(3):
        stripe=[(bx-4+j*3,by+2),(bx-7+j*4,by-5),(cx-4+j*4,cy+10),(cx+j*2,cy+6)]
        p.line('ink',stripe,6);p.line('olive',stripe,4);p.line('leaf',stripe,1)
    open_amt={'idle':.87+.1*k,'move':.85+.05*(k%2),'windup':.58-.1*k,
        'attack':[1.18,1.23,1.10][k%3],'recover':.7,'death':.87+.08*k,
        'zero_g_drift':.87+.07*sin(f),'zero_g_turn':.71-.18*k}[row]
    vert=[1,.85,.58,.29][death]
    # Distinct sepals behind the mouth curl down at each serrated lip.
    silhouette=[(-2,8),(-9,7),(-16,4),(-20,5),(-19,1),(-24,-2),(-27,-7),
                (-21,-6),(-17,-2),(-12,-3),(-8,-7),(-2,-4)]
    for side in (-1,1):
        shape(p,'plum',cx,cy,[(dx*side,dy) for dx,dy in silhouette],
              sx=open_amt*.83,sy=vert)
    for j,(dx,dy) in enumerate([(-17,-9),(-9,-13),(0,-14),(9,-12),(16,-8)]):
        dx*=open_amt;dy*=vert
        base=(cx+(j-2)*2,cy+4*vert)
        tip=(cx+dx,cy+dy)
        p.poly('brick' if j%2 else 'plum',[base,(cx+dx-4,cy+dy+4*vert),tip,(cx+dx+3,cy+dy+1),
            (cx+dx+2,cy+dy+5*vert),(base[0]+3,base[1])])
        p.line('coral',[(tip[0],tip[1]+1),(tip[0]+1,tip[1]+3),(base[0],base[1]-1)])
        p.dot('peach',tip[0]+1,tip[1]+2)
    shape(p,'wine',cx,cy,[(-14,-2),(-10,-6),(-4,-7),(4,-7),(11,-5),(15,-1),(12,5),
       (4,10),(-5,10),(-12,6)],sx=open_amt,sy=vert)
    shape(p,'ink',cx,cy,[(-10,-1),(-5,-4),(2,-4),(9,-2),(11,1),(6,6),
       (0,8),(-7,5)],sx=open_amt,sy=vert)
    for j in range(5):
        xx=cx+(j-2)*4*open_amt;yy=cy+(-3+abs(j-2))*vert
        p.poly('bone',[(xx-1,yy),(xx+2,yy),(xx,yy+(3 if j%2 else 2)*vert)],None)
    if death<2:
        p.line('pink' if row in ('windup','attack') else 'aqua',
               [(cx-3,cy+3*vert),(cx,cy+1*vert),(cx+4,cy+2*vert)],2)
        p.dot('pale',cx+2,cy+2*vert)
    p.line('coral',[(cx-7*open_amt,cy+7*vert),(cx-2,cy+9*vert),(cx+4,cy+8*vert)])
    if row=='attack':
        tx=[cx+11,59,51][k];ty=[cy-4,cy-3,cy+8][k]
        segment(p,(cx+2,cy+4),(cx+10,cy+2),(tx,ty),2.5,'brick','pink')

BOSSES={
 'hull_reaver':(reaver,(72,48),[34,47],[9,13,43,24],'ground','repair bay','scythe sweep',
    'The forward raptorial limb folds over the head, then snaps outward.'),
 'siphon_matron':(matron,(72,56),[34,28],[8,7,38,30],'hover','containment bay','grasping arms',
    'The mantle swells and all six arms curl in before they unfurl forward.'),
 'choir_bloom':(bloom,(64,58),[31,57],[14,12,34,34],'ground','hydroponics bay','barbed tongue',
    'The crown closes around a brightening throat before it opens for the lash.')}

def export(out):
    out=Path(out);directory=out/'bosses';directory.mkdir(parents=True,exist_ok=True);specs={}
    for name,(draw,size,pivot,body,motion,arena,attack,tell) in BOSSES.items():
        w,h=size;sheet=Image.new('RGBA',(4*w,8*h))
        spec=dict(id=name,sheet=f'bosses/{name}.png',frame_size=list(size),pivot=pivot,
            facing='right',hitbox=body,movement=motion,arena=arena,attack_name=attack,
            attack_tell=tell,animations={})
        for ri,(row,durations) in enumerate(ROWS.items()):
            frames=[];rec=dict(row=ri,loop=row in ('idle','move','zero_g_drift'),frames=frames)
            if row=='zero_g_turn':rec['on_complete']='flip facing to travel direction; enter zero_g_drift'
            spec['animations'][row]=rec;seen=set()
            for i,ms in enumerate(durations):
                p=Art(size);draw(p,row,i);im=p.final();assert im.tobytes() not in seen,(name,row,i);seen.add(im.tobytes())
                x,y=w*i,h*ri;sheet.paste(im,(x,y));frame=dict(rect=[x,y,w,h],duration_ms=ms)
                if row=='attack':
                    frame['attack_hitbox']={
                        'hull_reaver':[[51,5,15,13],[51,15,20,12],[51,25,18,13]],
                        'siphon_matron':[[44,20,20,24],[49,22,18,25],[49,23,22,28]],
                        'choir_bloom':[[30,15,14,12],[32,16,28,12],[32,24,22,13]]}[name][i]
                    if i==1:frame['cue']='attack_release'
                frames.append(frame)
        sheet.save(out/spec['sheet']);specs[name]=spec
        (directory/(name+'.json')).write_text(json.dumps(spec,indent=2),encoding='utf-8')
    (directory/'bosses.json').write_text(json.dumps(specs,indent=2),encoding='utf-8')
    return specs
