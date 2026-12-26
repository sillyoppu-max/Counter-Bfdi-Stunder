# Conteo de votos (TPOT / IDFB)

Página fan que muestra los votos de un episodio contando los comentarios de YouTube.
Es gratis de publicar y se actualiza sola.

## Qué es cada archivo

- `index.html` — la página. Edita el bloque **ESTILO** de arriba para cambiar colores/fuente.
- `config.json` — episodios y concursantes (letra, nombre, imagen). **Acá pegás el ID del video.**
- `contador.py` — el robot que cuenta los comentarios y escribe `resultados.json`.
- `resultados.json` — los votos actuales (lo pisa el robot; viene con datos de ejemplo).
- `.github/workflows/contar.yml` — programa cada cuánto corre el robot.
- `img/` — los íconos, títulos y favicon.

## Cómo publicarla GRATIS (GitHub Pages + Actions)

1. Creá un repositorio en GitHub y subí todos estos archivos.
2. **Settings → Pages →** en "Source" elegí la rama `main` y carpeta `/ (root)`. Guardá.
   En un minuto te da el link público (ej. `https://tuusuario.github.io/turepo/`).

## Cómo activar el conteo automático

1. Conseguí una API key de YouTube:
   - Entrá a https://console.cloud.google.com → creá un proyecto.
   - "APIs y servicios" → habilitá **YouTube Data API v3**.
   - "Credenciales" → Crear credenciales → **Clave de API**. Copiala.
2. Guardala como secreto en el repo (NO la pongas en el código):
   - **Settings → Secrets and variables → Actions → New repository secret**.
   - Nombre: `YOUTUBE_API_KEY` — Valor: tu clave.
3. En `config.json`, reemplazá `PEGA_AQUI_EL_ID_DEL_VIDEO` por el ID real del video de
   votación (lo que va después de `watch?v=`).
4. Listo. El robot corre según `contar.yml` (por defecto cada 30 min). También podés
   ejecutarlo a mano en la pestaña **Actions → Contar votos → Run workflow**.

## Cuota de la API (importante)

La API gratis da **10.000 unidades por día**. Cada 100 comentarios ≈ 1 unidad.
Un video con 75.000 comentarios gasta ~750 por conteo completo.

- Si el video tiene muchos votos, subí el intervalo del cron (ej. `0 * * * *` = cada hora)
  en `contar.yml` para no pasarte.
- El script tiene un freno (`MAX_UNIDADES`) para cortar antes del límite.

## Probar en tu compu

No funciona con doble clic (el navegador bloquea leer los `.json`). Usá un servidor simple:

```
python -m http.server
```

y abrí http://localhost:8000

## Créditos

Íconos y personajes: **BFDI / jacknjellify**. Esta página es un proyecto de fan, no oficial.
