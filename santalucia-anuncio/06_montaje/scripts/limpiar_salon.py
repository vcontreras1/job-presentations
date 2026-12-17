import sys
from PIL import Image, ImageFilter, ImageDraw
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
a = np.array(im).astype(np.float32)

def fill_from_border(box, pad=6):
    """Rellena la caja con un degradado interpolado desde sus bordes (borra marcas pequeñas)."""
    x0, y0, x1, y1 = box
    top = a[y0 - pad:y0, x0:x1].mean(axis=0)
    bot = a[y1:y1 + pad, x0:x1].mean(axis=0)
    h = y1 - y0
    for i in range(h):
        t = (i + 0.5) / h
        a[y0 + i, x0:x1] = top * (1 - t) + bot * t

# 1) logo de la tapa del portátil
fill_from_border((2196, 874, 2234, 896))
# 2) marca en el marco inferior de la tele
fill_from_border((1636, 879, 1676, 893), pad=3)
# 3) etiqueta del bote de la vela: color liso
x0, y0, x1, y1 = 1836, 897, 1862, 918
a[y0:y1, x0:x1] = a[y0:y1, x0:x1].mean(axis=(0, 1))

out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# 4) lomos de libros: desenfoque local (parece profundidad de campo)
for box in [(1396, 855, 1495, 912),   # pila a la izquierda de la tele
            (1630, 980, 1822, 1030),  # balda abierta del mueble de la tele
            (1262, 1118, 1430, 1185)]:  # libro de la mesa de centro
    region = out.crop(box).filter(ImageFilter.GaussianBlur(3.2))
    mask = Image.new("L", region.size, 0)
    ImageDraw.Draw(mask).rectangle([3, 3, region.size[0] - 4, region.size[1] - 4], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    out.paste(region, box[:2], mask)

# grano fino para que no se note el retoque
noise = np.random.default_rng(7).normal(0, 2.2, (out.size[1], out.size[0], 1))
b = np.clip(np.array(out).astype(np.float32) + noise, 0, 255).astype(np.uint8)
Image.fromarray(b).save(dst)
print("guardado", dst)
