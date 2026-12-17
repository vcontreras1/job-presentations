import subprocess, json, os
R = "/home/user/job-presentations/santalucia-anuncio/"
T = R + "06_montaje/tmp/"
S = os.path.dirname(os.path.abspath(__file__)) + "/"
def run(cmd):
    subprocess.run(cmd, check=True)

GRADE = ("eq=contrast=1.03:saturation=0.96,"
         "colorbalance=rs=0.015:bs=-0.02:rm=0.01:bm=-0.015,"
         "noise=alls=4:allf=t")
NORM = "scale=1920:1080:flags=lanczos,fps=25,format=rgb24,setsar=1"

# ---------- tramo app: grabación con las fotos del salón del anuncio, a 482×1048 ----------
# (tramo_app.py ... app_full.mkv 884 1920  →  fotos_app.py ... app_full_fotos.mkv)
run(["ffmpeg","-y","-v","error","-i",T+"app_full_fotos.mkv","-vf","scale=482:1048:flags=lanczos,format=rgb24,setsar=1",
     "-c:v","ffv1","-pix_fmt","rgb24",T+"app_vertical.mkv"])

# ---------- cartela: fondo con el último fotograma del plano 4 ----------
run(["ffmpeg","-y","-v","error","-sseof","-0.1","-i",R+"04_clips/clip4_sofa_taza_magi2.mp4","-frames:v","1",T+"ultimo_clip4.png"])
run(["python3",S+"cartela.py",T+"ultimo_clip4.png",T+"cartela_fondo.png",T+"cartela_texto.png"])

# ---------- vídeo ----------
fc = []
fc.append(f"[0:v]trim=start=0.30:end=3.80,setpts=PTS-STARTPTS,{NORM},{GRADE}[v1]")
fc.append(f"[1:v]trim=start=0.20:end=3.70,setpts=PTS-STARTPTS,{NORM},{GRADE}[v2]")
fc.append(f"[2:v]trim=start=0.20:end=3.20,setpts=PTS-STARTPTS,{NORM},{GRADE},"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.12:t=fill:enable='between(t,2.87,2.91)',"
          "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.25:t=fill:enable='gte(t,2.91)'[v3]")
# tramo app: fondo + grabación con esquinas redondeadas (sin tocar la interfaz)
fc.append("[4:v]trim=end_frame=250,setpts=PTS-STARTPTS,format=rgba[ap];[5:v]format=gray[mk];[ap][mk]alphamerge[apm];"
          "[3:v]fps=25,format=rgb24[fbg];[fbg][apm]overlay=719:16:shortest=1,format=rgb24,setsar=1[vapp]")
fc.append(f"[6:v]trim=start=0:end=7.0,setpts=PTS-STARTPTS,{NORM},{GRADE}[v4]")
fc.append("[7:v]fps=25,format=rgba[cbg];[8:v]fps=25,format=rgba[ctx];[cbg][ctx]overlay=0:0,format=rgb24,"
          "trim=end=3.3,setpts=PTS-STARTPTS,setsar=1[card]")
fc.append("[v4][card]xfade=transition=fade:duration=0.3:offset=6.7[v45]")
fc.append("[v1][v2][v3][vapp][v45]concat=n=5:v=1:a=0,"
          "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]")
inputs = ["-i",R+"04_clips/clip1a_taza_magi2.mp4",
          "-i",R+"04_clips/clip1b_salon_pov_magi2.mp4",
          "-i",R+"04_clips/clip2_espalda_movil_magi2.mp4",
          "-loop","1","-t","10","-i",T+"fondo_app.png",
          "-i",T+"app_vertical.mkv",
          "-loop","1","-t","10","-i",T+"mascara_movil.png",
          "-i",R+"04_clips/clip4_sofa_taza_magi2.mp4",
          "-loop","1","-t","3.3","-i",T+"cartela_fondo.png",
          "-loop","1","-t","3.3","-i",T+"cartela_texto.png"]
run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",";".join(fc),"-map","[vout]",
     "-c:v","libx264","-preset","slow","-crf","17","-r","25",
     "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv",
     T+"video_mudo.mp4"])

# ---------- audio ----------
A = R + "05_audio/"
VO = A + "voz/locucion_lulu_completa.mp3"
afc = []
# frases de la locución, sin cambiar ni una palabra; solo se colocan en el tiempo
afc.append("[0:a]atrim=0:2.95,asetpts=PTS-STARTPTS,afade=t=out:st=2.93:d=0.02,adelay=1350:all=1[s1]")
afc.append("[1:a]atrim=2.95:10.075,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=7.105:d=0.02,adelay=6650:all=1[s2]")
afc.append("[2:a]atrim=start=10.075,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,adelay=20250:all=1[s3]")
afc.append("[s1][s2][s3]amix=inputs=3:normalize=0,apad=whole_dur=30,asplit=2[vo][vosc]")
# música bajo la voz (ducking)
afc.append("[3:a]atrim=0:30,asetpts=PTS-STARTPTS,volume=-16dB,afade=t=in:d=1.0,afade=t=out:st=28.3:d=1.7[mus]")
afc.append("[mus][vosc]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=450:makeup=1[musd]")
# efectos
afc.append("[4:a]volume=-21dB,adelay=1100:all=1[taza]")
afc.append("[5:a]atrim=0.80:1.30,asetpts=PTS-STARTPTS,volume=-9dB,afade=t=out:st=0.4:d=0.1,adelay=9950:all=1[obt]")
afc.append("[6:a]atrim=30:60,asetpts=PTS-STARTPTS,volume=4dB,afade=t=in:d=0.5,afade=t=out:st=26.5:d=1.5,atrim=0:30[amb]")
afc.append("[vo][musd][taza][obt][amb]amix=inputs=5:normalize=0,atrim=0:30,aformat=sample_rates=48000:channel_layouts=stereo[mix]")
ain = ["-i",VO,"-i",VO,"-i",VO,"-i",A+"musica/musica_piano_guitarra_32s.mp3",
       "-i",A+"efectos/sfx_taza_mesa.mp3","-i",A+"efectos/sfx_obturador.mp3","-i",A+"efectos/sfx_ambiente_salon.mp3"]
run(["ffmpeg","-y","-v","error",*ain,"-filter_complex",";".join(afc),"-map","[mix]","-c:a","pcm_s24le",T+"mezcla_previa.wav"])
# loudnorm a -14 LUFS en dos pasadas
p = subprocess.run(["ffmpeg","-v","info","-nostats","-i",T+"mezcla_previa.wav","-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j = json.loads(p[p.rindex("{"):p.rindex("}")+1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
run(["ffmpeg","-y","-v","error","-i",T+"mezcla_previa.wav","-af",ln+",aresample=48000","-c:a","pcm_s24le",T+"mezcla_final.wav"])

# ---------- final ----------
os.makedirs(R+"07_entrega", exist_ok=True)
run(["ffmpeg","-y","-v","error","-i",T+"video_mudo.mp4","-i",T+"mezcla_final.wav","-map","0:v","-map","1:a",
     "-c:v","copy","-c:a","aac","-b:a","256k","-ar","48000","-shortest","-movflags","+faststart",
     R+"07_entrega/Santalucia_Asistente_Proteccion_Hogar_30s_16x9_1080p.mp4"])
print("OK")
