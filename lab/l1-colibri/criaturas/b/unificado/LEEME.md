# ES-0036 — Colibrí unificado (silueta y paleta de A + plumaje de B)

Un solo modelo: `colibri.py`. Toma de A, **por importación y sin copiarlo**, la anatomía, las poses, el ala, la cola, los ojos y los cuatro materiales. **Dependencia exacta:** `criatura_comun.py` y `conceptos_a.py` de la rama `feat/ES-0037-l1-fotogramas-universo`, carpeta `lab/l1-colibri/criaturas/a/`, en su último commit `04f417a` (2026-12-10, «ES-0032: colibrí natural — hoja de personaje, estudio anatómico y cuatro materiales (diseñador a)»), copiados a `/work/criaturas/a/` en la jaula. Con otra versión de esos dos archivos el resultado puede cambiar. El plumaje del cuerpo es el sistema de B: una nube de puntos guía por fórmula, en filas imbricadas, con campos por punto (flujo, normal, escala, tipo, azar, zona); un árbol de Geometry Nodes instancia el molde de cada tipo y realiza. Ninguna pluma se coloca a mano.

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
- Estados: `reposo` (alas alzadas, el de la lámina), `despegue`, `vuelo` (alas animadas; llama después a `colibri.desenfoque()`), `extendido`, `plano`.
- Materiales: `optico`, `laca`, `cristal`, `satinado`.
- Mira a +X, arriba +Z, ala izquierda +Y; la unidad es más o menos el largo del ave. No crea cámara ni luces; `colibri.luces(centro, alto)` da las de las láminas.
- Probado: `reposo`, `extendido`, `plano` y `vuelo`. `despegue` no se renderizó.
- Depende de que `/work/criaturas/a/` contenga los dos módulos de A en la versión indicada arriba (`04f417a`). Si A cambia sus funciones, este modelo cambia con ellas.

## Regenerar
`tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode -t 4 --python-exit-code 1 -P /work/criaturas/b/unificado/colibri.py -- vista=trescuartos res=640x480 spp=96 out=/work/criaturas/b/unificado/salida/unificado-trescuartos.png blend=/work/criaturas/b/unificado/colibri-unificado.blend`

Otras vistas: `vista=cabeza`; `vista=vuelo spp=48`; `vista=materiales material=laca|cristal|optico|satinado rotulo=1 res=314x236`; `vista=frontal|dorsal|perfil|trasera res=314x314`; `vista=abajo` (patas y arranque del ala). Las láminas de varias celdas se montan con `/work/criaturas/b/montar.py -- <columnas> <salida> <a> <b> …`.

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

## Ronda 3
- **Ala lejana.** El blanco venía de las dos luces de la cola, que estaban enlazadas también a las alas. La cola es ahora un objeto aparte (`colibri-cola`) y esas luces solo la tocan a ella; el filo de las alas bajó a un borde.
- **Vuelo con desenfoque real.** En `estado='vuelo'` cada ala es un objeto propio (`colibri-ala_d-vuelo`, etc.) con tres fotogramas clave que giran en el hombro ±24° de elevación. `colibri.desenfoque(2.0)` activa el desenfoque de movimiento de Cycles con el obturador sobre los tres fotogramas. Cuerpo y cabeza quedan nítidos. Sin esa llamada se ve UNA ala nítida en la posición media. Ya no se usan las copias semitransparentes de A.
- **Cabeza.** Clase `Cuerpo` propia que alarga 18 milésimas el último tramo de la línea central: frente y pico forman una línea. Las escamas del pliegue bajo la garganta van cortas y a ras.
- **Patas.** Material propio más claro y algo más gruesas; objeto aparte (`colibri-patas`).
- **Láminas rehechas** con la cabeza y la luz nuevas: las cinco de `salida/`. `unificado-vistas.png` pasa a cuatro celdas de 314 px (frontal, dorsal, perfil y tres cuartos trasero) con más exposición.
- Cifras de reposo (salida del script): 1.868 plumas de contorno, 1.032 de garganta, 126 de plumón; 300.208 triángulos de plumaje del cuerpo.

## Ronda 4 — la cabeza de frente
- **Cráneo en cuña.** Solo cambia el semiancho de la cabeza (0,044 en la sien frente a 0,103 de alto total): de frente es más estrecho que alto y las mejillas se afinan hacia el pico. Las columnas dorsal y ventral, que dibujan el perfil, no se tocaron.
- **Base del pico.** Un manguito de piel (`colibri-manguito`) envuelve la base y muere sobre el pico a grosor cero; encima van diez filas de plumas diminutas a ras. El pico es además un 16 % más fino de lado. Ya no hay labio ni hueco.
- **Ojos.** Radio 0,0100 (antes 0,0120), en una cuenca suave que hunde piel y plumas alrededor (`Cuerpo.punto`), un poco más adelante y con la órbita girada hacia delante. `brillo_ojos()` pone una luz pequeña por ojo, enlazada solo a los ojos.
- **Babero.** La zona cian baja hasta el pecho alto (t = 0,62).
- **Vistas nuevas:** `vista=frente` y `vista=trescuartos_frontal` (35° respecto al eje frontal), con una luz frontal azulada y un relleno bajo propios (`frente=` en `VISTAS`).
- Cifras de reposo (salida del script): 1.731 plumas de contorno, 974 de garganta, 126 de plumón.

## Lo que no funcionó o queda flojo
- **De frente puro la garganta sale cobalto, no cian**: el cian solo aparece donde la pluma mira a la cámara, así que el babero se lee en el pecho y en la mejilla, no bajo el pico.
- **De frente puro la coronilla se agrisa** (el material óptico pierde color al sesgo) y solo un ojo muestra punto de luz; en el tres cuartos frontal y en el perfil sí se ve.
- **El pliegue entre garganta y pecho** se lee de frente como un collar oscuro.
- **En vuelo el ala cercana casi desaparece**: el desenfoque la deja en un velo azul muy tenue; la lejana se lee mejor. Con menos amplitud se lee más ala y menos movimiento.
- **En vuelo la cola va cerrada** (pose de A): se lee como una varilla.
- **En el perfil de la lámina de vistas** el borde de la cola sale casi blanco: el filo rosado le da de lleno en ese ángulo.
- **Las patas** se ven en vuelo y desde abajo; en el tres cuartos siguen siendo un detalle mínimo.
- **El plumón aporta poco.** Con más cantidad o más alzado se leía como púas o como un collar erizado; lo dejé discreto.
- El `.blend` guarda las luces enlazadas; quien cargue el ave con `construir()` debe llamar a `colibri.luces(centro, alto, raiz=raiz, cam=camara)` para tenerlas.
- Quien ya usara el modelo: la cola y las patas dejaron de estar dentro de `colibri-vuelo` y `colibri-pico`.
- Sin exportación a glTF ni medidas de peso para este modelo: las transparencias y los sombreadores por nodos no viajan.

## Procedencia
Todo generado por script en la jaula; sin descargas ni dependencias nuevas. El código de A se importa, no se copia. Las láminas del fundador se usaron como objetivo, a través de `objetivo-artistico-2026-12-10.md`.

## Nota del orquestador sobre las imágenes del repositorio

Las láminas `unificado-*.png` que citan los apartados anteriores son las de la jaula (`salida/`). En esta carpeta del repositorio están las mismas siete en JPEG (`unificado-*.jpg`, 0,31 MB en total) para respetar el tope de 2 MB.
