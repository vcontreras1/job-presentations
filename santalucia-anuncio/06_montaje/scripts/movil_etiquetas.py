"""Plano largo de la mano haciendo la foto del salón, con etiquetas (opción B3).

Imagen en primera persona (K5): la mano sujeta el móvil delante del salón nítido.
En su pantalla verde va la grabación real de la app (parte3.mov):
  1. el visor de la cámara, apuntando al salón del anuncio. Sobre los objetos
     aparecen, una a una, etiquetas (recuadro con esquinas y pastilla blanca con
     icono y nombre). Las etiquetas son una RECREACIÓN: la app real no las muestra;
  2. el disparo y la revisión «Repetir / Usar foto» con la foto del salón;
  3. la pantalla «Estancias documentadas · 1 foto añadida», con esa foto en «Salón #1».
Solo se cambia el contenido fotográfico (visor, foto y miniatura); textos, botones
y zoom son los píxeles originales de la grabación.

La cámara se acerca poco a poco al móvil hasta que la pantalla ocupa casi todo el
alto, con vaivén de pulso y un pequeño golpe al disparar.

Salidas: fondo.mkv (mano y salón, para etalonar en el montaje), pantalla.mkv
(la grabación con alfa, sin etalonar) y la foto hecha (PNG).
Uso: python3 movil_etiquetas.py parte3.mov ref_salon.png K5.png fondo.mkv pantalla.mkv foto.png
"""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, ref_path, mano_path, out_bg, out_scr, out_foto = sys.argv[1:7]
FPS, N = 25, 292                   # 11,68 s
SHUT_K = 172                       # disparo: fotograma 172 del plano
CUT_K = 202                        # de la revisión a «1 foto añadida»
W, H = 884, 1920                   # pantalla a resolución de trabajo
CW, CH = 1920, 1080
PW, PH = 884, 1180                 # zona de foto 3:4 a todo el ancho
VF_Y0, REV_Y0 = 271, 370           # primera fila del visor / de la foto en revisión
FR = W * H * 3
F = "/usr/share/fonts/opentype/inter/"
TURQ, TEXTO = (1, 140, 164), (22, 38, 56)

# ---------- grabación ----------
def leer(t0, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", src, "-vf",
                        f"scale={W}:{H}:flags=lanczos:in_range=pc:in_color_matrix=bt709,format=rgb24,fps={FPS}",
                        "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True).stdout
    fr = [np.frombuffer(p[i * FR:(i + 1) * FR], np.uint8).reshape(H, W, 3) for i in range(len(p) // FR)]
    assert len(fr) == n, (t0, len(fr))
    return fr

B = leer(7.08, 60)                 # cámara de la foto 2: visor, disparo (30) y revisión (41)
A = leer(1.04, 81)                 # «1 foto añadida», ya asentada y quieta (1,04–4,24 s)
vf_B = [f[VF_Y0:VF_Y0 + PH].mean() for f in B]
SHUT_B = next(k for k in range(60) if vf_B[k] < 20)
REV_B = next(k for k in range(SHUT_B + 1, 60) if B[k][1520:1600].mean() > 25)
OFF = SHUT_K - SHUT_B
assert CUT_K - 1 - OFF < len(B) and N - 1 - CUT_K <= len(A) + 10
print("disparo B:", SHUT_B, " revisión B:", REV_B)

def fotograma(k):
    """Fotograma de la grabación para el fotograma k del plano."""
    if k >= CUT_K:
        return "lista", A[min(k - CUT_K, len(A) - 1)]
    j = max(k - OFF, 0)            # antes: la interfaz del visor, quieta (solo cambia lo que ve la cámara)
    return "camara", B[j], j

# ---------- pulso de la mano (lo comparten el plano y el visor) ----------
def pulso(k):
    dx = 4.0 * math.sin(2 * math.pi * k / 47 + .4) + 1.6 * math.sin(2 * math.pi * k / 13 + 1.1)
    dy = 3.0 * math.sin(2 * math.pi * k / 39 + 2.0) + 1.2 * math.sin(2 * math.pi * k / 11)
    th = 0.30 * math.sin(2 * math.pi * k / 53 + .7)
    j = k - SHUT_K                                  # al pulsar, la mano cede un poco
    if 0 <= j < 8:
        dy += 5.0 * math.exp(-j / 2.2) * math.sin(math.pi * (j + 1) / 4)
    return dx, dy, th

# ---------- lo que ve la cámara ----------
ref = Image.open(ref_path).convert("RGB")
S = 1110 / PW

def camino(k):
    """Encuadre del visor sobre la tele y el aparador, con el mismo pulso que el plano."""
    u = min(k, SHUT_K - 1) / (SHUT_K - 1)
    ease = 1 - (1 - u) ** 2
    dx, dy, th = pulso(min(k, SHUT_K - 1))
    return 1866 + 50 * ease - 2.2 * dx, 766 - 2.2 * dy, math.radians(-th)

def matriz_visor(cx, cy, th):
    """Afín visor → referencia (coeficientes de PIL)."""
    a, b = S * math.cos(th), -S * math.sin(th)
    d, e = S * math.sin(th), S * math.cos(th)
    return a, b, cx - a * PW / 2 - b * PH / 2, d, e, cy - d * PW / 2 - e * PH / 2

def visor(cx, cy, th):
    return np.asarray(ref.transform((PW, PH), Image.AFFINE, matriz_visor(cx, cy, th),
                                    resample=Image.BICUBIC)).astype(np.float32)

def a_visor(m, pts):
    """Puntos de la referencia → coordenadas del visor."""
    a, b, c, d, e, f = m
    inv = np.linalg.inv(np.array([[a, b, c], [d, e, f], [0, 0, 1]]))
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ inv.T
    return p[:, :2]

FOTO = visor(*camino(SHUT_K - 1))   # la foto hecha = lo último que vio el visor (sin etiquetas)
Image.fromarray(FOTO.astype(np.uint8)).save(out_foto)

# ---------- etiquetas (recreación) ----------
def icono(nombre, s):
    """Icono de línea, 34×34 a escala s, en turquesa."""
    im = Image.new("RGBA", (34 * s, 34 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = round(3.2 * s)
    P = lambda *xy: [(x * s, y * s) for x, y in zip(xy[::2], xy[1::2])]
    c = TURQ + (255,)
    if nombre == "tv":
        d.rounded_rectangle(P(3, 6, 31, 24), radius=3 * s, outline=c, width=w)
        d.line(P(17, 24, 17, 29), fill=c, width=w); d.line(P(10, 30, 24, 30), fill=c, width=w)
    elif nombre == "mueble":
        d.rounded_rectangle(P(2, 11, 32, 26), radius=2 * s, outline=c, width=w)
        d.line(P(17, 11, 17, 26), fill=c, width=w)
        d.line(P(6, 26, 6, 31), fill=c, width=w); d.line(P(28, 26, 28, 31), fill=c, width=w)
        d.rounded_rectangle(P(10, 3, 24, 9), radius=1 * s, outline=c, width=round(2.4 * s))
    elif nombre == "lampara":
        d.polygon(P(11, 3, 23, 3, 28, 15, 6, 15), outline=c, width=w)
        d.line(P(17, 15, 17, 28), fill=c, width=w); d.line(P(10, 30, 24, 30), fill=c, width=w)
    elif nombre == "planta":
        d.polygon(P(10, 20, 24, 20, 22, 31, 12, 31), outline=c, width=w)
        d.line(P(17, 20, 17, 7), fill=c, width=w)
        d.ellipse(P(4, 7, 15, 17), outline=c, width=w); d.ellipse(P(19, 7, 30, 17), outline=c, width=w)
    elif nombre == "aparador":
        d.rounded_rectangle(P(3, 5, 31, 26), radius=2 * s, outline=c, width=w)
        d.line(P(17, 5, 17, 26), fill=c, width=w); d.line(P(17, 15, 31, 15), fill=c, width=w)
        d.line(P(7, 26, 7, 31), fill=c, width=w); d.line(P(27, 26, 27, 31), fill=c, width=w)
    elif nombre == "mesa":
        d.rounded_rectangle(P(2, 11, 32, 16), radius=2 * s, outline=c, width=w)
        d.line(P(7, 16, 7, 29), fill=c, width=w); d.line(P(27, 16, 27, 29), fill=c, width=w)
    elif nombre == "alfombra":
        d.rounded_rectangle(P(6, 8, 28, 26), radius=2 * s, outline=c, width=w)
        for y in (11, 15, 19, 23):
            d.line(P(2, y, 6, y), fill=c, width=round(2.4 * s)); d.line(P(28, y, 32, y), fill=c, width=round(2.4 * s))
    return im

SS = 3                               # las pastillas se dibujan a 3× y se reducen
FONT = ImageFont.truetype(F + "Inter-SemiBold.otf", 31 * SS)
PH_P = 62                            # alto de la pastilla

def pastilla(texto, ic):
    tw = FONT.getlength(texto) / SS
    w = int(16 + 34 + 10 + tw + 24)
    im = Image.new("RGBA", ((w + 24) * SS, (PH_P + 24) * SS), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((12 * SS, 15 * SS, (12 + w) * SS, (15 + PH_P) * SS),
                                         radius=PH_P * SS // 2, fill=(0, 0, 0, 70))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5 * SS)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12 * SS, 12 * SS, (12 + w) * SS, (12 + PH_P) * SS), radius=PH_P * SS // 2,
                        fill=(255, 255, 255, 246))
    im.alpha_composite(icono(ic, SS), ((12 + 16) * SS, (12 + (PH_P - 34) // 2) * SS))
    bb = d.textbbox((0, 0), texto, font=FONT)
    d.text(((12 + 16 + 34 + 10) * SS - bb[0], (12 + PH_P / 2) * SS - (bb[1] + bb[3]) / 2), texto,
           font=FONT, fill=TEXTO + (255,))
    return im.resize((w + 24, PH_P + 24), Image.LANCZOS)

# objeto: nombre, icono, recuadro en la referencia (x0, y0, x1, y1), centro de la pastilla en la referencia
ETIQUETAS = [
    ("Televisión",     "tv",       (1493, 691, 1827, 902),   (1660, 630)),
    ("Mueble de TV",   "mueble",   (1356, 902, 1951, 1127),  (1800, 1000)),
    ("Lámpara",        "lampara",  (2157, 680, 2277, 867),   (2217, 622)),
    ("Planta",         "planta",   (2231, 789, 2449, 1113),  (2318, 1125)),
    ("Aparador",       "aparador", (2084, 847, 2480, 1427),  (2262, 1330)),
    ("Mesa de centro", "mesa",     (1300, 1037, 1671, 1480), (1562, 1150)),
    ("Alfombra",       "alfombra", (1330, 1165, 1975, 1500), (1836, 1292)),
]
K_ET = [27 + 19 * i for i in range(len(ETIQUETAS))]   # cada 0,76 s desde 7,40 s
PAST = [pastilla(t, ic) for t, ic, _, _ in ETIQUETAS]
DUR = 7

def ease_back(u, s=1.7):
    u -= 1
    return u * u * ((s + 1) * u + s) + 1

def capa_etiquetas(k, m):
    """Capa RGBA del visor (PW×PH) con las etiquetas visibles en el fotograma k."""
    capa = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    lineas = Image.new("RGBA", (PW * 2, PH * 2), (0, 0, 0, 0))
    sombra = Image.new("RGBA", (PW * 2, PH * 2), (0, 0, 0, 0))
    dl, ds = ImageDraw.Draw(lineas), ImageDraw.Draw(sombra)
    hay = False
    for i, (txt, ic, caja, centro) in enumerate(ETIQUETAS):
        if k < K_ET[i] or k >= SHUT_K:
            continue
        hay = True
        u = min((k - K_ET[i] + 1) / DUR, 1)
        al = min(u * 1.5, 1)
        x0, y0, x1, y1 = caja
        q = a_visor(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        cx, cy = q.mean(0)
        esc = 1.14 - 0.14 * (1 - (1 - u) ** 3)             # el recuadro se cierra sobre el objeto
        q = (q - [cx, cy]) * esc + [cx, cy]
        L = min(34, 0.22 * min(np.ptp(q[:, 0]), np.ptp(q[:, 1])))
        for j, (px, py) in enumerate(q):
            sx = 1 if j in (0, 3) else -1
            sy = 1 if j in (0, 1) else -1
            seg = [[(px, py), (px + sx * L, py)], [(px, py), (px, py + sy * L)]]
            for a_, b_ in seg:
                pts = [(a_[0] * 2, a_[1] * 2), (b_[0] * 2, b_[1] * 2)]
                dl.line(pts, fill=(255, 255, 255, int(235 * al)), width=7)
                ds.line([(x + 2, y + 3) for x, y in pts], fill=(0, 0, 0, int(80 * al)), width=9)
    if not hay:
        return None
    sombra = sombra.filter(ImageFilter.GaussianBlur(3))
    capa = Image.alpha_composite(capa, Image.alpha_composite(sombra, lineas).resize((PW, PH), Image.LANCZOS))
    for i, (txt, ic, caja, centro) in enumerate(ETIQUETAS):
        if k < K_ET[i] or k >= SHUT_K:
            continue
        u = min((k - K_ET[i] + 1) / DUR, 1)
        esc = 0.78 + 0.22 * ease_back(u)
        al = min(u * 1.6, 1)
        p = PAST[i]
        w, h = max(int(p.width * esc), 2), max(int(p.height * esc), 2)
        p = p.resize((w, h), Image.LANCZOS)
        if al < 1:
            p.putalpha(p.getchannel("A").point(lambda v: int(v * al)))
        (px, py), = a_visor(m, [centro])
        x = min(max(px - w / 2, 0), PW - w)          # la pastilla no se sale del visor
        capa.alpha_composite(p, (int(round(x)), int(round(py - h / 2))))
    return capa

# ---------- botones de zoom del visor (se conservan sus píxeles) ----------
def blend(dst, new, msk):
    return dst * (1 - msk[..., None]) + new * msk[..., None]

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

zoom_info = prep_zoom(B[5].astype(np.float32))

def con_visor(a, new):
    full = a.copy()
    full[VF_Y0:VF_Y0 + PH] = new
    for circ, txt, alpha in zoom_info:
        full = blend(full, full * (1 - alpha), circ)
        full = blend(full, a, txt * (circ > 0))
    a[VF_Y0:VF_Y0 + PH] = full[VF_Y0:VF_Y0 + PH]

# ---------- miniatura «Salón #1» (como en fotos_app.py) ----------
def aa_mask(w, h, draw_fn, ss=4):
    msk = Image.new("L", (w * ss, h * ss), 0)
    draw_fn(ImageDraw.Draw(msk), ss)
    return np.asarray(msk.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255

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
    reg = a[600:1150, x0:x1].astype(int)
    lum = reg.mean(2)
    sat = reg.max(2) - reg.min(2)
    msk = (lum < 235) | (sat > 30)
    ry = _longest(np.where(msk.sum(1) > 250)[0])
    rx = _longest(np.where(msk[ry[0]:ry[1] + 1].sum(0) > 150)[0])
    return x0 + rx[0], 600 + ry[0], x0 + rx[1] + 1, 600 + ry[1] + 1

BADGE_ALPHA = 0.72

def thumb(a, foto, box):
    x0, y0, x1, y1 = box
    tw, th_ = x1 - x0, y1 - y0
    img = Image.fromarray(foto.astype(np.uint8))
    sh = round(tw * PH / PW)
    img = img.resize((tw, sh), Image.LANCZOS)
    top = (sh - th_) // 2
    new = np.asarray(img.crop((0, top, tw, top + th_))).astype(np.float32)
    msk = aa_mask(tw, th_, lambda d, s: d.rounded_rectangle((.5 * s, .5 * s, (tw - .5) * s, (th_ - .5) * s), 17 * s, fill=255))
    orig = a[y0:y1, x0:x1].copy()
    comp = blend(orig, new, msk)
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

CAJA_1 = detect_thumb(A[0], 60, 445)
print("miniatura #1:", CAJA_1)

def pantalla(k):
    f = fotograma(k)
    if f[0] == "lista":
        a = f[1].astype(np.float32)
        thumb(a, FOTO, CAJA_1)
        return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))
    _, fr, j = f
    a = fr.astype(np.float32)
    if j < SHUT_B:
        m = matriz_visor(*camino(k))
        new = visor(*camino(k))
        et = capa_etiquetas(k, m)
        if et is not None:            # las etiquetas van sobre la imagen; los botones de la app, encima
            vis = Image.fromarray(np.clip(new + .5, 0, 255).astype(np.uint8)).convert("RGBA")
            new = np.asarray(Image.alpha_composite(vis, et).convert("RGB")).astype(np.float32)
        con_visor(a, new)
    elif SHUT_B < j < REV_B:          # el visor vuelve tras el negro del disparo
        g = float(np.clip(vf_B[j] / vf_B[SHUT_B - 1], 0, 1))
        con_visor(a, visor(*camino(k)) * g)
    elif j >= REV_B:                  # revisión de la foto hecha
        a[REV_Y0:REV_Y0 + PH] = FOTO
    return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))

# ---------- la imagen de la mano: llave del verde y esquinas de la pantalla ----------
mano = np.asarray(Image.open(mano_path).convert("RGB")).astype(np.float32)
r, g, b = mano[..., 0], mano[..., 1], mano[..., 2]
verde = g - np.maximum(r, b)
alfa = np.clip((verde - 20) / (200 - 20), 0, 1)
ys, xs = np.nonzero(alfa > .5)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
alfa[:max(y0 - 12, 0)] = 0; alfa[y1 + 13:] = 0; alfa[:, :max(x0 - 12, 0)] = 0; alfa[:, x1 + 13:] = 0
fondo_img = mano.copy()
zona = alfa > 0
fondo_img[..., 1][zona] = np.minimum(g, np.maximum(r, b))[zona]
fondo_img = Image.fromarray(np.clip(fondo_img + .5, 0, 255).astype(np.uint8))
alfa_img = Image.fromarray((alfa * 255 + .5).astype(np.uint8))

def borde(perfil):
    i = int(np.argmax(perfil > .5))
    a0, a1 = perfil[i - 1], perfil[i]
    return i - 1 + (.5 - a0) / max(a1 - a0, 1e-6)

M = 70
filas = np.arange(y0 + M, y1 - M)
cols = np.arange(x0 + M, x1 - M)
izq = np.polyfit(filas, [borde(alfa[y]) for y in filas], 1)
der = np.polyfit(filas, [alfa.shape[1] - 1 - borde(alfa[y][::-1]) for y in filas], 1)
arr = np.polyfit(cols, [borde(alfa[:, x]) for x in cols], 1)
aba = np.polyfit(cols, [alfa.shape[0] - 1 - borde(alfa[:, x][::-1]) for x in cols], 1)

def corte(lv, lh):
    y = (lh[0] * lv[1] + lh[1]) / (1 - lh[0] * lv[0])
    return lv[0] * y + lv[1], y

ESQ = np.array([corte(izq, arr), corte(der, arr), corte(der, aba), corte(izq, aba)])
c = ESQ.mean(0)
ESQ = c + (ESQ - c) * (1 + .5 / np.abs(ESQ - c))
SX, SY = ESQ.mean(0)                  # centro de la pantalla en la imagen de la mano
print("esquinas:", np.round(ESQ, 1).tolist())

# ---------- cámara: a pulso y acercándose al móvil ----------
CX0, CY0, ANCHO = 1639, 800, 1760

def camara(k):
    dx, dy, th = pulso(k)
    u = min(max((k - 5) / 235, 0), 1)
    u = u * u * (3 - 2 * u)
    z = (CW / ANCHO) * (1 + 0.37 * u + 0.03 * k / (N - 1))
    t = math.radians(th)
    ca, sa = math.cos(t) * z, math.sin(t) * z
    cx = CX0 + (SX - CX0) * u + dx
    cy = CY0 + (SY - CY0) * u + dy
    return np.array([[ca, -sa, CW / 2 - ca * cx + sa * cy],
                     [sa, ca, CH / 2 - sa * cx - ca * cy]])

def inversa(m):
    return np.linalg.inv(np.vstack([m, [0, 0, 1]]))[:2].ravel().tolist()

def homografia(dst, src_pts):
    A_, B_ = [], []
    for (x, y), (u, v) in zip(dst, src_pts):
        A_ += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B_ += [u, v]
    return np.linalg.solve(np.array(A_, float), np.array(B_, float)).tolist()

# ---------- render ----------
def enc(path, pix_in, pix_out):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", pix_in, "-s", f"{CW}x{CH}",
                             "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", pix_out, path], stdin=subprocess.PIPE)

e_bg = enc(out_bg, "rgb24", "bgr0")
e_sc = enc(out_scr, "rgba", "bgra")
for k in range(N):
    m = camara(k)
    inv = inversa(m)
    e_bg.stdin.write(fondo_img.transform((CW, CH), Image.AFFINE, inv, resample=Image.BICUBIC).tobytes())
    a_k = np.asarray(alfa_img.transform((CW, CH), Image.AFFINE, inv, resample=Image.BICUBIC))
    q = ESQ @ m[:, :2].T + m[:, 2]
    qw = int(round(np.hypot(*(q[1] - q[0]))))
    qh = int(round(np.hypot(*(q[3] - q[0]))))
    pan = pantalla(k).resize((qw, qh), Image.LANCZOS)
    bx0, by0 = np.floor(q.min(0)).astype(int) - 4
    bx1, by1 = np.ceil(q.max(0)).astype(int) + 4
    coef = homografia(q - [bx0, by0], [(0, 0), (qw, 0), (qw, qh), (0, qh)])
    trozo = pan.transform((bx1 - bx0, by1 - by0), Image.PERSPECTIVE, coef, resample=Image.BICUBIC)
    capa = np.zeros((CH, CW, 4), np.uint8)
    capa[by0:by1, bx0:bx1, :3] = np.asarray(trozo)
    capa[..., 3] = a_k
    capa[capa[..., 3] == 0, :3] = 0
    e_sc.stdin.write(capa.tobytes())
for e in (e_bg, e_sc):
    e.stdin.close(); e.wait()
print("fotogramas:", N, " etiquetas en:", K_ET, " disparo:", SHUT_K)
