import sys
from PIL import Image, ImageFilter, ImageDraw
src, dst = sys.argv[1], sys.argv[2]
boxes = [tuple(map(int, b.split(","))) for b in sys.argv[3:]]
out = Image.open(src).convert("RGB")
for box in boxes:
    region = out.crop(box).filter(ImageFilter.GaussianBlur(3.5))
    mask = Image.new("L", region.size, 0)
    ImageDraw.Draw(mask).rectangle([3, 3, region.size[0]-4, region.size[1]-4], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    out.paste(region, box[:2], mask)
out.save(dst)
