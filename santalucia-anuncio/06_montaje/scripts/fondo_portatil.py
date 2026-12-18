"""Fondo del tramo del portátil: fotograma desenfocado y oscurecido, con sombra.

La web va a tamaño real (1846×922, sin escalar) centrada en 1920×1080.
Uso: python3 fondo_portatil.py fotograma.png fondo.png mascara.png
"""
import sys
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
frame, out_bg, out_mask = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1920, 1080
PW, PH, R = 1846, 922, 14
X, Y = (W - PW) // 2, (H - PH) // 2
bg = Image.open(frame).convert("RGB").resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.GaussianBlur(36))
bg = ImageEnhance.Color(bg).enhance(0.8)
bg = ImageEnhance.Brightness(bg).enhance(0.55)
sh = Image.new("L", (W, H), 0)
ImageDraw.Draw(sh).rounded_rectangle([X, Y + 8, X + PW, Y + PH + 8], radius=R, fill=140)
sh = sh.filter(ImageFilter.GaussianBlur(18))
bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, sh)
bg.save(out_bg)
m = Image.new("L", (PW * 4, PH * 4), 0)
ImageDraw.Draw(m).rounded_rectangle([0, 0, PW * 4 - 1, PH * 4 - 1], radius=R * 4, fill=255)
m.resize((PW, PH), Image.LANCZOS).save(out_mask)
print(X, Y)
