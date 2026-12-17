import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
bg_src, out_bg, out_txt = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1920, 1080
F = "/usr/share/fonts/opentype/inter/"
TURQ, DARK, GREY = (1, 140, 164, 255), (38, 42, 46, 255), (92, 98, 104, 255)

# Fondo: último fotograma, desenfocado y aclarado
bg = Image.open(bg_src).convert("RGB").resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Color(bg).enhance(0.75)
veil = Image.new("RGB", (W, H), (248, 246, 242))
bg = Image.blend(bg, veil, 0.74)
bg.save(out_bg)

# Texto sobre transparente
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(txt)
lines = [
    ("Asistente de Protección del Hogar", ImageFont.truetype(F + "Inter-SemiBold.otf", 70), TURQ),
    ("Revisa si tu seguro encaja con lo que tienes en casa.", ImageFont.truetype(F + "Inter-Regular.otf", 40), DARK),
    ("Estimación orientativa.", ImageFont.truetype(F + "Inter-Regular.otf", 27), GREY),
]
gaps = [34, 52]
heights = []
for t, f, c in lines:
    a, de = f.getmetrics(); heights.append(a + de)
total = sum(heights) + sum(gaps)
y = (H - total) // 2 - 10
for i, (t, f, c) in enumerate(lines):
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, y), t, font=f, fill=c)
    y += heights[i] + (gaps[i] if i < len(gaps) else 0)
    if i == 0:
        # filete turquesa fino entre título y subtítulo
        bw = 72
        d.rounded_rectangle([(W - bw) / 2, y - 22, (W + bw) / 2, y - 18], radius=2, fill=TURQ)
txt.save(out_txt)
