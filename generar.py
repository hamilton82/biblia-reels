import argparse
import asyncio
import json
import math
import os
import random
import subprocess
import sys
import wave
from datetime import date
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).parent
W, H = 1080, 1920
VOICES_ES = [
    "es-VE-SebastianNeural",
    "es-MX-JorgeNeural",
    "es-ES-AlvaroNeural",
    "es-AR-TomasNeural",
]
CTA_ES = "¿Quieres aprender más de la Biblia? Descarga Biblia gratis desde el enlace de la biografía."

# Ganchos: se ven Y se escuchan en los primeros segundos (retencion inicial)
HOOKS = [
    "Si hoy estás cansado, lee esto",
    "No es casualidad que estés viendo esto",
    "Guárdalo para cuando lo necesites",
    "El versículo que necesitabas hoy",
    "Dios tiene un mensaje para ti hoy",
    "Nadie te ha dicho esto hoy",
    "Esto cambiará tu día",
    "La promesa que habías olvidado",
    "Lee esto antes de dormir",
    "Dios no te ha abandonado",
    "Esto te dará paz ahora mismo",
    "Si tienes miedo, presta atención",
    "Jesús dijo esto y lo olvidamos",
    "Nunca dejes de creer",
    "Lee esto y respira",
    "La palabra que faltaba hoy",
    "Esto es lo que la Biblia dice de ti",
    "Párate 10 segundos y lee",
    "El consejo más valioso de la Biblia",
    "Si estás solo, mira esto",
]

# Pies de pantalla: invitan a comentar/compartir (interaccion sube el alcance)
PIES = [
    "Comenta tu versículo favorito",
    "Comparte con quien lo necesite hoy",
    "Escribe AMEN si crees en esto",
    "Síguenos: el versículo de mañana es para ti",
    "Guardalo para hoy",
    "Etiqueta a alguien que necesita esto",
]

# Configuración por idioma: versículos, voces, textos y caption
IDIOMAS = {
    "es": {
        "versos": "verses.json",
        "voces": VOICES_ES,
        "hooks": HOOKS,
        "pies": PIES,
        "cta": CTA_ES,
        "cta_titulo": "¿Quieres aprender más de la Biblia?",
        "cta_boton": "Descarga Biblia+",
        "cta_enlace": "Enlace en la biografía",
        "pregunta": "¿Cuál es tu versículo favorito? Comenta 👇",
        "descarga": "📲 Descarga Biblia+ gratis — enlace en la biografía",
        "hashtags": "#biblia #versiculo #jesus #fe #dios #palabradedios #oracion "
                    "#bibleverse #faith #christian",
    },
    "en": {
        "versos": "verses_en.json",
        "voces": [
            "en-US-GuyNeural",
            "en-US-ChristopherNeural",
            "en-US-EricNeural",
            "en-GB-OliverNeural",
        ],
        "hooks": [
            "If you're tired today, read this",
            "It's no accident you're seeing this",
            "Save this for when you need it",
            "The verse you needed today",
            "God has a message for you today",
            "Nobody has told you this today",
            "This will change your day",
            "The promise you forgot",
            "Read this before you sleep",
            "God has not abandoned you",
            "This will give you peace right now",
            "If you're afraid, pay attention",
            "Jesus said this and we forgot it",
            "Never stop believing",
            "Read this and breathe",
            "The word that was missing today",
            "This is what the Bible says about you",
            "Stop for 10 seconds and read",
            "The best advice in the Bible",
            "If you're alone, look at this",
        ],
        "pies": [
            "Comment your favorite verse",
            "Share with someone who needs it today",
            "Type AMEN if you believe this",
            "Follow us: tomorrow's verse is for you",
            "Save it for today",
            "Tag someone who needs this",
        ],
        "cta": "Do you want to learn more about the Bible? Download Bible+ for free from the link in our bio.",
        "cta_titulo": "Do you want to learn more about the Bible?",
        "cta_boton": "Download Bible+",
        "cta_enlace": "Link in bio",
        "pregunta": "What's your favorite verse? Comment 👇",
        "descarga": "📲 Download Bible+ for free — link in bio",
        "hashtags": "#bible #verse #jesus #faith #god #wordofgod #prayer "
                    "#bibleverse #christian #dailyverse",
    },
    "fr": {
        "versos": "verses_fr.json",
        "voces": [
            "fr-FR-YvesNeural",
            "fr-FR-YvetteNeural",
            "fr-CA-JeanNeural",
            "fr-CA-SylvieNeural",
        ],
        "hooks": [
            "Si tu es fatigué aujourd'hui, lis ceci",
            "Ce n'est pas un hasard que tu vois ça",
            "Garde-le pour quand tu en auras besoin",
            "Le verset dont tu avais besoin aujourd'hui",
            "Dieu a un message pour toi aujourd'hui",
            "Personne ne t'a dit ça aujourd'hui",
            "Cela changera ta journée",
            "La promesse que tu avais oubliée",
            "Lis ceci avant de dormir",
            "Dieu ne t'a pas abandonné",
            "Cela te donnera la paix tout de suite",
            "Si tu as peur, fais attention",
            "Jésus a dit ça et nous l'avons oublié",
            "Ne cesse jamais de croire",
            "Lis ceci et respire",
            "La parole qui te manquait aujourd'hui",
            "Voici ce que la Bible dit de toi",
            "Arrête-toi 10 secondes et lis",
            "Le meilleur conseil de la Bible",
            "Si tu es seul, regarde ceci",
        ],
        "pies": [
            "Commente ton verset préféré",
            "Partage avec celui qui en a besoin aujourd'hui",
            "Écris AMÉN si tu crois en ça",
            "Suis-nous : le verset de demain est pour toi",
            "Garde-le pour aujourd'hui",
            "Étiquette quelqu'un qui a besoin de ça",
        ],
        "cta": "Tu veux en savoir plus sur la Bible ? Télécharge Biblia+ gratuitement depuis le lien de notre bio.",
        "cta_titulo": "Tu veux en savoir plus sur la Bible ?",
        "cta_boton": "Télécharge Biblia+",
        "cta_enlace": "Lien dans la bio",
        "pregunta": "Quel est ton verset préféré ? Commente 👇",
        "descarga": "📲 Télécharge Biblia+ gratuitement — lien dans la bio",
        "hashtags": "#bible #verset #jesus #foi #dieu #parledieu #priere "
                    "#bibleverse #chretien #versetdujour",
    },
}

PALETAS = [
    ((18, 30, 68), (75, 20, 90), (100, 120, 230)),
    ((10, 38, 54), (20, 16, 50), (50, 170, 190)),
    ((48, 12, 22), (22, 15, 48), (230, 130, 70)),
    ((12, 42, 32), (10, 22, 52), (70, 205, 165)),
    ((42, 16, 62), (16, 16, 46), (185, 95, 225)),
    ((26, 30, 48), (62, 26, 62), (150, 160, 210)),
    ((52, 26, 12), (36, 12, 32), (235, 175, 85)),
    ((12, 22, 50), (32, 62, 84), (90, 205, 225)),
]

NOTAS = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
    "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99,
    "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
}
PROGRESION = [
    ["C3", "E3", "G3", "C4", "E4", "G4", "C5", "E5"],
    ["G3", "E3", "G3", "B3", "D4", "G4", "B3", "D5"],
    ["A3", "E3", "A3", "C4", "E4", "A4", "C5", "E5"],
    ["F3", "C3", "F3", "A3", "C4", "F4", "A4", "C5"],
]


def fuente(size, negrita=True):
    nombres = [
        "C:/Windows/Fonts/segoeuib.ttf" if negrita else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if negrita else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrita else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for n in nombres:
        if os.path.exists(n):
            return ImageFont.truetype(n, size)
    return ImageFont.load_default()


def envolver(texto, fuente_obj, max_ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if fuente_obj.getlength(prueba) <= max_ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def fondo(idx):
    (r1, g1, b1), (r2, g2, b2), (gr, gg, gb) = PALETAS[idx % len(PALETAS)]
    ty = np.linspace(0, 1, H)[:, None]
    tx = np.linspace(0, 1, W)[None, :]
    t = (0.72 * ty + 0.28 * tx) if idx % 2 else ty
    t = t * t * (3 - 2 * t)
    img = np.empty((H, W, 3), dtype=np.uint8)
    for c, (a, b) in enumerate(((r1, r2), (g1, g2), (b1, b2))):
        img[:, :, c] = (a + (b - a) * t).astype(np.uint8)
    img = Image.fromarray(img, "RGB").convert("RGBA")

    rng = random.Random(idx * 97 + 13)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for _ in range(2):
        cx, cy = rng.randint(0, W), rng.randint(int(H * 0.25), int(H * 0.85))
        radio = rng.randint(320, 560)
        alpha = rng.randint(28, 45)
        d.ellipse([cx - radio, cy - radio, cx + radio, cy + radio], fill=(gr, gg, gb, alpha))
    overlay = overlay.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img, overlay)
    if idx % 3 == 0:
        estrellas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        de = ImageDraw.Draw(estrellas)
        for _ in range(120):
            x, y = rng.randint(0, W), rng.randint(int(H * 0.04), int(H * 0.30))
            r = rng.choice([1.2, 1.8, 2.4])
            a = rng.randint(60, 160)
            de.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240, a))
        for _ in range(35):
            x, y = rng.randint(0, W), rng.randint(int(H * 0.78), int(H * 0.98))
            r = rng.choice([1.0, 1.6])
            de.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240, rng.randint(40, 100)))
        img = Image.alpha_composite(img, estrellas)
    img = img.convert("RGB")
    return img


def diamante(d, cx, cy, tam, color):
    d.polygon([(cx, cy - tam), (cx + tam, cy), (cx, cy + tam), (cx - tam, cy)], fill=color)


def marca_superior(d):
    marca = fuente(46)
    d.text((W // 2, 160), "BIBLIA+", font=marca, fill=(200, 180, 120), anchor="mm")
    ancho = marca.getlength("BIBLIA+") / 2
    diamante(d, W // 2 - ancho - 40, 160, 12, (200, 180, 120))
    diamante(d, W // 2 + ancho + 40, 160, 12, (200, 180, 120))


def capa_rgba():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def dibujar_linea(img, texto, font, y, color=(245, 242, 232, 255)):
    d = ImageDraw.Draw(img)
    d.text((W // 2 + 3, y + 3), texto, font=font, fill=(0, 0, 0, 170), anchor="mm")
    d.text((W // 2, y), texto, font=font, fill=color, anchor="mm")


def capa_hook(texto):
    """Gancho grande para los primeros segundos."""
    f = fuente(94)
    lineas = envolver(texto.upper(), f, W - 140)
    while (len(lineas) > 3 or any(f.getlength(l) > W - 140 for l in lineas)) and f.size > 44:
        f = fuente(f.size - 6)
        lineas = envolver(texto.upper(), f, W - 140)
    paso = int(f.size * 1.22)
    bloque = len(lineas) * paso
    y0 = int(H * 0.36) - bloque // 2
    img = capa_rgba()
    for i, linea in enumerate(lineas):
        dibujar_linea(img, linea, f, y0 + i * paso, color=(250, 247, 238, 255))
    d = ImageDraw.Draw(img)
    bar_y = y0 + bloque + 34
    ancho_bar = min(int(max(f.getlength(l) for l in lineas)) + 80, W - 200)
    d.rounded_rectangle(
        [W // 2 - ancho_bar // 2, bar_y, W // 2 + ancho_bar // 2, bar_y + 12],
        radius=6, fill=(212, 175, 90, 255),
    )
    return img


def composicion_versiculo(texto):
    """Devuelve (fuente, lineas, y0) con el texto centrado en el hueco disponible."""
    cuerpo = fuente(64)
    lineas = envolver(f"“{texto}”", cuerpo, W - 160)
    while len(lineas) * 82 > H - 700 and cuerpo.size > 40:
        cuerpo = fuente(cuerpo.size - 4)
        lineas = envolver(f"“{texto}”", cuerpo, W - 160)
    y0 = H // 2 - (len(lineas) * 82) // 2 - 10
    return cuerpo, lineas, y0


def capa_verso(cuerpo, lineas, y0, color=(245, 242, 232, 255)):
    img = capa_rgba()
    for i, linea in enumerate(lineas):
        dibujar_linea(img, linea, cuerpo, y0 + i * 82, color=color)
    return img


def capa_ref(ref, y):
    img = capa_rgba()
    dibujar_linea(img, ref, fuente(52), y, color=(212, 175, 90, 255))
    return img


def render_base(idx, pie):
    """Fondo con marca superior y texto de llamada a la accion (siempre visible)."""
    img = fondo(idx).convert("RGBA")
    d = ImageDraw.Draw(img)
    marca_superior(d)
    fpie = fuente(42, negrita=False)
    ancho = fpie.getlength(pie)
    y = H - 230
    d.rounded_rectangle(
        [W // 2 - ancho // 2 - 34, y - 34, W // 2 + ancho // 2 + 34, y + 34],
        radius=34, fill=(0, 0, 0, 90), outline=(212, 175, 90, 160), width=2,
    )
    d.text((W // 2, y), pie, font=fpie, fill=(235, 228, 210, 255), anchor="mm")
    return img


def render_cta(idx, lang):
    img = fondo((idx + 5) % 997)
    d = ImageDraw.Draw(img)
    marca_superior(d)
    grande = fuente(72)
    lineas = envolver(lang["cta_titulo"], grande, W - 160)
    y = H // 2 - 220
    for linea in lineas:
        d.text((W // 2, y), linea, font=grande, fill=(245, 242, 232), anchor="mm")
        y += 92
    botón = fuente(60)
    d.rounded_rectangle([W // 2 - 340, y + 50, W // 2 + 340, y + 170], radius=28, fill=(30, 160, 80))
    d.text((W // 2, y + 110), lang["cta_boton"], font=botón, fill=(255, 255, 255), anchor="mm")
    enlace = fuente(42)
    d.text((W // 2, y + 240), lang["cta_enlace"], font=enlace, fill=(212, 175, 90), anchor="mm")
    flecha = fuente(70)
    d.text((W // 2, y + 345), "↑", font=flecha, fill=(212, 175, 90, 255), anchor="mm")
    return img


def capa_barra(color):
    """Barra de progreso de 10px en el borde superior (se desplaza con overlay)."""
    img = capa_rgba()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, 9], fill=color)
    return img


def capa_pista():
    img = capa_rgba()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, 9], fill=(255, 255, 255, 45))
    return img


async def tts(texto, ruta_mp3, voz):
    try:
        comunicado = edge_tts.Communicate(texto, voz, rate="-5%")
        await comunicado.save(str(ruta_mp3))
    except Exception as e:
        print(f"Aviso: voz {voz} fallo ({e}); uso la por defecto.")
        comunicado = edge_tts.Communicate(texto, VOICES_ES[0], rate="-5%")
        await comunicado.save(str(ruta_mp3))


def duracion_mp3(ruta):
    out = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-i", str(ruta)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    for linea in (out.stderr or "").splitlines():
        if "Duration" in linea:
            partes = linea.split("Duration:")[1].split(",")[0].strip()
            h, m, s = partes.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 5.0


def nota(freq, dur, rate, ataque=0.02, decaimiento=4.0, harmonicos=(1.0, 0.32, 0.14, 0.06)):
    n = int(rate * dur)
    t = np.arange(n) / rate
    audio = np.zeros(n)
    for k, peso in enumerate(harmonicos, start=1):
        audio += peso * np.sin(2 * math.pi * freq * k * t)
    ataque_n = max(1, int(rate * ataque))
    ataque_env = np.linspace(0, 1, ataque_n)
    audio[:ataque_n] *= ataque_env
    audio *= np.exp(-decaimiento * np.maximum(t - ataque, 0))
    return audio * 0.35


def generar_musica(segundos, bpm=66):
    rate = 44100
    n = int(rate * segundos)
    t = np.arange(n) / rate
    mezcla = np.zeros(n)
    dur_batida = 60 / bpm
    dur_acorde = dur_batida * 4

    for c in range(int(segundos / dur_acorde) + 1):
        inicio = int(c * dur_acorde * rate)
        acorde = PROGRESION[c % len(PROGRESION)]
        pad = acorde[0:3] + [acorde[6]]
        for nota_n in pad:
            f = NOTAS[nota_n]
            seg = nota(f, dur_acorde * 1.15, rate, ataque=0.9, decaimiento=0.35, harmonicos=(1.0, 0.25, 0.08, 0.02))
            pos = inicio
            if pos < n:
                fin = min(n, pos + len(seg))
                mezcla[pos:fin] += seg[: fin - pos] * 0.30
        for i, nota_n in enumerate(acorde):
            if nota_n not in NOTAS:
                continue
            f = NOTAS[nota_n]
            seg = nota(f, dur_batida * 2.0, rate, ataque=0.005, decaimiento=3.4)
            pos = inicio + int(i * dur_batida * rate)
            if pos < n:
                fin = min(n, pos + len(seg))
                mezcla[pos:fin] += seg[: fin - pos] * 0.22

    eco = np.zeros(n)
    retardo1 = int(0.30 * rate)
    retardo2 = int(0.60 * rate)
    eco[retardo1:] += mezcla[:-retardo1] * 0.30
    eco[retardo2:] += mezcla[:-retardo2] * 0.12
    mezcla = mezcla + eco

    a = math.exp(-2 * math.pi * 2400 / rate)
    taps = 400
    kernel = a ** np.arange(taps)
    kernel /= kernel.sum()
    mezcla = np.convolve(mezcla, kernel, mode="same")

    fade_in = int(1.2 * rate)
    mezcla[:fade_in] *= np.linspace(0, 1, fade_in)
    fade_out = int(1.6 * rate)
    mezcla[-fade_out:] *= np.linspace(1, 0, fade_out)
    pico = np.max(np.abs(mezcla)) or 1.0
    return mezcla / pico * 0.62


def escribir_wav(ruta, mezcla, rate=44100):
    mezcla = mezcla + np.random.normal(0, 0.0015, len(mezcla))
    pcm = (np.clip(mezcla, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())


def generar_whoosh(ruta, dur=0.8, rate=44100):
    """Swoosh de transicion: barrido de ruido + tono ascendente."""
    n = int(rate * dur)
    t = np.arange(n) / rate
    ruido = np.random.normal(0, 1, n)
    f0, f1 = 240.0, 1500.0
    fase = 2 * math.pi * (f0 * t + (f1 - f0) / (2 * dur) * t ** 2)
    tono = 0.4 * np.sin(fase)
    env = np.sin(math.pi * t / dur) ** 2
    x = (ruido * 0.6 + tono) * env
    k = np.ones(60) / 60
    x = np.convolve(x, k, mode="same")
    pico = np.max(np.abs(x)) or 1.0
    escribir_wav(ruta, x / pico * 0.45, rate)


def ffmpeg(*args):
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run([exe, "-y", *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stderr[-4000:] if r.stderr else "ffmpeg error")
        sys.exit(1)


def plan_tiempos(inicio, fin, n_lineas):
    """Lineas entre [inicio, fin] y la referencia al final. Devuelve (tiempos, t_ref, paso)."""
    if n_lineas <= 0:
        return [], fin, 1.0
    paso = (fin - inicio) / n_lineas
    paso = max(0.4, min(2.4, paso))
    if inicio + (n_lineas - 1) * paso > fin:
        paso = (fin - inicio) / max(n_lineas - 1, 1)
    tiempos = [inicio + i * paso for i in range(n_lineas)]
    t_ref = min(inicio + n_lineas * paso + 0.5, fin + 0.7)
    return tiempos, t_ref, paso


def construir_filter(cfg):
    """cfg: dict con todos los indices y tiempos. Devuelve el filter_complex."""
    p = []
    n = cfg["n"]
    dur_h, dur_v, dur_c, total = cfg["dur_h"], cfg["dur_v"], cfg["dur_c"], cfg["total"]
    scene1 = dur_h + dur_v

    # Fondo con zoom lento (ken burns)
    p.append(f"[0:v]zoompan=z='1+0.06*on/{cfg['frames_1']}':d=1:s={W}x{H}:fps=30,format=yuv420p[bg]")
    # Gancho: visible hasta que termina de hablarse
    p.append(
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.30:alpha=1,"
        f"fade=t=out:st={dur_h - 0.05:.2f}:d=0.40:alpha=1[hook]"
    )
    p.append(f"[bg][hook]overlay=enable='between(t,0,{dur_h + 0.5:.2f})'[s0]")
    actual = "s0"
    # Lineas blancas (se quedan)
    for i in range(n):
        t = cfg["tiempos"][i]
        p.append(f"[{2 + i}:v]format=rgba,fade=t=in:st={t:.2f}:d=0.30:alpha=1[l{i}]")
        p.append(f"[{actual}][l{i}]overlay=enable='gte(t,{t:.2f})'[s{i + 1}]")
        actual = f"s{i + 1}"
    # Referencia
    p.append(f"[{2 + n}:v]format=rgba,fade=t=in:st={cfg['t_ref']:.2f}:d=0.40:alpha=1[ref]")
    p.append(f"[{actual}][ref]overlay=enable='gte(t,{cfg['t_ref']:.2f})'[sref]")
    actual = "sref"
    # Resaltado dorado de la linea que se esta leyendo (karaoke)
    for i in range(n):
        t = cfg["tiempos"][i]
        fin_g = t + cfg["paso"] * 0.95
        idx = cfg["idx_gold"] + i
        p.append(
            f"[{idx}:v]format=rgba,fade=t=in:st={t:.2f}:d=0.25:alpha=1,"
            f"fade=t=out:st={fin_g:.2f}:d=0.30:alpha=1[g{i}]"
        )
        p.append(f"[{actual}][g{i}]overlay[e{i}]")
        actual = f"e{i}"
    p.append(f"[{actual}]format=yuv420p[vs]")
    # Pantalla final de descarga con zoom
    p.append(
        f"[{cfg['idx_cta']}:v]zoompan=z='1+0.05*on/{cfg['frames_c']}':d=1:s={W}x{H}:fps=30,"
        f"format=yuv420p[vc]"
    )
    p.append("[vs][vc]concat=n=2:v=1:a=0,format=yuv420p[vc2]")
    # Pista de progreso (fija) + barra que avanza
    p.append(f"[{cfg['idx_pista']}:v]format=rgba[pista]")
    p.append(f"[vc2][pista]overlay=0:0:shortest=0[vp]")
    p.append(f"[{cfg['idx_barra']}:v]format=rgba[barra]")
    p.append(
        f"[vp][barra]overlay=x='w*t/{total:.3f}-w':y=0:eof_action=pass,"
        f"format=yuv420p[v]"
    )
    # Audio: gancho + verso + cta
    p.append(
        f"[{cfg['idx_voz_h']}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
        f"apad=whole_dur={dur_h:.2f}[ah]"
    )
    p.append(
        f"[{cfg['idx_voz_v']}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
        f"apad=whole_dur={dur_v:.2f}[av]"
    )
    p.append(
        f"[{cfg['idx_voz_c']}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
        f"apad=whole_dur={dur_c:.2f}[ac]"
    )
    p.append("[ah][av][ac]concat=n=3:v=0:a=1[voz]")
    p.append(
        f"[{cfg['idx_musica']}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
        f"aloop=loop=-1:size=2e9,volume=0.70[mus]"
    )
    # Whoosh en la transicion verso -> cta
    ms = int(max(scene1 - 0.25, 0) * 1000)
    p.append(
        f"[{cfg['idx_whoosh']}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
        f"adelay={ms}:all=1,volume=0.8[woo]"
    )
    p.append(
        "[voz][mus][woo]amix=inputs=3:duration=first:dropout_transition=3:normalize=0,"
        f"afade=t=out:st={total - 1.4:.2f}:d=1.4[a]"
    )
    return ";".join(p)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--salida", default=str(ROOT / "media"))
    parser.add_argument("--nombre", default=None)
    parser.add_argument("--indice", type=int, default=None)
    parser.add_argument("--idioma", choices=sorted(IDIOMAS), default=None,
                        help="Idioma del reel; si se omite, rota es/en/fr automáticamente")
    args = parser.parse_args()

    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "build"
    tmp.mkdir(exist_ok=True)

    # Estado por idioma (migra el formato antiguo {"ultimo": n})
    estado_path = ROOT / "estado.json"
    estado = {}
    if estado_path.exists():
        estado = json.loads(estado_path.read_text(encoding="utf-8"))
    if "ultimo" in estado:
        estado.setdefault("es", estado.pop("ultimo"))

    idioma = args.idioma or ["es", "en", "fr"][estado.get("runs", 0) % 3]
    lang = IDIOMAS[idioma]
    # Deja constancia del idioma para publicar.py (cuenta IG por idioma)
    (tmp / "idioma.txt").write_text(idioma, encoding="utf-8")

    versos = json.loads((ROOT / lang["versos"]).read_text(encoding="utf-8"))
    ultimo = estado.get(idioma, -1)
    if args.indice is not None:
        indice = args.indice % len(versos)
    else:
        indice = (ultimo + 1) % len(versos)
        estado[idioma] = indice
        estado["runs"] = estado.get("runs", 0) + 1
        estado_path.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    verso = versos[indice]
    print(f"[{idioma}] Versículo {indice + 1}/{len(versos)}: {verso['ref']}")

    rng = random.Random(indice * 17 + 5)
    hook = rng.choice(lang["hooks"])
    pie = rng.choice(lang["pies"])
    voces = lang["voces"]
    voz = voces[indice % len(voces)]
    print(f"Gancho: {hook} | Pie: {pie} | Voz: {voz}")

    cuerpo, lineas, y0 = composicion_versiculo(verso["texto"])
    n = len(lineas)
    y_ref = y0 + n * 82 + 60

    # Imagenes
    p_bg = tmp / "fondo_verso.png"
    p_hook = tmp / "gancho.png"
    p_ref = tmp / "referencia.png"
    p_pista = tmp / "pista.png"
    p_barra = tmp / "barra.png"
    render_base(indice, pie).save(p_bg)
    capa_hook(hook).save(p_hook)
    capa_ref(verso["ref"], y_ref).save(p_ref)
    capa_pista().save(p_pista)
    capa_barra((212, 175, 90, 240)).save(p_barra)

    p_lineas, p_gold = [], []
    for i, linea in enumerate(lineas):
        rl = tmp / f"linea_{i}.png"
        rg = tmp / f"linea_gold_{i}.png"
        capa_verso(cuerpo, [linea], y0 + i * 82).save(rl)
        capa_verso(cuerpo, [linea], y0 + i * 82, color=(255, 224, 130, 255)).save(rg)
        p_lineas.append(rl)
        p_gold.append(rg)

    p_cta = tmp / "cta.png"
    render_cta(indice, lang).save(p_cta)

    # Voz: gancho, verso, cta (cada uno con su duracion real)
    p_voz_h = tmp / "voz_gancho.mp3"
    p_voz_v = tmp / "voz_versiculo.mp3"
    p_voz_c = tmp / "voz_cta.mp3"
    asyncio.run(tts(hook + ".", p_voz_h, voz))
    asyncio.run(tts(f"{verso['texto']}. {verso['ref']}.", p_voz_v, voz))
    asyncio.run(tts(lang["cta"], p_voz_c, voz))

    dur_h = duracion_mp3(p_voz_h) + 0.6
    dur_v = max(duracion_mp3(p_voz_v) + 3.4, 13.0)
    dur_c = duracion_mp3(p_voz_c) + 2.0
    total = dur_h + dur_v + dur_c
    scene1 = dur_h + dur_v

    # Lineas mientras se lee el verso; resaltado dorado durante su lectura
    tiempos, t_ref, paso = plan_tiempos(dur_h + 0.3, scene1 - 1.5, n)
    print(f"Lineas: {n} | inicio {dur_h:.1f}s | paso {paso:.1f}s | ref {t_ref:.1f}s | total {total:.1f}s")

    frames_1 = max(int(round(scene1 * 30)), 1)
    frames_c = max(int(round(dur_c * 30)), 1)

    # Musica + whoosh
    p_musica = tmp / "musica.wav"
    p_whoosh = tmp / "whoosh.wav"
    escribir_wav(p_musica, generar_musica(total + 1))
    generar_whoosh(p_whoosh)

    # Indices de entrada
    idx_pista = 3 + 2 * n
    idx_barra = idx_pista + 1
    idx_cta = idx_barra + 1
    idx_voz_h = idx_cta + 1
    idx_voz_v = idx_voz_h + 1
    idx_voz_c = idx_voz_v + 1
    idx_musica = idx_voz_c + 1
    idx_whoosh = idx_musica + 1
    idx_gold = 2 + n + 1  # tras fondo(0), gancho(1), lineas(2..2+n-1), ref(2+n)

    cfg = dict(
        n=n, tiempos=tiempos, t_ref=t_ref, paso=paso,
        dur_h=dur_h, dur_v=dur_v, dur_c=dur_c, total=total,
        frames_1=frames_1, frames_c=frames_c,
        idx_gold=idx_gold, idx_cta=idx_cta, idx_pista=idx_pista, idx_barra=idx_barra,
        idx_voz_h=idx_voz_h, idx_voz_v=idx_voz_v, idx_voz_c=idx_voz_c,
        idx_musica=idx_musica, idx_whoosh=idx_whoosh,
    )
    fc = construir_filter(cfg)

    entradas = ["-loop", "1", "-t", f"{scene1:.2f}", "-i", p_bg,
                "-loop", "1", "-t", f"{scene1:.2f}", "-i", p_hook]
    for ruta in p_lineas:
        entradas += ["-loop", "1", "-t", f"{scene1:.2f}", "-i", ruta]
    entradas += ["-loop", "1", "-t", f"{scene1:.2f}", "-i", p_ref]
    for ruta in p_gold:
        entradas += ["-loop", "1", "-t", f"{scene1:.2f}", "-i", ruta]
    entradas += ["-loop", "1", "-t", f"{total:.2f}", "-i", p_pista]
    entradas += ["-loop", "1", "-t", f"{total:.2f}", "-i", p_barra]
    entradas += ["-loop", "1", "-t", f"{dur_c:.2f}", "-i", p_cta]
    entradas += ["-i", p_voz_h, "-i", p_voz_v, "-i", p_voz_c, "-i", p_musica, "-i", p_whoosh]

    nombre = args.nombre or f"reel_{date.today().isoformat()}"
    p_video = salida / f"{nombre}.mp4"

    ffmpeg(
        *entradas,
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k",
        "-t", f"{total:.2f}",
        "-movflags", "+faststart",
        p_video,
    )

    caption = (
        f"{hook}.\n\n"
        f"“{verso['texto']}”\n\n-- {verso['ref']} --\n\n"
        f"{lang['pregunta']}\n\n"
        f"{lang['descarga']}\n\n"
        f"{lang['hashtags']}"
    )
    (tmp / "caption.txt").write_text(caption, encoding="utf-8")
    print(f"VIDEO: {p_video}")
    print(f"DURACION: {total:.1f}s")


if __name__ == "__main__":
    main()
