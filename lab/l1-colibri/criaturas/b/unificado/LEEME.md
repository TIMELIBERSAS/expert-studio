# ES-0036 — Colibrí unificado (silueta y paleta de A + plumaje de B)

Un solo modelo: `colibri.py`. Toma de A, **por importación y sin copiarlo**, la anatomía, las poses, el ala, la cola, los ojos y los cuatro materiales (`/work/criaturas/a/criatura_comun.py` y `conceptos_a.py`). El plumaje del cuerpo es el sistema de B: una nube de puntos guía por fórmula, en filas imbricadas, con campos por punto (flujo, normal, escala, tipo, azar, zona); un árbol de Geometry Nodes instancia el molde de cada tipo y realiza. Ninguna pluma se coloca a mano.

## Dónde está
- Jaula: `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/b/unificado/`
- Modelo: `colibri-unificado.blend` (5,6 MB, pose de reposo; todo cuelga del vacío `colibri`). No se versiona.
- Imágenes: `salida/unificado-trescuartos.png`, `unificado-cabeza.png`, `unificado-materiales.png`, `unificado-vistas.png`. Las copia al repositorio el orquestador (no tengo `cp`). Ronda 2: rehechas `unificado-trescuartos.png` y `unificado-cabeza.png`, nueva `unificado-vuelo.png`; las cinco suman 1,64 MB y ninguna pasa de 640 px.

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

Otras vistas: `vista=cabeza`; `vista=vuelo spp=48`; `vista=materiales material=laca|cristal|optico|satinado rotulo=1 res=314x236`; `vista=frontal|dorsal|perfil res=208x208`; `vista=abajo` (patas y arranque del ala). Las láminas de varias celdas se montan con `/work/criaturas/b/montar.py -- <columnas> <salida> <a> <b> …`.

## Qué corrige respecto a los dos modelos
1. **Cuerpo.** 57 filas alternas de la rabadilla a la frente; talla de 45 milésimas de unidad en la rabadilla a 5,6 en la frente. Escamas redondas en cabeza, garganta y pecho; contorno en dorso y flancos. Vientre cubierto sin huecos (comprobado en `vista=abajo`). Plumón: 126 piezas entre filas en flancos y vientre, y borde blando por transparencia.
2. **Cabeza.** Frente que baja hacia el pico, pico de dos ramas con la base hundida en la cara y cuatro filas de plumas diminutas montadas encima; ojo negro con córnea y una luz que solo se ve en reflejos; contraluz más bajo para no quemar la coronilla.
3. **Garganta.** Zona cian de babero, garganta y mejilla hasta debajo del ojo (959 escamas), fundida con el cobalto en el borde.
4. **Color.** Violeta solo desde el 80 % del largo de primarias y rectrices; translúcido de las alas en azul.
5. **Patas y ala.** Tarso y tres dedos por pata; tres filas de escapulares y axilares por cara en el arranque del ala.

Cifras de la pose de reposo tras la ronda 2 (salida del script): 1.692 plumas de contorno, 896 de garganta, 126 de plumón; 270.368 triángulos de plumaje del cuerpo. Las cifras de los puntos 2 y 3 de arriba son de la ronda 1.

## Ronda 2 (misma silueta y paleta)
- **Cabeza.** Perfil propio de t=0,74 a 1: cuello lleno, cráneo alargado hacia la nuca, frente en rampa hasta el pico. La base del pico se ensancha más despacio y lleva siete filas de plumas diminutas; las de la frente avanzan sobre el culmen.
- **Ojo.** Esferas finas, anillo de dos filas de plumas radiales y un punto de luz pequeño junto a la cámara, visible solo en reflejos.
- **Luz.** Tres luces enlazadas solo a alas y cola (light linking): filo rosado desde atrás para primarias y rectrices, y un toque frío para la cola. No tocan cuerpo ni coronilla. Exposición +0,28 en el tres cuartos.
- **Barbas.** En el óptico del cuerpo: 96 barbas por pluma en vez de 64 y relieve de 0,16 a 0,06.
- **Imágenes nuevas** en `salida/`: `unificado-trescuartos.png`, `unificado-cabeza.png` y `unificado-vuelo.png`. `unificado-materiales.png` y `unificado-vistas.png` son de la ronda 1: muestran la cabeza y la luz anteriores.

## Lo que no funcionó o queda flojo
- **Bajo la garganta** asoman dos o tres escamas sueltas en el primer plano de la cabeza.
- **El ala lejana** queda algo pálida en el tres cuartos y en la cabeza: recibe el filo rosado de lleno.
- **El vuelo** usa las copias semitransparentes de A para sugerir la batida; se lee como abanico, no como desenfoque. Tarda unos cinco minutos a 640×480 (equipo compartido, no es medida).
- **Las patas casi no se ven**: oscuras sobre vientre oscuro.
- **El plumón aporta poco.** Con más cantidad o más alzado se leía como púas o como un collar erizado; lo dejé discreto.
- El `.blend` guarda las luces enlazadas; quien cargue el ave con `construir()` debe llamar a `colibri.luces(centro, alto, raiz=raiz, cam=camara)` para tenerlas.
- Sin exportación a glTF ni medidas de peso para este modelo: las transparencias y los sombreadores por nodos no viajan.

## Procedencia
Todo generado por script en la jaula; sin descargas ni dependencias nuevas. El código de A se importa, no se copia. Las láminas del fundador se usaron como objetivo, a través de `objetivo-artistico-2026-12-10.md`.
