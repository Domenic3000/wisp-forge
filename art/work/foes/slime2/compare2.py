import sys,re; sys.path.insert(0,'/home/claude/codixel-work/foes/slime2')
from wrap import *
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
D='/home/claude/codixel-work/foes/slime2/'
theirs=[Image.open(D+'l%d.png'%i).convert('RGBA') for i in range(6)]
order=[0,0,3,4,3,5,0,0, 0,1,2,2,2,1,0,0]
mage=spr(old,'mage'); o1,o2=spr(old,'slime'),spr(old,'slime2')
sc=6; colw=26*sc; H=22*sc
labels=['the mage','in the game now','your six frames','new: your look, template motion']
W=sum([mage.width*sc+40]+[colw+40]*3)+20
frames=[]
for j in range(16):
    cv=Image.new('RGB',(W,H+40),(52,48,62)); d=ImageDraw.Draw(cv)
    ims=[outline(mage), outline(o1 if (j//2)%2==0 else o2), theirs[order[j]], outline(seq[j].crop(seq[j].getbbox()))]
    x=10
    for lab,im,cw in zip(labels,ims,[mage.width*sc+40,colw+40,colw+40,colw+40]):
        b=im.resize((im.width*sc,im.height*sc),Image.NEAREST)
        cv.paste(b,(x+(cw-40-b.width)//2,H+4-b.height),b)
        d.text((x,H+16),lab,fill=(235,235,240)); x+=cw
    frames.append(cv)
frames[0].save('/mnt/user-data/outputs/slime_compare2.gif',save_all=True,append_images=frames[1:],duration=[90]*16,loop=0)
a=[frames[i] for i in (0,3,11)]
c=Image.new('RGB',(W,(H+40)*3)); [c.paste(f,(0,i*(H+40))) for i,f in enumerate(a)]; c.save('/tmp/sc2.png')
