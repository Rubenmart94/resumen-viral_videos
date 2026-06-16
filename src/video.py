"""
video.py
Ensambla el vídeo final con FFmpeg:
  imágenes con efecto Ken Burns -> concatenadas -> voz (+ música opcional) -> subtítulos quemados.
Genera el formato indicado (16:9 = 1920x1080  o  9:16 = 1080x1920).
"""

import os
import subprocess

RES = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
}

# Estilo de subtítulos (ASS). Más grande en vertical.
def _estilo(orientacion):
    if orientacion == "9:16":
        return ("FontName=Arial,FontSize=16,Bold=1,PrimaryColour=&H00FFFFFF,"
                "OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=1,"
                "Alignment=2,MarginV=220")
    return ("FontName=Arial,FontSize=12,Bold=1,PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=1,"
            "Alignment=2,MarginV=70")


def _filtro_kenburns(idx, w, h, dur):
    frames = max(1, round(dur * 30))
    return (f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1,"
            f"zoompan=z='min(zoom+0.0009,1.25)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={w}x{h}:fps=30[v{idx}]")


def montar(formato, imagenes, duraciones, voz_mp3, srt, salida,
           musica=None, musica_vol=0.10):
    w, h = RES[formato]
    orient = formato
    n = len(imagenes)

    cmd = ["ffmpeg", "-y"]
    for img in imagenes:
        cmd += ["-loop", "1", "-i", img]          # entradas 0..n-1 = imágenes
    cmd += ["-i", voz_mp3]                          # entrada n = voz
    idx_voz = n
    idx_musica = None
    if musica and os.path.exists(musica):
        cmd += ["-stream_loop", "-1", "-i", musica]  # entrada n+1 = música
        idx_musica = n + 1

    # --- vídeo ---
    fpartes = [_filtro_kenburns(i, w, h, duraciones[i]) for i in range(n)]
    concat_in = "".join(f"[v{i}]" for i in range(n))
    fpartes.append(f"{concat_in}concat=n={n}:v=1:a=0[vcat]")
    srt_esc = srt.replace(":", r"\:").replace("'", r"\'")
    fpartes.append(f"[vcat]subtitles='{srt_esc}':force_style='{_estilo(orient)}'[vout]")

    # --- audio ---
    if idx_musica is not None:
        fpartes.append(f"[{idx_musica}:a]volume={musica_vol}[mlow]")
        fpartes.append(f"[{idx_voz}:a][mlow]amix=inputs=2:duration=first:"
                       f"dropout_transition=2[aout]")
        amap = "[aout]"
    else:
        amap = f"{idx_voz}:a"

    cmd += ["-filter_complex", ";".join(fpartes),
            "-map", "[vout]", "-map", amap,
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", salida]

    print(f"[video] Renderizando {formato} -> {salida}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stderr[-2000:])
        raise RuntimeError(f"FFmpeg falló en formato {formato}")
    print(f"[video] OK: {salida}")
    return salida
