import os
import sys
import time

import requests

BASE = "https://graph.instagram.com"
VIDEO_URL = os.environ.get("VIDEO_URL", "")
CAPTION = os.environ.get("CAPTION", "")

# Idioma del reel que se va a publicar (lo escribe generar.py)
IDIOMA = os.environ.get("IDIOMA", "").strip().lower()
if not IDIOMA:
    try:
        IDIOMA = open("build/idioma.txt", encoding="utf-8").read().strip().lower()
    except OSError:
        IDIOMA = ""
SUFIJO = f"_{IDIOMA.upper()}" if IDIOMA else ""

# Cuenta por idioma: IG_TOKEN_ES / IG_USER_ID_ES, IG_TOKEN_EN, IG_TOKEN_FR...
# - Idioma sin token específico: solo 'es' (o desconocido) usa la cuenta principal.
# - 'en' y 'fr' SIN token propio: se omite la publicación (esa cuenta es solo español).
TOKEN_ESPECIFICO = os.environ.get(f"IG_TOKEN{SUFIJO}", "")
if TOKEN_ESPECIFICO:
    TOKEN = TOKEN_ESPECIFICO
    IG_USER_ID = os.environ.get(f"IG_USER_ID{SUFIJO}", "")
elif IDIOMA in ("", "es"):
    TOKEN = os.environ.get("IG_TOKEN", "")
    IG_USER_ID = os.environ.get("IG_USER_ID", "") or "17841444271733710"
else:
    TOKEN = ""
    IG_USER_ID = ""


def exigir(condicion, mensaje):
    if not condicion:
        print(f"ERROR: {mensaje}")
        sys.exit(1)


def refrescar_token(token):
    r = requests.get(
        f"{BASE}/refresh_access_token",
        params={"grant_type": "ig_refresh_token", "access_token": token},
        timeout=30,
    )
    if r.ok:
        nuevo = r.json().get("access_token")
        print("Token refrescado (60 días más).")
        return nuevo or token
    print(f"Aviso: no se pudo refrescar el token ({r.status_code}). Uso el actual.")
    return token


def main():
    if not TOKEN and IDIOMA in ("en", "fr"):
        print(
            f"Aviso: sin cuenta configurada para '{IDIOMA}' "
            f"(falta IG_TOKEN_{IDIOMA.upper()}). Se OMITE la publicación; "
            "la cuenta principal es solo español."
        )
        sys.exit(0)
    exigir(TOKEN, "Falta la variable IG_TOKEN")
    exigir(VIDEO_URL, "Falta la variable VIDEO_URL (HTTPS público del vídeo)")
    exigir(CAPTION, "Falta la variable CAPTION")
    if TOKEN_ESPECIFICO:
        exigir(
            IG_USER_ID,
            f"Falta IG_USER_ID{SUFIJO}: hay token para el idioma '{IDIOMA}' pero no el ID de su cuenta",
        )
    print(f"Idioma: {IDIOMA or 'desconocido'} | Cuenta IG: {IG_USER_ID}")

    token = refrescar_token(TOKEN)

    r = requests.post(
        f"{BASE}/{IG_USER_ID}/media",
        data={
            "media_type": "REELS",
            "video_url": VIDEO_URL,
            "caption": CAPTION,
            "access_token": token,
        },
        timeout=60,
    )
    if not r.ok:
        print(f"ERROR creando contenedor: {r.status_code} {r.text}")
        sys.exit(1)
    container = r.json()["id"]
    print(f"Contenedor: {container}")

    for intento in range(60):
        time.sleep(10)
        r = requests.get(
            f"{BASE}/{container}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=30,
        )
        estado = r.json().get("status_code", "?")
        print(f"Estado: {estado}")
        if estado == "FINISHED":
            break
        if estado in ("ERROR", "EXPIRED"):
            print(f"ERROR procesando el vídeo: {r.json()}")
            sys.exit(1)
    else:
        print("ERROR: timeout esperando el vídeo (10 min).")
        sys.exit(1)

    r = requests.post(
        f"{BASE}/{IG_USER_ID}/media_publish",
        data={"creation_id": container, "access_token": token},
        timeout=60,
    )
    if not r.ok:
        print(f"ERROR publicando: {r.status_code} {r.text}")
        sys.exit(1)
    print(f"¡PUBLICADO! media_id={r.json().get('id')}")


if __name__ == "__main__":
    main()
