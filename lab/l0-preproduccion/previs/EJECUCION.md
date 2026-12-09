# Registro de ejecución (2026-12-09)

Ejecutó el orquestador, no el especialista. Todo dentro de `tools/sandbox/jaula.sh` (ES-0009, PR #8): sin red, sin GPU, solo una copia de `previs/` en `/work`. Blender 5.1.2, CPU.

| Paso | Código | Tiempo | Resultado |
|---|---|---|---|
| `blockout.py -- --formato 16x9` | 0 | 13 s | `blockout.blend`, 65 objetos |
| `exportar.py` | 0 | 13 s | `camaras.glb` (127 KB), `camaras.json` (365 KB) |
| `verificar.py` | 0 | < 1 s | 43 comprobaciones bien, 0 fallos |
| `animatica.py -- --formato 16x9` | 0 | 249 s | Workbench; `animatica-16x9.mp4` (372 KB) y fotogramas por plano |
| `animatica.py -- --formato 9x16` | 0 | 268 s | Workbench; `animatica-9x16.mp4` (292 KB) y fotogramas por plano |
| Validador de Khronos sobre `camaras.glb` | 0 | < 1 s | 0 errores, 0 advertencias, 9 notas informativas |

Workbench funcionó sin pantalla: no hizo falta Cycles. Se generaron 12 fotogramas por plano (5 en 16:9; 7 en 9:16, con P04a y P04c).

Primeros 16 caracteres del SHA-256 de lo generado (los binarios no se versionan; se entregan aparte):

```
4be7993e918db80c  blockout.blend
057874e6b97fe5ba  camaras.glb
5d0593da47f12b5a  camaras.json
6fb5ad3813c3ad91  animatica-16x9.mp4
32719aab95b01027  animatica-9x16.mp4
```

Los fotogramas por plano se pasaron al revisor independiente como imágenes; `camaras.json` y `camaras.glb`, por ruta de solo lectura.

No comprobado: que una segunda ejecución produzca los mismos bytes; la lectura de los planos por una persona ajena al equipo; el GLB cargado en Three.js.

## Segunda ejecución (2026-12-09, tras la ronda 3: plano 4 vertical y despeje de cámara)

Mismas condiciones: jaula, sin red, sin GPU, Blender 5.1.2, todo regenerado desde cero.

| Paso | Código | Tiempo | Resultado |
|---|---|---|---|
| `blockout.py -- --formato 16x9` | 0 | 1 s | `blockout.blend`, 65 objetos |
| `exportar.py` | 0 | 2 s | `camaras.glb` (127 KB), `camaras.json` (365 KB) |
| `verificar.py` | 0 | < 1 s | **52 comprobaciones bien, 0 fallos**, incluidas las nuevas: destino de P04c dentro del cuadro y cámara a ≥ 1,5 m de todo volumen en los 577 fotogramas de cada formato (con las posiciones exportadas) |
| `animatica.py` 16x9 y 9x16 | 0 y 0 | 169 s y 194 s | Workbench; dos MP4 y 12 fotogramas por plano |
| Validador de Khronos sobre `camaras.glb` | 0 | < 1 s | 0 errores, 0 advertencias |

Lo que se ve (revisión del orquestador sobre los fotogramas): en P04c vertical el Mundo C es ahora un pórtico entero dentro del cuadro, con las piezas llegando a su hueco y el núcleo a la izquierda; en P04 horizontal el pórtico también se reconoce a la derecha. No juzgado en imagen fija: el cruce del dintel por delante del núcleo hacia el fotograma 540 (solo se aprecia en la animática).

```
87c3107339aeaf8b  blockout.blend
dfddcf68037b5d3e  camaras.glb
67171c4ce83f5a43  camaras.json
a5a074164274a8a3  animatica-16x9.mp4
2e76b0df55471008  animatica-9x16.mp4
```
