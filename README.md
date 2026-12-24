# IQ Home Renovations: página web

Sitio en inglés (`/`) y español (`/es/`), publicado con GitHub Pages. No usa cookies, rastreo ni servicios externos.

**No edites los archivos de la raíz.** Se generan desde `src/`:

- `src/index.html`, `src/privacy.html`, `src/404.html`: contenido. `{English|Español}` contiene las dos versiones de cada texto.
- `src/layout.html`: encabezado, menú y pie comunes. `src/style.css` y `src/site.js`: estilos e interacción.
- `src/projects.json`: el diario de obra. Cada proyecto de la lista tiene su propia página en `projects/` y `es/projects/`.
- `src/facts.json`: datos por confirmar (reseñas, licencia, precios, plazos, ciudades, horario, dirección). Mientras un dato está en `null`, su parte no aparece en la página.
- `src/build.py`: genera todo. La dirección del sitio está en `SITE`, al comienzo; cámbiala al pasar a un dominio propio.

Para regenerar: `pip install pillow` y `python3 src/build.py`.

Ejemplo de `facts.json`: `"hours": {"en": "Mon to Fri", "es": "Lun a vie"}`, `"reviews": [{"name": "...", "text": "..."}]`.

Fuente: Mona Sans (SIL Open Font License).
