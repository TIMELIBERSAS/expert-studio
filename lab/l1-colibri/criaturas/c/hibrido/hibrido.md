# Experimento híbrido — resultado (ES-0038)

El colibrí es una secuencia prerenderizada en Cycles (película transparente, 48 muestras, 512 px, color + normales en
espacio de cámara) sobre un plano que mira a cámara. El entorno es tiempo real: fondo, seis cintas (cuatro detrás y dos
delante del ave), 420 partículas, halo y una luz que sigue al puntero.

## Qué formato ganó

**Hoja de sprites en WebP, con alfa, más una segunda hoja de normales.** Pesos medidos (bytes de los archivos, modelo
unificado, bucle de 32 fotogramas):

| Variante | Hoja | Color WebP | Normales WebP | Total WebP | Total PNG |
|---|---|---|---|---|---|
| 512 px (escritorio) | 4096 × 2048 | 429 KB | 271 KB | **700 KB** | 8.045 KB |
| 384 px (móvil, por defecto) | 3072 × 1536 | 344 KB | 154 KB | **497 KB** | 3.648 KB |
| 256 px | 2048 × 1024 | 184 KB | 91 KB | **276 KB** | 1.784 KB |

- El objetivo de 1,5 MB en móvil se cumple con margen a 384 px, incluso con normales. En PNG no se cumple ni a 256.
- El giro (24 fotogramas, modelo unificado), color + normales en WebP: 602 KB a 512 px, 430 KB a 384 y 236 KB a 256.
- **Fotogramas sueltos**: descartados sin medir; 32 peticiones y 32 texturas no aportan nada frente a una hoja.
- **Vídeo con alfa**: no producido ni medido. Por lo que sé (sin comprobar aquí): Safari e iOS solo aceptan alfa en
  HEVC, el resto en WebM VP9, así que serían dos codificaciones; y un vídeo no se deja gobernar fotograma a fotograma
  por el recorrido con precisión. La hoja no tiene ese problema. WebP lo admite Safari desde la versión 14 (sin probar).
- Riesgo de la hoja: memoria de GPU sin comprimir. Las dos texturas ocupan 64 MB a 512 px, 38 MB a 384 y 16 MB a 256.

## Tamaño y número de fotogramas

- 256 px se veía blando en móvil al acercarse la cámara (observación del orquestador sobre captura). 384 px se saca
  de los mismos renders de 512 por remuestreo de áreas y pesa 497 KB. **Sin ver todavía en captura.**
- 32 fotogramas a 12 por segundo con fundido entre vecinos dan un bucle de 2,7 s. **Solo lo he visto en imágenes
  fijas**: no puedo afirmar que no se note el salto ni que el fundido no deje doble contorno en las alas.
- El giro usa 24 fotogramas para 60° (2,6° por paso), también con fundido.

## Integración de la luz

- **Alfa premultiplicado** al subir la textura: en las capturas el recorte no deja filo claro ni oscuro sobre el fondo.
- **Halo** detrás del ave y **cintas por delante**: son lo que más la mete en el mundo.
- **Pase de normales**: permite que la luz del puntero tiña el ave (cálido donde da, frío donde no) y dibuje un filo.
  En la primera versión la diferencia con el «vídeo pegado» era muy sutil; la subí. **La versión nueva no está vista.**
  Si tras la captura sigue sin notarse, el segundo pase no compensa sus 154–271 KB y su textura.
- **Arco blanco en la coronilla**: venía del contraluz del prerender, quemado. Ahora el sombreador comprime lo que
  llega casi blanco. Es un parche: lo correcto es bajar esa luz en el render.

## Recorrido o bucle

Juicio propio, sobre imágenes fijas: **las dos cosas, cada una para lo suyo.**

- El **giro gobernado por el recorrido** es la mejor integración: la cámara orbita de verdad, cintas y partículas se
  desplazan por paralaje y el ave muestra el ángulo que toca. Pero el ave queda congelada salvo el flotar del plano.
- El **bucle por tiempo** da vida, pero la cámara solo puede moverse unos grados antes de que el plano se note.
- Gobernar el fotograma del bucle con el recorrido no aporta: solo adelanta y atrasa las alas.
- Lo que pediría el producto es una rejilla ángulo × tiempo; no se hizo (multiplicaría el peso por el número de ángulos).

## Coste medido

Capturas del orquestador sobre la primera versión (modelo de criatura-a): Chromium sin pantalla, móvil emulado, equipo
compartido con carga 28–31 sobre 16 núcleos. **Ninguna cifra es de equipo real; no hay fps.**

| | Llamadas de dibujo | Triángulos | ms por cuadro forzado (bucle / giro) |
|---|---|---|---|
| Escritorio 1440 × 900 | 10 | 1.158 (+ 420 puntos) | 3,9 / 1,8 |
| Móvil emulado | 10 | 1.158 (+ 420 puntos) | 8,7 / 10,6 |

Llamadas y triángulos son deterministas. Los milisegundos, con esa carga, solo dicen que el orden de magnitud es el de
la página de viabilidad en su nivel medio; el coste aquí es de relleno (cintas y halo aditivos a pantalla completa).
Render de la secuencia: entre 14 y 45 s por fotograma según la carga; no es medición.

## Qué no convence

- **El modelo unificado cambió durante el render del bucle.** Los fotogramas 0–23 son de la cabeza anterior y los
  24–31 de una posterior (pico algo distinto): hay un salto pequeño dos veces por vuelta. Tampoco recoge la ronda 3
  de criatura-b (cabeza alargada, ala lejana sin blanco). Por indicación del orquestador no se repitió; se cura con
  `rehacer=1` en las tres tandas. El giro sí salió entero con un mismo estado del modelo (unión 11–12 comprobada).
- **Nada se ha visto en movimiento**; todo el juicio es sobre capturas fijas.
- **Las alas no baten**: es una suspensión a cámara lenta con las alas alzadas, no el aleteo real de un colibrí.
- **Sin giro de cabeza hacia cámara**: el cuerpo del modelo es un perfil en un plano y no gira la cabeza de lado.
- **El plano mira siempre a cámara**: con órbitas grandes en el bucle el ave no rota y se nota la trampa.
- En el giro el encuadre es justo: la punta del ala llega casi al borde superior en los primeros fotogramas.
- Las luces del render son las de la lámina de criatura-b copiadas por valor, no su `colibri.luces()` nueva.
- La reiluminación es aditiva sobre un render ya iluminado: la luz original del prerender no se puede quitar.
- Sin probar en Safari, iOS ni ningún equipo real.
