"""Biological inhabitants of the wreck; original cells use integer pixel clusters."""
from math import sin, pi
from pathlib import Path
import json
from PIL import Image, ImageDraw

ROWS = [('idle',[290,340]),('move',[120,130,120,140]),('windup',[175,190]),
        ('attack',[95,140]),('recover',[220]),('death',[115,180,310]),
        ('zero_g_drift',[205,220,210]),('zero_g_turn',[135,165]),('zero_g_attack',[95,150])]
PALETTE = dict(ink='#202238', plum='#4b3959',violet='#785787',iris='#a487b2',pearl='#d9b6ce',
               aqua='#82d4c4',white='#d9f4d2',teal='#498591',blue='#3f6178',wine='#63364d',
               ripe='#aa4b65',mem='#e77981',pink='#ffabb3',shell='#995641',bark='#653d39',
               ochre='#be8154',amber='#ecc174',mint='#a9df85',moss='#667d64',darkfin='#394f68')

class Art:
    def __init__(self,size):
        self.size=size
        self.im=Image.new('RGBA',(size[0]+16,size[1]+16));self.d=ImageDraw.Draw(self.im)
    def points(self,points): return [(round(x)+8,round(y)+8) for x,y in points]
    def poly(self,c,*pts,outline=None):
        self.d.polygon(self.points(pts),fill=PALETTE[c],outline=PALETTE[outline] if outline else None)
    def line(self,c,*pts,w=1):self.d.line(self.points(pts),fill=PALETTE[c],width=w)
    def dot(self,c,x,y):self.d.point(self.points([(x,y)]),fill=PALETTE[c])
    def oval(self,c,x,y,w,h):self.d.ellipse((x+8,y+8,x+w+7,y+h+7),fill=PALETTE[c])
    def done(self):
        w,h=self.size;l,t,r,b=self.im.getbbox()
        assert l>=8 and t>=8 and r<=w+8 and b<=h+8,(self.size,(l-8,t-8,r-8,b-8))
        return self.im.crop((8,8,8+w,8+h))

def jelly(p,a,k):
    # Bell compression and the lagging fringe are keyed independently.
    # Center x, crest y, half width, bell height, current, fringe reach.
    v={'idle':[(14,3,8,8,0,9),(14,4,9,7,1,8)],
       'move':[(14,3,9,7,-3,9),(16,2,7,10,-5,8),(16,4,8,8,-4,8),(14,4,10,6,-1,9)],
       'windup':[(13,3,8,9,2,8),(12,2,7,10,4,7)],'attack':[(18,5,9,6,-5,7),(17,4,8,8,-3,7)],
       'recover':[(14,5,10,6,-1,8)],'death':[(14,5,8,8,3,7),(13,11,9,5,1,5),(12,17,10,4,1,2)],
       'zero_g_drift':[(14,4,9,7,-4,8),(14,3,8,8,-2,9),(15,4,9,7,2,8)],
       'zero_g_turn':[(13,4,7,9,5,7),(14,4,6,8,6,8)],
       'zero_g_attack':[(16,3,7,10,-6,5),(18,5,9,6,-5,8)]}[a][k]
    x,y,r,h,current,reach=v;base=y+h
    for j,dx in enumerate([-r+2,-r//2,0,r//2,r-2]):
        length=reach-(j%2)*3
        cx=x+dx;wiggle=(2 if j%2 else -2)
        b=(cx+current//2+wiggle,base+length//2)
        end=(cx+current-wiggle,base+length)
        if 'attack' in a and j==4:
            b=(x+r+1,base+1);end=(min(29,x+r+4),base-2+k)
        p.line('plum' if j in (1,3) else 'teal',(cx,base-2),b,end,w=2)
        p.dot('iris' if a=='death' else 'aqua',*end)
    p.poly('violet',(x-r,base),(x-r+1,y+4),(x-4,y+1),(x,y),(x+3,y),(x+r-1,y+4),
           (x+r+1,base-1),(x+r-1,base+1),(x+4,base),(x+2,base+2),(x-2,base),(x-5,base+1),outline='ink')
    p.poly('iris',(x-r+2,base-2),(x-r+3,y+4),(x-3,y+2),(x+1,y+1),(x+3,y+2),(x-2,y+3),(x-4,base-2))
    p.line('pearl',(x-4,y+2),(x-2,y+1),(x,y+1))
    p.oval('plum',x-1,base-4,6,4);p.line('pink' if 'attack' in a or a=='windup' else 'aqua',(x+1,base-3),(x+3,base-3))
    if a!='death':p.dot('white',x+3,base-3)
    p.line('iris',(x+4,y+3),(x+6,base-2));p.dot('pearl',x-r+2,base-1)

def mite(p,a,k):
    # six legs, with independently clocked alternate tripods and curling hook feet
    floated=a.startswith('zero'); dead=a=='death';att='attack' in a
    x=8+(2+k if att else -k if a=='windup' else 0)
    y=7+(k%2 if a in ('idle','move') else 2 if dead else -1 if floated else 0)
    if dead:y+=k*2
    for side in range(2):
        for j,dx in enumerate((1,6,11)):
            ox=x+dx+side; oy=y+3
            phase=(k+2*((j+side)%2))%4
            swing=(-2,0,2,1)[phase] if a=='move' else (k-1 if floated else 0)
            spread=(-4,-1,3)[j]; knee=(ox+spread,oy+(1 if side else -1))
            toe=(ox+spread+(-2,0,2)[j]+swing,min(18,oy+6-(phase%2)*2))
            if floated:
                knee=(ox+spread+(k if j==2 else -1),oy+1-(j==0)*k)
                toe=(knee[0]+(-2,1,3)[j],oy+3+((phase+j)%3))
                if a=='zero_g_turn':toe=(knee[0]+2-k,oy+3-j)
            if dead:toe=(max(0,ox+spread),min(18,oy+2-k))
            path=[(ox,oy),knee,toe,(toe[0]+1,toe[1])]
            p.line('ink',*path,w=3);p.line('bark' if side==0 else 'ochre',*path,w=1)
    for j,(dx,r) in enumerate(((1,5),(6,5),(11,4))):
        cx=x+dx;ty=y+(-1 if j==1 else 0)
        p.poly('shell',(cx-r,ty+1),(cx-r+1,ty-2),(cx-2,ty-3),(cx+2,ty-3),
               (cx+r,ty),(cx+r-1,ty+4),(cx+1,ty+5),(cx-r+1,ty+4),outline='ink')
        p.line('ochre',(cx-r+2,ty),(cx-1,ty-2),(cx+2,ty-2));p.dot('amber',cx,ty-2)
        p.line('bark',(cx-1,ty+3),(cx+1,ty+2))
    hx=x+14;hy=y+1
    p.poly('bark',(hx-2,hy),(hx,hy-2),(hx+3,hy-1),(hx+4,hy+1),(hx+2,hy+4),(hx-2,hy+4),outline='ink')
    p.line('mint' if not dead else 'moss',(hx+1,hy),(hx+3,hy))
    gape=4 if a=='windup' or att and k==0 else 2 if floated else 1
    extra=2 if att else 0
    for s in (-1,1):
        start=(hx+2,hy+1+s);tip=(hx+6+extra,hy+1+gape*s)
        p.line('bark',start,(hx+4+extra,hy+1+(gape+1)*s),tip,w=2);p.dot('amber',*tip)
    if not dead:
        p.line('moss',(hx,hy-1),(hx+2,hy-3),(hx+5,hy-4-(k%2)))

def eel(p,a,k):
    # Continuous ribbon traced tail-to-snout. Its sail follows each local bend.
    poses={'idle':[(24,11,2,0),(25,11,2,.8)],'move':[(25,10,3,0),(25,11,3,1.1),(25,10,3,2.4),(25,9,3,3.5)],
           'windup':[(22,10,4,1.8),(20,9,4,2.1)],'attack':[(27,10,1,1),(26,11,2,2)],
           'recover':[(23,12,2,2.8)],'death':[(22,12,3,1.5),(21,14,2,2),(20,16,1,2.5)],
           'zero_g_drift':[(24,10,3,1.3),(24,10,4,2.5),(25,11,3,3.9)],
           'zero_g_turn':[(21,9,4,.3),(20,10,4,1.3)],'zero_g_attack':[(26,9,2,.5),(27,11,1,2.6)]}
    hx,y,amp,phase=poses[a][k];pts=[]
    for i in range(hx):
        t=i/(hx-1); yy=round(y+amp*(1-t*.45)*sin(t*2.3*pi+phase))
        pts.append((i+1,yy))
    for i,(x,yy) in enumerate(pts):
        t=i/(hx-1)
        thick=round(1+t*2)
        p.line('ink',(x,yy-thick),(x,yy+thick))
        p.line('teal',(x,yy-thick+1),(x,yy+thick-1))
        if i>4:
            p.dot('aqua',x,yy+thick-1)
            sail=3 if (i//4)%2==1 else 1
            p.line('ripe',(x,yy-thick-sail),(x,yy-thick))
            if sail==3:p.dot('mem',x,yy-thick-sail)
    yy=pts[-1][1];dead=a=='death'
    p.poly('blue',(hx-4,yy-2),(hx-2,yy-4),(hx+1,yy-4),(hx+4,yy-2),(hx+6,yy),
           (hx+3,yy+2),(hx+1,yy+3),(hx-3,yy+2),outline='ink')
    p.line('mem',(hx-2,yy-3),(hx,yy-3))
    p.dot('white' if not dead else 'teal',hx+2,yy-1)
    if 'attack' in a or a=='windup':
        p.line('ink',(hx+2,yy+1),(hx+6,yy));p.line('pink',(hx+2,yy+2),(hx+5,yy+3))
    else:p.line('aqua',(hx+2,yy+1),(hx+4,yy))

FOES={
    'vacuum_jelly':(jelly,(31,25),[14,12],[6,4,18,11],'hover','pearlescent bell / aquamarine cilia'),
    'hull_mite':(mite,(35,21),[16,19],[5,5,21,11],'ground','rust carapace / chartreuse eyes'),
    'ribbon_eel':(eel,(35,23),[16,11],[5,6,23,10],'hover','turquoise belly / coral sail')}

def export(out):
    out=Path(out);dest=out/'aliens';dest.mkdir(exist_ok=True,parents=True);specs={}
    for key,(fn,size,pivot,hit,movement,accent) in FOES.items():
        w,h=size;sheet=Image.new('RGBA',(4*w,len(ROWS)*h))
        spec=dict(id=key,sheet='aliens/'+key+'.png',frame_size=list(size),pivot=pivot,hitbox=hit,
                  facing='right',movement=movement,accent=accent,animations={})
        for i,(row,times) in enumerate(ROWS):
            frames=[];seen=set()
            for j,ms in enumerate(times):
                p=Art(size);fn(p,row,j);im=p.done()
                assert im.tobytes() not in seen,(key,row,j)
                seen.add(im.tobytes());sheet.paste(im,(j*w,i*h))
                f=dict(rect=[j*w,i*h,w,h],duration_ms=ms)
                if 'attack' in row:
                    if j==0:f['cue']='attack_release'
                    if key=='vacuum_jelly':f['attack_hitbox']=[23,7,7,8]
                    elif key=='hull_mite':f['attack_hitbox']=[24,5,10,10]
                    else:
                        f['projectile_origin']=([[32,10],[33,11]] if row=='zero_g_attack' else [[33,11],[32,11]])[j]
                frames.append(f)
            spec['animations'][row]=dict(row=i,loop=row in ('idle','move','zero_g_drift'),frames=frames)
        spec['attack_style']={'vacuum_jelly':'nematocyst lash','hull_mite':'mandible pinch','ribbon_eel':'spit'}[key]
        sheet.save(out/spec['sheet']);specs[key]=spec
        (dest/(key+'.json')).write_text(json.dumps(spec,indent=2))
    (dest/'aliens.json').write_text(json.dumps(specs,indent=2))
    return specs
