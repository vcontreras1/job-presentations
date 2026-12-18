"""Plano del móvil haciendo la foto del salón (opción B, versión con el portátil).

Sale de la grabación real (parte3.mov) a velocidad normal: visor de la cámara,
disparo y revisión «Repetir / Usar foto». Solo se cambia el contenido fotográfico
(lo que ve la cámara y la foto hecha) por el salón del anuncio; textos, botones y
zoom son los píxeles originales de la grabación.

El móvil va delante del salón del anuncio, nítido (sin desenfocar), apuntando a la
tele y el aparador, con un ligero pulso de mano. Sin manos ni marca en el móvil.

Salidas: fondo.mkv (salón, para etalonar en el montaje) y movil.mkv (móvil con alfa).
Uso: python3 movil_disparo.py parte3.mov ref_salon.png fondo.mkv movil.mkv [foto.png]
"""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, ref_path, out_bg, out_phone = sys.argv[1:5]
out_foto = sys.argv[5] if len(sys.argv) > 5 else None
T0, N, FPS = 6.20, 75, 25          # 3 s de grabación; el disparo cae en el fotograma ~52
W, H = 884, 1920                   # pantalla a resolución de trabajo (como el tramo de la app)
CW, CH = 1920, 1080
PW, PH = 884, 1180                 # zona de foto 3:4 a todo el ancho
VF_Y0, REV_Y0 = 271, 370           # primera fila del visor / de la foto en revisión
FR = W * H * 3

# ---------- grabación ----------
p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(T0), "-i", src, "-vf",
                    f"scale={W}:{H}:flags=lanczos:in_range=pc:in_color_matrix=bt709,format=rgb24,fps={FPS}",
                    "-frames:v", str(N), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                   capture_output=True, check=True).stdout
frames = [np.frombuffer(p[i * FR:(i + 1) * FR], np.uint8).reshape(H, W, 3) for i in range(len(p) // FR)]
assert len(frames) == N, len(frames)
vf_mean = [f[VF_Y0:VF_Y0 + PH].mean() for f in frames]
band = [f[1520:1600].mean() for f in frames]
SHUT = next(k for k in range(N) if vf_mean[k] < 20)                  # negro del disparo
REV = next(k for k in range(SHUT + 1, N) if band[k] > 25)             # entra la revisión
print("disparo:", SHUT, " revisión:", REV)

# ---------- lo que ve la cámara ----------
ref = Image.open(ref_path).convert("RGB")
S = 1110 / PW

def camino(k):
    """Encuadre del móvil: se asienta sobre la tele y el aparador, con pulso de mano."""
    u = min(k, SHUT - 1) / (SHUT - 1)
    ease = 1 - (1 - u) ** 2
    cx = 1866 + 50 * ease + 3 * math.sin(2 * math.pi * k / 11 + .3) + 1.5 * math.sin(2 * math.pi * k / 5.3)
    cy = 766 + 2.5 * math.sin(2 * math.pi * k / 9 + 1) + 1.2 * math.sin(2 * math.pi * k / 4.1)
    th = math.radians(0.25 * math.sin(2 * math.pi * k / 13))
    return cx, cy, th

def visor(cx, cy, th):
    a, b = S * math.cos(th), -S * math.sin(th)
    d, e = S * math.sin(th), S * math.cos(th)
    c = cx - a * PW / 2 - b * PH / 2
    f = cy - d * PW / 2 - e * PH / 2
    return np.asarray(ref.transform((PW, PH), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)).astype(np.float32)

FOTO = visor(*camino(SHUT - 1))      # la foto hecha = lo último que vio el visor
if out_foto:
    Image.fromarray(FOTO.astype(np.uint8)).save(out_foto)

# ---------- botones de zoom (se conservan sus píxeles) ----------
def blend(dst, new, m):
    return dst * (1 - m[..., None]) + new * m[..., None]

ZOOM = [(322, 1369, 24.4), (401.6, 1370, 37), (483.8, 1369, 24.2), (563, 1369, 24.2)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def prep_zoom(a):
    info = []
    lum = a.mean(2)
    for cx, cy, r in ZOOM:
        dist = np.hypot(xx - cx, yy - cy)
        circ = np.clip(r + .5 - dist, 0, 1)
        yellow = (a[..., 0] > 160) & (a[..., 2] < 120) & (a[..., 1] > 120)
        txt = ((lum > 150) | yellow) & (dist < r - 3)
        txt = np.asarray(Image.fromarray((txt * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
                         .filter(ImageFilter.GaussianBlur(.6))).astype(np.float32) / 255
        ring_in = (dist > r - 7) & (dist < r - 3) & (txt < .01)
        ring_out = (dist > r + 3) & (dist < r + 7)
        alpha = 1 - lum[ring_in].mean() / lum[ring_out].mean()
        info.append((circ, np.clip(txt, 0, 1), float(np.clip(alpha, 0, .9))))
    return info

zoom_info = prep_zoom(frames[10].astype(np.float32))
print("alfa zoom:", [round(z[2], 2) for z in zoom_info])

def con_visor(a, new):
    full = a.copy()
    full[VF_Y0:VF_Y0 + PH] = new
    for circ, txt, alpha in zoom_info:
        full = blend(full, full * (1 - alpha), circ)
        full = blend(full, a, txt * (circ > 0))
    a[VF_Y0:VF_Y0 + PH] = full[VF_Y0:VF_Y0 + PH]

# ---------- móvil (marco negro liso, sin marca) ----------
SW, SH, B = 378, 821, 12            # pantalla 884×1920 → 378×821
OW, OH = SW + 2 * B, SH + 2 * B
RO, RS = 54, 42
PAD = 90
SS = 4

def rr_mask(w, h, box, r):
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([v * SS for v in box], radius=r * SS, fill=255)
    return m.resize((w, h), Image.LANCZOS)

outer = rr_mask(OW, OH, (0, 0, OW - 1, OH - 1), RO)
rim_in = rr_mask(OW, OH, (2, 2, OW - 3, OH - 3), RO - 2)
screen_m = rr_mask(SW, SH, (0, 0, SW - 1, SH - 1), RS)
body = Image.new("RGB", (OW, OH), (13, 13, 15))
body = Image.composite(body, Image.new("RGB", (OW, OH), (74, 74, 78)), rim_in)   # canto fino

LW, LH = OW + 2 * PAD, OH + 2 * PAD
sombra = Image.new("L", (LW, LH), 0)
sombra.paste(outer, (PAD, PAD + 18))
sombra = sombra.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * .45))
alpha_movil = Image.new("L", (LW, LH), 0)
alpha_movil.paste(outer, (PAD, PAD))
alpha_total = Image.fromarray(np.maximum(np.asarray(sombra), np.asarray(alpha_movil)).astype(np.uint8))

def capa_movil(pantalla, k):
    ph = body.copy()
    ph.paste(pantalla.resize((SW, SH), Image.LANCZOS), (B, B), screen_m)
    lay = Image.new("RGB", (LW, LH), (0, 0, 0))
    lay.paste(ph, (PAD, PAD))
    lay.putalpha(alpha_total)
    cx, cy, th = camino(k)
    z = 1 + 0.012 * k / (N - 1)
    px = CW / 2 + (cx * .75 - 1020) * z
    py = CH / 2 + (cy * .75 - 576) * z + 12
    ca, sa = math.cos(th), math.sin(th)
    a, b, d, e = ca, sa, -sa, ca
    c = LW / 2 - a * px - b * py
    f = LH / 2 - d * px - e * py
    return lay.transform((CW, CH), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)

# ---------- salón de fondo, nítido, con un acercamiento casi imperceptible ----------
ref_bg = ref.resize((2040, 1152), Image.LANCZOS)

def fondo(k):
    z = 1 + 0.012 * k / (N - 1)
    a = 1 / z
    c = 1020 - a * CW / 2
    f = 576 - a * CH / 2
    return ref_bg.transform((CW, CH), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BICUBIC)

# ---------- render ----------
def enc(path, pix_in, pix_out):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", pix_in, "-s", f"{CW}x{CH}",
                             "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", pix_out, path], stdin=subprocess.PIPE)

e_bg = enc(out_bg, "rgb24", "bgr0")
e_ph = enc(out_phone, "rgba", "bgra")
ref_lum = vf_mean[SHUT - 1]
for k in range(N):
    a = frames[k].astype(np.float32)
    if k < SHUT:
        con_visor(a, visor(*camino(k)))
    elif SHUT < k < REV:              # el visor vuelve tras el negro del disparo
        g = float(np.clip(vf_mean[k] / ref_lum, 0, 1))
        con_visor(a, visor(*camino(k)) * g)
    elif k >= REV:                    # revisión de la foto hecha
        a[REV_Y0:REV_Y0 + PH] = FOTO
    pantalla = Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))
    lay = capa_movil(pantalla, k)
    arr = np.asarray(lay).copy()
    arr[arr[..., 3] == 0, :3] = 0
    e_ph.stdin.write(arr.tobytes())
    e_bg.stdin.write(fondo(k).tobytes())
for e in (e_bg, e_ph):
    e.stdin.close(); e.wait()
print("fotogramas:", N)
