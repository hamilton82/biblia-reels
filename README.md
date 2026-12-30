# Biblia+ — Reels automáticos (Instagram)

Genera y publica reels automáticamente: gancho hablado, karaoke dorado, barra de
progreso, transiciones con whoosh, voces variadas y CTA a la bio.

## Idiomas

Rota automáticamente **es → en → fr → es…** (1 ejecución cada 6h, 4 al día):

| Idioma | Versículos | Fuente | Archivo |
|---|---|---|---|
| `es` | 155 | RVR1960 | `verses.json` |
| `en` | 150 | King James | `verses_en.json` |
| `fr` | 150 | Louis Segond 1910 | `verses_fr.json` |

- Cada ejecución escribe `build/idioma.txt` → `publicar.py` publica en la cuenta de ese idioma.
- **Mientras no existan las cuentas EN/FR**: solo se publican los reels en español
  (~1-2 al día); los de inglés/francés se generan pero se omiten al publicar.
- Para forzar un idioma: `python generar.py --idioma en --nombre prueba`.
- El estado (versículo y contador de rotación) vive en `estado.json`.

## Cuentas de Instagram (una por idioma)

`publicar.py` busca los secrets en este orden:

| Idioma | Secret del token | Secret del ID de cuenta |
|---|---|---|
| Cuenta principal (fallback) | `IG_TOKEN` | `IG_USER_ID` |
| 🇪🇸 Español | `IG_TOKEN_ES` | `IG_USER_ID_ES` |
| 🇺🇸 Inglés | `IG_TOKEN_EN` | `IG_USER_ID_EN` |
| 🇫🇷 Francés | `IG_TOKEN_FR` | `IG_USER_ID_FR` |

**Comportamiento:**
- La **cuenta principal (`IG_TOKEN`) solo publica reels en español**.
- Si falta `IG_TOKEN_EN` / `IG_TOKEN_FR`, ese reel **se omite** (la ejecución
  termina bien, sin publicar nada) hasta que configures la cuenta de ese idioma.
- Si existe `IG_TOKEN_<IDIOMA>` pero falta `IG_USER_ID_<IDIOMA>`, el workflow
  **falla con un mensaje claro** en vez de publicar en la cuenta equivocada.

### Pasos para crear una cuenta nueva (cuando quieras)

1. Crea la cuenta de Instagram (ej. `@biblia.plus.en`) y actívala como **cuenta profesional/creador**.
2. En [developers.facebook.com](https://developers.facebook.com) (la misma app que usas hoy):
   - Añade la nueva cuenta de Instagram al sistema de usuarios.
   - Genera un token de la **Instagram Graph API** (long-lived, 60 días).
3. En GitHub → Settings → Secrets and variables → **Actions**:
   - `IG_TOKEN_EN` = token de la cuenta inglesa
   - `IG_USER_ID_EN` = ID de la cuenta inglesa
   - (igual con `IG_TOKEN_FR` / `IG_USER_ID_FR`)
4. Pon el enlace de tu bio (`onestore.link`) en la biografía de la cuenta nueva.

> ⚠️ Los tokens se refrescan solos en cada publicación (60 días). Los enlaces
> gratis de onestore.link se borran a los 30 días sin visitas: revísalos.

## Workflow

`.github/workflows/reel.yml` — cron `0 13,17,22,1 * * *` (01, 13, 17, 22 UTC):

1. `generar.py --nombre reel` (rota idioma + versículo)
2. Sube `estado.json` al repo
3. Publica el video en GitHub Pages (`media/reel.mp4`)
4. `publicar.py` → publica el REEL en Instagram según `build/idioma.txt`

## Uso local

```bash
pip install -r requirements.txt
python generar.py --idioma es --nombre prueba   # generar sin publicar
```
