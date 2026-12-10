# TRASPASO · ES-0023 rig del colibrí (L1)

Rama `feat/ES-0023-l1-colibri-rig`, sin push. Rol: technical-artist. Jaula: `~/.cache/expert-studio/jaulas/l1-rig` (dentro se ve como `/work`).

## Archivos

| En el repositorio (`lab/l1-colibri/rig/`) | Qué es |
|---|---|
| `rig_comun.py` | Configuración, importación, línea media, esqueleto, pesos, medidores de deformación y colisión |
| `rig_anim.py` | Los tres ciclos, los dos métodos del tentáculo, horneado y acciones |
| `glb_leer.py` | Lectura directa del GLB (JSON y binario) y error de reducción de claves |
| `01_rig.py` | Canal completo: de un GLB de malla a GLB con rig, `.blend` y medidas |
| `02_laminas.py` | Las 11 láminas de la V1 (se versionan 8) |
| `03_video.py` | Un mp4 por ciclo |
| `04_tabla.py` | Tablas en Markdown y `medidas_rig.json` |
| `rig.md` | Resultado, tabla medida y lista para la malla V2 |

Los scripts de la jaula (`/work/rig/`) son copia idéntica de estos (comprobado con `git diff --no-index`).

## Preparar la jaula desde el checkout

Blender solo ve la carpeta de la jaula (dentro, `/work`). Antes de reproducir hay que llevar allí los scripts y las mallas. Lo ejecuta quien regenera, desde la raíz del worktree:

```zsh
mkdir -p ~/.cache/expert-studio/jaulas/l1-rig/rig ~/.cache/expert-studio/jaulas/l1-rig/malla ~/.cache/expert-studio/jaulas/l1-rig/malla-v2
cp lab/l1-colibri/rig/*.py ~/.cache/expert-studio/jaulas/l1-rig/rig/
```

Qué se copia y adónde:

| Qué | Adónde en la jaula | De dónde sale |
|---|---|---|
| Los 11 `.py` de `lab/l1-colibri/rig/` | `rig/` | este repositorio (la orden `cp` de arriba) |
| `colibri_B_heroe.glb`, `colibri_B_movil.glb` (malla V1) | `malla/` | no están en el repositorio (los GLB no se versionan). Los dejó el orquestador en la jaula; no comprobé de qué encargo salen |
| `colibri_v2_heroe.glb`, `colibri_v2_movil.glb` (malla V2) | `malla-v2/` | salida de ES-0019 (modelado V2); los dejó el orquestador. Tampoco se versionan |

Las salidas se escriben solas en `out/` y `out/v2/`. No escribo aquí las órdenes `cp` de las mallas porque no sé su ruta de origen fuera de la jaula. Esta preparación no la ejecuté yo tal cual: en mi sesión los scripts se escribieron directamente en la jaula y las mallas ya estaban.

## Reproducir

Desde la raíz del worktree, uno cada vez y en este orden, con la jaula preparada como arriba.

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/01_rig.py -- /work/malla/colibri_B_heroe.glb
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/01_rig.py -- /work/malla/colibri_B_movil.glb
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/02_laminas.py
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/03_video.py
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/04_tabla.py
```

- `01_rig.py` decide el nivel por el nombre del archivo (`heroe` o `movil`). Solo sirve para la malla V1 (piezas separadas). **Para la malla V2 no se usa `01_rig.py`: el canal es `05_rig_v2.py`** (sección «V2», más abajo). El contrato de cada canal está en `rig.md`, «Contrato de entrada».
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
| `laminas/01…11*.png` (11 archivos, ≤ 640 px, 1,1 MB en total) | 8 sí; `03-reposo-8-poses.png`, `05-avance-8-poses.png` y `10-heroe-y-movil.png` no |

## Por copiar al repositorio

No tengo `cp`. El orquestador copia:

- De `~/.cache/expert-studio/jaulas/l1-rig/out/laminas/` solo estas ocho: `01-esqueleto.png`, `02-pesos.png`, `04-aleteo-8-poses.png`, `06-deformaciones.png`, `07-tentaculo-metodos.png`, `08-colisiones.png`, `09-aleteo-frecuencia.png`, `11-fallos-que-pide-la-malla.png` → `lab/l1-colibri/rig/laminas/`
- De `~/.cache/expert-studio/jaulas/l1-rig/out/v2/laminas/` solo estas cuatro: `12-v2-esqueleto-y-pesos.png`, `13-v2-ciclos.png`, `14-v1-frente-a-v2.png`, `15-v2-fallos.png` → `lab/l1-colibri/rig/laminas/`
- `~/.cache/expert-studio/jaulas/l1-rig/out/medidas_rig.json` → `lab/l1-colibri/rig/medidas_rig.json`

El orquestador copió láminas y `medidas_rig.json` el 2026-12-09 y pasó los dos GLB por el validador de Khronos (`validacion-khronos.txt`).

**Límite de 12 PNG.** En `lab/l1-colibri/rig/laminas/` quedan 12: de la V1, `01`, `02`, `04`, `06`, `07`, `08`, `09` y `11`; de la V2, `12` a `15`. En la ronda 2 el orquestador retiró del repositorio las tres que menos sostienen el documento: `03-reposo-8-poses.png` y `05-avance-8-poses.png` (ciclos lentos que en imagen fija apenas se distinguen; juicio propio) y `10-heroe-y-movil.png` (el móvil ya está en las tablas). Siguen en la jaula, en `~/.cache/expert-studio/jaulas/l1-rig/out/laminas/`, y se regeneran con `02_laminas.py -- reposo avance movil`.

**Comprobación de la V1 tras la segunda parte (ronda 2).** Después de tocar `rig_comun.py` y `rig_anim.py` volví a ejecutar `01_rig.py` (héroe y móvil) y `04_tabla.py`. El `medidas_rig.json` regenerado solo difiere del versionado en `segundos` (héroe 60,6 → 27,6; móvil 103,9 → 11,2), comprobado con `git diff --no-index`: ninguna medida, tamaño ni cuenta del GLB cambió. No hace falta volver a copiarlo. Los dos GLB de la V1 de la jaula se reescribieron en esa ejecución; el JSON da los mismos bytes (569 044 y 250 836), pero no comparé los archivos byte a byte con los que pasaron el validador. No regeneré láminas ni vídeos de la V1.

## Para el visor (ES-0021)

- Animaciones: `reposo`, `aleteo`, `avance`. `aleteo` solo toca las alas; las otras dos no las tocan. Se reproducen a la vez con `AnimationMixer`, sin mezcla de pesos.
- `aleteo` dura 0,333 s (3 Hz). Con `timeScale` se acelera; por encima de 4 Hz a 24 fps o de 10 Hz a 60 fps deja de leerse (ver `rig.md`).
- Un skin de 21 huesos compartido por 5 mallas; máximo 4 influencias.

## Procedencia

- Mallas de entrada: `colibri_B_heroe.glb` y `colibri_B_movil.glb`, tal como estaban en `malla/` de la jaula (malla V1, provisional; no comprobé de qué encargo salen).
- Hitos del esqueleto: derivados de la geometría del isotipo; la marca no se copió al repositorio.
- Sin dependencias externas: solo Blender 5.1.2 y su Python con NumPy. Sin red.

## V2

Segunda parte, misma rama, sin push. El rig reaplicado a la malla V2 de ES-0019. Resultado y cifras: sección «V2» de `rig.md`.

### Archivos nuevos o cambiados

| En `lab/l1-colibri/rig/` | Qué es |
|---|---|
| `rig_v2.py` (nuevo) | Análisis y pesos para la V2: piel que se bifurca, cola, cuello por planos, manguito del ala, aros de ventosa |
| `05_rig_v2.py` (nuevo) | Canal V2: de un GLB V2 a GLB con rig, `.blend`, recorridos libres y medidas |
| `06_laminas_v2.py` (nuevo) | Las 4 láminas V2 (12 a 15) |
| `07_tabla_v2.py` (nuevo) | Tablas y `medidas_rig_v2.json`, con la comparación V1 frente a V2 |
| `rig_comun.py` (cambiado) | `importar` acepta los nombres de la V2 y puede conservar normales; eje de aleteo configurable |
| `rig_anim.py` (cambiado) | Factores `AVANCE` y `REPOSO`; por defecto valen lo de la V1 |
| `02_laminas.py` (cambiado) | Se puede importar desde `06_laminas_v2.py` |

Copia idéntica a `/work/rig/` de la jaula (comprobado con `git diff --no-index`, sin salida en los siete).

### Reproducir la V2

Desde la raíz del worktree, uno cada vez y en este orden. Las mallas V2 deben estar en `~/.cache/expert-studio/jaulas/l1-rig/malla-v2/`. Los pasos 3 y 4 necesitan además las salidas de la V1 en `/work/out/` (`rig.blend`, `rig_heroe.npz`, `medidas_rig.json`).

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/05_rig_v2.py -- /work/malla-v2/colibri_v2_heroe.glb
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/05_rig_v2.py -- /work/malla-v2/colibri_v2_movil.glb
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/06_laminas_v2.py -- heroe
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-rig -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/07_tabla_v2.py
```

- `05_rig_v2.py` decide el nivel por el nombre del archivo. Tiempos medidos: héroe 40 a 66 s, móvil 12 a 18 s.
- `06_laminas_v2.py` admite nombres: `-- heroe esqueleto ciclos comparacion fallos`. Con `movil` escribe las mismas láminas con el sufijo `-movil` (no se entregan).
- Las cuatro órdenes se ejecutaron tal cual con código 0. La última ejecución de `05_rig_v2.py` es anterior a un cambio de dos comentarios en ese archivo; no lo volví a lanzar.

### Salidas en la jaula (`/work/out/v2/`)

| Archivo | Se versiona |
|---|---|
| `colibri_v2_rig_heroe.glb` (1 127 160 bytes), `colibri_v2_rig_movil.glb` (326 384 bytes) | no |
| `rig_v2_heroe.blend`, `rig_v2_movil.blend`, `rig_v2_heroe.npz`, `rig_v2_movil.npz` | no |
| `medidas_rig_v2_heroe.json`, `medidas_rig_v2_movil.json`, `tabla_rig_v2.md` | no (intermedios) |
| `medidas_rig_v2.json` (resumen) | **sí, por copiar** |
| `laminas/12-v2-esqueleto-y-pesos.png`, `13-v2-ciclos.png`, `14-v1-frente-a-v2.png`, `15-v2-fallos.png` (≤ 638 px) | **sí, por copiar** |

### Por copiar al repositorio (V2)

- `~/.cache/expert-studio/jaulas/l1-rig/out/v2/laminas/12-v2-esqueleto-y-pesos.png`, `13-v2-ciclos.png`, `14-v1-frente-a-v2.png`, `15-v2-fallos.png` → `lab/l1-colibri/rig/laminas/`
- `~/.cache/expert-studio/jaulas/l1-rig/out/v2/medidas_rig_v2.json` → `lab/l1-colibri/rig/medidas_rig_v2.json`

En esa carpeta hay también láminas `*-movil.png` de pruebas intermedias, anteriores a los últimos cambios: no se copian.

### Para el visor (V2)

- Mismos nombres de animación y de hueso que en la V1. Un skin de 21 huesos compartido por 3 mallas (el cuerpo trae dos primitivas, una por material); máximo 4 influencias.
- El aleteo ya no es simétrico respecto al reposo: el hombro va de −35° a +65°.
- Los GLB V2 no han pasado por el validador de Khronos ni por el visor.

### Procedencia (V2)

- Mallas de entrada: `colibri_v2_heroe.glb` y `colibri_v2_movil.glb` de ES-0019, tal como estaban en `malla-v2/` de la jaula. Interfaz leída en `TRASPASO.md` y `presupuestos-v2.md` de ese encargo.
- `colibri_v2_lejano.glb` no se usó: el encargo pedía héroe y móvil.
- Sin dependencias nuevas.
