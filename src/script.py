"""
script.py
Convierte las historias top en un guion de locución (~430 palabras ≈ 3 min)
y en "escenas" (una por noticia) para sincronizar imágenes.
Soporta Gemini (free tier) o Groq (free).
"""

import os
import re
import json
import requests

GEMINI_URL = ("https://generativelanguage.googleapis.com/v1beta/"
              "models/{model}:generateContent?key={key}")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def _prompt(stories, palabras, idioma):
    lista = "\n".join(f"- {s['title']}" for s in stories)
    return f"""Eres un guionista de vídeos virales de noticias para YouTube en {idioma}.
Escribe el GUION DE LOCUCIÓN de un vídeo resumen de unas {palabras} palabras (máx. 3 minutos).

Noticias a cubrir (de más a menos viral):
{lista}

Requisitos:
- Empieza con un gancho de 1 frase muy potente.
- Una sección por noticia: explica el qué, por qué importa y un dato concreto. 2-4 frases.
- Tono dinámico, claro y neutral. Reescribe los hechos con TUS palabras (no copies titulares).
- Termina con una llamada a la acción para suscribirse.
- NO inventes datos que no sean de dominio público. Si dudas de una cifra, sé genérico.

Devuelve SOLO un JSON válido, sin markdown, con esta forma exacta:
{{"escenas": [{{"texto": "...", "keywords": "2-3 palabras clave en inglés para buscar imagen"}}]}}
La primera escena es el gancho y la última la llamada a la acción."""


def _call_gemini(prompt, model, key):
    url = GEMINI_URL.format(model=model, key=key)
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.8, "maxOutputTokens": 2048}}
    r = requests.post(url, json=body, timeout=90)
    r.raise_for_status()
    data = r.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _call_groq(prompt, model, key):
    headers = {"Authorization": f"Bearer {key}"}
    body = {"model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.8}
    r = requests.post(GROQ_URL, headers=headers, json=body, timeout=90)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def _parse_json(text):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if m:
        text = m.group(0)
    return json.loads(text)


def generar_guion(stories, cfg):
    palabras = cfg["video"]["palabras_objetivo"]
    idioma = cfg.get("idioma", "es")
    llm = cfg["llm"]
    prompt = _prompt(stories, palabras, idioma)

    if llm["proveedor"] == "gemini":
        key = os.environ["GEMINI_API_KEY"]
        raw = _call_gemini(prompt, llm["modelo_gemini"], key)
    elif llm["proveedor"] == "groq":
        key = os.environ["GROQ_API_KEY"]
        raw = _call_groq(prompt, llm["modelo_groq"], key)
    else:
        raise ValueError(f"Proveedor LLM no soportado: {llm['proveedor']}")

    parsed = _parse_json(raw)
    escenas = parsed["escenas"]
    texto_completo = " ".join(e["texto"].strip() for e in escenas)
    print(f"[script] Guion generado: {len(texto_completo.split())} palabras, "
          f"{len(escenas)} escenas")
    return texto_completo, escenas
