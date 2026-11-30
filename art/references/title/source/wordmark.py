"""Original native 180 x 28 gold title lettering; coordinates in local broad-pen units."""
from PIL import Image,ImageDraw,ImageFilter

def glyph(ch):
    im=Image.new("L",(23,23))
    d=ImageDraw.Draw(im)
    def p(*xy):d.polygon(xy,fill=255)
    def cut(*xy):d.polygon(xy,fill=0)
    if ch=="W":
        p((0,1),(8,1),(6,3),(8,13),(11,3),(13,2),(15,13),(18,4),(16,2),(22,0),(20,4),(16,19),(13,22),(10,12),(7,19),(5,22),(2,4))
        w=23
    elif ch=="I":
        p((0,2),(8,0),(7,3),(5,4),(5,17),(8,19),(1,21),(0,19),(2,17),(2,4));w=9
    elif ch=="S":
        p((2,4),(5,1),(14,1),(15,0),(14,7),(11,4),(6,4),(4,6),(5,9),(12,10),(15,13),(15,17),(11,21),(3,21),(1,22),(1,15),(5,18),(10,18),(12,16),(11,14),(4,13),(1,10),(1,6));w=16
    elif ch=="P":
        p((0,2),(4,1),(11,1),(15,4),(15,9),(11,13),(6,13),(6,17),(9,19),(1,21),(1,19),(3,17),(3,4))
        cut((6,4),(10,4),(12,6),(11,9),(9,10),(6,10));w=16
    elif ch=="F":
        p((0,2),(4,1),(13,1),(15,0),(14,7),(12,4),(6,4),(6,10),(11,10),(13,8),(12,15),(10,13),(6,13),(6,17),(9,19),(1,21),(1,19),(3,17),(3,4));w=16
    elif ch=="O":
        p((0,6),(5,1),(12,1),(16,5),(16,16),(11,21),(5,21),(1,17))
        cut((4,6),(7,4),(10,4),(13,6),(13,15),(10,18),(7,18),(4,16));w=17
    elif ch=="R":
        p((0,2),(4,1),(11,1),(15,5),(15,9),(11,12),(14,17),(17,19),(13,21),(8,14),(6,13),(6,17),(8,19),(0,21),(2,17),(2,4))
        cut((6,4),(10,4),(12,6),(11,9),(9,10),(6,10));w=18
    elif ch=="G":
        p((0,7),(5,2),(12,1),(16,0),(15,7),(12,4),(7,5),(4,8),(4,16),(7,18),(12,17),(12,13),(9,13),(10,10),(17,10),(16,13),(16,18),(11,21),(4,21),(0,17));w=18
    else:
        p((0,2),(4,1),(14,1),(16,0),(15,7),(12,4),(6,4),(6,10),(11,10),(13,8),(12,15),(10,13),(6,13),(6,18),(12,18),(16,15),(15,21),(4,20),(0,21),(2,17),(2,4));w=17
    return im.crop((0,0,w,23))

def render():
    mast=Image.new("L",(180,28))
    words=[[glyph(i) for i in word] for word in ("WISP","FORGE")]
    spacing=2
    length=sum(g.width for w in words for g in w)+7*spacing+7
    x=(180-length)//2
    for i,word in enumerate(words):
        for j,g in enumerate(word):
            mast.paste(g,(x,2))
            x+=g.width+(spacing if j<len(word)-1 else 0)
        x+=7
    # A single crisp exterior keyline, recessed warm underside and upper-left
    # chamfer read on either bright mist or the indigo sky.
    key=mast.filter(ImageFilter.MaxFilter(3));out=Image.new("RGBA",mast.size)
    out.paste("#251B30",(0,2,180,30),key)
    out.paste("#251B30",(0,0,180,28),key)
    pix=out.load();m=mast.load()
    for y in range(1,27):
        for x in range(1,179):
            if m[x,y]==0:continue
            if not m[x,y-1]:
                col=(255,235,166) if y<14 else (252,205,128)
            elif not m[x-1,y]:
                col=(249,211,143) if y<14 else (239,181,105)
            elif not m[x+1,y] or not m[x,y+1]:
                col=(156,91,64) if y<13 else (130,72,53)
            else:
                col=(246,201,121) if y<8 else (224,167,95) if y<12 else (192,128,79) if y<17 else (222,160,93)
            pix[x,y]=col+(255,)
    return out
