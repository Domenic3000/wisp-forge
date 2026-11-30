"""Native side extensions for the title. Coordinate zero is the old canvas' left edge."""
from random import Random

from PIL import Image, ImageDraw

import cliff
import cloudsea
import sky
import trees
import verdance


WING = 168
HEIGHT = 180
CORE_WIDTH = 384


def clear_wing():
    return Image.new("RGBA",(WING,HEIGHT))


def star_field(seed):
    image = clear_wing()
    draw = ImageDraw.Draw(image)
    rng = Random(seed)
    stars = []
    colors = ["#727083", "#888299", "#9b92a7", "#9a9aaf", "#a8a4b3", "#a2acbf"]
    while len(stars) < 50:
        x = rng.randrange(3, WING - 3)
        y = 2 + int(rng.random() ** 1.9 * 122)
        if any(abs(x - sx) < 4 and abs(y - sy) < 3 for sx, sy in stars):
            continue
        stars.append((x, y))
        if len(stars) in (12, 45):
            draw.line((x - 1, y, x + 1, y), fill="#85859e")
            draw.line((x, y - 1, x, y + 1), fill="#85859e")
            draw.point((x, y), fill="#cec6d6")
        else:
            draw.point((x, y), fill=rng.choice(colors))
    return image


def left_crag():
    # These coordinates are relative to the original left edge (x=0).
    surface = [(-82,117),(-76,116),(-73,113),(-67,112),(-60,110),
               (-53,110),(-45,108),(-37,109),(-31,111),(-24,111),
               (-18,113),(-10,114),(0,115)]
    underside = [(0,141),(-6,142),(-12,145),(-19,145),(-24,149),(-31,150),
                 (-35,147),(-39,147),(-42,145),(-48,145),(-53,140),(-58,140),
                 (-62,137),(-66,137),(-67,133),(-72,133),(-72,129),(-77,128),
                 (-78,124),(-81,123),(-80,121),(-84,120)]
    plane = clear_wing()
    pen = trees.Paint(plane, WING)
    pen.polygon(surface + underside, "#242537")
    pen.polygon([(-80,119),(-68,116),(-58,115),(-49,112),(-42,112),(-31,116),
                 (0,118),(0,137),(-10,140),(-16,142),(-22,142),(-29,146),
                 (-35,141),(-43,141),(-49,138),(-54,137),(-61,132),
                 (-66,131),(-70,127),(-76,124)], "#38394f")
    pen.polygon([(-74,119),(-64,117),(-56,116),(-48,114),(-44,114),
                 (-47,117),(-57,120),(-66,120),(-71,122),(-75,121)], "#5b5462")
    pen.polygon([(-55,122),(-44,119),(-37,118),(-35,119),(-40,122),
                 (-48,122),(-50,124),(-60,125)], "#4c495b")
    pen.polygon([(-37,125),(-31,123),(-26,123),(-21,121),(-16,122),
                 (-21,125),(-29,127),(-37,127),(-41,128)], "#545363")
    pen.polygon([(-17,124),(-11,122),(-4,123),(0,123),(0,127),
                 (-7,127),(-11,128),(-18,127),(-21,127)], "#4c495b")
    pen.polygon([(-60,128),(-47,125),(-43,126),(-47,129),(-54,130),
                 (-59,132),(-63,131)], "#2e2e41")
    pen.polygon([(-50,132),(-40,130),(-32,130),(-28,129),(-26,131),
                 (-31,134),(-40,134),(-45,136),(-51,135)], "#494755")
    pen.polygon([(-22,133),(-14,132),(-8,130),(0,130),(0,133),
                 (-10,133),(-16,135),(-21,135),(-25,136)], "#2e2e41")
    pen.polygon([(-31,139),(-26,137),(-18,137),(-14,136),(-15,138),
                 (-23,141),(-28,141),(-30,143),(-34,142)], "#4a4c5d")
    pen.line([(-74,118),(-69,117),(-64,117)], "#72636a")
    pen.line([(-54,126),(-51,125),(-47,125)], "#706977")
    pen.line([(-30,146),(-26,144),(-23,144)], "#46657a")
    for roots in ([(-59,111),(-58,117),(-55,119),(-55,123),(-53,124)],
                  [(-38,109),(-38,114),(-36,118),(-37,123),(-35,126)],
                  [(-24,142),(-25,147),(-23,150),(-25,154)],
                  [(-44,141),(-45,146),(-48,149),(-48,153)]):
        pen.line(roots, "#54434a")
        pen.line(roots[:2], "#82705d")

    def top_y(x):
        for (x0, y0), (x1, y1) in zip(surface, surface[1:]):
            if x <= x1:
                return round(y0 + (x-x0) * (y1-y0) / (x1-x0))
        return surface[-1][1]

    top = [(x, top_y(x)) for x in range(-82, 1)]
    pen.polygon(top + [(x, y+3) for x,y in reversed(top)], "#423d3e")
    pen.polygon(top + [(x, y+2) for x,y in reversed(top)], "#40523f")
    pen.line(top, "#708657")
    rng = Random(67)
    for x in range(-78, -2, 7):
        y = top_y(x)
        pen.line([(x, y), (x+2, top_y(x+2))], rng.choice(["#91a664","#849c61","#708553"]))
        if rng.random() < .65:
            pen.line([(x, y), (x+1, y-2)], "#778c56")
    for x in [-69, -63, -40, -39, -16]:
        y=top_y(x)
        pen.dot(x, y-2, "#a98096")
    # Original oak canopy continues in the same four sway phases as the central art.
    ground = cliff.top_y(4)
    oak = trees.oak(ground, clear_wing(), WING + 32)
    shrubs = clear_wing()
    pen = trees.Paint(shrubs, WING)
    for where,radius,seed in [(-62,4,125),(-21,5,61),(4,7,88)]:
        trees.shrubs(pen,where,top_y(min(where,0)),radius,seed)
    frames = []
    for phase in range(4):
        foliage = clear_wing()
        for x,height,radius,seed,far in [(-43,22,5,27,True),(-32,33,7,97,False)]:
            pine = trees.pine(24, top_y(x), height, radius, seed, far)
            waving = trees.sway(pine,phase,top_y(x),height,0 if far else 1)
            foliage.alpha_composite(waving, (WING+x-56,0))
        foliage.alpha_composite(trees.sway(oak,phase,ground,77,2).crop((0,0,WING,HEIGHT)))
        foliage.alpha_composite(shrubs)
        frames.append(foliage)
    return plane, frames


def distant_islets(image):
    draw = ImageDraw.Draw(image)
    # Distant floating scree. Muted ridgetops and softened edges keep the foreground dominant.
    for x,y,scale in [(31,124,1),(46,130,.33),(12,132,.25)]:
        def shape(points,col):
            draw.polygon([(x+round(a*scale), y+round(b*scale)) for a,b in points], fill=col)
        shape([(-15,1),(-11,0),(-8,0),(-6,-2),(-3,-2),(-2,-3),(2,-3),
               (4,-1),(11,-1),(13,1),(10,2),(7,2),(4,5),(2,5),(0,8),
               (-4,6),(-5,5),(-8,5),(-12,3)], "#5b4b60")
        shape([(-14,1),(-8,-1),(-6,-2),(2,-3),(5,-1),(11,-1),
               (12,1),(6,1),(2,2),(-5,2),(-9,3)], "#776074")
        shape([(-5,4),(-1,3),(5,3),(0,5),(-3,6)], "#645369")


def right_banks():
    far = [(380,174,17,10),(393,173,14,9),(404,176,18,10),(422,178,20,7),
           (439,177,15,7),(450,176,16,10),(463,178,19,9),(481,176,17,11),
           (495,173,15,12),(505,174,12,9),(521,171,18,12),(536,170,17,14)]
    near = [(377,183,16,9),(390,185,18,8),(407,185,20,6),(423,183,14,7),
            (437,185,18,6),(455,183,17,7),(470,183,14,8),(483,184,14,7),
            (496,182,16,10),(511,181,15,8),(524,181,15,10),(535,182,15,9)]
    return (cloudsea.bank(cloudsea.FAR+far,False,CORE_WIDTH,WING,
                          [(374,170,9),(400,172,14),(444,173,13),(477,170,10),(503,166,11)]),
            cloudsea.bank(cloudsea.NEAR+near,True,CORE_WIDTH,WING,
                          [(374,177,12),(422,179,13),(468,177,12),(503,175,10)]))


def render_layers(layers=None, grove=None):
    """Return independently registered scenes flanking the original 384x180 artwork."""
    west = {"sky":sky._sky(-WING,WING),"stars_moon":star_field(1213)}
    east = {"sky":sky._sky(CORE_WIDTH,WING),"stars_moon":star_field(7031)}
    west.update({key:clear_wing() for key in ["planet","planet_clouds","cloud_far","cloud_near"]})
    west["cliff"],west["trees"] = left_crag()
    distant_islets(west["cliff"])
    east["planet"],east["planet_clouds"] = verdance.render(CORE_WIDTH,WING)
    east["cloud_far"],east["cloud_near"] = right_banks()
    east["cliff"] = clear_wing()
    east["trees"] = [clear_wing() for _ in range(4)]
    return west,east


def render(layers=None, grove=None):
    """Return the opaque left and right wings for the 384x180 registered scene."""
    wings = []
    for side in render_layers(layers,grove):
        image = side["sky"].copy()
        for name in ["stars_moon","planet","planet_clouds","cloud_far","cloud_near","cliff"]:
            image.alpha_composite(side[name])
        image.alpha_composite(side["trees"][0])
        wings.append(image)
    return tuple(wings)
