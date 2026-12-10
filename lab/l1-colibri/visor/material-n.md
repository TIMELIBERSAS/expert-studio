# ES-0026 · material N refinado, en la luz de la experiencia y en el navegador

2026-12-10 · `lookdev-artist` (Claude Fable 5.2). **Exploración: nada es dirección definitiva.** Todo se hizo en el visor (Three.js 0.187.0), sobre `colibri_v2r2_heroe.glb`. Las cifras salen de `medir.mjs` y están en `medidas/2026-12-10-*.json`; lo demás va marcado «juicio propio».

**Ninguna cifra es de un equipo real.** Todo es Chromium sin pantalla con la GPU física de este equipo (AMD Radeon por ANGLE/OpenGL), con el equipo saturado (carga a 1 minuto ≈ 35 sobre 16 núcleos), y el perfil «móvil» es además emulación. La medición real está preparada y sin hacer (`LEEME.md`).

## Qué se ve

| Captura (`capturas/`) | Contenido |
|---|---|
| `lamina-heroe.png` | N refinada en la luz de la experiencia, tres cuartos delantero |
| `lamina-angulos.png`, `lamina-angulos-gris.png` | Lateral, tres cuartos, frontal y posterior a tamaño héroe; la misma en gris |
| `lamina-pequeno.png` | Los cuatro ángulos a tamaño pequeño (cámara 3,2 veces más lejos) |
| `lamina-antes-despues.png` | N original en la luz de estudio · N original en la luz nueva · N refinada |
| `lamina-transmision.png` | Transmisión real frente a sustituto barato, entera y de cerca |
| `lamina-niveles.png` | Calidad alta, media y baja, a tamaño héroe y pequeño |
| `lamina-apariencias.png` | N refinada · laca · núcleo bajo cristal, de frente y por detrás |
| `movil-gpu-n-barrido-auto-alto-n.png` | La tarjeta de resultado en un móvil emulado de 390 px |
| `../estatico/colibri-n.png` | Imagen fija para cuando no hay 3D |

Se abren en vivo con `lamina.html?id=heroe` (y `angulos`, `pequeno`, `antes-despues`, `transmision`, `niveles`, `apariencias`).

## La luz de la experiencia (`luz-experiencia.js`)

Un mapa de entorno generado en local, sin HDR ni luces directas: siete emisores de borde suave sobre negro y un anillo tenue de horizonte. Clave fría alta, franja baja que recorre vientre y tentáculo, dos contraluces estrechos, franja cenital y un relleno corto de frente. Fondo `#05070b`. Sin suelo ni sombra arrojada. Coste por cuadro: ninguno más allá de una textura.

- **Fija en el mundo.** Al rodear al colibrí cambia el carácter: de lado modela, por detrás recorta. `orientar()` permite que acompañe a la cámara si la narrativa lo pide.
- **El horizonte** existe para el canto: en reflexión rasante dibuja una línea fina que separa la silueta del fondo desde cualquier ángulo. Sin él se fundía más canto con el fondo (visto en capturas de trabajo; no hay cifra versionada del «sin»). Con él, el plano héroe queda en el 13,1 %.
- No lleva lima. ES-0020 midió que como luz baja empeora la lectura; si se quiere, que sea un objeto del entorno.

## N refinada (`materiales.js`, traje `n`)

Tres piezas, un mismo criterio: laca azul tinta muy oscura bajo capa transparente, con una **luz interior** baja que pesa donde la superficie mira a la cámara y se apaga en el canto. No es un resplandor: es un suelo de color con forma. El canto lo dibuja la luz, no la emisión.

- **Cuerpo:** base `#0b1d5c`, 45 % metálico, emisión 0,055 (la N original llevaba 0,12 y uniforme).
- **Alas:** algo más claras y menos metálicas, emisión 0,05.
- **Tentáculo:** arranca siendo la laca del cuerpo y se funde, en 0,09 unidades, con un «núcleo bajo piel»: emisión azul vivo 0,26 concentrada en el centro de la forma. La fusión usa los 49 vértices que comparte con el cuerpo: **ya no hay corte recto** en la unión (era el defecto que vio el orquestador en ES-0020).

| Tres cuartos delantero, calidad alta | Luma media | Fundido | Quemado | Croma media · p95 |
|---|---|---|---|---|
| Antes: N original, luz de estudio | 0,294 | 14,4 % | 0,74 % | 0,306 · 0,467 |
| N original, luz de la experiencia | 0,225 | 0,0 % | 0 % | 0,416 · 0,557 |
| Después: N refinada, luz de la experiencia | 0,158 | 9,4 % | 0 % | 0,262 · 0,400 |

La N original, puesta en la luz nueva, es la más saturada de todas y la más plana: un azul uniforme, de juguete (juicio propio, lámina `antes-despues`). La refinada baja la croma un 37 % y recupera el modelado; a cambio, parte del canto vuelve a acercarse al fondo. «Croma» aquí es máx − mín de RGB en pantalla: no es comparable con la de los guiones de Blender.

| N refinada, tamaño héroe | Luma media · p95 | Fundido | Croma media |
|---|---|---|---|
| Lateral | 0,165 · 0,400 | 12,0 % | 0,262 |
| Tres cuartos | 0,156 · 0,384 | 9,4 % | 0,254 |
| Frontal | 0,194 · 0,412 | 4,4 % | 0,234 |
| Posterior | 0,278 · 0,584 | 0,3 % | 0,213 |

A tamaño pequeño el fundido queda entre 0 y 2,4 % y la forma se lee como una silueta azul continua; el tentáculo deja de distinguirse (juicio propio).

**Defectos que veo:**

- **Por detrás las alas se aclaran** (luma p95 0,584, la croma más baja): reflejan la clave casi de canto y tiran a azul grisáceo. Teñir contraluces y horizonte lo redujo, no lo quitó.
- **De frente y de espalda sigue siendo estrecho.** Es la malla; el material no lo arregla.
- El 9–13 % fundido de lateral y tres cuartos está en cantos de alas y cola que no miran a ningún emisor.
- La luz interior es un parche del sombreador de Three.js (`onBeforeCompile`): **no viaja en un GLB** y depende de los nombres internos de la versión 0.187. La N refinada vive en `materiales.js`.
- **No hay render de Cycles de esta versión.** Se ajustó solo en navegador; no hay comparación con Blender.

## Con y sin transmisión

Misma N, mismo encuadre. «Real»: el tentáculo es una piel de cristal (transmisión, índice 1,45) sobre un núcleo emisivo que el visor genera retrayendo la malla del tentáculo. «Barata»: sin pase de transmisión y sin malla extra; el núcleo es la luz interior.

| | Real | Barata |
|---|---|---|
| Triángulos dibujados por cuadro | 67 296 | 29 696 |
| Llamadas de dibujo · programas · texturas | 9 · 5 · 3 | 4 · 2 · 2 |
| `render()` en el hilo principal, escritorio | 6,46 ms | 1,27 ms |
| `render()`, móvil emulado (CPU ×4) | 10,96 ms | 3,58 ms |
| Cuadros por segundo, escritorio · móvil emulado | 33,5 · 39,3 | 50,9 · 50,7 |
| Generar el núcleo al cargar (bloquea la página) | 0,8 – 1,9 s | 0 |
| Croma p95 (entera · de cerca) | 0,490 · 0,576 | 0,412 · 0,443 |

- La transmisión real dibuja la escena dos veces y multiplica por cinco el trabajo de `render()` en escritorio y por tres en el móvil emulado. Los cuadros por segundo llevan el ruido de un equipo saturado; **el tiempo de GPU no está medido**.
- A la vista (juicio propio): la real da un tentáculo más saturado y más plano, con una banda donde empieza el núcleo; la barata se integra mejor con el cuerpo. No veo nada en la real que justifique su coste.
- El núcleo generado es un apaño de laboratorio: si algún día se quiere la real, el núcleo debe venir en el GLB.

**Por eso la N base no usa transmisión en ningún nivel.** `?transmision=real` la fuerza para compararla.

## Calidad adaptativa

| Nivel | Malla | Píxeles (tope) | Antialias | Material | Luma · croma media |
|---|---|---|---|---|---|
| Alto | `v2r2_heroe`, 29 696 tri | ×2 | sí | físico con capa | 0,157 · 0,259 |
| Medio | `v2_movil`, 6 864 tri | ×1,5 | sí | físico con capa | 0,164 · 0,254 |
| Bajo | `v2_lejano`, 1 680 tri | ×1 | no | estándar, sin capa | 0,155 · 0,283 |

- **Alto y medio se ven iguales** a tamaño héroe a 400 px de ancho (lámina `niveles`); la diferencia está en la malla y la resolución.
- **Bajo se nota a tamaño héroe:** facetas en las alas, brillos que chispean por falta de antialias y un azul algo más saturado. A tamaño pequeño es aceptable (juicio propio). Es el nivel para cuando el colibrí está lejos o el equipo no puede.
- La calidad inicial sale de pistas del equipo (táctil pequeña, memoria, núcleos) y baja un nivel si dos ventanas seguidas pasan de 25 ms por cuadro. **Nunca se ha visto actuar en un equipo real.**
- Las cifras de cuadros entre niveles no siguen ningún orden (el nivel medio salió más lento que el alto en las dos pasadas): con el equipo así no dicen nada del coste de cada nivel. Eso es justo lo que debe responder la medición real.

**Si no hay WebGL**, o con `?estatico=1`: imagen fija (`estatico/colibri-n.png`) con texto alternativo, sin cargar Three.js. **Con movimiento reducido:** el mismo 3D en pose fija, sin giro. Las dos cosas están en `--comprobar` (doce de doce). El visor sigue redibujando cada cuadro aunque nada se mueva; en el sitio convendría dibujar solo cuando algo cambia.

## N frente a laca frente a núcleo

| Tres cuartos delantero | Luma media | Fundido | Croma media · p95 | Triángulos dibujados |
|---|---|---|---|---|
| N refinada (base) | 0,157 | 7,7 % | 0,259 · 0,396 | 29 696 |
| Laca (alternativa segura) | 0,162 | 2,3 % | 0,291 · 0,380 | 29 696 |
| Núcleo bajo cristal (secundaria) | 0,199 | 0,3 % | 0,386 · 0,565 | 81 600 |

- **En esta luz la laca se sostiene sola.** Mide la misma luma que la N y se funde menos. La razón por la que nació la N (sobrevivir a un fondo oscuro) pesa menos ahora que la luz está pensada para ese fondo. Lo que la N añade es el tentáculo diferenciado y un centro con profundidad; la legibilidad ya no depende de ella.
- **El núcleo bajo cristal** es el más saturado y el más plano, cuesta casi el triple de triángulos y generar sus núcleos bloqueó la página entre 3,8 y 5,2 s. Sus alas van opacas como las de la N porque el cristal fino se apaga sobre fondo oscuro. No lo recomiendo.

## Autoevaluación (criterios 5 y 6 de `CRITERIOS.md`, 1–4, puntuación propia)

N refinada en esta luz: **3** en riqueza por material y **3** en luz selectiva y espacio negativo, en lateral y tres cuartos. Frontal y posterior, **2**: estrechos, y por detrás las alas pierden el azul. No puntúo el navegador: no hay equipo real.

## Qué decide el fundador

1. **N o laca como base.** Con la luz de la experiencia las dos se leen. ¿Se mantiene la luz propia de la N por el tentáculo y la profundidad, o se vuelve a la laca, que es más simple y viaja en un GLB?
2. **La vista posterior.** Hoy es un contraluz con las alas claras. ¿Es un plano que la narrativa quiere así, o debe conservar el azul?
3. **Luz fija en el espacio o que acompañe a la cámara.** La primera da continuidad espacial y cambia el carácter por plano; la segunda mantiene el mismo retrato desde cualquier ángulo.
