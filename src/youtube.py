"""
youtube.py
Sube el vídeo a YouTube con la Data API v3 usando un refresh token
(generado UNA vez con get_token.py) para que funcione sin navegador en CI.

Coste de cuota: videos.insert = 100 unidades (desde dic-2025). Con 10.000/día
caben de sobra 2 vídeos/semana (16:9 + Short).
NOTA: si el proyecto de Google Cloud no está verificado, YouTube fuerza el vídeo
a 'private' hasta pasar la auditoría de la API.
"""

import os
import google.oauth2.credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _cliente():
    creds = google.oauth2.credentials.Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds)


def subir(ruta, titulo, descripcion, tags, category_id="25",
          privacy="private", made_for_kids=False, es_short=False):
    youtube = _cliente()
    if es_short and "#Shorts" not in titulo:
        titulo = f"{titulo} #Shorts"
        descripcion = f"{descripcion}\n\n#Shorts"

    body = {
        "snippet": {
            "title": titulo[:100],
            "description": descripcion[:4900],
            "tags": tags[:30],
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": made_for_kids,
        },
    }
    media = MediaFileUpload(ruta, chunksize=-1, resumable=True,
                            mimetype="video/*")
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    print(f"[youtube] Subiendo: {os.path.basename(ruta)}")
    response = None
    while response is None:
        status, response = req.next_chunk()
        if status:
            print(f"  ... {int(status.progress() * 100)}%")
    vid = response["id"]
    print(f"[youtube] Publicado: https://youtu.be/{vid}  (privacidad: {privacy})")
    return vid
