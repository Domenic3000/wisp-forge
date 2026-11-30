"""Forest foliage batch 1: seventeen authored native still plants.

Every map is drawn on its final pixel grid. Dot is transparent; hexadecimal
characters encode the shared palette IDs. No shadows, soil tiles or effects
are added outside the plant. The bottom-center root is registered per cell.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

SLOTS = {
    'outline':1,'leaf_dark':2,'leaf_mid':3,'leaf_light':4,'leaf_sun':5,
    'bark_dark':6,'bark_mid':7,'bark_light':8,'tan':9,'cream':10,
    'coral_dark':11,'coral':12,'blue':13,'purple_dark':14,'lavender':15,
}
PALETTE = {
    'outline':'#1e2b22','leaf_dark':'#31543a','leaf_mid':'#4f7a44',
    'leaf_light':'#7fa653','leaf_sun':'#b5cd78','bark_dark':'#493b2d',
    'bark_mid':'#75543b','bark_light':'#a67b50','tan':'#d2ad79','cream':'#f3e8ca',
    'coral_dark':'#b94d55','coral':'#ee8b80','blue':'#699ed0',
    'purple_dark':'#73558e','lavender':'#b296cd',
}

PIXEL_MAPS = {
    'grass_01':[
        '..3..',
        '2.4.3',
        '.232.',
    ],
    'grass_02':[
        '.....4.',
        '..3..3.',
        '2.4.43.',
        '.24332.',
        '..232..',
    ],
    'grass_03':[
        '....4....',
        '.3..3..4.',
        '.4..34.3.',
        '..3.33.3.',
        '2.343343.',
        '.223332..',
        '...232...',
    ],
    'grass_04':[
        '......44',
        '...4333.',
        '.4.33.34',
        '.343343.',
        '223332..',
        '..232...',
    ],
    'fern_01':[
        '..44..44.',
        '.432.43.4',
        '43.343.32',
        '2..434..2',
        '..23432..',
        '...232...',
        '....2....',
    ],
    'fern_02':[
        '......44.',
        '....434..',
        '..443....',
        '.43.3.4..',
        '.3.4344..',
        '223232332',
        '....2....',
    ],
    'bush_small':[
        '...333...',
        '.2344432.',
        '234554432',
        '233443332',
        '.223332..',
        '...212...',
    ],
    'bush_medium':[
        '....233......',
        '..234443.....',
        '.234554432...',
        '234444333332.',
        '2334433444432',
        '2233334554432',
        '.22333344332.',
        '...223332....',
        '.....212.....',
    ],
    'bush_large':[
        '......233........',
        '....234443.......',
        '..234455443.233..',
        '.234554444323443.',
        '23444433333455432',
        '23344333444444432',
        '22333334554443332',
        '.223334444333332.',
        '..223333333332...',
        '....222333222....',
        '.......212.......',
    ],
    'wildflower_white':[
        '.a.',
        'a9a',
        '.3.',
        '432',
        '.2.',
    ],
    'wildflower_blue':[
        '..d..',
        '.dad.',
        '..d..',
        '4.3.4',
        '.332.',
        '..2..',
    ],
    'wildflower_coral':[
        '.cbc.',
        'bcacb',
        '.bcb.',
        '..3..',
        '.432.',
        '..34.',
        '..2..',
    ],
    'wildflower_purple':[
        '.ff.',
        'efae',
        '.ee.',
        '..3.',
        '4334',
        '..2.',
    ],
    'mushroom_01':[
        '.cc.',
        'bcac',
        '..a.',
        '.9a.',
    ],
    'mushroom_02':[
        '.99.',
        '8989',
        '.aa.',
        '..9.',
    ],
    'stump':[
        '..8888...',
        '.899998..',
        '899889986',
        '.678876..',
        '.676876..',
        '.676876..',
        '67.676.76',
    ],
    'fallen_log':[
        '...2344........',
        '..23348888888..',
        '.6782337778998.',
        '678877787789898',
        '677677776789998',
        '.667776777.888.',
        '...66777766....',
    ],
}

_SPEC = [
    ('grass_01','Grass · small',(5,3),'grass'),
    ('grass_02','Grass · tall blades',(7,5),'grass'),
    ('grass_03','Grass · broad tuft',(9,7),'grass'),
    ('grass_04','Grass · leaning tuft',(8,6),'grass'),
    ('fern_01','Fern · fan fronds',(9,7),'fern'),
    ('fern_02','Fern · arching fronds',(9,7),'fern'),
    ('bush_small','Bush · small',(9,6),'bush'),
    ('bush_medium','Bush · medium',(13,9),'bush'),
    ('bush_large','Bush · large',(17,11),'bush'),
    ('wildflower_white','Wildflower · white',(3,5),'wildflower'),
    ('wildflower_blue','Wildflower · blue',(5,6),'wildflower'),
    ('wildflower_coral','Wildflower · coral',(5,7),'wildflower'),
    ('wildflower_purple','Wildflower · purple',(4,6),'wildflower'),
    ('mushroom_01','Mushroom · coral cap',(4,4),'mushroom'),
    ('mushroom_02','Mushroom · tan cap',(4,4),'mushroom'),
    ('stump','Cut stump',(9,7),'wood'),
    ('fallen_log','Fallen log · moss',(15,7),'wood'),
]
ASSETS = {key:{'display_name':name,'size':list(size),'category':category,
               'origin':[size[0]//2,size[1]],'root_pixel':[size[0]//2,size[1]-1],
               'origin_convention':'central_pixel_column_at_bottom_edge',
               'animation':'still'} for key,name,size,category in _SPEC}


def render_asset(asset_id):
    if asset_id not in ASSETS:raise ValueError(f'Unknown foliage cell: {asset_id!r}')
    w,h=ASSETS[asset_id]['size'];rows=PIXEL_MAPS[asset_id]
    if len(rows)!=h or any(len(row)!=w for row in rows):
        raise ValueError(f'{asset_id}: explicit pixel map does not match {w}x{h}')
    values=[0 if value=='.' else int(value,16) for row in rows for value in row]
    im=Image.new('L',(w,h));im.putdata(values);return im


def render_indexed(asset_id,padding=0):
    if type(padding) is not int or padding<0:raise ValueError('Padding must be a nonnegative integer')
    im=render_asset(asset_id)
    if not padding:return im
    padded=Image.new('L',(im.width+padding*2,im.height+padding*2),0)
    padded.paste(im,(padding,padding));return padded


def decode(indexed):
    if indexed.mode!='L':raise ValueError('Expected an L-mode palette-ID image')
    table={0:(0,0,0,0),**{i:(*ImageColor.getrgb(PALETTE[key]),255) for key,i in SLOTS.items()}}
    values=indexed.get_flattened_data() if hasattr(indexed,'get_flattened_data') else indexed.getdata()
    im=Image.new('RGBA',indexed.size);im.putdata([table[v] for v in values]);return im


def render(asset_id,padding=0):return decode(render_indexed(asset_id,padding))


def make_review(path):
    cols,cw,ch,scale=5,230,225,12
    rows=(len(ASSETS)+cols-1)//cols
    im=Image.new('RGB',(cols*cw+32,rows*ch+95),'#222a25');d=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    d.text((18,17),'FOREST FOLIAGE / NATIVE STILL CELLS',font=title,fill='#f3e8ca')
    d.text((18,52),'Shared palette · attached roots · all shown at 12× with nearest-neighbor scaling',font=font,fill='#b5cd78')
    for i,(key,record) in enumerate(ASSETS.items()):
        x=16+(i%cols)*cw;y=90+(i//cols)*ch;w,h=record['size']
        d.rounded_rectangle((x,y,x+cw-12,y+ch-12),radius=9,fill='#303a32')
        d.text((x+10,y+10),key,font=font,fill='#f3e8ca')
        d.text((x+10,y+31),f'{w} × {h} native',font=font,fill='#b5cd78')
        # All cells use a common ground line, so relative plant sizes read.
        px=x+(cw-12-w*scale)//2;py=y+ch-40-h*scale
        sprite=render(key).resize((w*scale,h*scale),Image.Resampling.NEAREST)
        im.paste(sprite,(px,py),sprite)
        d.line((x+12,y+ch-39,x+cw-24,y+ch-39),fill='#51604b')
    im.save(path)


if __name__=='__main__':make_review(Path(__file__).with_name('foliage_cells_draft_review.png'))
