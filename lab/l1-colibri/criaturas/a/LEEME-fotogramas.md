# ES-0037 — Fotogramas del colibrí en el universo

Entregable 6 del objetivo artístico. Escena y ave propios, Blender 5.1.2, Cycles en CPU. Sin IA generativa.

## Qué hay
- `universo.py`: la escena reutilizable. Cintas de luz, filamentos, destellos, tres cúpulas de cristal con interior ámbar, todo por script y con posiciones en tablas (`CUPULAS`, `CINTAS`).
- `u1_fotograma.py`: un fotograma por ejecución. Cada uno es una fila de la tabla `F`: dónde se rueda, pose y giro del ave, encuadre, lente, diafragma y luz.
- `u9_hoja.py`: reducciones a 640 px y la hoja.

El ave entra por una sola llamada, `universo.ave()`, que importa el módulo `colibri` de ES-0036 (sin copiar la malla).

## De qué depende regenerar
- **El módulo `colibri.py` no está en esta rama.** Está en la rama `feat/ES-0036-l1-colibri-unificado`, commit `488c05d`, ruta `lab/l1-colibri/criaturas/b/unificado/colibri.py` (su último cambio es `a1c7c93`, ronda 4 de ES-0036).
- Hay que copiar ese archivo a `criaturas/b/unificado/colibri.py` de la jaula (`/work/criaturas/b/unificado/` visto desde dentro). `universo.ave()` lo importa de ahí.
- Los cinco PNG entregados se hicieron con ese estado: el orquestador comparó el `colibri.py` de la jaula con el de `488c05d` y son iguales. Con otra revisión del módulo las imágenes cambian.
- `colibri.py` importa a su vez `criatura_comun.py` y `conceptos_a.py` de `/work/criaturas/a/`, que sí están en esta rama.
- Con el argumento `doble` se usa el modelo de ES-0032 y no se toca nada de criatura-b (ni el modelo ni sus luces); la salida lleva `-doble` en el nombre.

## Imágenes (jaula `criaturas/a/salida/`; las copia el orquestador a esta carpeta)
| Archivo | Qué muestra |
|---|---|
| `fotogramas-640.png` | Hoja con los cuatro, en el orden del guion. |
| `f03-vida-640.png` | Primer plano: el ave vuelve la cabeza hacia cámara, garganta cian, una cúpula ámbar desenfocada detrás. |
| `f02-revelacion-640.png` | Silueta a contraluz sobre una cinta violeta, con filo cálido. |
| `f05-ecosistema-640.png` | Plano general: el ave en primer término y tres cúpulas en profundidad unidas por filamentos. |
| `f04-movimiento-640.png` | El ave parte hacia una cúpula, alas fundidas por desenfoque de movimiento. |

Los originales (1280×720; f03 y f04 a 960×540) quedan en la jaula con el mismo nombre sin `-640`.

## Regenerar
```
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/a/u1_fotograma.py -- f03
```
Lo mismo con `f02`, `f05`, `f04`; `universo` da la escena sin ave; `prueba` la saca a 480×270. Después, `-P /work/criaturas/a/u9_hoja.py` sin argumentos.

## Ronda 2 (qué cambió)
- **Vía sobria de f02 para todos**: cada fotograma elige sus cintas (`universo=dict(cintas={índice: fuerza})`); una dominante y, como mucho, una tenue. Una sola línea por unión entre cúpulas.
- **Interiores**: sin textura de ladrillo. Volúmenes oscuros y limpios (losas en voladizo y pórtico, láminas esbeltas, terrazas) y la luz ámbar sale por rendijas y bandas emisoras.
- **Atmósfera**: velo por distancia sobre el cristal y la base de cada cúpula (`velar`), además de la atenuación de la emisión. Cúpulas a 10, 20 y 38 unidades de cámara en f05.
- **Alas**: reciben solo una fracción de la luz (enlace de luces), para que no se enciendan en blanco.
- **f03** usa `colibri.luces` de criatura-b (punto de luz del ojo); **f04** usa su vuelo con desenfoque de movimiento real.

## Lo que no funcionó o queda flojo
- **Resolución y muestras recortadas** por el tope de 600 s: 24–32 muestras con reducción de ruido; f03 y f04 a 960×540.
- **La atmósfera sigue siendo un truco de sombreador**, no un volumen: vela las cúpulas, pero no hay rayos ni halos de luz en el aire.
- **f03** (ronda 3, cabeza nueva de criatura-b a tres cuartos frontal): el ojo es pequeño en cuadro aunque lleva su punto de luz; el tramo de cinta es muy tenue; el borde claro del ala lejana asoma junto al pecho.
- **f02**: el ala cercana, en silueta sobre negro, casi se pierde; el filo sale rosado en cuerpo y ala lejana, pero casi blanco en cola y coronilla.
- **f04**: el barrido de las alas es pálido y poco denso; la cola se quema en una raya blanca. No hay estela.
- **f05**: el ave queda oscura; se reconoce por contorno, pero el filo rosado apenas asoma.
- El resplandor y la viñeta se aplican después, sobre el PNG, no en el render.

## Procedencia
Todo generado por script en la jaula; sin descargas ni dependencias nuevas. El intento anterior con IA (`hoja-universo.png`) no se usó ni se copió.
