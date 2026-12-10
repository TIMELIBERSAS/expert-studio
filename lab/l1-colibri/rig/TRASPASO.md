# TRASPASO · ES-0023 rig del colibrí (L1)

Rama `feat/ES-0023-l1-colibri-rig`, sin push. Rol: technical-artist. Jaula: `~/.cache/expert-studio/jaulas/l1-rig` (dentro se ve como `/work`).

## Archivos

| En el repositorio (`lab/l1-colibri/rig/`) | Qué es |
|---|---|
| `rig_comun.py` | Configuración, importación, línea media, esqueleto, pesos, medidores de deformación y colisión |
| `rig_anim.py` | Los tres ciclos, los dos métodos del tentáculo, horneado y acciones |
| `glb_leer.py` | Lectura directa del GLB (JSON y binario) y error de reducción de claves |
| `01_rig.py` | Canal completo: de un GLB de malla a GLB con rig, `.blend` y medidas |
| `02_laminas.py` | Las 11 láminas |
| `03_video.py` | Un mp4 por ciclo |
| `04_tabla.py` | Tablas en Markdown y `medidas_rig.json` |
| `rig.md` | Resultado, tabla medida y lista para la malla V2 |

Los scripts de la jaula (`/work/rig/`) son copia idéntica de estos (comprobado con `git diff --no-index`).

## Reproducir

Desde la raíz del worktree, uno cada vez y en este orden. Los scripts deben estar en `~/.cache/expert-studio/jaulas/l1-rig/rig/` y las mallas en `~/.cache/expert-studio/jaulas/l1-rig/malla/`.

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/01_rig.py -- /work/malla/colibri_B_heroe.glb
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/01_rig.py -- /work/malla/colibri_B_movil.glb
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/02_laminas.py
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/03_video.py
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/04_tabla.py
```

- `01_rig.py` decide el nivel por el nombre del archivo (`heroe` o `movil`). Para la malla V2: el mismo comando con la ruta del GLB nuevo.
- `02_laminas.py` admite nombres para rehacer solo algunas: `-- esqueleto pesos reposo aleteo avance deformaciones tentaculo colisiones frecuencia fallos movil`.
- No usar `--log-level`: genera decenas de MB de salida.
- Tiempos medidos: héroe 61 s, móvil 104 s.

## Salidas en la jaula (`/work/out/`)

| Archivo | Se versiona |
|---|---|
| `colibri_rig_heroe.glb` (569 044 bytes), `colibri_rig_movil.glb` (250 836 bytes) | no |
| `rig.blend` (héroe), `rig_movil.blend` | no |
| `video/reposo.mp4`, `video/aleteo.mp4`, `video/avance.mp4` (640×360, 24 fps) | no |
| `variantes/*.glb` (pruebas de reducción de claves) | no |
| `rig_heroe.npz`, `rig_movil.npz` (pesos y ciclos que leen las láminas) | no |
| `medidas_rig_heroe.json`, `medidas_rig_movil.json`, `medidas_video.json`, `tabla_rig.md` | no (intermedios) |
| `medidas_rig.json` (resumen, 41 KB) | **sí, por copiar** |
| `laminas/01…11*.png` (11 archivos, ≤ 640 px, 1,1 MB en total) | **sí, por copiar** |

## Por copiar al repositorio

No tengo `cp`. El orquestador copia:

- `~/.cache/expert-studio/jaulas/l1-rig/out/laminas/*.png` → `lab/l1-colibri/rig/laminas/`
- `~/.cache/expert-studio/jaulas/l1-rig/out/medidas_rig.json` → `lab/l1-colibri/rig/medidas_rig.json`

El orquestador copió láminas y `medidas_rig.json` el 2026-12-09 y pasó los dos GLB por el validador de Khronos (`validacion-khronos.txt`).

## Para el visor (ES-0021)

- Animaciones: `reposo`, `aleteo`, `avance`. `aleteo` solo toca las alas; las otras dos no las tocan. Se reproducen a la vez con `AnimationMixer`, sin mezcla de pesos.
- `aleteo` dura 0,333 s (3 Hz). Con `timeScale` se acelera; por encima de 4 Hz a 24 fps o de 10 Hz a 60 fps deja de leerse (ver `rig.md`).
- Un skin de 21 huesos compartido por 5 mallas; máximo 4 influencias.

## Procedencia

- Mallas de entrada: `colibri_B_heroe.glb` y `colibri_B_movil.glb`, tal como estaban en `malla/` de la jaula (malla V1, provisional; no comprobé de qué encargo salen).
- Hitos del esqueleto: derivados de la geometría del isotipo; la marca no se copió al repositorio.
- Sin dependencias externas: solo Blender 5.1.2 y su Python con NumPy. Sin red.
