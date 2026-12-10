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

Las 17 capturas de la ronda 1 salieron con 0 errores. El orquestador ejecutó después las de
esta ronda: 12 capturas (escritorio y móvil emulado), 0 errores, 0 avisos, 0 peticiones externas,
y `en_pausa_bajo_el_cierre: true` en las dos del cierre.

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
- **Secuencia «revelacion»**: opcional; se activa con `colibri_sprite.secuencias.revelacion` en
  `escena.json` (no se sondea el archivo: una petición fallida ensuciaría la consola). Con
  movimiento reducido no se pide. Está activa desde que llegaron las hojas (ver abajo).
- **Versionado**: `sec/*.webp` sale del `.gitignore`.

## Hojas definitivas (ES-0041, añadidas por el orquestador)

Las hojas de `sec/` son ya las definitivas de criatura-c, hechas con la cabeza final del modelo
(copia congelada `modelo-r4`): suspensión de 32 fotogramas, giro de 48 ángulos (de −34° a 62°
desde el perfil, unos 2° por paso; la hoja pasa a 8 columnas) y revelación de 8 fotogramas, en
512, 384 y 256 px, color y normales. Las 18 WebP suman 4 355 162 bytes y **están versionadas**.
Pesos de color + normales: 2 083 KB a 512 px, 1 464 KB a 384 y 809 KB a 256.

- **La revelación está activa** (`secuencias.revelacion: "revelacion"` en `escena.json`). El
  fotograma k de la revelación tiene la pose del fotograma 4k de la suspensión. Capturas del
  arranque (p 0 a 0,1; escritorio y móvil emulado): 8 capturas, 0 errores, y las medidas dicen
  `revelacion: "secuencia propia"`.
- Recorrido completo con las tres secuencias (10 pasos, escritorio y móvil emulado): 20 capturas,
  0 errores, 0 avisos, 0 peticiones externas.
- `capturas/` (alternativa estática) está regenerada con estas hojas, en PNG de 48 colores.
- **Sin comprobar:** el móvil a 384 px carga ahora 1 464 KB de hojas, pegado al tope de 1,5 MB.
  La memoria de GPU del giro es de unos 101 MB a 512 px y 57 MB a 384 (cálculo de criatura-c,
  sin medir): si pesa en móvil, la salida es volver a 36 ángulos. El filo de la revelación sale
  cobalto, no cálido.

```
ORDEN: node --check lab/l2-sitio/colibri-sprite.js
ORDEN: node --check lab/l2-sitio/pelicula.js
ORDEN: node --check lab/l2-sitio/arranque.js
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0,0.2,0.6 --espera-ms 900 --etiqueta r2 --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?captura=cierre" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 1 --espera-ms 900 --etiqueta r2-cierre --gpu --medir
```

## Pesos de lo que se descarga

Bytes de las hojas definitivas, medidos sobre los archivos de `sec/` por el orquestador. El GLB
ya no se descarga por defecto, ni `GLTFLoader`.

| Caso | Al abrir (suspensión + revelación) | Al acercarse el despegue (giro) | Total hojas |
|---|---|---|---|
| Escritorio, `alto`, 512 px, color + normales | 978 636 | 856 952 | **1 835 588** |
| Móvil, `medio`, 384 px, color + normales | 687 748 | 599 810 | **1 287 558** |
| `bajo`, 256 px, solo color | 263 528 | 230 404 | **493 932** |
| Movimiento reducido (solo suspensión, solo color): 512 / 384 / 256 | 513 404 / 392 652 / 211 634 | — | igual |

- El móvil queda en 1,29 MB, bajo el tope de 1,5 MB. En vertical nunca se pide la hoja de 512.
- Memoria de GPU sin comprimir (calculada, sin medir): solo el giro son 84 MB a 512 px y 47 MB
  a 384, con sus normales. Es el riesgo real de este método.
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
- La media vuelta enseña una pose quieta: las alas no baten mientras gira.
- La suspensión no bate las alas (lo dice su autor): en las paradas es una cámara lenta.
- La reiluminación actúa sobre un render ya iluminado; la revelación oscurece ese render, no
  apaga su luz original.
- Las cintas del séquito miran a cámara y no tienen paralaje propio; el retraso al seguir al ave
  lo disimula, no lo resuelve.
- Las imágenes de la alternativa estática (`capturas/`) no incluyen el cierre (que en estático
  es HTML normal).
- La cinta de contraluz de la apertura tiene el borde duro en escritorio.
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

## Media vuelta (pedida por el fundador al verlo en su tableta)

Antes, al cambiar el sentido de la marcha el ave se espejaba de un cuadro al siguiente, y se veía
como un golpe. Ahora gira en 1,4 s (`vuelta_segundos`) hasta quedar de frente, ahí se funde con su
espejo y sigue hacia el otro lado, subiendo y acercándose un poco. Con las animaciones detenidas o
con movimiento reducido el cambio sigue siendo directo.

La hoja del giro es nueva: 37 ángulos, de unos 3° a 90° desde el perfil (30 de los anteriores, los
que el recorrido llegaba a usar, y 7 de frente a 4° de paso). Los 7 se renderizaron con
`secuencia.py modo=giro n=8 az0=28 az1=56 desde=1`, reutilizando el `encuadre.json` del giro
anterior; la hoja se montó con `hoja=1 n=37` tras juntar los fotogramas y escribir sus ángulos en
`encuadre.json`.

Comprobado (Chromium sin pantalla): grabación del recorrido completo desplazando de verdad, sin
excepciones; 29 capturas (escritorio, móvil emulado, movimiento reducido y calidad baja) con 0
errores y 0 peticiones externas. Las medidas de 101 MB y 57 MB que aparecen más arriba son de la
hoja anterior.
