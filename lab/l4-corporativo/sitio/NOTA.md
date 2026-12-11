# Variante corporativa (ES-0050) — no publicada

Ver: `python3 -I -m http.server 8750 --bind 127.0.0.1 --directory lab/l4-corporativo` y abrir `http://127.0.0.1:8750/` (compara con la publicada) o `/sitio/`.

## Qué cambió

- De seis momentos en fila a cuatro (Inicio, Cómo pensamos, Productos, Contacto), con salto directo y enlace propio, por ejemplo `#ecosistema/gastro`.
- Productos para explorar libremente: se elige con cursor, toque o teclado; la cámara se acerca y muestra nombre, para quién, frase, estado y «Conocer <producto>».
- Todo sale de `catalogo.json` (ES-0048): 8 entradas visibles, productos y capacidades separados, estado siempre a la vista.
- Textos de ES-0048, sin explicaciones sobre el colibrí. Sale la descripción B; `?descripcion=a` muestra la del fundador (para dejarla fija, cambiar el atributo `hidden` en `index.html`).
- Se conservan el ave, los hilos, las capas 4K, la cámara continua, `?medir=1` y `noindex`.

## Agregar un producto

Una entrada con `"mostrar": true` en `catalogo.json`; la escena se reacomoda sola. «Conocer» solo aparece con `url` https y `url_comprobada`; si no, dice «Preguntar por …» y abre WhatsApp. Sin imagen se dibuja como un nudo de hilos. Para darle lugar propio: sus capas en `local/capas/<nombre>/`, declararlo en `momentos.json` → `mundos` y poner `"mundo": "<nombre>"` en la entrada.

## Primera carga (medida)

Escritorio 1440×900 emulado, sin caché: 22 peticiones, **2,48 MB** sin comprimir (2,1 MB son Three.js). Con gzip serían **0,68 MB** (calculado sobre los mismos archivos; el servidor de prueba no comprime). Las imágenes de los mundos se bajan después, al acercarse a ellos. Ninguna petición a otros servidores.

## Comprobado

`node lab/l4-corporativo/sitio/herramientas/prueba.mjs http://127.0.0.1:8750/sitio/ [carpeta-de-capturas]`

40 comprobaciones en Chromium sin pantalla, todas pasan: clic y toque en un mundo, teclado completo, salto entre momentos, catálogo de prueba de 9 entradas (`?catalogo=9`) en las tres pantallas y funcionamiento sin WebGL. Capturas rotuladas como emuladas (1440×900, 820×1180, 390×844) en `~/.cache/excelencia/creative-engineering/capturas-ES-0050/`.

## Se queda corto

- **Nada probado en teléfono ni tableta físicos.** La fluidez real hay que mirarla allí con `?medir=1`.
- Falta aplicar lo de ritmo (ES-0047) y navegación y arte (ES-0049).
- Solo Gastro, Travel y Operis tienen lugar propio. Citas, Proyectos, Muebles, Foveo y Calendario son nudos de hilos y se ven más pobres: les falta imagen.
- Citas y Calendario no tienen página propia.
- Probado con 8 y 9 entradas. Con muchas más, en teléfono habría que agrupar o permitir desplazar.
- Antes de publicar: confirmar el correo y el WhatsApp de contacto y resolver las preguntas abiertas de `contenido/auditoria.md` (ES-0048).
- `local/` (imágenes y Three.js) no está en git: para llevarla a otro equipo hay que copiar esa carpeta.
