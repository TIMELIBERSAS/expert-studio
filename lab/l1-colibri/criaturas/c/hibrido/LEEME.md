# Experimento híbrido — colibrí prerenderizado en una escena en tiempo real (ES-0038)

Página de prueba, no producto. Three.js 0.187.0 de `lab/l1-colibri/visor/node_modules/three`; sin dependencias nuevas.

## Abrir

```
python3 -m http.server 8141 --bind 127.0.0.1 --directory lab
```

y abrir `http://127.0.0.1:8141/l1-colibri/criaturas/c/hibrido/`. Necesita las hojas en `hibrido/sec/` (no versionadas):
se generan en la jaula y se copian desde `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/c/hibrido/hojas/`.

| Parámetro | Qué hace |
|---|---|
| `?sec=bucle\|giro\|vuelo` | suspensión en bucle, giro de cámara horneado que gobierna el recorrido (ángulo más cercano, sin fundir), o vuelo con alas desenfocadas |
| `?fot=tiempo\|recorrido` | en el bucle, qué mueve el fotograma |
| `?relum=0` | sin reiluminación: el «vídeo pegado» de referencia; la hoja de normales no se descarga |
| `?ave=u\|a1` | modelo unificado de ES-0036 (por defecto; si falta su hoja, cae a a1) o el de criatura-a |
| `?var=entera\|media\|mitad`, `?fmt=webp\|png` | hoja de 512, 384 o 256 px (pantalla estrecha: 384) y formato |
| `?p=`, `?px=`, `?py=` | recorrido (0…1) y puntero (−1…1) fijos, para capturas |
| `?ver=normales`, `?mezcla=0`, `?limpio` | pase de normales, sin fundido entre fotogramas, sin rótulos |

## Regenerar la secuencia (en la jaula, una ejecución cada vez)

```
J="tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/c/hibrido/secuencia.py --"
$J ave=u modo=bucle n=32 tam=512 cols=8 desde=0 hasta=16 rehacer=1
$J ave=u modo=bucle n=32 tam=512 cols=8 desde=16 hasta=32 rehacer=1
$J ave=u modo=bucle n=32 tam=512 cols=8 hoja=1
$J ave=u modo=giro n=36 tam=512 cols=6 desde=0 hasta=20 rehacer=1
$J ave=u modo=giro n=36 tam=512 cols=6 desde=20 hasta=36 rehacer=1
$J ave=u modo=giro n=36 tam=512 cols=6 hoja=1
$J ave=u modo=vuelo n=8 tam=512 cols=4 rehacer=1
$J ave=u modo=vuelo n=8 tam=512 cols=4 hoja=1
```

`secuencia.py` (copia en esta carpeta) carga el ave por la llamada de su autor, sin modificarla: `ave=u` (unificado,
`colibri.construir` + `colibri.luces`) o `ave=a1` (criatura-a). El unificado se importa de `modelo=<carpeta>`, por
defecto `/work/criaturas/c/hibrido/modelo-r3` (copia congelada de la ronda 3 que dejó el orquestador, para que el
modelo no cambie a mitad de render); para otra versión, `modelo=/work/criaturas/b/unificado` con `rehacer=1` en todas
las tandas. Parámetros: `ave`, `modo` (`bucle`, `giro`, `vuelo`), `n`, `tam`, `muestras`, `desde`, `hasta`, `cols`,
`az0`, `az1`, `hoja`, `rehacer`, `modelo`. Los fotogramas existentes se saltan salvo con `rehacer=1`; una secuencia
reanudada conserva el encuadre del primer fotograma.

## Dependencias en la jaula

`secuencia.py` no funciona solo: importa módulos de otros dos diseñadores que **no están en esta rama**. Dentro de la
jaula (`/work` = `~/.cache/expert-studio/jaulas/l1-concepto`) tienen que estar en estas rutas exactas:

| Módulo | Quién lo usa | Ruta en la jaula | Origen en el repositorio |
|---|---|---|---|
| `criatura_comun.py` | `secuencia.py` siempre (escena, cámara, luces, render, lectura) y `colibri.py` | `/work/criaturas/a/` | `lab/l1-colibri/criaturas/a/`, criatura-a (rama `feat/ES-0037-l1-fotogramas-universo`) |
| `conceptos_a.py` | `secuencia.py` solo con `ave=a1`; `colibri.py` siempre | `/work/criaturas/a/` | la misma carpeta y rama |
| `colibri.py` | `secuencia.py` con `ave=u` | la carpeta de `modelo=` (por defecto `/work/criaturas/c/hibrido/modelo-r3/`) | `lab/l1-colibri/criaturas/b/unificado/`, criatura-b (rama `feat/ES-0036-l1-colibri-unificado`) |

Con `ave=u`, que es lo normal, hacen falta los tres (los dos primeros los importa también `colibri.py`). Sin ellos el
guion falla al importar, antes de renderizar. Las ramas son las que tenían esos árboles de trabajo el 2026-12-10;
`modelo-r3` es una copia de `colibri.py` hecha por el orquestador cuando criatura-b cerró su ronda 3, y las hojas de
`hibrido.md` salieron de ella. `criatura_comun.py` y `conceptos_a.py` no se congelaron: se usaron los que había en la
jaula ese día.

Resultados y límites: `hibrido.md`.
