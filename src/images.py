"""
images.py
Descarga imágenes libres de derechos para cada escena.
Usa Pexels (clave gratuita). Fallback: Pixabay, y por último un fondo de color.
IMPORTANTE: solo bancos de imágenes libres -> evita strikes de copyright.
"""

import os
import subprocess
import requests

PEXELS_URL = "https://api.pexels.com/v1/search"
PIXABAY_URL = "https://pixabay.com/api/"
UA = {"User-Agent": "ViralNewsBot/1.0"}

COLORES = ["0a0a23", "1a1a2e", "16213e", "0f3460", "1b1b2f"]


def _descargar(url, destino):
    r = requests.get(url, headers=UA, timeout=40)
    r.raise_for_status()
    with open(destino, "wb") as f:
        f.write(r.content)


def _pexels(keywords, destino, orientacion):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return False
    try:
        r = requests.get(PEXELS_URL,
                         headers={"Authorization": key},
                         params={"query": keywords, "per_page": 5,
                                 "orientation": orientacion},
                         timeout=30)
        r.raise_for_status()
        fotos = r.json().get("photos", [])
        if not fotos:
            return False
        _descargar(fotos[0]["src"]["large2x"], destino)
        return True
    except Exception as e:
        print(f"[images] Pexels falló para '{keywords}': {e}")
        return False


def _pixabay(keywords, destino, orientacion):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return False
    try:
        r = requests.get(PIXABAY_URL,
                         params={"key": key, "q": keywords, "per_page": 5,
                                 "image_type": "photo",
                                 "orientation": "horizontal" if orientacion == "landscape" else "vertical"},
                         timeout=30)
        r.raise_for_status()
        hits = r.json().get("hits", [])
        if not hits:
            return False
        _descargar(hits[0]["largeImageURL"], destino)
        return True
    except Exception as e:
        print(f"[images] Pixabay falló para '{keywords}': {e}")
        return False


def _fondo_color(destino, idx, w=1920, h=1080):
    color = COLORES[idx % len(COLORES)]
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x{color}:s={w}x{h}",
         "-frames:v", "1", destino],
        capture_output=True)


def obtener_imagenes(escenas, carpeta="imgs", orientacion="landscape"):
    os.makedirs(carpeta, exist_ok=True)
    rutas = []
    for i, esc in enumerate(escenas):
        destino = os.path.join(carpeta, f"img_{i:02d}.jpg")
        kw = esc.get("keywords", "news")
        ok = _pexels(kw, destino, orientacion) or _pixabay(kw, destino, orientacion)
        if not ok:
            png = os.path.join(carpeta, f"img_{i:02d}.png")
            _fondo_color(png, i)
            destino = png
        rutas.append(destino)
        print(f"[images] escena {i}: {os.path.basename(destino)}  ({kw})")
    return rutas
