"""Apply a crypt palette and optional biome accent to any keeper's palette-ID atlas."""
import argparse
from pathlib import Path
from PIL import Image
from common import SCHEMA, colorize

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("id_atlas",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--crypt",choices=tuple(SCHEMA["crypts"]),required=True)
    p.add_argument("--accent",help="Biome accent in hex, e.g. #55C6EA.")
    args=p.parse_args()
    if args.output.resolve()==args.id_atlas.resolve():
        p.error("Use a separate output path to preserve the palette-ID atlas.")
    with Image.open(args.id_atlas) as image:
        if image.mode!="RGBA":p.error("Expected an RGBA8 palette-ID atlas.")
        red,green,blue,alpha=image.split()
        if green.getbbox() or blue.getbbox():p.error("Expected ID values in the red channel only.")
        if set(alpha.tobytes())-{0,255}:p.error("Expected binary alpha.")
        ids=Image.composite(red,Image.new("L",image.size,0),alpha)
        if ids.getextrema()[1]>17 or ids.point(lambda n:255 if n else 0).tobytes()!=alpha.tobytes():
            p.error("Opaque pixels must use palette IDs 1 through 17.")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    colorize(ids,args.crypt,args.accent).save(args.output)

if __name__=="__main__":main()
