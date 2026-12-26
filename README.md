# IQ Home Renovations: página web

- `index.html`: la página. `privacy.html`: privacidad. `404.html`: la que sale cuando un enlace no existe.
- `assets/`: fotos y fuente. `sitemap.xml`: direcciones para Google. `og.jpg`: imagen al compartir el enlace.
- `src/`: textos, estilos, fotos, fuente y el dibujo del plano (`plan.py`).

Todo menos `og.jpg` se genera: edita `src/` y ejecuta `python3 src/build.py`. La dirección pública está en `SITE`, al inicio de `src/build.py`.

Al inicio de ese archivo también está `WHATSAPP` (número confirmado; vacío, la página ofrece solo llamada y correo). Las cinco casas abiertas (dibujo, cuartos, fotos y textos) se definen en `src/houses.py`. `purpose` (para qué era) y `time` (duración de la obra) están vacíos hasta tener el dato confirmado; mientras tanto no se muestran. La casa de la grúa se define en `src/crane.py`: cada fila de `ROOMS` es un cuarto, con sus videos `tour-*.mp4` (grande y `-s` para la ventana) y sus imágenes en `src/img/`. Todos los videos son de la misma casa.

En los textos, `{English|Español}` contiene las dos versiones. Los datos por confirmar están entre corchetes y resaltados en amarillo.

## Qué usa la página

Páginas estáticas en GitHub Pages. Sin plugins, base de datos, cookies, analítica ni servicios de terceros. El formulario abre WhatsApp o el correo del visitante con el mensaje escrito.

## Revisión

- Cada mes: abrir la página en un teléfono, llamar, enviar el formulario y probar los enlaces.
- Cada tres meses: medir en https://pagespeed.web.dev y revisar quién tiene acceso a la cuenta de GitHub.
- Cada año: teléfono, correo, fotos y página de privacidad al día.

## Si algo falla

1. Mirar https://www.githubstatus.com por si el problema es de GitHub.
2. Si falló un cambio reciente, deshacerlo: `git revert <commit>` y `git push`. Todas las versiones quedan en el historial.
3. Si alguien entró a la cuenta: cambiar la contraseña, cerrar las sesiones abiertas y revisar los últimos commits.

Fuente: Mona Sans (SIL Open Font License).
