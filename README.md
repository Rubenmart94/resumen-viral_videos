# 🎬 Resumen Viral Semanal (100% gratis, 100% automático)

Genera **cada viernes** un vídeo (≈3 min) con las noticias más virales de la semana,
lo locuta con voz IA, le pone subtítulos y lo **sube solo a YouTube** en **16:9 y Short 9:16**.
Rota entre **Deportes → Mundo → Tecnología** según el número de semana.

Todo el stack es gratuito. La orquestación es **GitHub Actions** (cron), así que no necesitas
servidor ni dejar el ordenador encendido.

---

## 🧩 Cómo funciona

```
GitHub Actions (cron viernes)
  └─ src/main.py
       1. news.py      → GDELT + Google News RSS  → puntúa por nº de fuentes (viralidad)
       2. script.py    → guion ~430 palabras (Gemini o Groq)
       3. tts.py       → voz neuronal española (edge-tts)
       4. images.py    → imágenes libres (Pexels / Pixabay)
       5. subtitles.py → subtítulos sincronizados (faster-whisper)
       6. video.py     → FFmpeg: Ken Burns + subs + música → 16:9 y 9:16
       7. youtube.py   → sube ambos formatos (Data API v3)
```

La gestión de "qué se sube" está en **`config.json`**: orden de rotación, nº de noticias,
voz, formatos y privacidad. Edítalo cuando quieras.

---

## 🔑 Claves que necesitas (todas gratis)

| Servicio | Para qué | Free tier | Secret |
|---|---|---|---|
| **Gemini API** *(o Groq)* | guion | gratis | `GEMINI_API_KEY` / `GROQ_API_KEY` |
| **Pexels** | imágenes | gratis | `PEXELS_API_KEY` |
| **Pixabay** *(opcional)* | imágenes de respaldo | gratis | `PIXABAY_API_KEY` |
| **YouTube Data API v3** | subir vídeo | gratis (10.000 u/día; subir = 100 u) | `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` |

---

## 🚀 Instalación paso a paso

### 1. Sube el proyecto a un repo de GitHub
Repo **público** = minutos de Actions ilimitados. Privado = 2.000 min/mes (de sobra).

### 2. Consigue las claves de IA e imágenes
- **Gemini:** https://aistudio.google.com/apikey → "Create API key".
- **Groq** (alternativa): https://console.groq.com/keys
- **Pexels:** https://www.pexels.com/api/ → regístrate → copia la API key.
- **Pixabay** (opcional): https://pixabay.com/api/docs/

### 3. Autoriza YouTube (una sola vez, en tu PC)
1. https://console.cloud.google.com → crea proyecto → habilita **YouTube Data API v3**.
2. Pantalla de consentimiento OAuth (**Externo**) → añádete como **usuario de prueba**.
3. **Credenciales → ID de cliente OAuth → App de escritorio** → descarga el JSON
   como `client_secret.json` junto a `get_token.py`.
4. En tu PC:
   ```bash
   pip install google-auth-oauthlib
   python get_token.py
   ```
   Autoriza en el navegador y copia los 3 valores que imprime.

### 4. Mete los secrets en GitHub
Repo → **Settings → Secrets and variables → Actions → New repository secret**.
Añade: `GEMINI_API_KEY` (o `GROQ_API_KEY`), `PEXELS_API_KEY`, `YT_CLIENT_ID`,
`YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

### 5. (Opcional) Música de fondo
Coloca un MP3 libre de derechos en `assets/music.mp3`. Si no existe, el vídeo va solo con voz.

### 6. Prueba sin esperar al viernes
Pestaña **Actions → "Resumen viral semanal" → Run workflow**. Verás los logs y, en
"Artifacts", los `.mp4` generados aunque la subida falle.

---

## ⚠️ Tres cosas importantes (léelas)

1. **YouTube fuerza privado hasta verificar el proyecto.** Los vídeos subidos por API
   desde un proyecto **sin auditar** quedan en **privado**. Por eso `privacy_status` viene
   en `"private"`. Cuando pases la verificación de la API en Google Cloud, cámbialo a
   `"public"` en `config.json`. Mientras tanto puedes usar `"unlisted"` y compartir el enlace.

2. **Copyright.** El sistema usa **solo imágenes libres** (Pexels/Pixabay) y el guion lo
   **reescribe la IA con sus palabras**. Los *hechos* de una noticia no tienen derechos,
   pero las **imágenes/vídeos de las agencias sí** → no metas metraje de telediarios.

3. **Política de YouTube sobre contenido automatizado.** Para que el canal sea sano (y
   monetizable a futuro) aporta valor: buen guion, edición cuidada, miniaturas. El contenido
   "en masa" sin valor añadido puede penalizarse. Ojo también: el free tier de **GNews**
   prohíbe uso comercial (por eso aquí se usa GDELT + Google News RSS, que sí valen).

---

## 🛠️ Personalización rápida (`config.json`)

- `categorias_rotacion`: orden y categorías activas.
- `video.voz`: `es-ES-AlvaroNeural`, `es-ES-ElviraNeural`, `es-MX-JorgeNeural`…
- `video.formatos`: `["16:9", "9:16"]` (quita uno si solo quieres uno).
- `video.n_noticias` / `palabras_objetivo`: duración del vídeo.
- `llm.proveedor`: `"gemini"` o `"groq"`.
- `youtube.privacy_status`: `"private"` / `"unlisted"` / `"public"`.

---

## 💸 Coste

**0 €.** GitHub Actions, GDELT, Google News RSS, edge-tts, faster-whisper y FFmpeg son
gratis; Gemini/Groq/Pexels tienen free tier de sobra para 1 vídeo semanal; subir a YouTube
gasta 100 de las 10.000 unidades diarias gratuitas.
