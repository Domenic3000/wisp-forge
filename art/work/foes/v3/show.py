from PIL import Image
import sys
def show(ims, path, sc=8, pad=12, bgc=(40, 40, 50, 255)):
    W = sum(o.width * sc + pad for o in ims); H = max(o.height * sc for o in ims)
    cv = Image.new('RGBA', (W, H), (20, 20, 26, 255)); x = 0
    for o in ims:
        b = Image.new('RGBA', o.size, bgc); b.alpha_composite(o)
        cv.paste(b.resize((o.width * sc, o.height * sc), Image.NEAREST), (x, H - o.height * sc)); x += o.width * sc + pad
    cv.save(path)
