# Experimento híbrido — resultado (ES-0038)

El colibrí es una secuencia prerenderizada en Cycles (película transparente, 64 muestras, 512 px, color + normales en
espacio de cámara) sobre un plano que mira a cámara. El entorno es tiempo real: fondo, seis cintas (cuatro detrás y dos
delante del ave), 420 partículas, halo y una luz que sigue al puntero.

**Ronda 2.** Las tres secuencias (bucle, giro, vuelo) se rehicieron enteras desde una copia congelada del modelo
unificado en su ronda 3 (`modelo-r3/` en la jaula, la dejó el orquestador), con `colibri.luces()` y la exposición de
la lámina de tres cuartos (0,28). No llevan la ronda 4 de criatura-b (cabeza de frente; el perfil no cambia de forma):
por indicación del orquestador no se repiten. Las cifras de peso de abajo son de esta ronda; **la página con estas
secuencias no está vista en captura todavía.**

## Qué formato ganó

**Hoja de sprites en WebP, con alfa, más una segunda hoja de normales.** Pesos medidos (bytes de los archivos, color +
normales):

| Variante | Bucle, 32 fotogramas (WebP) | Bucle (PNG) | Giro, 36 ángulos (WebP) | Vuelo, 8 fotogramas (WebP) |
|---|---|---|---|---|
| 512 px (escritorio) | **788 KB** (509 + 279) | 8.512 KB | **927 KB** (599 + 327) | 299 KB |
| 384 px (móvil, por defecto) | **552 KB** (391 + 161) | 3.879 KB | **651 KB** (459 + 193) | 186 KB |
| 256 px | **303 KB** (211 + 92) | 1.891 KB | **361 KB** (250 + 111) | 95 KB |

- El objetivo de 1,5 MB en móvil se cumple con margen a 384 px, incluso con normales. En PNG no se cumple ni a 256.
- Pesan algo más que en la ronda 1 (el bucle a 384 px, 552 KB frente a 497) porque el ave ahora tiene color saturado.
- **Fotogramas sueltos**: descartados sin medir; 32 peticiones y 32 texturas no aportan nada frente a una hoja.
- **Vídeo con alfa**: no producido ni medido. Por lo que sé (sin comprobar aquí): Safari e iOS solo aceptan alfa en
  HEVC, el resto en WebM VP9, así que serían dos codificaciones; y un vídeo no se deja gobernar fotograma a fotograma
  por el recorrido con precisión. La hoja no tiene ese problema. WebP lo admite Safari desde la versión 14 (sin probar).
- Riesgo de la hoja: memoria de GPU sin comprimir (calculada, dos texturas RGBA). Bucle: 64 MB a 512 px, 36 MB a 384
  y 16 MB a 256. Giro de 36 ángulos: 72 MB a 512 px, 41 MB a 384 y 18 MB a 256.

## Tamaño y número de fotogramas

- 256 px se veía blando en móvil al acercarse la cámara; a 384 px (remuestreo de áreas de los renders de 512) el
  orquestador lo vio nítido en captura.
- **Bucle**: 32 fotogramas a 12 por segundo con fundido entre vecinos, 2,7 s. Entre fotogramas vecinos de un mismo
  ángulo el fundido vale; **en movimiento no lo he visto**.
- **Error de la página en el giro (rondas 1 a 3, corregido sin ver)**: el sombreador calculaba la celda con
  `mod(f, 6)` y `floor(f / 6)`. Con 6 columnas, en la GPU `18.0 / 6.0` puede dar 2,9999998: la fila baja a 2 y la
  columna sale 6, fuera de la hoja, que es transparente. Por eso en la ronda 3 el ave desaparecía a medio recorrido
  (fotograma 18 de 36), y por eso mismo en la ronda 1 salía semitransparente (fotograma 12 de 24, fundido al 50 % con
  una celda vacía). La hoja y el manifiesto están bien: las 36 celdas están pintadas. El bucle y el vuelo no lo
  sufren porque usan 8 y 4 columnas, que dividen exacto. **Consecuencia: el «fantasma» de la ronda 1 era en parte
  este error, así que no está demostrado que el fundido entre ángulos a 2,6° sea malo**; el doble contorno sí lo vio
  el orquestador. Por defecto el giro no funde; `?sec=giro&mezcla=1` vuelve a fundir, para compararlo ya sin el error.
- **Giro**: la página muestra el ángulo más cercano, sin fundir, y el giro tiene
  36 ángulos para 60° (1,7° por paso; antes 2,6°). Cuesta 927 KB a 512 px y 651 KB a 384 (con 24 ángulos y el color
  antiguo eran 602 y 430). **Si el salto de 1,7° se nota al arrastrar el recorrido no lo sé: hay que verlo en
  movimiento.** Con 48 ángulos la hoja de 512 px sería de 4096 × 3072 y, por regla de tres, unos 1,2 MB.
- **Vuelo**: 8 fotogramas a 8 por segundo. Las alas son el desenfoque de movimiento real de Cycles y no cambian entre
  fotogramas; solo respiran cabeza, cuerpo y cola.

## Integración de la luz

- **Alfa premultiplicado** al subir la textura: en las capturas el recorte no deja filo claro ni oscuro sobre el fondo.
- **Halo** detrás del ave y **cintas por delante**: son lo que más la mete en el mundo.
- **Pase de normales**: la luz del puntero tiñe el ave (cálido donde da, frío donde no) y dibuja un filo. En las
  capturas de la ronda 1 el orquestador distinguió luz izquierda, derecha y «pegado»: el segundo pase se queda.
- **Color grisáceo de la ronda 1**: tenía tres causas y las tres están corregidas. (1) El render no usaba la luz ni
  la exposición de criatura-b: ahora llama a `colibri.luces()` con exposición 0,28 y el fotograma sale en cobalto
  saturado con la garganta cian, como su lámina. (2) Mi compresión de blancos actuaba sobre el canal más alto y
  aplastaba también el cian y el azul claros: ahora solo recorta el exceso común a los tres canales (blanco puro).
  (3) La reiluminación sumaba un difuso cálido sobre el azul y lo agrisaba: ahora tiñe multiplicando y solo suma un
  filo y un brillo pequeños. El premultiplicado no lava: se hace una sola vez, al subir la textura.
- En el vuelo las normales del ala desenfocada son ruido promediado; ahí la reiluminación apenas actúa.

## Recorrido o bucle

Juicio propio, sobre imágenes fijas: **las dos cosas, cada una para lo suyo.**

- El **giro gobernado por el recorrido** es la mejor integración: la cámara orbita de verdad, cintas y partículas se
  desplazan por paralaje y el ave muestra el ángulo que toca. Pero el ave queda congelada salvo el flotar del plano.
- El **bucle por tiempo** da vida, pero la cámara solo puede moverse unos grados antes de que el plano se note.
- Gobernar el fotograma del bucle con el recorrido no aporta: solo adelanta y atrasa las alas.
- Lo que pediría el producto es una rejilla ángulo × tiempo; no se hizo (multiplicaría el peso por el número de ángulos).

## Coste medido

Capturas del orquestador sobre la primera versión (modelo de criatura-a; la geometría de la página no ha cambiado
desde entonces, las hojas sí): Chromium sin pantalla, móvil emulado, equipo
compartido con carga 28–31 sobre 16 núcleos. **Ninguna cifra es de equipo real; no hay fps.**

| | Llamadas de dibujo | Triángulos | ms por cuadro forzado (bucle / giro) |
|---|---|---|---|
| Escritorio 1440 × 900 | 10 | 1.158 (+ 420 puntos) | 3,9 / 1,8 |
| Móvil emulado | 10 | 1.158 (+ 420 puntos) | 8,7 / 10,6 |

Llamadas y triángulos son deterministas. Los milisegundos, con esa carga, solo dicen que el orden de magnitud es el de
la página de viabilidad en su nivel medio; el coste aquí es de relleno (cintas y halo aditivos a pantalla completa).
Render de la secuencia: entre 12 y 40 s por fotograma según la carga; no es medición.

## Qué no convence

- **Nada se ha visto en movimiento**; todo el juicio es sobre capturas fijas. Lo que más depende de ello: si el giro
  sin fundido salta a 1,7° por paso y si el vuelo aguanta.
- **Vuelo: resultado negativo, cerrado.** El desenfoque de alas prerenderizado no aguanta como sprite sobre fondo
  oscuro: en la captura de la página el ala es un velo casi invisible y el ave parece no tener alas (confirmado por
  el orquestador). Cuerpo y cabeza sí salen nítidos y en cobalto. Además el barrido es idéntico en los 8 fotogramas,
  así que no vibra. El batido habría que resolverlo de otra forma; no se invierte más aquí.
- **El bucle de suspensión no bate las alas**: es una cámara lenta con las alas alzadas, no el aleteo de un colibrí.
- **Sin giro de cabeza hacia cámara**: el cuerpo del modelo es un perfil en un plano y no gira la cabeza de lado.
- **El plano mira siempre a cámara**: con órbitas grandes en el bucle el ave no rota y se nota la trampa.
- En el giro el encuadre es justo: en el primer ángulo la punta de la cola llega casi al borde inferior.
- **Las secuencias no llevan la ronda 4** de criatura-b (cabeza de frente). El modelo se carga de una copia congelada
  de la ronda 3 para que no cambie a mitad de render, que es lo que causó el salto de cabeza de la ronda 1.
- La reiluminación actúa sobre un render ya iluminado: la luz original del prerender no se puede quitar.
- El recorte de blancos del sombreador sigue ahí por si el contraluz rosado quema; con la luz nueva puede sobrar.
- Sin probar en Safari, iOS ni ningún equipo real.
