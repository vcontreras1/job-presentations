"""Montaje de la opción B (30 s): versión con la web en el portátil.

Planos (25 fps, 750 fotogramas):
  0,00–4,00  taza (clip1a)                     «¿Tu seguro de hogar sigue encajando…?»
  4,00–16,00 web en el portátil (grabación)    «Con el Asistente… sin hacer listas ni buscar precios.»
 16,00–19,48 ella levanta el móvil (clip2)     «Así puedes comparar esa cifra con la cobertura de tu seguro»
 19,48–22,48 móvil haciendo la foto            «y decidir si te conviene revisarla.» + obturador
 22,48–27,00 sofá y café (clip4)               «Empieza con una foto. Pruébalo gratis.»
 27,00–30,00 cartela
Requiere antes: movil_disparo.py → tmp/b_movil_fondo.mkv y tmp/b_movil_capa.mkv
"""
import subprocess, json, os
R = "/home/user/job-presentations/santalucia-anuncio/"
T = R + "06_montaje/tmp/"
S = os.path.dirname(os.path.abspath(__file__)) + "/"
G = R + "02_grabacion_app/original/"
def run(cmd):
    subprocess.run(cmd, check=True)

GRADE = ("eq=contrast=1.03:saturation=0.96,"
         "colorbalance=rs=0.015:bs=-0.02:rm=0.01:bm=-0.015,"
         "noise=alls=4:allf=t")
NORM = "scale=1920:1080:flags=lanczos,fps=25,format=rgb24,setsar=1"
WEB = "scale=in_range=tv:in_color_matrix=bt709,format=rgb24,fps=25"

# ---------- fondos y cartela ----------
run(["ffmpeg","-y","-v","error","-sseof","-0.05","-i",R+"04_clips/clip1a_taza_magi2.mp4","-frames:v","1",T+"b_ultimo_clip1a.png"])
run(["python3",S+"fondo_portatil.py",T+"b_ultimo_clip1a.png",T+"b_fondo_portatil.png",T+"b_mascara_portatil.png"])
run(["ffmpeg","-y","-v","error","-ss","4.76","-i",R+"04_clips/clip4_sofa_taza_magi2.mp4","-frames:v","1",T+"b_clip4_4s76.png"])
run(["python3",S+"cartela.py",T+"b_clip4_4s76.png",T+"b_cartela_fondo.png",T+"b_cartela_texto.png"])

# ---------- vídeo ----------
fc = []
fc.append(f"[0:v]trim=start=0.24:end=4.24,setpts=PTS-STARTPTS,{NORM},{GRADE}[v1]")
# web: portada (se sostiene) → fundido corto → «3 sencillos pasos» y bajada real hasta las tarjetas
fc.append("[1:v]split=2[la][lb]")
fc.append(f"[la]trim=start=0:end=1.2,setpts=PTS-STARTPTS,{WEB},tpad=start=45:start_mode=clone[wa]")
fc.append(f"[lb]trim=start=12.1:end=18.9,setpts=PTS-STARTPTS,{WEB},tpad=start=11:stop=50:start_mode=clone:stop_mode=clone[wb]")
fc.append("[wa][wb]xfade=transition=fade:duration=0.24:offset=2.76,format=rgba[web];[3:v]format=gray[wm];[web][wm]alphamerge[webm]")
fc.append("[2:v]fps=25,format=rgb24[wbg];[wbg][webm]overlay=37:79:shortest=1,format=rgb24,trim=end_frame=300,setpts=PTS-STARTPTS,setsar=1[vweb]")
fc.append(f"[4:v]trim=start=0.20,setpts=PTS-STARTPTS,{NORM},{GRADE},trim=end_frame=87[v3]")
# móvil: salón etalonado como los demás planos; la pantalla, sin tocar; destello al disparar
fc.append(f"[5:v]format=rgb24,fps=25,setsar=1,{GRADE}[mbg];[6:v]format=rgba[mph];"
          "[mbg][mph]overlay=0:0,format=rgb24,"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.40:t=fill:enable='eq(n,52)',"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.22:t=fill:enable='eq(n,53)',"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.10:t=fill:enable='eq(n,54)',"
          "trim=end_frame=75,setpts=PTS-STARTPTS,setsar=1[vmov]")
fc.append(f"[7:v]trim=start=0:end=4.8,setpts=PTS-STARTPTS,{NORM},{GRADE}[v4]")
fc.append("[8:v]fps=25,format=rgba[cbg];[9:v]fps=25,format=rgba[ctx];[cbg][ctx]overlay=0:0,format=rgb24,"
          "trim=end_frame=75,setpts=PTS-STARTPTS,setsar=1[card]")
fc.append("[v4][card]xfade=transition=fade:duration=0.28:offset=4.52[v45]")
fc.append("[v1][vweb][v3][vmov][v45]concat=n=5:v=1:a=0,"
          "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]")
inputs = ["-i",R+"04_clips/clip1a_taza_magi2.mp4",
          "-i",G+"portatil.mp4",
          "-loop","1","-t","12","-i",T+"b_fondo_portatil.png",
          "-loop","1","-t","12","-i",T+"b_mascara_portatil.png",
          "-i",R+"04_clips/clip2_espalda_movil_magi2.mp4",
          "-i",T+"b_movil_fondo.mkv",
          "-i",T+"b_movil_capa.mkv",
          "-i",R+"04_clips/clip4_sofa_taza_magi2.mp4",
          "-loop","1","-t","3","-i",T+"b_cartela_fondo.png",
          "-loop","1","-t","3","-i",T+"b_cartela_texto.png"]
run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",";".join(fc),"-map","[vout]",
     "-c:v","libx264","-preset","slow","-crf","17","-r","25",
     "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv",
     T+"b_video_mudo.mp4"])

# ---------- audio ----------
A = R + "05_audio/"
VO = A + "voz/locucion_lulu_propuesta_valor.mp3"
afc = []
# la locución, sin cambiar ni una palabra; solo se reparte en el tiempo por las pausas
afc.append("[0:a]atrim=0:3.10,asetpts=PTS-STARTPTS,afade=t=out:st=3.04:d=0.06,adelay=700:all=1[s1]")
afc.append("[1:a]atrim=3.20:14.46,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=11.22:d=0.04,adelay=4110:all=1[s2]")
afc.append("[2:a]atrim=14.46:19.97,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=5.47:d=0.04,adelay=16090:all=1[s3]")
afc.append("[3:a]atrim=start=19.97,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay=22680:all=1[s4]")
afc.append("[s1][s2][s3][s4]amix=inputs=4:normalize=0,apad=whole_dur=30,asplit=2[vo][vosc]")
afc.append("[4:a]atrim=0:30,asetpts=PTS-STARTPTS,volume=-16dB,afade=t=in:d=1.0,afade=t=out:st=28.3:d=1.7[mus]")
afc.append("[mus][vosc]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=450:makeup=1[musd]")
afc.append("[5:a]volume=-21dB,adelay=1160:all=1[taza]")
afc.append("[6:a]atrim=0.80:1.30,asetpts=PTS-STARTPTS,volume=-9dB,afade=t=out:st=0.4:d=0.1,adelay=21525:all=1[obt]")
afc.append("[7:a]atrim=30:60,asetpts=PTS-STARTPTS,volume=4dB,afade=t=in:d=0.5,afade=t=out:st=26.5:d=1.5,atrim=0:30[amb]")
afc.append("[vo][musd][taza][obt][amb]amix=inputs=5:normalize=0,atrim=0:30,aformat=sample_rates=48000:channel_layouts=stereo[mix]")
ain = ["-i",VO,"-i",VO,"-i",VO,"-i",VO,"-i",A+"musica/musica_piano_guitarra_32s.mp3",
       "-i",A+"efectos/sfx_taza_mesa.mp3","-i",A+"efectos/sfx_obturador.mp3","-i",A+"efectos/sfx_ambiente_salon.mp3"]
run(["ffmpeg","-y","-v","error",*ain,"-filter_complex",";".join(afc),"-map","[mix]","-c:a","pcm_s24le",T+"b_mezcla_previa.wav"])
p = subprocess.run(["ffmpeg","-v","info","-nostats","-i",T+"b_mezcla_previa.wav","-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j = json.loads(p[p.rindex("{"):p.rindex("}")+1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
run(["ffmpeg","-y","-v","error","-i",T+"b_mezcla_previa.wav","-af",ln+",aresample=48000","-c:a","pcm_s24le",T+"b_mezcla_final.wav"])

# ---------- final ----------
run(["ffmpeg","-y","-v","error","-i",T+"b_video_mudo.mp4","-i",T+"b_mezcla_final.wav","-map","0:v","-map","1:a",
     "-c:v","copy","-c:a","aac","-b:a","256k","-ar","48000","-shortest","-movflags","+faststart",
     R+"07_entrega/Santalucia_Asistente_Proteccion_Hogar_30s_16x9_1080p_opcionB.mp4"])
print("OK")
