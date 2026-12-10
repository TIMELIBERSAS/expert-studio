# ES-0036 — Colibrí unificado (silueta y paleta de A + plumaje de B)

Un solo modelo: `colibri.py`. Toma de A, **por importación y sin copiarlo**, la anatomía, las poses, el ala, la cola, los ojos y los cuatro materiales (`/work/criaturas/a/criatura_comun.py` y `conceptos_a.py`). El plumaje del cuerpo es el sistema de B: una nube de puntos guía por fórmula, en filas imbricadas, con campos por punto (flujo, normal, escala, tipo, azar, zona); un árbol de Geometry Nodes instancia el molde de cada tipo y realiza. Ninguna pluma se coloca a mano.

## Dónde está
- Jaula: `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/b/unificado/`
- Modelo: `colibri-unificado.blend` (5,6 MB, pose de reposo; todo cuelga del vacío `colibri`). No se versiona.
- Imágenes: `salida/unificado-trescuartos.png`, `unificado-cabeza.png`, `unificado-materiales.png`, `unificado-vistas.png`. **Sin copiar al repositorio** (no tengo `cp`); destino previsto: esta carpeta. Las cuatro suman 1,27 MB y ninguna pasa de 640 px.

## Cargar el ave en otra escena (dentro de la jaula)
```python
import sys; sys.path.insert(0, '/work/criaturas/b/unificado')
import colibri
raiz, info = colibri.construir(estado='reposo', material='optico')
raiz.location = (x, y, z); raiz.rotation_euler = (0, 0, giro)
```
- Estados: `reposo` (alas alzadas, el de la lámina), `despegue`, `vuelo` (batida con copias semitransparentes de A), `extendido`, `plano`.
- Materiales: `optico`, `laca`, `cristal`, `satinado`.
- Mira a +X, arriba +Z, ala izquierda +Y; la unidad es más o menos el largo del ave. No crea cámara ni luces; `colibri.luces(centro, alto)` da las de las láminas.
- Probado: `reposo`, `extendido`, `plano` y `vuelo`. `despegue` no se renderizó.
- Depende de que `/work/criaturas/a/` siga como está. Si A cambia sus funciones, este modelo cambia con ellas.

## Regenerar
`tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode -t 4 --python-exit-code 1 -P /work/criaturas/b/unificado/colibri.py -- vista=trescuartos res=640x480 spp=96 out=/work/criaturas/b/unificado/salida/unificado-trescuartos.png blend=/work/criaturas/b/unificado/colibri-unificado.blend`

Otras vistas: `vista=cabeza`; `vista=materiales material=laca|cristal|optico|satinado rotulo=1 res=314x236`; `vista=frontal|dorsal|perfil res=208x208`; `vista=abajo` (patas y arranque del ala). Las láminas de varias celdas se montan con `/work/criaturas/b/montar.py -- <columnas> <salida> <a> <b> …`.

## Qué corrige respecto a los dos modelos
1. **Cuerpo.** 57 filas alternas de la rabadilla a la frente; talla de 45 milésimas de unidad en la rabadilla a 5,6 en la frente. Escamas redondas en cabeza, garganta y pecho; contorno en dorso y flancos. Vientre cubierto sin huecos (comprobado en `vista=abajo`). Plumón: 126 piezas entre filas en flancos y vientre, y borde blando por transparencia.
2. **Cabeza.** Frente que baja hacia el pico, pico de dos ramas con la base hundida en la cara y cuatro filas de plumas diminutas montadas encima; ojo negro con córnea y una luz que solo se ve en reflejos; contraluz más bajo para no quemar la coronilla.
3. **Garganta.** Zona cian de babero, garganta y mejilla hasta debajo del ojo (959 escamas), fundida con el cobalto en el borde.
4. **Color.** Violeta solo desde el 80 % del largo de primarias y rectrices; translúcido de las alas en azul.
5. **Patas y ala.** Tarso y tres dedos por pata; tres filas de escapulares y axilares por cara en el arranque del ala.

Cifras de la pose de reposo (salida del script): 1.686 plumas de contorno, 959 de garganta, 126 de plumón; 275.840 triángulos de plumaje del cuerpo.

## Lo que no funcionó o queda flojo
- **La cola queda casi negra** en el tres cuartos: cae a la sombra del cuerpo. Una luz dedicada lavaba todo el ave y la quité.
- **El filo rosado a contraluz apenas se ve.** Al bajar el contraluz para salvar la coronilla se perdió en alas y cola.
- **Las patas casi no se ven**: son correctas de tamaño, pero oscuras sobre vientre oscuro.
- **El plumón aporta poco.** Con más cantidad o más alzado se leía como púas o como un collar erizado; lo dejé discreto.
- **De cerca, las barbas del pecho dibujan rayas** algo duras en el material óptico.
- **El cuello** sigue marcando un escalón entre cabeza y pecho en el primer plano.
- **El punto de luz del ojo** es un brillo blando, no un punto nítido.
- La tira de vistas es pequeña (208 px por celda) y oscura.
- Sin exportación a glTF ni medidas de peso para este modelo: las transparencias y los sombreadores por nodos no viajan.

## Procedencia
Todo generado por script en la jaula; sin descargas ni dependencias nuevas. El código de A se importa, no se copia. Las láminas del fundador se usaron como objetivo, a través de `objetivo-artistico-2026-12-10.md`.
