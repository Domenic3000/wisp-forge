"""Two native, registered banks. All source x coordinates start in the 320-px view."""
from math import sin, cos, sqrt, floor
from PIL import Image

# Low broad masses with irregular banks of smaller turrets. Skyward puffs and
# deep foreground cloud are independent, opaque wherever a paint pixel exists.
FAR = [
    (159,181,16,3),(174,180,15,6),(185,179,15,7),(200,177,19,6),
    (213,176,10,7),(222,178,17,10),(235,177,14,8),(243,176,18,12),
    (254,174,14,9),(266,176,17,13),(274,171,13,10),(281,170,13,13),
    (290,171,12,9),(302,174,18,14),(310,168,11,12),(318,167,14,13),
    (329,165,17,14),(340,168,12,11),(352,172,17,15),(365,174,17,12),
]
NEAR = [
    (183,185,19,4),(194,183,20,5),(208,183,20,7),(223,185,14,6),
    (235,183,20,7),(249,183,13,8),(258,183,17,10),(266,185,15,7),
    (276,181,15,7),(288,183,23,10),(300,181,13,13),(311,181,15,9),
    (322,182,17,11),(331,180,13,13),(345,179,21,13),(358,181,14,11)
]

def blend(a,b,t):
    return tuple(round(l+(r-l)*t) for l,r in zip(a,b))

def hexc(s):
    return tuple(bytes.fromhex(s))

def bank(forms, near, x_origin=0, width=384, extra_shelves=()):
    image=Image.new("RGBA",(width,180))
    dim=list(map(hexc, (["38405B","434661","50526F","62657E","72728A","83849B"]
                        if near else ["41425C","484862","53516B","626179","757185","868697"])))
    lit=list(map(hexc, (["3A3B5C","4D4A6B","615973","847A91","AEA6B7","CBC5D0"]
                        if near else ["444562","54516C","6A6080","867B91","A59CAD","BFBAC8"])))
    from PIL import ImageDraw
    d=ImageDraw.Draw(image)
    for x in range(max(144,x_origin-32),x_origin+width-32):
        grade=min(1,max(0,(x-250)/75))
        # Keep the menu's lower edge in mellow half-light.
        grad=round(grade*6)/6
        pal=[blend(a,b,grad) for a,b in zip(dim,lit)]
        for y in range(147,180):
            # Slightly pleated skyline; the silhouette is still pixel-clustered.
            sx=x+.8*sin(y*.31+x*.13)
            sy=y+.34*sin(x*.84)+.30*cos(x*.34)
            found=[]
            for cx,cy,rx,ry in forms:
                lon=(sx-cx)/rx
                if abs(lon)>=1:continue
                crest=cy-ry*sqrt(1-lon*lon)
                if sy+.3<crest:continue
                dep=(sy-crest)/ry
                # Light catches the left shoulder and turns away on the lip.
                facet=1.0-dep*.98-lon*.31
                found.append((cx,cy,dep,facet))
            if not found:continue
            # Lit surface often occludes a darker mass but the deep folds remain
            # legible where two rounded towers overlap.
            best=max(found,key=lambda q:q[-1])
            v=best[-1]
            if v>.92:k=5
            elif v>.75:k=4
            elif v>.45:k=3
            elif v>.17:k=2
            elif v>-.18:k=1
            else:k=0
            if k==5 and best[2]>.155:k=4
            d.point((x+32-x_origin,y),pal[k]+(255,))
    # Staggered anvils below the main domes make the banks feel like volume
    # rather than a single continuous hill. Their exposed upper edges catch light.
    shelves=([(219,178,11),(249,177,13),(270,178,14),(294,174,13),(316,175,17),(340,172,12)]
             if near else [(204,177,10),(235,173,14),(260,172,13),(283,165,13),(300,168,10),(332,161,13),(346,166,12)])
    for x,y,w in [*shelves,*extra_shelves]:
        t=min(1,max(0,(x-250)/75))
        p=[blend(a,b,t) for a,b in zip(dim,lit)]
        for row,(l,r,c) in enumerate([(3,w-4,4),(0,w,3),(2,w+3,2),(6,w+1,1)]):
            for j in range(l,r):
                xx=x+j+32-x_origin;yy=y+row
                if 0<=xx<width and 0<=yy<180 and image.getpixel((xx,yy))[3]:d.point((xx,yy),p[c]+(255,))
    return image

def render():
    return bank(FAR,False),bank(NEAR,True)
