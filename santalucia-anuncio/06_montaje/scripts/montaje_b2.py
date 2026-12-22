"""Montaje de la versión B2 (30 s): opción B con la corrección del jefe.

Planos (25 fps, 750 fotogramas):
  0,00–1,80  café (clip1a)                      «¿Tu seguro de hogar sigue…»
  1,80–2,56  corte al sofá (clip1b)             «…encajando»
  2,56–3,16  café, sigue la acción (clip1a)     «con lo que tienes»
  3,16–4,00  corte a la tele (clip1b)           «en casa?»
  4,00–6,32  web: portada, quieta               «Con el Asistente de Protección del Hogar,»
  6,32–7,12  ella levanta el móvil (clip2)      «puedes empezar»
  7,12–9,52  su mano con el móvil; disparo a 8,60
                                                «con una foto de tu salón.»
  9,52–19,52 web: «3 sencillos pasos» quieta → bajada → las seis ventajas quietas
             (con «Detecta posibles desajustes»), sin acercamiento
                                                «En unos minutos… sin hacer listas ni buscar precios.
                                                 Así puedes comparar esa cifra con la cobertura de tu seguro»
 19,52–25,60 sofá y café (clip4)                «y decidir si te conviene revisarla.» «Empieza con una foto.»
 25,32–30,00 cartela; el botón «Pruébalo gratis» aparece a 25,60
                                                «Pruébalo gratis.»
Requiere antes (en 06_montaje/tmp):
  web_b2.py     → b2_web_portada.mkv, b2_web_ventajas.mkv
  movil_mano.py --t0=6.80 --n=60 → b2_movil_fondo.mkv, b2_movil_capa.mkv
  cartela_b2.py → b2_cartela.mkv (117 fotogramas, botón en el 7)
"""
import subprocess, json, os
R = "/home/user/job-presentations/santalucia-anuncio/"
T = R + "06_montaje/tmp/"
def run(cmd):
    subprocess.run(cmd, check=True)

GRADE = ("eq=contrast=1.03:saturation=0.96,"
         "colorbalance=rs=0.015:bs=-0.02:rm=0.01:bm=-0.015,"
         "noise=alls=4:allf=t")
NORM = "scale=1920:1080:flags=lanczos,fps=25,format=rgb24,setsar=1"

def clip(i, start, n, label, grade=True):
    g = f",{GRADE}" if grade else ""
    return (f"[{i}]trim=start={start},setpts=PTS-STARTPTS,{NORM}{g},"
            f"trim=end_frame={n},setpts=PTS-STARTPTS[{label}]")

# ---------- vídeo ----------
fc = []
fc.append("[0:v]split=2[c0][c1];[1:v]split=2[s0][s1]")
fc.append(clip("c0", 0.24, 45, "cafe1"))          # 0,00–1,80
fc.append(clip("s0", 0.00, 19, "sofa"))           # 1,80–2,56
fc.append(clip("c1", 2.80, 15, "cafe2"))          # 2,56–3,16 (la acción sigue donde iba)
fc.append(clip("s1", 1.50, 21, "tele"))           # 3,16–4,00
fc.append("[2:v]fps=25,format=rgb24,setsar=1,trim=end_frame=58,setpts=PTS-STARTPTS[web1]")
fc.append(clip("3:v", 0.50, 20, "ella"))          # 6,32–7,12
fc.append(f"[4:v]format=rgb24,fps=25,setsar=1,{GRADE}[mbg];[5:v]format=rgba[mph];"
          "[mbg][mph]overlay=0:0,format=rgb24,"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.40:t=fill:enable='eq(n,37)',"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.22:t=fill:enable='eq(n,38)',"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.10:t=fill:enable='eq(n,39)',"
          "trim=end_frame=60,setpts=PTS-STARTPTS,setsar=1[movil]")
fc.append("[6:v]fps=25,format=rgb24,setsar=1,trim=end_frame=250,setpts=PTS-STARTPTS[web2]")
fc.append(clip("7:v", 0.00, 152, "sofa_cafe"))    # 19,52–25,60 (0,28 s de fundido con la cartela)
fc.append("[8:v]fps=25,format=rgb24,setsar=1,trim=end_frame=117,setpts=PTS-STARTPTS[card]")
fc.append("[sofa_cafe][card]xfade=transition=fade:duration=0.28:offset=5.80[final]")
fc.append("[cafe1][sofa][cafe2][tele][web1][ella][movil][web2][final]concat=n=9:v=1:a=0,"
          "trim=end_frame=750,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]")
inputs = ["-i", R + "04_clips/clip1a_taza_magi2.mp4",
          "-i", R + "04_clips/clip1b_salon_pov_magi2.mp4",
          "-i", T + "b2_web_portada.mkv",
          "-i", R + "04_clips/clip2_espalda_movil_magi2.mp4",
          "-i", T + "b2_movil_fondo.mkv",
          "-i", T + "b2_movil_capa.mkv",
          "-i", T + "b2_web_ventajas.mkv",
          "-i", R + "04_clips/clip4_sofa_taza_magi2.mp4",
          "-i", T + "b2_cartela.mkv"]
run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]",
     "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", "25",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     T + "b2_video_mudo.mp4"])

# ---------- audio ----------
A = R + "05_audio/"
VO = A + "voz/locucion_lulu_propuesta_valor.mp3"
afc = []
# la locución, sin cambiar ni una palabra; solo se reparte en el tiempo por las pausas
afc.append("[0:a]atrim=0:3.10,asetpts=PTS-STARTPTS,afade=t=out:st=3.04:d=0.06,adelay=700:all=1[s1]")
afc.append("[1:a]atrim=3.20:14.46,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=11.22:d=0.04,adelay=4110:all=1[s2]")
afc.append("[2:a]atrim=14.46:19.97,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=5.47:d=0.04,adelay=16090:all=1[s3]")
afc.append("[3:a]atrim=19.97:21.60,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=1.59:d=0.04,adelay=23330:all=1[s4]")
afc.append("[4:a]atrim=start=21.60,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay=25350:all=1[s5]")
afc.append("[s1][s2][s3][s4][s5]amix=inputs=5:normalize=0,apad=whole_dur=30,asplit=2[vo][vosc]")
afc.append("[5:a]atrim=0:30,asetpts=PTS-STARTPTS,volume=-16dB,afade=t=in:d=1.0,afade=t=out:st=28.3:d=1.7[mus]")
afc.append("[mus][vosc]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=450:makeup=1[musd]")
afc.append("[6:a]volume=-21dB,adelay=1160:all=1[taza]")
afc.append("[7:a]atrim=0.80:1.30,asetpts=PTS-STARTPTS,volume=-9dB,afade=t=out:st=0.4:d=0.1,adelay=8605:all=1[obt]")
afc.append("[8:a]atrim=30:60,asetpts=PTS-STARTPTS,volume=4dB,afade=t=in:d=0.5,afade=t=out:st=26.5:d=1.5,atrim=0:30[amb]")
afc.append("[vo][musd][taza][obt][amb]amix=inputs=5:normalize=0,atrim=0:30,aformat=sample_rates=48000:channel_layouts=stereo[mix]")
ain = ["-i", VO, "-i", VO, "-i", VO, "-i", VO, "-i", VO, "-i", A + "musica/musica_piano_guitarra_32s.mp3",
       "-i", A + "efectos/sfx_taza_mesa.mp3", "-i", A + "efectos/sfx_obturador.mp3", "-i", A + "efectos/sfx_ambiente_salon.mp3"]
run(["ffmpeg", "-y", "-v", "error", *ain, "-filter_complex", ";".join(afc), "-map", "[mix]", "-c:a", "pcm_s24le",
     T + "b2_mezcla_previa.wav"])
p = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", T + "b2_mezcla_previa.wav", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(p[p.rindex("{"):p.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
run(["ffmpeg", "-y", "-v", "error", "-i", T + "b2_mezcla_previa.wav", "-af", ln + ",aresample=48000",
     "-c:a", "pcm_s24le", T + "b2_mezcla_final.wav"])

# ---------- final ----------
run(["ffmpeg", "-y", "-v", "error", "-i", T + "b2_video_mudo.mp4", "-i", T + "b2_mezcla_final.wav",
     "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest",
     "-movflags", "+faststart",
     R + "07_entrega/Santalucia_Asistente_Proteccion_Hogar_30s_16x9_1080p_opcionB2.mp4"])
print("OK")
