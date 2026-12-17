"""Sustituye las fotos de la grabación (casa real) por el salón del anuncio.

Solo cambia el contenido fotográfico: la foto en revisión, el visor de la cámara
y las miniaturas. Botones, textos, «#1/#2», papeleras y zoom se conservan con los
píxeles originales de la grabación.

Uso: python3 fotos_app.py app_full.mkv ref_salon.png salida.mkv carpeta_fotos
"""
import subprocess, sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, ref_path, out, fotos_dir = sys.argv[1:5]
W, H = 884, 1920
FR = W * H * 3

# ---------- fotos del salón del anuncio ----------
ref = Image.open(ref_path).convert("RGB")
PW, PH = 884, 1180                       # zona de foto 3:4 a todo el ancho
foto1 = ref.crop((250, 0, 1401, 1536)).resize((PW, PH), Image.LANCZOS)   # sofá y ventana

def visor(k):
    """Vista del móvil apuntando a la tele y el aparador, con pulso de mano."""
    s = 1110 / PW
    cx = 1892 + 40 * min(k, 31) / 31 + 3 * math.sin(2 * math.pi * k / 11 + .3) + 1.5 * math.sin(2 * math.pi * k / 5.3)
    cy = 768 + 2.5 * math.sin(2 * math.pi * k / 9 + 1) + 1.2 * math.sin(2 * math.pi * k / 4.1)
    th = math.radians(0.25 * math.sin(2 * math.pi * k / 13))
    a, b = s * math.cos(th), -s * math.sin(th)
    d, e = s * math.sin(th), s * math.cos(th)
    c = cx - a * PW / 2 - b * PH / 2
    f = cy - d * PW / 2 - e * PH / 2
    return ref.transform((PW, PH), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)

V0, CAPTURA = 190, 215                    # primer fotograma del visor; último antes del disparo
foto2 = visor(CAPTURA - V0)
os.makedirs(fotos_dir, exist_ok=True)
foto1.save(os.path.join(fotos_dir, "foto1_sofa.png"))
foto2.save(os.path.join(fotos_dir, "foto2_tele_aparador.png"))
F1 = np.asarray(foto1).astype(np.float32)
F2 = np.asarray(foto2).astype(np.float32)

# ---------- utilidades ----------
def aa_mask(w, h, draw_fn, ss=4):
    m = Image.new("L", (w * ss, h * ss), 0)
    draw_fn(ImageDraw.Draw(m), ss)
    return np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255

def blend(dst, new, m):
    return dst * (1 - m[..., None]) + new * m[..., None]

def _longest(idx):
    best, s0, prev = (0, 0), idx[0], idx[0]
    for i in list(idx[1:]) + [None]:
        if i is None or i != prev + 1:
            if prev - s0 > best[1] - best[0]:
                best = (s0, prev)
            s0 = i
        prev = i
    return best

def detect_thumb(a, x0, x1):
    """Rectángulo de una miniatura: el bloque de píxeles de foto más largo de la tarjeta."""
    reg = a[600:1150, x0:x1].astype(int)
    lum = reg.mean(2)
    sat = reg.max(2) - reg.min(2)
    m = (lum < 235) | (sat > 30)
    ry = _longest(np.where(m.sum(1) > 250)[0])
    rx = _longest(np.where(m[ry[0]:ry[1] + 1].sum(0) > 150)[0])
    return x0 + rx[0], 600 + ry[0], x0 + rx[1] + 1, 600 + ry[1] + 1

def thumb(a, foto, box):
    x0, y0, x1, y1 = box
    tw, th_ = x1 - x0, y1 - y0
    img = Image.fromarray(foto.astype(np.uint8))
    sh = round(tw * PH / PW)
    img = img.resize((tw, sh), Image.LANCZOS)
    top = (sh - th_) // 2
    new = np.asarray(img.crop((0, top, tw, top + th_))).astype(np.float32)
    r = 17
    m = aa_mask(tw, th_, lambda d, s: d.rounded_rectangle((.5 * s, .5 * s, (tw - .5) * s, (th_ - .5) * s), r * s, fill=255))
    orig = a[y0:y1, x0:x1].copy()
    comp = blend(orig, new, m)
    # «#n» y papelera: capa oscura translúcida sobre la foto nueva y el icono/texto original encima
    shapes = aa_mask(tw, th_, lambda d, s: (
        d.rounded_rectangle((17 * s, 16.3 * s, 75 * s, 54.5 * s), 19 * s, fill=255),
        d.ellipse(((tw - 45.7 - 28.4) * s, (44.6 - 28.4) * s, (tw - 45.7 + 28.4) * s, (44.6 + 28.4) * s), fill=255)))
    inner = aa_mask(tw, th_, lambda d, s: (
        d.rounded_rectangle((20 * s, 19.3 * s, 72 * s, 51.5 * s), 16 * s, fill=255),
        d.ellipse(((tw - 45.7 - 25.4) * s, (44.6 - 25.4) * s, (tw - 45.7 + 25.4) * s, (44.6 + 25.4) * s), fill=255)))
    txt = (orig.mean(2) > 150) & (inner > .99)
    txt = np.asarray(Image.fromarray((txt * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
                     .filter(ImageFilter.GaussianBlur(.5))).astype(np.float32) / 255
    comp = blend(comp, comp * (1 - BADGE_ALPHA), shapes)
    comp = blend(comp, orig, np.clip(txt, 0, 1))
    a[y0:y1, x0:x1] = comp

BADGE_ALPHA = 0.72

# botones de zoom del visor (centro x, centro y, radio)
ZOOM = [(322, 1369, 24.4), (401.6, 1370, 37), (483.8, 1369, 24.2), (563, 1369, 24.2)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
zoom_info = None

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

def viewfinder(a, new, gain):
    global zoom_info
    y0 = 271
    new = new * gain
    full = a.copy()
    full[y0:y0 + PH] = new
    for circ, txt, alpha in zoom_info:
        dark = full * (1 - alpha)
        full = blend(full, dark, circ)
        full = blend(full, a, txt * (circ > 0))
    a[y0:y0 + PH] = full[y0:y0 + PH]

# ---------- fotogramas que hacen falta por adelantado ----------
def read_frames(ns):
    sel = "+".join(f"eq(n,{n})" for n in ns)
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"select='{sel}'", "-vsync", "0",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return {n: np.frombuffer(p[i * FR:(i + 1) * FR], np.uint8).reshape(H, W, 3) for i, n in enumerate(ns)}

pre = read_frames([171, 177, 200])
zoom_info = prep_zoom(pre[200].astype(np.float32))
print("alfa zoom:", [round(z[2], 2) for z in zoom_info])
GAIN = {217: 0.40, 218: 0.87}

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25",
                        "-i", "-", "-c:v", "ffv1", "-pix_fmt", "rgb24", out], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(FR)
    if len(buf) < FR:
        break
    a = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    if n == 172:                      # fotograma de transición: se mantiene la revisión de la foto
        a = pre[171]
    elif 173 <= n <= 176:             # la tarjeta aparece fundiéndose: se muestra ya asentada
        a = pre[177]
    a = a.astype(np.float32)
    if 154 <= n <= 172:               # revisión de la foto 1 («Repetir / Usar foto»)
        a[370:1550] = F1
    elif 173 <= n <= 189:             # «1 foto añadida»
        thumb(a, F1, detect_thumb(a.astype(np.uint8), 60, 445))
    elif V0 <= n <= 221 and n != 216: # visor de la cámara (216 es el negro del disparo)
        viewfinder(a, np.asarray(visor(n - V0)).astype(np.float32), GAIN.get(n, 1.0))
    elif n == 222:                    # la foto 2 entrando en revisión
        a[370:1550] = F2
    elif n >= 223:                    # «2 fotos añadidas»
        thumb(a, F1, detect_thumb(a.astype(np.uint8), 60, 445))
        thumb(a, F2, detect_thumb(a.astype(np.uint8), 445, 830))
    enc.stdin.write(np.clip(a + .5, 0, 255).astype(np.uint8).tobytes())
    n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("fotogramas:", n)
