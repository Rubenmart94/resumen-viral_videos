"""
get_token.py — EJECUTAR UNA SOLA VEZ EN TU ORDENADOR (no en CI).

Genera el refresh token de YouTube que luego pondrás en GitHub Secrets.

Pasos previos:
  1. Google Cloud Console -> crea proyecto -> habilita "YouTube Data API v3".
  2. Pantalla de consentimiento OAuth (tipo "Externo"); añade tu correo como usuario de prueba.
  3. Credenciales -> "ID de cliente OAuth" -> tipo "App de escritorio".
  4. Descarga el JSON y guárdalo como client_secret.json junto a este archivo.
  5. pip install google-auth-oauthlib
  6. python get_token.py   (se abrirá el navegador para autorizar)
"""

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, prompt="consent")

print("\n=== COPIA ESTO A GITHUB SECRETS ===")
print("YT_CLIENT_ID     =", creds.client_id)
print("YT_CLIENT_SECRET =", creds.client_secret)
print("YT_REFRESH_TOKEN =", creds.refresh_token)
