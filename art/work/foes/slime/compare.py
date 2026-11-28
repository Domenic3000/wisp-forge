import sys,re; sys.path.insert(0,'/home/claude/codixel-work/foes/slime')
from draw import *
from PIL import ImageDraw
new=all_frames()
seq=[im for r,i,im in new if r=='stretch']+[im for r,i,im in new if r=='squash']
old=open('/tmp/defs_old.gd').read()
def spr(s,key):
    a=s.index('\t"%s": {"rows": ['%key); b=s.index('}},',a)
    blk=s[a:b]; rows=re.findall(r'"([^"]+)",\n',blk.split('"pal"')[0])
    pal=dict(re.findall(r'"(.)": "(#[0-9a-f]{6})"',blk.split('"pal"')[1]))
    im=Image.new('RGBA',(len(rows[0]),len(rows)),(0,0,0,0))
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch!='.': im.putpixel((x,y),tuple(int(pal[ch][i:i+2],16) for i in (1,3,5))+(255,))
    return im
def outline(im):
    o=Image.new('RGBA',(im.width+2,im.height+2),(0,0,0,0)); o.alpha_composite(im,(1,1))
    A=np.array(o); a=A[:,:,3]>0; n=np.zeros_like(a)
    n[1:]|=a[:-1]; n[:-1]|=a[1:]; n[:,1:]|=a[:,:-1]; n[:,:-1]|=a[:,1:]
    A[n&~a]=(18,10,26,255); return Image.fromarray(A)
def strip_edge(im):
    A=np.array(im.convert('RGBA')); a=A[:,:,3]>0
    n=np.zeros_like(a); n[1:]|=~a[:-1]; n[:-1]|=~a[1:]; n[:,1:]|=~a[:,:-1]; n[:,:-1]|=~a[:,1:]
    n[0,:]=n[-1,:]=n[:,0]=n[:,-1]=True
    A[a&n&(A[:,:,:3].sum(axis=2)<130)]=0; o=Image.fromarray(A); return o.crop(o.getbbox())
mage=spr(old,'mage'); o1,o2=spr(old,'slime'),spr(old,'slime2')
keys={k:strip_edge(Image.open('/home/claude/codixel-work/foes/slime/key_%s.png'%k)) for k in ['idle','squash','stretch','recovery']}
def keyfor(j):
    if j<8: return keys['stretch'] if 2<=j<=4 else keys['idle']
    j-=8; return keys['squash'] if 2<=j<=4 else (keys['recovery'] if j>=5 else keys['idle'])
sc=6; colw=26*sc; H=22*sc
labels=['the mage','in the game now','your key frames (SVG)','new: template motion, SVG look']
W=sum([mage.width*sc+40]+[colw+40]*3)+20
frames=[]
for j in range(16):
    cv=Image.new('RGB',(W,H+40),(52,48,62)); d=ImageDraw.Draw(cv)
    ims=[outline(mage), outline(o1 if (j//2)%2==0 else o2), outline(keyfor(j)), outline(seq[j].crop(seq[j].getbbox()))]
    x=10
    for lab,im,cw in zip(labels,ims,[mage.width*sc+40,colw+40,colw+40,colw+40]):
        b=im.resize((im.width*sc,im.height*sc),Image.NEAREST)
        cv.paste(b,(x+(cw-40-b.width)//2,H+4-b.height),b)
        d.text((x,H+16),lab,fill=(235,235,240)); x+=cw
    frames.append(cv)
frames[0].save('/mnt/user-data/outputs/slime_compare.gif',save_all=True,append_images=frames[1:],duration=[90]*16,loop=0)
frames[3].save('/tmp/sc3.png'); frames[11].save('/tmp/sc11.png'); frames[0].save('/tmp/sc0.png')
