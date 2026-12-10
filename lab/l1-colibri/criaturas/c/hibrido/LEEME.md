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
| `?sec=bucle\|giro` | suspensión con micro-movimiento en bucle, o giro de cámara horneado que gobierna el recorrido |
| `?fot=tiempo\|recorrido` | en el bucle, qué mueve el fotograma |
| `?relum=0` | sin reiluminación: el «vídeo pegado» de referencia |
| `?ave=u\|a1` | modelo unificado de ES-0036 (por defecto; si falta su hoja, cae a a1) o el de criatura-a |
| `?var=entera\|media\|mitad`, `?fmt=webp\|png` | hoja de 512, 384 o 256 px (pantalla estrecha: 384) y formato |
| `?p=`, `?px=`, `?py=` | recorrido (0…1) y puntero (−1…1) fijos, para capturas |
| `?ver=normales`, `?mezcla=0`, `?limpio` | pase de normales, sin fundido entre fotogramas, sin rótulos |

## Regenerar la secuencia (en la jaula, una ejecución cada vez)

```
J="tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/c/hibrido/secuencia.py --"
$J ave=u modo=bucle n=32 tam=512 muestras=48 cols=8 desde=0 hasta=12
$J ave=u modo=bucle n=32 tam=512 muestras=48 cols=8 desde=12 hasta=24
$J ave=u modo=bucle n=32 tam=512 muestras=48 cols=8 desde=24 hasta=32
$J ave=u modo=bucle n=32 tam=512 cols=8 hoja=1
$J ave=u modo=giro n=24 tam=512 muestras=48 cols=6 desde=0 hasta=12
$J ave=u modo=giro n=24 tam=512 muestras=48 cols=6 desde=12 hasta=24
$J ave=u modo=giro n=24 tam=512 cols=6 hoja=1
```

`secuencia.py` (copia en esta carpeta) carga el ave por la llamada de su autor, sin copiarla ni modificarla: `ave=u`
(unificado, `colibri.construir`) o `ave=a1` (criatura-a). Parámetros: `ave`, `modo`, `n`, `tam`, `muestras`, `desde`,
`hasta`, `cols`, `az0`, `az1`, `hoja`, `rehacer`. Los fotogramas existentes se saltan salvo con `rehacer=1`; una
secuencia reanudada conserva el encuadre del primer fotograma. Para repetirla con el modelo ya quieto: `rehacer=1`
en todas las tandas.

Resultados y límites: `hibrido.md`.
