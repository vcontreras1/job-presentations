"""Cartela final de la versión B2, con la llamada a la acción.

Título «Asistente de Protección del Hogar», la frase «Revisa si tu seguro encaja con
lo que tienes en casa.», debajo el botón «Pruébalo gratis» (mismo verde azulado que
el título y los botones de la web, texto blanco) y «Estimación orientativa.».
El botón aparece, con un pequeño crecimiento, en el fotograma BOTON (al oír «Pruébalo»).
Sin logo.

Uso: python3 cartela_b2.py fotograma.png salida.mkv [fotogramas] [fotograma_del_botón]
"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

src, out = sys.argv[1:3]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 117
BOTON = int(sys.argv[4]) if len(sys.argv) > 4 else 7
W, H, FPS = 1920, 1080, 25
F = "/usr/share/fonts/opentype/inter/"
TURQ, DARK, GREY, WHITE = (1, 140, 164, 255), (38, 42, 46, 255), (92, 98, 104, 255), (255, 255, 255, 255)

# fondo: el fotograma del sofá, desenfocado y aclarado (como la cartela anterior)
bg = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Color(bg).enhance(0.75)
bg = Image.blend(bg, Image.new("RGB", (W, H), (248, 246, 242)), 0.74).convert("RGBA")

f_tit = ImageFont.truetype(F + "Inter-SemiBold.otf", 70)
f_sub = ImageFont.truetype(F + "Inter-Regular.otf", 40)
f_bot = ImageFont.truetype(F + "Inter-SemiBold.otf", 38)
f_leg = ImageFont.truetype(F + "Inter-Regular.otf", 27)

def alto(f):
    a, d = f.getmetrics()
    return a + d

BH = 88                                   # alto del botón
G1, G2, G3 = 34, 50, 44                   # título→frase, frase→botón, botón→nota
total = alto(f_tit) + G1 + alto(f_sub) + G2 + BH + G3 + alto(f_leg)
y = (H - total) // 2 - 6

txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(txt)
def centrado(t, f, c, y):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)

centrado("Asistente de Protección del Hogar", f_tit, TURQ, y)
y += alto(f_tit) + G1
d.rounded_rectangle([(W - 72) / 2, y - 22, (W + 72) / 2, y - 18], radius=2, fill=TURQ)   # filete
centrado("Revisa si tu seguro encaja con lo que tienes en casa.", f_sub, DARK, y)
y += alto(f_sub) + G2
BY = y                                    # arriba del botón
y += BH + G3
centrado("Estimación orientativa.", f_leg, GREY, y)
base = Image.alpha_composite(bg, txt)

# botón, dibujado a doble tamaño para escalarlo limpio
S = 2
t = "Pruébalo gratis"
tw = d.textlength(t, font=f_bot)
BW = int(tw + 2 * 52)
bot = Image.new("RGBA", (BW * S, BH * S), (0, 0, 0, 0))
db = ImageDraw.Draw(bot)
db.rounded_rectangle([0, 0, BW * S - 1, BH * S - 1], radius=12 * S, fill=TURQ)
fb2 = ImageFont.truetype(F + "Inter-SemiBold.otf", 38 * S)
a, de = fb2.getmetrics()
bb = db.textbbox((0, 0), t, font=fb2)
db.text(((BW * S - (bb[2] - bb[0])) / 2 - bb[0], (BH * S - (bb[3] - bb[1])) / 2 - bb[1]), t, font=fb2, fill=WHITE)
sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sombra).rounded_rectangle([(W - BW) / 2, BY + 6, (W + BW) / 2, BY + BH + 6], radius=12,
                                         fill=(1, 70, 82, 70))
sombra = sombra.filter(ImageFilter.GaussianBlur(10))
CX, CY = W / 2, BY + BH / 2
print("botón:", BW, "×", BH, " centro y =", CY)

def ease_back(u, s=1.6):
    u -= 1
    return u * u * ((s + 1) * u + s) + 1

DUR = 8                                   # fotogramas de la aparición (0,32 s)
e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0", out], stdin=subprocess.PIPE)
for k in range(N):
    fr = base
    if k >= BOTON:
        u = min((k - BOTON + 1) / DUR, 1)
        esc = 0.86 + 0.14 * ease_back(u)
        alfa = min(u * 1.6, 1)
        w, h = max(int(BW * esc), 2), max(int(BH * esc), 2)
        capa = sombra.copy()
        b = bot.resize((w, h), Image.LANCZOS)
        capa.alpha_composite(b, (int(round(CX - w / 2)), int(round(CY - h / 2))))
        capa.putalpha(capa.getchannel("A").point(lambda v: int(v * alfa)))
        fr = Image.alpha_composite(base, capa)
    e.stdin.write(fr.convert("RGB").tobytes())
e.stdin.close(); e.wait()
print("fotogramas:", N, " botón desde el", BOTON)
