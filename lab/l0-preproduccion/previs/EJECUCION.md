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
