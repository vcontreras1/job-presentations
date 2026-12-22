"""Tramos de la web en el portátil para la versión B2 (corrección del jefe).

Dos tramos, ya compuestos en 1920×1080 (web a tamaño real en su ventana, sobre
el fondo desenfocado de fondo_portatil.py):

  portada.mkv  (2,32 s)  la portada, quieta
  ventajas.mkv (10,0 s)  «3 sencillos pasos», quieta (2,48 s)
                         → desplazamiento real hasta las seis ventajas (1,92 s)
                         → las seis ventajas, quietas y enteras (5,6 s)

Las paradas son un fotograma real de la grabación, sin tocar. Sin acercamientos:
la web se ve siempre entera, sin recortar ni retocar.
Uso: python3 web_b2.py portatil.mp4 fondo.png mascara.png portada.mkv ventajas.mkv
"""
import subprocess, sys, math
import numpy as np
from PIL import Image

src, bg_path, mask_path, out_portada, out_ventajas = sys.argv[1:6]
W, H, FPS_IN, FPS = 1846, 922, 30, 25
CW, CH, X, Y = 1920, 1080, 37, 79
FR = W * H * 3

bg = Image.open(bg_path).convert("RGB")
mask = Image.open(mask_path).convert("L")

def fotogramas(ts):
    """Fotogramas de la grabación en los tiempos pedidos (en orden)."""
    want = sorted(set(int(round(t * FPS_IN)) for t in ts))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf",
                            "scale=in_range=tv:in_color_matrix=bt709,format=rgb24",
                            "-frames:v", str(want[-1] + 1), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    got = {}
    for i in range(want[-1] + 1):
        b = dec.stdout.read(FR)
        assert len(b) == FR
        if i in want:
            got[i] = Image.frombytes("RGB", (W, H), b)
    dec.wait()
    return {t: got[int(round(t * FPS_IN))] for t in ts}

def componer(web):
    f = bg.copy()
    f.paste(web, (X, Y), mask)
    return f

def enc(path):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{CW}x{CH}",
                             "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0", path], stdin=subprocess.PIPE)

# ---------- tiempos de la grabación para cada fotograma ----------
PORTADA_T, PASOS_T, VENTAJAS_T = 0.50, 12.80, 18.00       # paradas (fotograma fijo)
N_PORTADA = 58
N_PASOS, N_BAJADA, N_VENTAJAS = 62, 48, 140

# bajada real 13,50 → 17,40: desplazamientos a la misma velocidad, pausas cortas
BAJADA = [(13.50, 14.06, "mov"), (14.06, 15.10, 0.25), (15.10, 15.63, "mov"),
          (15.63, 16.50, 0.15), (16.50, 17.40, "mov")]
mov = sum(b - a for a, b, d in BAJADA if d == "mov")
quieto = sum(d for a, b, d in BAJADA if d != "mov")
vel = mov / (N_BAJADA / FPS - quieto)
ks, kt, t = [0.0], [BAJADA[0][0]], 0.0
for a, b, d in BAJADA:
    t += (b - a) / vel if d == "mov" else d
    ks.append(t); kt.append(b)
t_bajada = list(np.interp((np.arange(N_BAJADA) + 0.5) / FPS, ks, kt))
print(f"bajada a {vel:.2f}× la velocidad real")

frames = fotogramas([PORTADA_T, PASOS_T, VENTAJAS_T] + t_bajada)

# ---------- portada ----------
e = enc(out_portada)
p = componer(frames[PORTADA_T]).tobytes()
for _ in range(N_PORTADA):
    e.stdin.write(p)
e.stdin.close(); e.wait()

# ---------- pasos → bajada → ventajas ----------
e = enc(out_ventajas)
pasos = componer(frames[PASOS_T]).tobytes()
for _ in range(N_PASOS):
    e.stdin.write(pasos)
for t in t_bajada:
    e.stdin.write(componer(frames[t]).tobytes())
ventajas = componer(frames[VENTAJAS_T]).tobytes()
for _ in range(N_VENTAJAS):
    e.stdin.write(ventajas)
e.stdin.close(); e.wait()
print("portada:", N_PORTADA, " ventajas:", N_PASOS + N_BAJADA + N_VENTAJAS)
