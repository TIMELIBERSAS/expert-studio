# TRASPASO · ES-0032 · diseñador «a»

## Qué se entrega
- Guiones (duplicados de `/work/criaturas/a/` de la jaula `l1-concepto`):
  `criatura_comun.py` (escultura y sombreado), `conceptos_a.py` (parámetros, poses, cuatro materiales),
  `b1_vista.py` (una vista), `b2_anatomia.py` (estudio anatómico), `b9_hoja.py` (composición de hojas),
  `a1`–`a4` (fase anterior: siluetas, volumen, planos, movimiento).
- `criaturas-a.md`: pie de las imágenes y distancia a la vara de acabado.
- Imágenes: las copia el orquestador (ver abajo). No se versiona ningún .blend, .glb ni vídeo.

## Regenerar
Desde la raíz del repositorio, una ejecución cada vez. Prefijo común:

    tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/a/<guion> -- <argumentos>

| Orden | Guion y argumentos | Salida en `salida/` |
|---|---|---|
| 1–5 | `b1_vista.py -- frontal` · `trescuartos` · `dorsal` · `perfil` · `cabeza` | `n-<vista>.png` |
| 6 | `b9_hoja.py -- personaje` | `personaje.png`, `personaje-640.png` |
| 7–10 | `b1_vista.py -- parche` · `parche laca` · `parche cristal` · `parche satinado` | `n-parche[-<material>].png` |
| 11 | `b9_hoja.py -- materiales` | `materiales.png`, `materiales-640.png` |
| 12 | `b2_anatomia.py` (sin argumentos tras `--`) | `anatomia.png`, `anatomia-640.png`, `anatomia.json` |

Los guiones deben estar en `criaturas/a/` de la jaula (allí están los originales). Sin medición de
tiempos: en mi ejecución, con el equipo compartido con otros renders, cada vista tardó del orden de
medio minuto a un minuto y las hojas unos segundos. No hay registro de esas ejecuciones en la rama.

## Imágenes
- **Para versionar** (jaula `criaturas/a/salida/` → `lab/l1-colibri/criaturas/a/`): `personaje-640.png`
  (640×346), `anatomia-640.png` (640×240) y `materiales-640.png` (640×400). Las copia el orquestador;
  hasta que lo haga no están en la rama.
- **Solo en la jaula**: las teselas `n-trescuartos.png`, `n-cabeza.png`, `n-dorsal.png` y el resto de
  `n-*.png` (640×480). No se versionan: con los cinco fotogramas de ES-0037 la rama pasaría del tope
  de 2 MiB de imágenes. Se regeneran con las órdenes 1–5 de la tabla.

## Límites
- Escultura de concepto: sin UV, sin rig, sin presupuesto de triángulos; no es malla de producción.
- Las proporciones de `anatomia.json` son del modelo, no de un ave medida.
- No hay pruebas automáticas ni registros de ejecución en la rama; la verificación fue mirar cada
  imagen. Lo que sigue es lo que observé al ejecutar, no algo comprobable desde aquí: las doce órdenes
  de la tabla y `a3_plano.py -- 2 plumaje` terminaron sin error con el código que aquí se versiona;
  `a1`, `a2` y `a4` no se volvieron a ejecutar después de los últimos cambios del módulo común.
- Las imágenes `c1-*` de la fase anterior ya no se reproducen igual (el concepto 1 cambió).

## Procedencia
Todo generado por estos guiones con Blender 5.1.2 dentro de la jaula, sin dependencias nuevas, sin red,
sin partir del isotipo ni de las mallas V1/V2. Anatomía orientada por
`investigacion/criaturas-2026-12-10.md` y `plumaje-produccion-2026-12-10.md`. Los fotogramas de
referencia generados por IA se usaron solo como vara de acabado y no están en el repositorio.
