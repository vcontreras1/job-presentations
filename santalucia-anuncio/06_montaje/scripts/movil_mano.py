"""Plano de la mano haciendo la foto del salón (opción B).

Imagen en primera persona (K5): la mano de ella, con la manga de punto crema,
sujeta un móvil negro sin marca delante del salón, que se ve nítido. La pantalla
de la imagen es verde liso y en ella se mete la grabación real (parte3.mov) a
velocidad normal: visor de la cámara, disparo y revisión «Repetir / Usar foto».
Solo se cambia el contenido fotográfico (lo que ve la cámara y la foto hecha) por
el salón del anuncio; textos, botones y zoom son los píxeles originales.

La cámara se mueve como a pulso: acercamiento muy lento, vaivén suave y un pequeño
golpe al disparar. El móvil y el salón se mueven juntos.

Salidas: fondo.mkv (mano y salón, sin pantalla, para etalonar en el montaje) y
pantalla.mkv (la grabación con alfa, sin etalonar).
Uso: python3 movil_mano.py parte3.mov ref_salon.png K5.png fondo.mkv pantalla.mkv [foto.png] [--t0=6.20] [--n=75]
  --t0 y --n: segundo de la grabación en que empieza el plano y número de fotogramas
  (por defecto, 3 s desde 6,20: el disparo cae en el fotograma 52; con --t0=6.80 --n=60, en el 37).
"""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageFilter

opts = {a[2:].split("=")[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--")}
args = [a for a in sys.argv[1:] if not a.startswith("--")]
src, ref_path, mano_path, out_bg, out_scr = args[:5]
out_foto = args[5] if len(args) > 5 else None
T0, N, FPS = float(opts.get("t0", 6.20)), int(opts.get("n", 75)), 25
W, H = 884, 1920                   # pantalla a resolución de trabajo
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

# ---------- pulso de la mano (lo comparten el plano y el visor) ----------
def pulso(k):
    dx = 4.0 * math.sin(2 * math.pi * k / 47 + .4) + 1.6 * math.sin(2 * math.pi * k / 13 + 1.1)
    dy = 3.0 * math.sin(2 * math.pi * k / 39 + 2.0) + 1.2 * math.sin(2 * math.pi * k / 11)
    th = 0.30 * math.sin(2 * math.pi * k / 53 + .7)
    j = k - SHUT                                    # al pulsar, la mano cede un poco
    if 0 <= j < 8:
        dy += 5.0 * math.exp(-j / 2.2) * math.sin(math.pi * (j + 1) / 4)
    return dx, dy, th

# ---------- lo que ve la cámara ----------
ref = Image.open(ref_path).convert("RGB")
S = 1110 / PW

def camino(k):
    """Encuadre del visor sobre la tele y el aparador, con el mismo pulso que el plano."""
    u = min(k, SHUT - 1) / (SHUT - 1)
    ease = 1 - (1 - u) ** 2
    dx, dy, th = pulso(min(k, SHUT - 1))
    return 1866 + 50 * ease - 2.2 * dx, 766 - 2.2 * dy, math.radians(-th)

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

def con_visor(a, new):
    full = a.copy()
    full[VF_Y0:VF_Y0 + PH] = new
    for circ, txt, alpha in zoom_info:
        full = blend(full, full * (1 - alpha), circ)
        full = blend(full, a, txt * (circ > 0))
    a[VF_Y0:VF_Y0 + PH] = full[VF_Y0:VF_Y0 + PH]

def pantalla(k):
    a = frames[k].astype(np.float32)
    if k < SHUT:
        con_visor(a, visor(*camino(k)))
    elif SHUT < k < REV:              # el visor vuelve tras el negro del disparo
        g = float(np.clip(vf_mean[k] / vf_mean[SHUT - 1], 0, 1))
        con_visor(a, visor(*camino(k)) * g)
    elif k >= REV:                    # revisión de la foto hecha
        a[REV_Y0:REV_Y0 + PH] = FOTO
    return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))

# ---------- la imagen de la mano: llave del verde y esquinas de la pantalla ----------
mano = np.asarray(Image.open(mano_path).convert("RGB")).astype(np.float32)
r, g, b = mano[..., 0], mano[..., 1], mano[..., 2]
verde = g - np.maximum(r, b)
alfa = np.clip((verde - 20) / (200 - 20), 0, 1)
ys, xs = np.nonzero(alfa > .5)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
print("pantalla verde:", x0, x1, y0, y1)
alfa[:max(y0 - 12, 0)] = 0; alfa[y1 + 13:] = 0; alfa[:, :max(x0 - 12, 0)] = 0; alfa[:, x1 + 13:] = 0
# sin verde en la imagen de fondo: el canal verde no pasa del mayor de los otros dos
fondo_img = mano.copy()
zona = alfa > 0
fondo_img[..., 1][zona] = np.minimum(g, np.maximum(r, b))[zona]
fondo_img = Image.fromarray(np.clip(fondo_img + .5, 0, 255).astype(np.uint8))
alfa_img = Image.fromarray((alfa * 255 + .5).astype(np.uint8))

def borde(perfil):
    """Posición subpíxel donde la llave pasa por 0,5 (de fuera a dentro)."""
    i = int(np.argmax(perfil > .5))
    a0, a1 = perfil[i - 1], perfil[i]
    return i - 1 + (.5 - a0) / max(a1 - a0, 1e-6)

M = 70                                # lejos de las esquinas redondeadas
filas = np.arange(y0 + M, y1 - M)
cols = np.arange(x0 + M, x1 - M)
izq = np.polyfit(filas, [borde(alfa[y]) for y in filas], 1)
der = np.polyfit(filas, [alfa.shape[1] - 1 - borde(alfa[y][::-1]) for y in filas], 1)
arr = np.polyfit(cols, [borde(alfa[:, x]) for x in cols], 1)
aba = np.polyfit(cols, [alfa.shape[0] - 1 - borde(alfa[:, x][::-1]) for x in cols], 1)

def corte(lv, lh):                    # x = lv[0]*y + lv[1]  con  y = lh[0]*x + lh[1]
    y = (lh[0] * lv[1] + lh[1]) / (1 - lh[0] * lv[0])
    return lv[0] * y + lv[1], y

# media píxel hacia fuera: el contenido llega justo al borde de la llave
ESQ = np.array([corte(izq, arr), corte(der, arr), corte(der, aba), corte(izq, aba)])
c = ESQ.mean(0)
ESQ = c + (ESQ - c) * (1 + .5 / np.abs(ESQ - c))
print("esquinas:", np.round(ESQ, 1).tolist())

# ---------- cámara a pulso ----------
CX0, CY0, ANCHO = 1639, 800, 1760      # encuadre: el móvil algo a la derecha, mano y muñeca abajo

def camara(k):
    """Matriz 2x3 de la imagen de la mano (2720×1530) a la salida (1920×1080)."""
    dx, dy, th = pulso(k)
    z = (CW / ANCHO) * (1 + 0.035 * (k / (N - 1)) ** 1.2)
    t = math.radians(th)
    ca, sa = math.cos(t) * z, math.sin(t) * z
    cx, cy = CX0 + dx, CY0 + dy
    return np.array([[ca, -sa, CW / 2 - ca * cx + sa * cy],
                     [sa, ca, CH / 2 - sa * cx - ca * cy]])

def inversa(m):
    a = np.vstack([m, [0, 0, 1]])
    return np.linalg.inv(a)[:2].ravel().tolist()

def homografia(dst, src_pts):
    """Coeficientes de PIL (salida → entrada) que llevan src_pts a dst."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src_pts):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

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
    q = ESQ @ m[:, :2].T + m[:, 2]                  # esquinas de la pantalla en la salida
    qw = int(round(np.hypot(*(q[1] - q[0]))))
    qh = int(round(np.hypot(*(q[3] - q[0]))))
    pan = pantalla(k).resize((qw, qh), Image.LANCZOS)
    bx0, by0 = np.floor(q.min(0)).astype(int) - 4
    bx1, by1 = np.ceil(q.max(0)).astype(int) + 4
    loc = q - [bx0, by0]
    coef = homografia(loc, [(0, 0), (qw, 0), (qw, qh), (0, qh)])
    trozo = pan.transform((bx1 - bx0, by1 - by0), Image.PERSPECTIVE, coef, resample=Image.BICUBIC)
    capa = np.zeros((CH, CW, 4), np.uint8)
    capa[by0:by1, bx0:bx1, :3] = np.asarray(trozo)
    capa[..., 3] = a_k
    capa[capa[..., 3] == 0, :3] = 0
    e_sc.stdin.write(capa.tobytes())
for e in (e_bg, e_sc):
    e.stdin.close(); e.wait()
print("fotogramas:", N)
