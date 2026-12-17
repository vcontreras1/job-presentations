import subprocess, sys
base = "/home/user/job-presentations/santalucia-anuncio/02_grabacion_app/original/"
out = sys.argv[1]
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (482, 1048)
# (input index, src start, src end, speed, extra freeze seconds)
edl = [
    (0,  9.75, 11.75, 1.0, 0),   # inicio, «Valorar protección de mi hogar»
    (0, 18.20, 19.80, 2.0, 0),   # Antes de empezar: casilla + «¡Vamos a ello!»
    (0, 27.20, 29.00, 2.0, 0),   # pregunta con respuesta + Continuar
    (1,  9.30, 10.00, 1.0, 0),   # Conoce mejor la protección de tu hogar
    (1, 10.30, 11.00, 1.0, 0),   # Mis estancias, Salón
    (1, 14.10, 15.10, 1.0, 0),   # Cómo fotografiar tus estancias
    (2,  0.00,  0.70, 1.0, 0),   # foto 1, Usar foto
    (2,  0.80,  1.50, 1.0, 0),   # 1 foto añadida
    (2,  6.40,  8.75, 1.8, 0),   # cámara, foto 2
    (2, 10.25, 10.77, 1.0, 0.68),# 2 fotos añadidas + congelado
]
parts, labels = [], []
for i, (inp, a, b, sp, frz) in enumerate(edl):
    f = (f"[{inp}:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{sp},"
         f"scale={W}:{H}:flags=lanczos:in_range=pc:in_color_matrix=bt709,format=rgb24,fps=25")
    if frz:
        f += f",tpad=stop_mode=clone:stop_duration={frz}"
    f += f",setsar=1[s{i}]"
    parts.append(f); labels.append(f"[s{i}]")
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(edl)}:v=1:a=0[v]"
cmd = ["ffmpeg", "-y", "-v", "error",
       "-i", base + "parte1.mov", "-i", base + "parte2.mov", "-i", base + "parte3.mov",
       "-filter_complex", fc, "-map", "[v]", "-c:v", "ffv1", "-pix_fmt", "rgb24", out]
subprocess.run(cmd, check=True)
