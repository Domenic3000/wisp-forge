"""Native special foliage: explicit pixel grids with shared semantic color IDs.

The grids contain only the plant and intentional dandelion seed clusters.
All timing values are adjustable inspection defaults, not gameplay integration.
"""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

SLOTS = {
    'outline':1, 'leaf_dark':2, 'leaf_mid':3, 'leaf_light':4, 'leaf_sun':5,
    'bark_dark':6, 'bark_mid':7, 'bark_light':8, 'tan':9, 'cream':10,
    'coral_dark':11, 'coral':12, 'blue':13, 'purple_dark':14, 'lavender':15,
}
PALETTE = {
    'outline':'#1e2b22', 'leaf_dark':'#31543a', 'leaf_mid':'#4f7a44',
    'leaf_light':'#7fa653', 'leaf_sun':'#b5cd78', 'bark_dark':'#493b2d',
    'bark_mid':'#75543b', 'bark_light':'#a67b50', 'tan':'#d2ad79',
    'cream':'#f3e8ca', 'coral_dark':'#b94d55', 'coral':'#ee8b80',
    'blue':'#699ed0', 'purple_dark':'#73558e', 'lavender':'#b296cd',
}

ANIMATIONS = {
    'daybloom': {
        'display_name':'Daybloom', 'size':[9,9], 'frame_count':4,
        'phase_names':['Closed bud','Part open','Nearly open','Fully open'],
        'playback':'reversible_endpoint_hold',
        'root_pixel':[4,8], 'ground_anchor_pixel':[4,8],
        'ground_anchor_edge':[4.5,9],
        'preview_durations_ms':[300,250,250,300],
        'preview_timing_source':'chosen_adjustable_inspection_default',
        'loop':False, 'forward_context':'dawn', 'reverse_context':'dusk',
        'endpoint_hold_frames':[0,3],
        'runtime_note':'The game controls day progression. Forward opening and reverse closing hold their endpoints; neither transition is a continuous runtime loop.',
        'detached_components_allowed_frames':[],
    },
    'dandelion': {
        'display_name':'Dandelion', 'size':[13,13], 'frame_count':4,
        'phase_names':['Full puff','Release begins','Seeds spread','Spent head'],
        'playback':'triggered_once_hold_last',
        'root_pixel':[6,12], 'ground_anchor_pixel':[6,12],
        'ground_anchor_edge':[6.5,13],
        'preview_durations_ms':[500,160,240,500],
        'preview_timing_source':'chosen_adjustable_inspection_default',
        'loop':False, 'hold_last':True,
        'runtime_note':'A game trigger starts one release. Hold the spent head afterward; regrowth is externally controlled.',
        'detached_components_allowed_frames':[1,2],
    },
    'glow_bellflower': {
        'display_name':'Glow Bellflower', 'size':[9,11], 'frame_count':4,
        'phase_names':['Low','Medium rising','Bright','Medium falling'],
        'playback':'pulse_loop_external_enable',
        'root_pixel':[4,10], 'ground_anchor_pixel':[4,10],
        'ground_anchor_edge':[4.5,11],
        'preview_durations_ms':[400,400,400,400],
        'preview_timing_source':'chosen_adjustable_inspection_default',
        'loop':True,
        'runtime_note':'The game enables the pulse at night. Native frames use daylight palette colors and a stable plant silhouette; no blurred glow or night overlay is baked in.',
        'detached_components_allowed_frames':[],
    },
}
ASSETS = ANIMATIONS

_DAY_BASE = [
    '....3....',
    '.1323431.',
    '..13231..',
    '...121...',
]
_DAY_HEADS = [
    ['....1....','...1C1...','...BCC...','...BCB...','...232...'],
    ['....1....','...1C1...','..1CCC1..','..1BCB1..','...232...'],
    ['...1C1...','..1CCC1..','.1CCACC1.','..BCACB..','...232...'],
    ['.........','.1C...C1.','.CCAAACC.','..CCACC..','...BCB...'],
]
_DANDELION_BASE = [
    '......3......',
    '......3......',
    '..2...3...2..',
    '.12323234321.',
    '...1342431...',
    '.....121.....',
]
_DANDELION_HEADS = [
    ['.....999.....','....9AAA9....','...9AAAAA9...','...AA9A9AA...',
     '...9AA9AA9...','....9A9A9....','.....989.....'],
    ['.....99......','....9AAA.....','...9AAA9.....','...AAA9......',
     '...9AA99.....','....9A98.....','.....989.....'],
    ['.............','.............','....9A.......','...9AA9......',
     '...9A989.....','....989......','......8......'],
    ['.............','.............','.............','.............',
     '.....989.....','.....869.....','......8......'],
]
_BELL_GRID = [
    '.........',
    '...233...',
    '..23.23..',
    '..3...E..',
    '..3..EDE.',
    '..3..DFD.',
    '..3.EDDFE',
    '..3.EFAFE',
    '.2332.A..',
    '..13231..',
    '...121...',
]
# Every released seed is a complete three-pixel cluster: two cream tuft pixels
# and one attached tan stalk pixel. Coordinates are native pixel indices.
SEED_COMPONENTS = {
    'dandelion': {
        0:[],
        1:[[(10,1),(11,1),(10,2)], [(10,5),(11,5),(11,6)]],
        2:[[(7,0),(8,0),(7,1)], [(11,1),(12,1),(11,2)],
           [(10,5),(11,5),(11,6)]],
        3:[],
    }
}


def _grid(rows, size):
    w,h=size
    if len(rows)!=h or any(len(row)!=w for row in rows):
        raise ValueError(f'Invalid grid for {size}: {[len(row) for row in rows]}')
    image=Image.new('L',(w,h),0)
    image.putdata([0 if char=='.' else int(char,16) for row in rows for char in row])
    return image


def render_frame(asset_id, index):
    """Return an independent native L-mode semantic-ID image, phase 0..3."""
    if asset_id not in ANIMATIONS:
        raise ValueError(f'Unknown special plant: {asset_id!r}')
    if type(index) is not int or not 0<=index<4:
        raise ValueError(f'Frame index must be an integer from 0 to 3, got {index!r}')
    spec=ANIMATIONS[asset_id]
    if asset_id=='daybloom':
        return _grid(_DAY_HEADS[index]+_DAY_BASE,spec['size'])
    if asset_id=='dandelion':
        image=_grid(_DANDELION_HEADS[index]+_DANDELION_BASE,spec['size'])
        for component in SEED_COMPONENTS['dandelion'][index]:
            for point in component[:2]: image.putpixel(point,SLOTS['cream'])
            image.putpixel(component[2],SLOTS['tan'])
        return image
    image=_grid(_BELL_GRID,spec['size'])
    highlights=[(6,4),(6,5),(5,6),(7,6),(6,7)]
    pulse_colors=[
        ['blue','lavender','blue','blue','blue'],
        ['lavender','cream','lavender','blue','lavender'],
        ['lavender','cream','cream','cream','lavender'],
        ['blue','lavender','blue','cream','lavender'],
    ][index]
    for point,color in zip(highlights,pulse_colors):
        if image.getpixel(point)==0:
            raise ValueError('Pulse highlight must remain within fixed geometry')
        image.putpixel(point,SLOTS[color])
    return image


def render_indexed(asset_id,phase=0,padding=0):
    if type(padding) is not int or padding<0:
        raise ValueError('padding must be a non-negative integer')
    native=render_frame(asset_id,phase)
    if not padding: return native
    image=Image.new('L',(native.width+2*padding,native.height+2*padding),0)
    image.paste(native,(padding,padding))
    return image


def decode(indexed):
    if indexed.mode!='L': raise ValueError('Expected L-mode semantic IDs')
    lookup={0:(0,0,0,0)}
    lookup.update({SLOTS[slot]:(*ImageColor.getrgb(color),255) for slot,color in PALETTE.items()})
    if not set(indexed.tobytes()).issubset(lookup):
        raise ValueError('Unknown semantic palette ID')
    image=Image.new('RGBA',indexed.size)
    image.putdata([lookup[value] for value in indexed.tobytes()])
    return image


def render(asset_id,phase=0,padding=0):
    return decode(render_indexed(asset_id,phase,padding))


def records():
    return deepcopy(ANIMATIONS)


def _components(image):
    points={(x,y) for y in range(image.height) for x in range(image.width) if image.getpixel((x,y))}
    found=[]
    while points:
        component={points.pop()}
        queue=list(component)
        while queue:
            x,y=queue.pop()
            for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if point in points:
                    points.remove(point);component.add(point);queue.append(point)
        found.append(component)
    return found


def validate():
    report={}
    for asset,spec in ANIMATIONS.items():
        images=[render_frame(asset,i) for i in range(4)]
        assert len({im.tobytes() for im in images})==4,(asset,'duplicate phases')
        report[asset]=[]
        for i,im in enumerate(images):
            assert im.mode=='L' and list(im.size)==spec['size']
            assert set(im.tobytes()).issubset(range(16))
            root=tuple(spec['root_pixel'])
            assert im.getpixel(root)==SLOTS['leaf_dark']
            components=_components(im)
            detached=[c for c in components if root not in c]
            expected=[set(c) for c in SEED_COMPONENTS.get(asset,{}).get(i,[])]
            assert len(detached)==len(expected),(asset,i,components)
            assert all(c in expected for c in detached),(asset,i,'unexpected detached geometry')
            plant=next(c for c in components if root in c)
            assert max(y for x,y in plant)==im.height-1
            report[asset].append({'components':len(components),'seed_clusters':len(expected),'plant_pixels':len(plant)})
        if asset=='glow_bellflower':
            assert len({bytes(bool(v) for v in im.tobytes()) for im in images})==1
    return report


def make_review():
    out=Path(__file__).resolve().parent
    page=Image.new('RGB',(1000,660),'#242b2c')
    d=ImageDraw.Draw(page)
    try:
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
        title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
    except OSError:
        font=ImageFont.load_default();title=font
    d.text((20,12),'SPECIAL FOREST PLANTS — NATIVE DRAFT',font=title,fill='#f3e8ca')
    for row,(asset,spec) in enumerate(ANIMATIONS.items()):
        y=52+row*200
        d.text((20,y),f"{spec['display_name']}  {spec['size'][0]}×{spec['size'][1]}",font=font,fill='#b5cd78')
        for i in range(4):
            x=20+i*245
            box=(x,y+24,x+220,y+164)
            for yy in range(box[1],box[3],10):
                for xx in range(box[0],box[2],10):
                    color='#364244' if ((xx-box[0])//10+(yy-box[1])//10)%2 else '#303a3c'
                    d.rectangle((xx,yy,min(xx+9,box[2]-1),min(yy+9,box[3]-1)),fill=color)
            native=render(asset,i)
            scale=10
            large=native.resize((native.width*scale,native.height*scale),Image.Resampling.NEAREST)
            px=x+(220-large.width)//2
            py=y+24+140-large.height
            page.paste(large,(px,py),large)
            page.paste(native,(x+203,y+148),native)
            d.text((x,y+170),spec['phase_names'][i],font=font,fill='#f3e8ca')
    target=out/'specials_draft_review.png'
    page.save(target)
    return target


if __name__=='__main__':
    print(validate())
    print(make_review())
