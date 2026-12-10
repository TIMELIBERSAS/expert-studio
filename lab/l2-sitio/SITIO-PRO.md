# ES-0040 · El sitio a nivel profesional

Rama `feat/ES-0040-l2-sitio-pro`, apilada sobre ES-0039. Solo se escribió en `lab/l2-sitio/`. Sin
dependencias, fuentes ni peticiones externas; three se carga solo de la ruta local fija del
`importmap` (no hay parámetro para cambiarla). **Nada de esto se ha ejecutado ni visto en
pantalla**: en este encargo no hay permiso para lanzar node. Todo lo que sigue es por
construcción; las órdenes para comprobarlo están al final.

## Qué cambió

**1. Colibrí prerenderizado por defecto** (`colibri-sprite.js`, ajustes en `escena.json` →
`colibri_sprite`). El GLB sigue en `?colibri=glb` y como reserva si las hojas no cargan.

- Plano que mira a cámara, en la posición 3D del camino: la escala sale de la perspectiva.
- Alfa premultiplicado al subir la textura, reiluminación con el pase de normales (puntero, o una
  deriva lenta si nadie lo mueve, más la dirección del mundo al que mira) y halo detrás.
- Dos pasadas (profundidad del cuerpo y color) dibujadas antes que el resto: lo lejano queda
  detrás del ave y lo cercano pasa por delante. Cuatro cintas finas propias la acompañan con
  retraso, dos por detrás y dos por delante (tres en `medio`, dos en `bajo`).
- Coreografía: suspensión en bucle por tiempo en la apertura, las paradas y el final; entre
  paradas, giro gobernado por el avance (0° → ±30° → 0°), mostrando siempre el ángulo más cercano
  sin fundir. El paso de una secuencia a otra es un fundido corto entre dos imágenes del mismo
  ángulo. El plano se espeja según el sentido de la marcha en pantalla.
- Revelación: empieza como silueta oscura con el contorno encendido contra el halo y se ilumina en
  unos 3 s o al empezar a desplazarse.
- Movimiento reducido: un fotograma fijo por parada, sin bucle, sin giro y sin normales.
- Depende del manifiesto de cada secuencia (`sec/u-bucle.json`, `sec/u-giro.json`), no del
  contenido: sustituir las hojas con los mismos nombres basta.

**2. Jerarquía editorial** (`sitio.css`, `index.html`). Antetítulo con filete y numeración,
titular grande, cuerpo con medida de 32 caracteres; pila de sistema; velo oscuro detrás de cada
bloque para que el contraste no dependa de la escena; el bloque entra escalonado con el propio
desplazamiento (antetítulo, titular, cuerpo). Los grises de texto pasan de 0,42 a 0,6 de opacidad
como mínimo (≈ 6:1 sobre el fondo, calculado, no medido).

**3. Estructura** (`index.html`, `arranque.js`). Cabecera fija con la marca en texto, los tres
productos (llevan a su momento del recorrido) y Contacto (lleva al cierre). Tras la vista de
conjunto, un cierre que sube sobre la película: frase de marca, tres accesos, llamada a la acción.
Textos en `TEXTOS.md`. El rótulo de prototipo sigue fijo, abajo.

## Ronda 2 (tras ver las capturas el orquestador)

Las 17 capturas de la ronda 1 salieron con 0 errores. Estos ajustes, en cambio, **no se han
ejecutado**; las capturas de comprobación están al final.

- **Carga de hojas**: si falla una hoja de una secuencia, la que sí cargó se libera.
- **Halo**: 60 % del radio y 55 % de la intensidad, menos violeta y caída suave en redondo. En
  la apertura queda casi apagado y entra con la luz.
- **Cinta de contraluz**: una cinta ancha justo detrás del ave es la que recorta la silueta en la
  apertura; después baja a un resto tenue. Ajustes `halo`, `halo_radio` y `contraluz`.
- **Margen seguro**: si el ave queda a menos del 8 % de un borde, la cámara gira lo justo para
  devolverla dentro (`margen_seguro`). Solo actúa donde hacía falta (Travel en p 0,6, «Tres
  mundos» en p 0,2); en esos planos el mundo se desplaza en el encuadre lo mismo que el ave.
- **Cierre compacto**: menos aire arriba, titular en una línea y accesos más bajos. Por cálculo,
  en 1440 × 900 el botón termina hacia los 580 px. Con el cierre arriba la película deja de
  animarse y de dibujarse (`__medidas.en_pausa_bajo_el_cierre`); asoma quieta por la franja del
  degradado.
- **Secuencia «revelacion»**: prevista. Cuando exista `sec/u-revelacion.json` se activa poniendo
  `colibri_sprite.secuencias.revelacion` a `"revelacion"` en `escena.json`. No es automático:
  sondear un archivo que no existe deja un error de red en consola. Supuestos, a confirmar con
  criatura-c: mismo esquema de manifiesto, mismo ángulo que la suspensión, fotograma 0 = silueta
  y último = ave iluminada (con un solo fotograma, silueta fija que funde a la suspensión). Su
  peso se suma a la carga inicial; con movimiento reducido no se pide.
- **Versionado**: `sec/*.webp` sale del `.gitignore`; las hojas actuales siguen sin añadir.

```
ORDEN: node --check lab/l2-sitio/colibri-sprite.js
ORDEN: node --check lab/l2-sitio/pelicula.js
ORDEN: node --check lab/l2-sitio/arranque.js
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0,0.2,0.6 --espera-ms 900 --etiqueta r2 --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?captura=cierre" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 1 --espera-ms 900 --etiqueta r2-cierre --gpu --medir
```

## Pesos de lo que se descarga

Bytes de las hojas según sus manifiestos (los escribió criatura-c al generarlas; yo no he podido
medir los archivos). El GLB ya no se descarga por defecto, ni `GLTFLoader`.

| Caso | Al abrir (suspensión) | Al acercarse el despegue (giro) | Total hojas |
|---|---|---|---|
| Escritorio, `alto`, 512 px, color + normales | 788 318 | 926 552 | **1 714 870** |
| Móvil, `medio`, 384 px, color + normales | 552 040 | 651 356 | **1 203 396** |
| `bajo`, 256 px, solo color | 210 998 | 250 064 | **461 062** |
| Movimiento reducido (solo color, sin giro): 512 / 384 / 256 | 508 950 / 391 304 / 210 998 | — | igual |

- El móvil queda en 1,20 MB, bajo el tope de 1,5 MB. En vertical nunca se pide la hoja de 512.
- Memoria de GPU sin comprimir (calculada): 136 MB en escritorio con las dos secuencias y sus
  normales, 77 MB en móvil, 17 MB en `bajo`. Es el riesgo real de este método.
- **No medido**: el peso de `three.module.js` y de los módulos propios, ni el total de la página.
  Sale de la orden `du` de abajo; los bytes reales de cada hoja quedan además en
  `__medidas.colibri.hojas` de cualquier captura con `--medir`.
- Un descenso de calidad vuelve a descargar las hojas del tamaño nuevo.

## Qué no convence

- **Está sin ver.** Tamaño del ave (`lado: 1.5`), hacia dónde mira en la hoja (`mira`), fuerza del
  halo y de la revelación son estimaciones; se ajustan en `escena.json` sin tocar código.
- **Entre paradas la cámara va casi a la espalda del colibrí y la hoja lo enseña de tres cuartos.**
  Con solo dos secuencias no hay vista trasera: el ave se aleja hacia el fondo de perfil. Es lo
  que más puede delatar el plano. Arreglarlo de verdad pide una secuencia de espaldas o mover la
  cámara de viaje a un lado en `camino.js`, que no toqué porque cambia el encuadre de los mundos.
- **El giro no responde al ángulo real de la cámara**, solo al avance: es un gesto, no una vista
  coherente. Y si el salto de 1,7° por paso se nota al arrastrar, no lo sé.
- **El espejado es un corte**, sin transición; con histéresis para que no titubee.
- La suspensión no bate las alas (lo dice su autor): en las paradas es una cámara lenta.
- La reiluminación actúa sobre un render ya iluminado; la revelación oscurece ese render, no
  apaga su luz original.
- Las cintas del séquito miran a cámara y no tienen paralaje propio; el retraso al seguir al ave
  lo disimula, no lo resuelve.
- Mientras se lee el cierre, la película sigue dibujándose debajo.
- Las imágenes de la alternativa estática (`capturas/`) siguen siendo las del colibrí viejo hasta
  que se lancen las capturas de abajo, y no incluyen el cierre (que en estático es HTML normal).
- **Las hojas no están versionadas** (`sec/*.webp` en `.gitignore`; sí los dos manifiestos): son
  3,7 MB de binarios que criatura-c va a sustituir. Sin ellas la página cae al GLB con un aviso
  en consola. Decide el orquestador si entran al repositorio.
- Textos: ver las dudas al final de `TEXTOS.md`.
- Sin probar en Safari, iOS ni ningún equipo real.

## Órdenes pendientes (desde la raíz del repositorio)

```
ORDEN: node --check lab/l2-sitio/colibri-sprite.js
ORDEN: node --check lab/l2-sitio/pelicula.js
ORDEN: node --check lab/l2-sitio/arranque.js
ORDEN: du -b lab/l2-sitio/sec/*.webp lab/l2-sitio/*.js lab/l2-sitio/sitio.css lab/l2-sitio/index.html lab/l1-colibri/visor/node_modules/three/build/three.module.js
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/capturas --perfiles escritorio --pasos 0,0.2,0.4,0.6,0.8,1 --espera-ms 900 --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/capturas-movil --perfiles movil --pasos 0,0.2,0.4,0.6,0.8,1 --espera-ms 900 --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?captura=cierre" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 1 --espera-ms 900 --etiqueta cierre --gpu
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0.3,0.5,0.7 --espera-ms 900 --etiqueta giro --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0,0.4,1 --espera-ms 900 --etiqueta pro-lamina --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?colibri=glb" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 0,0.4,1 --espera-ms 900 --etiqueta pro-glb --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0,0.4,1 --espera-ms 900 --etiqueta pro-reducido --movimiento-reducido --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?calidad=bajo" --salida lab/l2-sitio/borrador --perfiles movil --pasos 0,0.4 --espera-ms 900 --etiqueta pro-bajo --gpu --medir
```

Las dos primeras más la del cierre son el recorrido completo en siete pasos (seis momentos y el
cierre), en escritorio y móvil; escriben en `capturas/` y `capturas-movil/` porque esas imágenes
son también la alternativa estática. La captura de p 0 cae a ~1 s de cargar: debe verse la
silueta a contraluz. Qué mirar además: 0 errores y 0 peticiones externas; en
`__medidas.colibri`, `tipo: "prerenderizado"` y las hojas descargadas (en `pro-reducido` y
`pro-bajo`, ninguna de normales; en p 0, ninguna de giro); que el ave mire hacia donde avanza; y
que ningún texto pise al colibrí.
