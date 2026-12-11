# ES-0034 — criaturas, diseñador c

Estado: **archivado como aprendizaje** por la dirección nueva del fundador (2026-12-10): el personaje pasa a ser un
colibrí de anatomía natural, sin apéndices. El concepto 6 y su cinta caudal quedan archivados. Del concepto 5 sobrevive
la técnica (plumas como piezas solapadas por tractos), no la premisa de cristal. El trabajo vigente está en `web/`.

## Qué se hizo

Escultura de concepto procedural en Blender (jaula `l1-concepto`, carpeta `criaturas/c/`): espina con cabeceo por
tramos, sección dorsal/ventral asimétrica, plumas con grosor colocadas por tractos sobre la superficie, ala de brazo
corto y mano larga (10 primarias, 6 secundarias, coberteras en tres filas), 10 rectrices, pico de dos mandíbulas.

| Concepto | Idea | Anatomía real | Inventado | Material | Movimiento |
|---|---|---|---|---|---|
| 5 «Mil plumas» | El cuerpo es la suma de ~1.000 plumas-hoja; respira erizando el plumaje | Cuerpo a ~50° suspendido, cabeza nivelada, pecho dominante, ala casi toda primarias | Grosor de las plumas, estela de plumas sueltas | Cristal ahumado gris azulado; azul saturado solo en gorguera y corona | Reposo a media respiración; despegue erizado con cola abierta; viaje alisado con alas fantasma |
| 6 «Pico de espada» (archivado) | Línea pico-cuello-cinta | Proporción de pico espada (pico ≈ 0,8 del cuerpo), se sostiene con el pico alto | Cinta caudal con discos | Satinado metálico oscuro, pico pavonado | En guardia, estocada, tendido |

## Autocrítica (lo que enseñan las imágenes)

- La silueta y el volumen funcionan en negro y en arcilla; se leen como colibrí desde tres cuartos, frente y dorso.
- El plumaje por piezas da relieve real, pero con plumas gruesas y brillo ancho se lee como escamas o piña, no como
  pluma: le faltan barbas, borde blando y variación de tamaño por tracto. Es el fallo «escultura plástica».
- El color quedó demasiado uniforme y saturado en las primeras pasadas; mejoró al oscurecer la base y reservar el azul
  para gorguera y corona, pero sigue lejos de la vara de acabado (destello estrecho roto pluma a pluma).
- Coste: ~1.000–1.600 plumas de 130 triángulos son 130.000–210.000 triángulos por ave. En web eso obliga a instanciar
  y a niveles; es lo que mide `web/`.
- Sin fuente: proporciones de cabeza y cuello, número de coberteras, grosor de pluma.

## Archivos en la jaula (no versionados; los copia el orquestador si los quiere conservar)

Origen `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/c/`:

- Guiones: `criatura.py`, `disenos.py`, `lamina.py` → `lab/l1-colibri/criaturas/c/`. **No los dupliqué en el
  repositorio**: el cambio de dirección llegó antes del cierre y no tengo permiso para copiar archivos.
- Imágenes en `salida/` → `lab/l1-colibri/criaturas/c/aprendizaje/`: `c5-siluetas.png`, `c6-siluetas.png`,
  `c5-volumen.png` (primera pasada, sobreexpuesta), `c6-volumen.png`, `c5-plumaje.png` y `c5-movimiento.png`
  (material anterior al último ajuste), `c6-plumaje.png` (encuadre sin corregir), `c6-movimiento.png`,
  `c5-da1.png` y `c5-da2.png` (640×360; los 1280×720 son `c5-da1-1280.png` y `c5-da2-1280.png`).
- No se hicieron los fotogramas de dirección del concepto 6.

Regenerar una lámina: `tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b
--factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/c/lamina.py -- <5|6>
<siluetas|volumen|plumaje|movimiento|da1|da2>`.
