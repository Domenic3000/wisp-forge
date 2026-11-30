from pathlib import Path
from PIL import Image,ImageDraw,ImageColor
import json,zipfile,html,base64,io,sys

out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
# Palette entries from darkest edge through the lit face and brightest accent.
art=[
("venom_glob",6,6,130,"233328 38633B 67A543 A1DC59 E6FF9B",[
 ".111.. 12531. 143331 133321 .12221 ..111.",
 "..11.. .1541. 123331 143321 123321 .1111."]),
("mud_ball",7,7,140,"382E29 534130 73513A 92694A B69B73",[
 "..111.. .14531. 1433331 1334221 1233221 .12221. ..111..",
 "..111.. .13441. 1335431 1233331 .132221 .12221. ..111.."]),
("ice_shard",9,5,0,"263347 19587F 208DB1 98EDFA DDFEFF",[
 ".11...... 144441... 125554441 .133321.. ..111...."]),
("rock",7,7,150,"333345 504E60 716D79 98939B C0B6AF",[
 "..1111. .154431 1544331 1433221 1332221 .12221. ..111..",
 "..111.. .14541. 1443331 1432231 1322211 .12221. .1111.."]),
("sand_ball",6,6,110,"654735 98683F BF9151 E5BA72 F8DB99",[
 "..11.. .1541. 144331 133321 .1221. 3..1..",
 ".4.... ..111. .15431 .43321 .1321. 3.11.2"]),
("spore",5,5,180,"382440 6B3D70 297D79 79E8CB C9FFE4",[
 "..2.. .232. .343. .232. ..2..",
 "..2.. .232. 34543 .232. ..2.."]),
("wisp",9,9,110,"333056 515CA4 538ECC 80E2F0 E8FFFF",[
 ".....3... ....33... ...243.2. ...34432. ..345543. .2345543. ..234432. ...2332.. ....2....",
 "....3.... ....43.2. ..2.4332. ..334432. ..345543. ..345543. .2334432. ...2332.. ....2....",
 "...3..... ...43.... ...343... .2.3443.. ..345543. ..3455432 ..234432. ...2332.. ....2....",
 "....3.... ...33.... ..2443... ...3443.. ..345543. ..345543. ..234432. ...2332.. ....2...."])
]
animations={}; assets={}; pictures=[]
for name,w,h,ms,palette,poses in art:
    colors=[(0,0,0,0)]+[(*ImageColor.getrgb('#'+s),255) for s in palette.split()]
    frames=[];strip=Image.new('RGBA',(w*len(poses),h))
    for i,pose in enumerate(poses):
        rows=pose.split();assert len(rows)==h and all(len(r)==w for r in rows)
        im=Image.new('RGBA',(w,h));im.putdata([colors[0 if c=='.' else int(c)] for r in rows for c in r])
        assert im.getbbox() and im.tobytes() not in [f.tobytes() for f in frames]
        frames.append(im);strip.paste(im,(i*w,0));assets[f'frames/{name}_{i+1}.png']=im
    assets[f'strips/{name}.png']=strip
    animations[name]=dict(strip=f'strips/{name}.png',size=[w,h],frames=len(poses),frame_ms=ms or None,loop=len(poses)>1,pivot=[w/2,h/2])
    if name=='ice_shard':animations[name]['orientation']='Right (+X) at zero rotation. Rotate to velocity.'
    pictures.append(frames)

def panel(t):
    board=Image.new('RGB',(336,200),'#202430');d=ImageDraw.Draw(board)
    for i,((name,w,h,ms,_,_),frames) in enumerate(zip(art,pictures)):
        x=7+(i%2)*168;y=6+(i//2)*49
        im=frames[t//(ms or 1)%len(frames)].resize((w*4,h*4),Image.Resampling.NEAREST)
        board.paste(im,(x+(38-im.width)//2,y+(38-im.height)//2),im)
        d.text((x+45,y+12),name.replace('_',' ').title(),fill='#e7efe9')
    return board
preview=panel(0);preview.save(out/'preview.png')
ticks=sorted({0,1540}|{k for _,_,_,ms,_,_ in art if ms for k in range(ms,1540,ms)})
seq=[panel(t) for t in ticks[:-1]]
seq[0].save(out/'preview.gif',save_all=True,append_images=seq[1:],duration=[b-a for a,b in zip(ticks,ticks[1:])],loop=0)
for path,im in assets.items():
    path=out/path;path.parent.mkdir(exist_ok=True);im.save(path)
for name,a in animations.items():
    strip=Image.open(out/a['strip']);w,h=a['size']
    for i in range(a['frames']):
        assert strip.crop((i*w,0,(i+1)*w,h)).tobytes()==Image.open(out/f'frames/{name}_{i+1}.png').tobytes()
(out/'animations.json').write_text(json.dumps(animations,indent=2))
(out/'viewer.html').write_text('<title>Wisp Forge effects</title><style>body{background:#202430;color:white;font:16px system-ui}img{width:min(100%,672px);image-rendering:pixelated}</style><img alt="Animated game effects" src="data:image/gif;base64,'+base64.b64encode((out/'preview.gif').read_bytes()).decode()+'">')
with zipfile.ZipFile(out.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for p in out.rglob('*'):
        if p.is_file():z.write(p,p.relative_to(out))
    z.write(__file__,'source/draw_effects.py')
with zipfile.ZipFile(out.with_suffix('.zip')) as z:assert z.testzip() is None
