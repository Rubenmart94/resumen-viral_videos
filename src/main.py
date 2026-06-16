"""
main.py — Orquestador del resumen viral semanal (100% automático).

Flujo:
  1. Lee config y elige la categoría de la semana (rotación por nº de semana ISO).
  2. Recopila las noticias más virales (GDELT + Google News).
  3. Genera el guion (~3 min) con LLM.
  4. Locuta con edge-tts.
  5. Descarga imágenes libres + subtítulos sincronizados (Whisper).
  6. Renderiza 16:9 y/o 9:16 con FFmpeg.
  7. Sube cada formato a YouTube.
"""

import os
import json
import datetime as dt

from news import get_top_stories, semana_iso
from script import generar_guion
from tts import generar_audio
from images import obtener_imagenes
from subtitles import generar_srt, duracion_audio, duraciones_por_escena
from video import montar
from youtube import subir

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(BASE, "work")
MUSICA = os.path.join(BASE, "assets", "music.mp3")  # opcional


def cargar_config():
    with open(os.path.join(BASE, "config.json"), encoding="utf-8") as f:
        return json.load(f)


def elegir_categoria(cfg):
    rot = cfg["categorias_rotacion"]
    semana = dt.date.today().isocalendar()[1]
    clave = rot[semana % len(rot)]
    return clave, cfg["categorias"][clave]


def descripcion_video(cat_cfg, stories, semana):
    lineas = [f"Resumen de lo más viral de la semana {semana}.", "",
              "Noticias destacadas:"]
    lineas += [f"• {s['title']}" for s in stories]
    lineas += ["", "Suscríbete para no perderte el resumen de cada viernes.",
               "", " ".join(cat_cfg.get("hashtags", []))]
    return "\n".join(lineas)


def main():
    cfg = cargar_config()
    os.makedirs(WORK, exist_ok=True)
    os.chdir(WORK)

    semana = semana_iso()
    clave, cat = elegir_categoria(cfg)
    print(f"=== Semana {semana} | categoría: {clave} ===")

    # 1-2) noticias
    stories = get_top_stories(cat, cfg.get("idioma", "es"),
                              n=cfg["video"]["n_noticias"])

    # 3) guion
    texto, escenas = generar_guion(stories, cfg)

    # 4) voz
    voz = generar_audio(texto, cfg["video"]["voz"], "voz.mp3")
    dur = duracion_audio(voz)
    print(f"[main] Duración locución: {dur:.1f}s")

    # 5) subtítulos + duraciones por escena
    srt = generar_srt(voz, cfg["whisper"]["modelo"], "subs.srt",
                      cfg.get("idioma", "es"))
    dur_escenas = duraciones_por_escena(escenas, dur)

    # 6) render por formato
    salidas = {}
    for fmt in cfg["video"]["formatos"]:
        orient = "landscape" if fmt == "16:9" else "portrait"
        imgs = obtener_imagenes(escenas, carpeta=f"imgs_{fmt.replace(':','x')}",
                                orientacion=orient)
        out = f"video_{fmt.replace(':','x')}.mp4"
        montar(fmt, imgs, dur_escenas, voz, srt, out,
               musica=MUSICA, musica_vol=cfg["video"]["musica_volumen"])
        salidas[fmt] = out

    # 7) subida
    titulo = f"{cat['titulo']} | Semana {semana}"
    desc = descripcion_video(cat, stories, semana)
    tags = cat.get("hashtags", []) + [clave, "noticias", "viral", "resumen"]
    yt = cfg["youtube"]
    for fmt, ruta in salidas.items():
        subir(ruta, titulo, desc, [t.lstrip("#") for t in tags],
              category_id=yt["category_id"], privacy=yt["privacy_status"],
              made_for_kids=yt["made_for_kids"], es_short=(fmt == "9:16"))

    print("=== Listo ===")


if __name__ == "__main__":
    main()
