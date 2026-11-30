"""Fallen Keeper material slots. Slot 0 is transparent."""
from PIL import Image, ImageColor, ImageDraw

SLOTS=["outline","face_void"]+[f"{group}_{shade}" for group in ("cloth","armour","bone","trim_metal","accent") for shade in ("shadow","base","light")]
IDS={name:n for n,name in enumerate(SLOTS,1)}

# Four independently authored material palettes. The biome supplies the final three slots.
MATERIALS={
 "bone": ["#211D2A","#100D18", "#453847","#705569","#A48389", "#424550","#74747A","#A9A6A3",
          "#826951","#C4AD88","#F0DBB2", "#695039","#A8804A","#E0B977"],
 "shade":["#191727","#0B0A15", "#302C4A","#53436F","#85709B", "#39374D","#625D79","#9A92AD",
          "#6E627B","#A79CB5","#D5C8DB", "#535065","#89829F","#BEB9CD"],
 "rot":  ["#22241F","#101713", "#343D2C","#596345","#90966D", "#414839","#6C7358","#A4A78A",
          "#80714F","#B7AA78","#DDD2A0", "#62513A","#958057","#C8B582"],
 "ember":["#281B21","#140E14", "#4A2C35","#75404A","#A46662", "#423C40","#706368","#A5928D",
          "#8A685A","#BF9B81","#E8C8AB", "#724831","#AB7045","#DEA76E"]}
DEFAULT_ACCENT={"bone":"#68D9D1","shade":"#B094F6","rot":"#A6D85C","ember":"#FF8752"}

def palette(crypt,accent=None):
    rgb=ImageColor.getrgb(accent or DEFAULT_ACCENT[crypt])
    def encode(ch):return "#"+"".join(f"{c:02X}" for c in ch)
    dark=encode([(54*c+50)//100 for c in rgb])
    light=encode([(45*c+55*255+50)//100 for c in rgb])
    return dict(zip(SLOTS,MATERIALS[crypt]+[dark,encode(rgb),light]))

SCHEMA={"schema":"fallen-keeper-palette/1","transparent_id":0,"slot_to_id":IDS,
        "id_to_slot":{str(i):s for s,i in IDS.items()},
        "id_encoding":{"format":"RGBA8","red":"slot ID","green":0,"blue":0,"alpha":[0,255]},
        "crypts":{k:{"colors":palette(k),"default_accent":v} for k,v in DEFAULT_ACCENT.items()},
        "accent_algorithm":{"input":"Biome RGB (sRGB bytes)","slots":[15,16,17],"shadow":"floor(0.54*c+0.5)","base":"c","light":"floor(0.45*c+0.55*255+0.5)","mask":"Use IDs 15 through 17 for emissive pixels."}}

def colorize(ids,crypt,accent=None):
    lookup=palette(crypt,accent)
    index=Image.frombytes("P",ids.size,ids.tobytes())
    index.putpalette([0,0,0]+[c for s in SLOTS for c in ImageColor.getrgb(lookup[s])])
    index.info["transparency"]=0
    return index.convert("RGBA")

class Canvas:
    """Native indexed drawing with overscan for 48 x 48 cells."""
    def __init__(self):
        self.im=Image.new("L",(72,72));self.d=ImageDraw.Draw(self.im)
    def coords(self,xy):return [(x+12,y+12) for x,y in xy]
    def poly(self,c,*xy,edge=None):self.d.polygon(self.coords(xy),fill=c,outline=edge)
    def line(self,c,*xy,w=1):self.d.line(self.coords(xy),fill=c,width=w)
    def dot(self,c,x,y):self.d.point((x+12,y+12),fill=c)
    def finish(self):
        b=self.im.getbbox()
        assert b and b[0]>=12 and b[1]>=12 and b[2]<=60 and b[3]<=60,b
        return self.im.crop((12,12,60,60))
