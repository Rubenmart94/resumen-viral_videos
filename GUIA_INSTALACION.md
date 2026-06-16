# 📘 GUÍA PASO A PASO (para empezar de cero)

No necesitas saber programar: vas a **crear cuentas, copiar claves y pegarlas**.
Hazlo con calma. La parte 4 (YouTube) es la más larga; ve despacio ahí.

Tiempo total: ~30-45 min la primera vez. Después, el bot funciona solo cada viernes.

---

## ✅ Lo que vas a montar
Un robot en GitHub que **cada viernes** crea un vídeo resumen de noticias virales
(rotando Deportes → Mundo → Tecnología), en 16:9 y en Short 9:16, y lo sube a tu YouTube.

Vas a necesitar 3 cuentas gratuitas: **GitHub**, **Google Cloud** (para YouTube) y
**Google AI Studio** (para la IA del guion). Y opcional: **Pexels** (imágenes).

---

## FASE 1 — Subir el proyecto a GitHub

1. Crea una cuenta en https://github.com (si no tienes).
2. Arriba a la derecha: **+ → New repository**.
3. Nombre: `resumen-viral` · marca **Public** (Actions ilimitado gratis) · **Create repository**.
4. En la página del repo, pulsa **uploading an existing file**.
5. **Descomprime** el zip que te he dado y **arrastra TODAS las carpetas y archivos**
   (`src`, `.github`, `config.json`, etc.) a la ventana del navegador.
   - ⚠️ Importante: que se suba la carpeta `.github` (contiene el "reloj" del viernes).
6. Abajo pulsa **Commit changes**.

> Si la carpeta `.github` no aparece al arrastrar, créala a mano:
> **Add file → Create new file**, escribe `.github/workflows/weekly.yml` y pega dentro
> el contenido del archivo `weekly.yml` del zip.

---

## FASE 2 — Clave de la IA (guion) · Google AI Studio

1. Entra en https://aistudio.google.com/apikey con tu cuenta de Google.
2. Pulsa **Create API key** → **Create API key in new project**.
3. Copia la clave larga que aparece (empieza por `AIza...`). Guárdala un momento en un bloc de notas.

> Es gratis. El modelo por defecto del proyecto es `gemini-2.5-flash`. Si algún día
> diera error "model not found", entra en `config.json` y cambia `modelo_gemini` por
> otro modelo Flash disponible (p. ej. `gemini-2.5-flash-lite`).

---

## FASE 3 — Clave de imágenes · Pexels (opcional pero recomendado)

1. Entra en https://www.pexels.com/api/ → **Get Started** → regístrate.
2. Copia tu **API Key**. Guárdala en el bloc de notas.

> Si te la saltas, el vídeo se hará igual pero con fondos de color en vez de fotos.

---

## FASE 4 — Autorizar tu canal de YouTube (la parte clave)

Esto se hace **una sola vez** y desde **tu ordenador** (no en GitHub).

### 4A. Crear el proyecto y activar la API
1. Entra en https://console.cloud.google.com con tu cuenta de Google.
2. Arriba, en el selector de proyectos, **New Project** → nombre `resumen-viral` → **Create**.
3. Asegúrate de tenerlo seleccionado (arriba).
4. Busca arriba "**YouTube Data API v3**" → ábrela → **Enable / Habilitar**.

### 4B. Pantalla de consentimiento
1. Menú ☰ → **APIs y servicios → Pantalla de consentimiento de OAuth**.
2. Tipo de usuario: **Externo** → **Crear**.
3. Rellena solo lo obligatorio (nombre de la app: `resumen-viral`, tu correo) → guarda y continúa.
4. En **Usuarios de prueba** → **Add users** → **añade tu propio correo de Gmail** → guarda.

### 4C. Crear las credenciales
1. **APIs y servicios → Credenciales → Crear credenciales → ID de cliente de OAuth**.
2. Tipo de aplicación: **App de escritorio** → **Crear**.
3. Pulsa **Descargar JSON**. Renómbralo a **`client_secret.json`**.

### 4D. Obtener el "refresh token" (en tu PC)
Necesitas Python instalado (https://www.python.org/downloads/ → marca "Add to PATH").
1. Pon `client_secret.json` y el archivo `get_token.py` (del zip) en la misma carpeta.
2. Abre una terminal en esa carpeta y ejecuta:
   ```bash
   pip install google-auth-oauthlib
   python get_token.py
   ```
3. Se abrirá el navegador. Elige tu cuenta. Verás un aviso de "app no verificada":
   pulsa **Configuración avanzada → Ir a resumen-viral (no seguro)** y **Permitir**.
4. La terminal imprimirá 3 líneas: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
   Cópialas al bloc de notas.

---

## FASE 5 — Pegar todas las claves en GitHub (Secrets)

1. En tu repo de GitHub: **Settings → Secrets and variables → Actions**.
2. Pulsa **New repository secret** y crea uno por cada fila (Name exacto, Value = tu clave):

| Name | Value |
|---|---|
| `GEMINI_API_KEY` | la de AI Studio (Fase 2) |
| `PEXELS_API_KEY` | la de Pexels (Fase 3) — si la tienes |
| `YT_CLIENT_ID` | de la Fase 4D |
| `YT_CLIENT_SECRET` | de la Fase 4D |
| `YT_REFRESH_TOKEN` | de la Fase 4D |

> Los Secrets son privados y cifrados. Nadie (ni tú) los vuelve a ver enteros.

---

## FASE 6 — Probar AHORA (sin esperar al viernes)

1. En tu repo: pestaña **Actions**.
2. Si te pide habilitar workflows, pulsa el botón verde para activarlos.
3. Elige **"Resumen viral semanal"** (lista de la izquierda) → **Run workflow** → **Run workflow**.
4. Pulsa la ejecución que aparece para ver los logs en directo (tarda unos 5-10 min).
5. Al terminar, en esa misma página, en **Artifacts**, podrás descargar los `.mp4`
   para comprobar el resultado.

Cuando el log diga `Publicado: https://youtu.be/...`, ¡ya está en tu canal!

---

## 🔓 Importante sobre la privacidad de los vídeos

Los primeros vídeos saldrán en **privado**: YouTube obliga a ello hasta que tu proyecto
de la API pase una auditoría. Tienes dos caminos:

- **Rápido:** en `config.json` pon `"privacy_status": "unlisted"` (no listado). Así no
  salen en búsquedas pero puedes compartir el enlace y verlos.
- **Definitivo:** solicita la verificación/auditoría de la API en Google Cloud
  (Pantalla de consentimiento → "Publicar app" y verificación). Cuando la tengas,
  cambia a `"public"` y los vídeos se publicarán públicos automáticamente.

Para cambiar `config.json` en GitHub: ábrelo en el repo → icono del lápiz ✏️ →
edita el valor → **Commit changes**.

---

## 🛠️ Si algo falla, mira el log de Actions

- **`401 / invalid_grant`** en YouTube → el refresh token caduca si no se usa en mucho
  tiempo o si revocas permisos. Repite la Fase 4D y actualiza el secret.
- **`model not found`** → cambia `modelo_gemini` en `config.json` (Fase 2, nota).
- **`Google News no devolvió noticias`** → reintenta; suele ser un fallo puntual de red.
- **El vídeo sale sin fotos** → falta `PEXELS_API_KEY` o agotaste su límite por hora.

---

## ⏰ ¿A qué hora se ejecuta?

Cada **viernes a las 08:00 UTC** (sobre las 09:00-10:00 en España peninsular).
Para cambiarlo, edita la línea `cron` en `.github/workflows/weekly.yml`
(la hora va en UTC).
