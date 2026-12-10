# ES-0037 — Fotogramas del colibrí en el universo

Entregable 6 del objetivo artístico. Escena y ave propios, Blender 5.1.2, Cycles en CPU. Sin IA generativa.

## Qué hay
- `universo.py`: la escena reutilizable. Cintas de luz, filamentos, destellos, tres cúpulas de cristal con interior ámbar, todo por script y con posiciones en tablas (`CUPULAS`, `CINTAS`).
- `u1_fotograma.py`: un fotograma por ejecución. Cada uno es una fila de la tabla `F`: dónde se rueda, pose y giro del ave, encuadre, lente, diafragma y luz.
- `u9_hoja.py`: reducciones a 640 px y la hoja.

El ave entra por una sola llamada, `universo.ave()`. Hoy carga el modelo unificado de ES-0036 desde `/work/criaturas/b/unificado` (solo lectura, sin copiar la malla). Si criatura-b lo pule, basta repetir los renders. Con el argumento `doble` se usa el modelo de ES-0032.

## Imágenes (jaula `criaturas/a/salida/`; las copia el orquestador a esta carpeta)
| Archivo | Qué muestra |
|---|---|
| `fotogramas-640.png` | Hoja con los cuatro, en el orden del guion. |
| `f03-vida-640.png` | Primer plano: el ave vuelve la cabeza hacia cámara, garganta cian, una cúpula ámbar desenfocada detrás. |
| `f02-revelacion-640.png` | Silueta a contraluz sobre una cinta violeta, con filo cálido. |
| `f05-ecosistema-640.png` | Plano general: el ave en primer término y tres cúpulas en profundidad unidas por filamentos. |
| `f04-movimiento-640.png` | El ave parte hacia una cúpula, alas en abanico de batida. |

Los originales (1280×720; f03 y f04 a 960×540) quedan en la jaula con el mismo nombre sin `-640`.

## Regenerar
```
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/a/u1_fotograma.py -- f03
```
Lo mismo con `f02`, `f05`, `f04`; `universo` da la escena sin ave; `prueba` la saca a 480×270. Después, `-P /work/criaturas/a/u9_hoja.py` sin argumentos.

## Lo que no funcionó o queda flojo
- **Resolución y muestras recortadas** por el tope de 600 s: 24 muestras con reducción de ruido; f03 y f04 a 960×540. Hay zonas algo lavadas por el filtro.
- **Sin atmósfera real.** La profundidad es un truco: la emisión se atenúa con la distancia. Las cúpulas lejanas no se velan, solo se ven más pequeñas.
- **Interiores de las cúpulas esquemáticos**: bloques con ventanas por textura de ladrillo. De lejos funcionan; en f04, de cerca, se leen como maqueta.
- **f05 sigue cargado**: la cinta superior y los haces de filamentos compiten con las cúpulas. Es el que más riesgo tiene de leerse como ilustración.
- **f03**: el ave mira a tres cuartos, no del todo a cámara; el ojo tiene brillo pero es pequeño en el cuadro. El fondo violeta ocupa demasiado.
- **f02**: el ala lejana queda iluminada, no en silueta pura; el filo es más blanco que cálido en las alas.
- **f04**: la batida son copias semitransparentes del ala, no desenfoque de movimiento; no hay estela. El borde de otra cúpula se cuela a la izquierda.
- El resplandor y la viñeta se aplican después, sobre el PNG, no en el render.

## Procedencia
Todo generado por script en la jaula; sin descargas ni dependencias nuevas. El intento anterior con IA (`hoja-universo.png`) no se usó ni se copió.
