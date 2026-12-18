"""Recorrido completo de la web en el portátil (opción B), en 12 s.

Pasa por toda la grabación, de la portada a la llamada final «Comprobar mi hogar
gratis»: cada desplazamiento real se ve entero, acelerado (VEL), y las pausas se
acortan. Se sostiene un poco más en las secciones que acompañan a la locución.
No se recorta ni se retoca ningún fotograma: solo se elige cuál se muestra.

Uso: python3 web_portatil.py portatil.mp4 salida.mkv
"""
import subprocess, sys
import numpy as np

src, out = sys.argv[1:3]
W, H, FPS_IN, FPS, N = 1846, 922, 30, 25, 300
VEL = 2.0                    # velocidad de los desplazamientos (las preguntas frecuentes, VEL2)
VEL2 = 2.4
PAUSA = 0.07                 # pausas cortas entre desplazamientos

# (inicio, fin) en la grabación; "mov"/"mov2" = desplazamiento, número = segundos que se sostiene
TRAMOS = [
    (0.00, 1.30, 0.65),      # portada «¿Sabes si tu hogar está realmente protegido?»
    (1.30, 2.30, "mov"),
    (2.30, 3.35, 0.20),      # formulario (solo marcadores de ejemplo)
    (3.35, 4.00, "mov"),
    (4.00, 4.50, PAUSA),
    (4.50, 5.25, "mov"),
    (5.25, 6.03, 0.70),      # fotos de estancias (Estantería / Plantas / Escritorio)
    (6.03, 6.57, "mov"),
    (6.57, 7.50, 0.33),      # «Tu casa cambia. Tu protección puede no hacerlo.»
    (7.50, 8.25, "mov"),
    (8.25, 9.10, 0.30),      # antes / después
    (9.10, 9.70, "mov"),
    (9.70, 10.20, PAUSA),
    (10.20, 10.67, "mov"),
    (10.67, 11.40, PAUSA),
    (11.40, 12.05, "mov"),
    (12.05, 13.50, 0.70),    # «3 sencillos pasos»
    (13.50, 14.06, "mov"),
    (14.06, 15.10, 0.22),    # «No se trata de saber cuánto vale tu sofá»
    (15.10, 15.63, "mov"),
    (15.63, 16.50, 0.12),
    (16.50, 17.40, "mov"),
    (17.40, 19.00, 0.80),    # las seis ventajas
    (19.00, 19.60, "mov"),
    (19.60, 20.90, 0.10),
    (20.90, 21.48, "mov"),
    (21.48, 22.95, 1.00),    # «Hacer un inventario a mano sería eterno» (forma tradicional / Fotocotizador)
    (22.95, 23.65, "mov"),
    (23.65, 25.15, 0.25),
    (25.15, 25.85, "mov2"),
    (25.85, 26.38, PAUSA),   # preguntas frecuentes
    (26.38, 26.90, "mov2"),
    (26.90, 27.55, PAUSA),
    (27.55, 28.15, "mov2"),
    (28.15, 28.68, 0.05),
    (28.68, 29.35, "mov2"),
    (29.35, 31.70, None),    # llamada final: lo que quede hasta los 12 s
]

dur = [(b - a) / VEL if d == "mov" else (b - a) / VEL2 if d == "mov2" else d for a, b, d in TRAMOS]
resto = N / FPS - sum(d for d in dur if d is not None)
assert resto > 0.35, f"no queda tiempo para la llamada final: {resto:.2f}"
dur = [resto if d is None else d for d in dur]
ks, kt, t = [0.0], [TRAMOS[0][0]], 0.0
for (a, b, _), d in zip(TRAMOS, dur):
    t += d
    ks.append(t); kt.append(b)
    print(f"  salida {t - d:5.2f}–{t:5.2f}  grabación {a:5.2f}–{b:5.2f}")

# fotograma de la grabación que toca en cada fotograma de salida (al más cercano)
tsrc = np.interp((np.arange(N) + 0.5) / FPS, ks, kt)
idx = np.minimum(np.round(tsrc * FPS_IN).astype(int), int(31.70 * FPS_IN))
assert np.all(np.diff(idx) >= 0)

FR = W * H * 3
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf",
                        "scale=in_range=tv:in_color_matrix=bt709,format=rgb24",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0", out], stdin=subprocess.PIPE)
i, frame = -1, None
for k in range(N):
    while i < idx[k]:
        frame = dec.stdout.read(FR); i += 1
        assert len(frame) == FR
    enc.stdin.write(frame)
dec.stdout.close(); dec.kill()
enc.stdin.close(); enc.wait()
print("fotogramas:", N, " último de la grabación:", idx[-1] / FPS_IN)
