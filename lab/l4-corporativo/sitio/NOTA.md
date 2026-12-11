# Variante corporativa (ES-0050) — no publicada

Ver: `python3 -I -m http.server 8750 --bind 127.0.0.1 --directory lab/l4-corporativo` y abrir `http://127.0.0.1:8750/` (compara con la publicada) o `/sitio/`.

## Qué cambió

- Cuatro momentos (Inicio, Cómo pensamos, Ecosistema, Contacto) en un solo espacio, con salto directo y enlace propio, por ejemplo `#ecosistema/gastro`.
- **Cámara (ES-0047):** un gesto, un viaje, y siempre descansa en un momento. Dentro del ecosistema el cursor y el dedo exploran; solo se sale con un gesto claro (tres muescas de rueda o deslizar un cuarto de pantalla), con Av Pág o con el menú. Aplicados también su arreglo de texturas y el cruce solapado.
- **Ecosistema (ES-0049):** cada entrada es una cúpula; al elegirla se abre a pantalla completa. Menú arriba (barra abajo en teléfono) y botón «Productos» en todos los momentos. Atrás cierra y devuelve el foco. Sin scroll-snap.
- **El valle no es el dibujo plano de la maqueta:** se arma con las capas 4K (cordilleras y bruma, arboleda con luces, lago, hojas desenfocadas), cada plano a su profundidad, con las cúpulas asentadas y unidas por hilos 3D.
- Textos y catálogo de ES-0048. Sale la descripción B; `?descripcion=a` muestra la del fundador. Donde ES-0048 y ES-0049 nombraban distinto, manda el texto de ES-0048 («Cómo pensamos», «En pruebas»).
- Se mantienen `?medir=1` y `noindex`.

## Agregar un producto

Una entrada con `"mostrar": true` en `catalogo.json`; la escena se reacomoda sola y, si no caben, aparecen páginas. «Conocer» solo sale con `url` https y `url_comprobada`; si no, dice «Aún no tiene página propia» y ofrece preguntar por WhatsApp. Sin imagen se dibuja como cúpula tejida. Para darle imagen: sus capas en `local/capas/<nombre>/`, declararlo en `momentos.json` → `mundos` y poner `"mundo": "<nombre>"`.

## Peso de la primera carga (medido)

Escritorio 1440×900 emulado, sin caché. El gzip está calculado sobre los mismos archivos (el servidor de prueba no comprime).

| | Peticiones | Sin comprimir | Con gzip |
|---|---|---|---|
| Hasta ver la portada | 29 | 2,71 MB | 0,87 MB |
| Con todo lo que se adelanta después | 39 | 3,95 MB | 2,10 MB |

Three.js son 2,1 MB sin comprimir. Las imágenes grandes de un mundo se bajan al abrirlo. Ninguna petición a otros servidores.

## Comprobado

`node lab/l4-corporativo/sitio/herramientas/prueba.mjs http://127.0.0.1:8750/sitio/ [carpeta-de-capturas]`

72 comprobaciones en Chromium sin pantalla, todas pasan: rueda, clic, toque y teclado; salto entre momentos; Atrás; botón «Productos»; 8, 9 y 24 entradas en 1440×900, 820×1180, 390×844 y 844×390; «reducir movimiento» y sin WebGL. Capturas rotuladas como emuladas en `~/.cache/excelencia/creative-engineering/capturas-ES-0050/v2/`.

## Se queda corto

- **Nada probado en teléfono ni tableta físicos.** El ecosistema dibuja más capas que antes: es lo primero que hay que mirar allí con `?medir=1`.
- El valle reutiliza los fondos de Travel, Operis y Gastro. Un panorama hecho para esto se vería mejor, sobre todo en vertical.
- Solo Gastro, Travel y Operis tienen imagen. Citas, Proyectos, Muebles, Foveo y Calendario son hilos: se ven bien, pero no muestran un lugar con gente.
- Citas y Calendario no tienen página propia.
- Antes de publicar: confirmar correo y WhatsApp de contacto, resolver las preguntas de `contenido/auditoria.md` (ES-0048) y la licencia de las dos fuentes.

## Lo que no está en git (`local/`)

Para llevar la variante a otro equipo hay que copiar esa carpeta.

- `local/capas/`, `local/provisional/`: imágenes del fundador.
- `local/marca/`: isotipo, Fraunces y Atkinson Hyperlegible Next, copiados de la entrega de ES-0049. **Su licencia no venía anotada y no la verifiqué.**
- `local/three*.js`: Three.js r187, MIT.
