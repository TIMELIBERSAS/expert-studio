# TRASPASO — ES-0033, plumaje y movimiento

## Qué se entrega
- `plumaje-y-movimiento.md`: método, comparación, recomendación y límites.
- `medidas.json`: cifras transcritas de la salida de los scripts.
- Seis láminas PNG, **sin copiar todavía**: están en la jaula y las copia el orquestador.

## Por copiar (origen en `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/b/`)
| Origen | Destino en el repositorio |
|---|---|
| `entrega/plumaje-ave.png`, `plumaje-tractos.png`, `plumaje-general.png`, `plumaje-detalle.png`, `movimiento-poses.png`, `movimiento-batido.png` (1,59 MB en total) | `lab/l1-colibri/criaturas/b/plumaje/` |
| `plumaje/plumaje.py`, `plumaje/ave.py` | `lab/l1-colibri/criaturas/b/plumaje/` |
| `criatura_lib.py`, `concepto3.py`, `montar.py` (dependencias de los dos anteriores) | `lab/l1-colibri/criaturas/b/` |

**Los scripts se versionaron después, en el primer commit de ES-0036** (duplicados a mano desde la jaula; se comprobó número de líneas y líneas sueltas, no byte a byte). Las láminas PNG siguen pendientes de copia. `ave.py` importa `plumaje.py`, `criatura_lib.py` y dos funciones de `concepto3.py` (`M_ala`, `deformar`).

No se versionan (quedan en la jaula): `plumaje/glb/*.glb` (0-base, 1a, 1b, 1c-sin-realizar, 1c-gn-mesh, 2, 3, ave-alta, ave-baja), `plumaje/tex/*.png`, `plumaje/salida/`.

## Regenerar (de uno en uno, desde la raíz del repositorio)
Prefijo común: `tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode -t 4 --python-exit-code 1 -P`
- Comparación de técnicas: `/work/criaturas/b/plumaje/plumaje.py -- etapa=1`, luego `etapa=2`, `etapa=3` y `etapa=4` (la 4 reimporta los GLB y monta las dos láminas).
- Ave y medidas: `/work/criaturas/b/plumaje/ave.py -- pose=despegue lod=alta medir=1` (o `lod=baja dens=1.0`).
- Mapas: `ave.py -- pose=despegue modo=zonas` y `modo=tallas`.
- Poses: `ave.py -- pose=reposo blur=2`, `pose=despegue`, `pose=vuelo blur=2`, `pose=giro`.
- Tira del batido: `ave.py -- pose=tira res=156x150 "vistas=30,30,85:3.5,0.02,0,0.0" out=/work/criaturas/b/plumaje/salida/tira montar=/work/criaturas/b/entrega/movimiento-batido.png`.
- Láminas de 2×2: `/work/criaturas/b/montar.py -- 2 <salida> <a> <b> <c> <d>`.

## Límites
- Blender 5.1.2, Cycles en CPU con 4 hilos compartidos: los tiempos sirven para comparar entre sí, no como cifra absoluta.
- Ninguna medida de navegador ni de equipo real.
- Boceto de concepto: sin rig, sin presupuesto de triángulos, UV solo en el cuerpo y en los moldes.

## Procedencia
Todo generado por script en la jaula, sin descargas, complementos ni material de terceros. Las láminas del fundador y los fotogramas de referencia generados por IA se usaron solo como vara de medir; no se copiaron ni se partió de ellos. Anatomía y método según `investigacion/criaturas-2026-12-10.md` y `plumaje-produccion-2026-12-10.md`; lo no respaldado va marcado en el documento.
