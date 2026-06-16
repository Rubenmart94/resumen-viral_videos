"""
news.py
Recopila las noticias más virales de la semana.

Estrategia robusta y a prueba de fallos:
  - FUENTE PRINCIPAL: Google News RSS por categoría e idioma (ya viene ordenado
    por relevancia y EN ESPAÑOL). La posición en la lista marca la importancia.
  - REFUERZO OPCIONAL: GDELT Project (gratis, mundial) SOLO sube la puntuación de
    las noticias que ya tenemos, premiando las que cubren muchas fuentes. Si GDELT
    falla o no encuentra nada, el sistema sigue funcionando igual.
"""

import re
import html
import datetime as dt
from difflib import SequenceMatcher

import requests
import feedparser

GDELT_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
GNEWS_TOPIC_RSS = (
    "https://news.google.com/rss/headlines/section/topic/{topic}"
    "?hl={lang}-ES&gl=ES&ceid=ES:{lang}"
)
UA = {"User-Agent": "Mozilla/5.0 (compatible; ViralNewsBot/1.0)"}


def _clean(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _google_news(topic: str, lang: str):
    """Lista ordenada de noticias en español. La posición = importancia."""
    url = GNEWS_TOPIC_RSS.format(topic=topic, lang=lang)
    feed = feedparser.parse(url, request_headers=UA)
    historias = []
    for pos, entry in enumerate(feed.entries):
        title = _clean(entry.get("title", ""))
        source = "google-news"
        if " - " in title:
            title, source = title.rsplit(" - ", 1)
            title = title.strip()
        if len(title) < 15:
            continue
        historias.append({
            "title": title,
            "url": entry.get("link", ""),
            "source": source.strip(),
            "pos": pos,
            "score": 0.0,
        })
    return historias


def _gdelt_titulos(query: str):
    """Devuelve títulos virales globales (mejor esfuerzo). Nunca lanza error."""
    params = {"query": query, "mode": "ArtList", "maxrecords": 75,
              "timespan": "1w", "sort": "hybridrel", "format": "json"}
    try:
        r = requests.get(GDELT_URL, params=params, headers=UA, timeout=30)
        r.raise_for_status()
        arts = r.json().get("articles", [])
        return [_clean(a.get("title", "")) for a in arts if a.get("title")]
    except Exception as e:
        print(f"[news] GDELT no disponible ({e}); uso solo Google News")
        return []


def _dedup(historias, umbral=0.75):
    """Quita duplicados quedándose con el de mejor posición."""
    out = []
    for h in historias:
        dup = next((o for o in out if _similar(h["title"], o["title"]) >= umbral), None)
        if dup:
            dup["pos"] = min(dup["pos"], h["pos"])
        else:
            out.append(h)
    return out


def get_top_stories(cat_cfg: dict, lang: str, n: int = 5):
    print(f"[news] Buscando lo más viral de: {cat_cfg.get('titulo')}")
    historias = _google_news(cat_cfg.get("google_news_topic", "WORLD"), lang)
    if not historias:
        raise RuntimeError("Google News no devolvió noticias (revisa conexión/topic).")
    historias = _dedup(historias)

    # Puntuación base: cuanto antes aparece, más importante.
    total = len(historias)
    for h in historias:
        h["score"] = float(total - h["pos"])

    # Refuerzo de viralidad con GDELT (suma puntos a las que ya tenemos).
    titulares_globales = _gdelt_titulos(cat_cfg.get("gdelt_query", ""))
    for h in historias:
        coincidencias = sum(1 for t in titulares_globales if _similar(h["title"], t) >= 0.5)
        if coincidencias:
            h["score"] += min(coincidencias, 5) * 2.0  # bonus por cobertura global

    historias.sort(key=lambda h: h["score"], reverse=True)
    top = historias[:n]
    for i, s in enumerate(top, 1):
        print(f"  {i}. (score {s['score']:.0f}) {s['title'][:80]}")
    return top


def semana_iso() -> str:
    iso = dt.date.today().isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"
