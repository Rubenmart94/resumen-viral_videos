"""
subtitles.py
- Transcribe el audio con faster-whisper para obtener subtítulos sincronizados (.srt).
- Calcula la duración de cada escena (para sincronizar el cambio de imagen),
  repartiendo la duración real del audio en proporción a las palabras de cada escena.
"""

import subprocess
from faster_whisper import WhisperModel


def duracion_audio(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True)
    return float(out.stdout.strip())


def _fmt(t):
    h = int(t // 3600); m = int((t % 3600) // 60)
    s = int(t % 60); ms = int((t - int(t)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def generar_srt(audio_path, modelo="base", salida="subs.srt", idioma="es"):
    """Subtítulos en bloques cortos (estilo viral) a partir de timestamps de palabra."""
    model = WhisperModel(modelo, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, language=idioma, word_timestamps=True)

    lineas, idx = [], 1
    buffer, t_ini = [], None
    seg = None  # por si no hay segmentos
    MAX_PAL = 5  # palabras por subtítulo (lectura ágil)

    def volcar(t_fin):
        nonlocal idx
        if not buffer:
            return
        texto = " ".join(buffer)
        lineas.append(f"{idx}\n{_fmt(t_ini)} --> {_fmt(t_fin)}\n{texto}\n")
        idx += 1

    for seg in segments:
        for w in (seg.words or []):
            if t_ini is None:
                t_ini = w.start
            buffer.append(w.word.strip())
            if len(buffer) >= MAX_PAL:
                volcar(w.end)
                buffer, t_ini = [], None
    if buffer and seg is not None:
        volcar(seg.end)

    with open(salida, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    print(f"[subs] {salida} generado ({idx-1} subtítulos)")
    return salida


def duraciones_por_escena(escenas, dur_total):
    """Reparte dur_total entre escenas según nº de palabras de cada texto."""
    pesos = [max(1, len(e["texto"].split())) for e in escenas]
    total = sum(pesos)
    return [dur_total * p / total for p in pesos]
