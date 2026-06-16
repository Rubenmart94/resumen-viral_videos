"""
tts.py
Locución con edge-tts (Microsoft Edge Neural TTS): gratis, sin clave.
Voces en español: es-ES-AlvaroNeural, es-ES-ElviraNeural, es-MX-JorgeNeural, ...
"""

import asyncio
import edge_tts


async def _synth(texto, voz, salida):
    communicate = edge_tts.Communicate(texto, voz, rate="+6%")
    await communicate.save(salida)


def generar_audio(texto, voz, salida="voz.mp3"):
    asyncio.run(_synth(texto, voz, salida))
    print(f"[tts] Audio generado: {salida}")
    return salida
