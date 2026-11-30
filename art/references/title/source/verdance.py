"""Verdance and its high cloud deck. Transparent 384 × 180, integer native pixels."""
from math import asin, atan2, cos, degrees, floor, radians, sin, sqrt
from PIL import Image, ImageDraw


SIZE = (384, 180)
OVERSCAN_X = 32
CX, CY = 268.0, 305.0
RX, RY = 188.0, 210.0
MAP_ORIGIN = 180
MAP_SCALE = 3

# Longitude and latitude in degrees. Coasts, basins and ranges are specified
# on the surface and foreshorten together around the limb.
WEST = [
    (-100,67),(-88,65),(-87,63),(-78,62),(-78,61),(-68,60),(-65,58),
    (-57,58),(-52,56),(-45,57),(-46,60),(-39,62),(-41,64),(-32,65),
    (-28,62),(-29,60),(-21,59),(-17,60),(-11,58),(-14,56),(-21,55),
    (-19,53),(-24,52),(-18,50),(-14,49),(-15,46),(-22,45),(-23,42),
    (-30,43),(-35,39),(-33,37),(-39,35),(-41,31),(-47,29),(-49,33),
    (-53,35),(-58,34),(-59,37),(-68,37),(-68,40),(-79,39),(-86,42),
    (-83,45),(-90,48),(-85,52),(-93,54),(-94,58),(-101,61)]
EAST = [
    (0,41),(3,45),(9,47),(13,46),(13,49),(18,51),(20,55),(25,57),
    (31,58),(33,62),(30,65),(38,68),(42,67),(48,69),(57,68),(62,71),
    (73,71),(77,69),(94,70),(100,75),(124,71),(123,24),(77,26),
    (71,31),(64,32),(53,30),(50,34),(44,34),(40,37),(34,37),
    (28,40),(23,39),(18,42),(13,40),(8,43),(4,40)]
NORTHLAND = [
    (-86,73),(-73,74),(-78,77),(-64,77),(-58,76),(-46,78),(-39,77),
    (-34,76),(-28,78),(-24,76),(-13,77),(-8,75),(-1,74),(-6,72),
    (-14,71),(-18,68),(-26,68),(-29,70),(-35,69),(-36,67),(-41,66),
    (-46,67),(-53,66),(-59,68),(-69,66),(-73,69),(-82,69)]
ISLANDS = [
    [(-13,55),(-9,56),(-6,54),(-8,53),(-13,54)],
    [(-7,52),(-3,53),(0,51),(-4,49),(-8,50)],
    [(2,48),(5,49),(8,48),(4,46)],
    [(-5,68),(3,70),(8,69),(8,67),(2,66),(-2,66)],
    [(15,63),(21,64),(24,63),(22,61),(19,61)]]
WEST_BASIN = [
    (-70,53),(-61,54),(-56,52),(-47,53),(-42,51),(-34,52),
    (-23,50),(-20,47),(-28,45),(-33,46),(-39,43),(-43,44),(-47,41),
    (-54,44),(-61,44),(-64,47),(-70,47)]
EAST_BASIN = [
    (29,54),(34,58),(38,58),(43,62),(55,61),(62,64),(68,62),
    (64,59),(58,58),(55,55),(49,54),(46,51),(38,53),(33,52)]


def _surface_map():
    size = (360 * MAP_SCALE, 180 * MAP_SCALE)
    globe = Image.new("L", size)
    d = ImageDraw.Draw(globe)

    def project(points):
        return [(round((lon + MAP_ORIGIN) * MAP_SCALE),
                 round((90-lat) * MAP_SCALE)) for lon,lat in points]

    def polygon(value, points):
        d.polygon(project(points), fill=value)
    def ridge(value, points, width=1):
        d.line(project(points), fill=value, width=width*MAP_SCALE)
    for land in [WEST,EAST,NORTHLAND,*ISLANDS]:
        polygon(1,land)
    polygon(2,WEST_BASIN)
    polygon(2,EAST_BASIN)
    for chain in [
        [(-85,59),(-75,56),(-63,57),(-58,55),(-48,55),(-43,53),(-37,53)],
        [(-40,50),(-35,48),(-35,46),(-42,43),(-43,41)],
        [(29,59),(35,60),(39,64),(45,64),(48,66)],
        [(-75,72),(-64,72),(-58,74),(-50,72),(-43,72),(-35,73)]]:
        ridge(3,chain)
    for stream in [
        [(-63,57),(-63,55),(-58,54),(-56,52),(-52,51),(-48,49),(-42,48),
         (-40,46),(-35,45),(-33,42),(-30,42)],
        [(40,63),(39,60),(42,58),(39,57),(37,55),(32,54),(32,52),(28,50)]]:
        d.line(project(stream),fill=0,width=2)
    polygon(0,[(-36,59),(-31,60),(-31,58),(-35,57),(-38,57)])
    return globe


def _cloud_map():
    cloud=Image.new("L",(360*MAP_SCALE,180*MAP_SCALE))
    d=ImageDraw.Draw(cloud)
    # Long filaments break into discrete islands and curve around clear swaths.
    banks=[
        [(-97,68),(-84,66),(-73,65),(-66,64),(-56,65),(-50,64),(-47,63),
         (-38,62),(-32,61),(-43,61),(-50,62),(-57,62),(-62,63),(-72,63),(-83,65)],
        [(-42,61),(-35,60),(-29,60),(-25,58),(-30,59),(-37,59)],
        [(-88,46),(-81,46),(-77,47),(-66,47),(-64,48),(-57,47),(-50,46),
         (-47,44),(-53,45),(-61,45),(-72,45),(-76,44),(-83,44)],
        [(-43,43),(-38,43),(-33,41),(-28,40),(-32,40),(-37,41)],
        [(-15,74),(-8,74),(-3,75),(7,75),(13,76),(22,75),(28,74),
         (19,75),(14,74),(7,74),(1,73),(-11,73)],
        [(0,59),(6,60),(12,60),(18,62),(26,63),(23,64),(14,63),(10,63),
         (14,65),(23,66),(31,65),(32,63),(29,61),(21,61),(17,60),(11,59),(5,59)],
        [(35,62),(44,63),(51,61),(55,61),(60,60),(52,60),(47,61),(41,61)],
        [(6,42),(16,43),(25,45),(35,46),(40,48),(49,49),(54,48),(61,50),
         (68,50),(75,51),(65,48),(59,47),(52,47),(47,46),(42,46),
         (35,44),(26,44),(17,41)],
        [(-67,39),(-60,39),(-55,38),(-46,38),(-43,37),(-51,37),(-56,36),(-63,37)]]
    for cloud_bank in banks:
        p=[(round((lon+180)*MAP_SCALE),round((90-lat)*MAP_SCALE)) for lon,lat in cloud_bank]
        d.polygon(p,fill=1)
    return cloud


RAMPS = {
    "ocean":["#141D3D","#19294A","#203758","#254566","#2A5473","#336484"],
    "shelf":["#1A2742","#21354E","#294459","#30566A","#366779","#447788"],
    "forest":["#1D2C3C","#243B42","#2C4B49","#395B51","#4B705A","#638361"],
    "desert":["#353044","#49414A","#5E5050","#776454","#917A5D","#A88F6E"],
    "ridge":["#303445","#40504C","#526054","#64735E","#828C70","#94A185"],
    "ice":["#414157","#53566E","#6E738B","#9193A6","#B6B6C4","#D9D5D4"],
    "cloud":["#353550","#49455E","#625D75","#837D92","#A7A1B1","#D6CDD0"],
    "cloudshade":["#2B2C48","#3F3D56","#514D65","#69657C","#838298","#A3A2B1"],
}

def _rgba(code):
    return tuple(int(code[i:i+2],16) for i in (1,3,5))+(255,)

def render(x_origin=0, width=SIZE[0]):
    planet=Image.new("RGBA",(width,SIZE[1]));clouds=Image.new("RGBA",planet.size)
    terrain=_surface_map().load(); cloudmap=_cloud_map().load()
    colors={name:[_rgba(c) for c in row] for name,row in RAMPS.items()}
    p,c=planet.load(),clouds.load()
    for y in range(93,180):
        for ix in range(width):
            x=x_origin+ix-OVERSCAN_X
            dx=(x-CX)/RX; north=(CY-y)/RY
            d2=dx*dx+north*north
            if d2>1:continue
            z=sqrt(max(0,1-d2))
            lon=degrees(atan2(dx,z));lat=degrees(asin(min(1,north)))
            # Slightly rotate the geography so the pole and continents read at this angle.
            lon+=6
            # Small coordinate perturbations give coasts uneven native-pixel steps.
            wx=lon+.8*sin(radians(lat*15+lon*8))+.25*sin(radians(lon*38-lat*22))
            wy=lat+.65*sin(radians(lon*15-lat*7))+.28*cos(radians(lat*26+lon*22))
            gx=int((180+wx)*MAP_SCALE);gy=int((90-wy)*MAP_SCALE)
            land=terrain[gx,gy]
            kind=["ocean","forest","desert","ridge"][land]
            if land==0 and any(terrain[gx+u,gy+v] for u,v in ((3,0),(-4,-1),(1,3))):
                kind="shelf"
            cap=77.4+2*sin(radians(lon*4))+1.3*sin(radians(lon*10))
            if wy>cap:kind="ice"
            # Long terminator shades the right-hand arc. Detail stays restrained
            # through center stage; polar ice and high atmospheric light sit above it.
            daylight=max(0,min(1,.49-1.05*dx+.22*north-.14*z))
            forms=.31*sin(radians(wx*5+wy*11))+.17*sin(radians(wx*17-wy*15))
            detail=forms if kind not in ("ocean","shelf") else .09*sin(radians(wy*19+wx*.5))
            light=daylight*4.6+detail
            if kind=="ice":light+=.48
            level=max(0,min(5,int(light)))
            p[ix,y]=colors[kind][level]
            depth=(1-sqrt(d2))*RY
            if depth<.8:
                p[ix,y]=_rgba("#85C6E2" if dx<-.04 else "#629AC7" if dx<.22 else "#506991")
            elif depth<2:
                p[ix,y]=_rgba("#487FAE" if dx<.05 else "#42668D" if dx<.23 else "#344867")
            elif depth<2.8 and kind=="ocean":
                p[ix,y]=colors["shelf"][level]
            if depth<=3 or not cloudmap[gx,gy]:continue
            # Pale upper edge, lilac shadow on the underside.
            top=not cloudmap[gx,max(0,gy-3)]
            edge=not cloudmap[gx,min(539,gy+3)]
            cloud_kind="cloudshade" if edge and not top else "cloud"
            ci=max(0,min(5,int(light+(.85 if top else .15))))
            c[ix,y]=colors[cloud_kind][ci]
    return planet,clouds
