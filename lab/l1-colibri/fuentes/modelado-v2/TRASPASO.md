# TRASPASO · modelado · ES-0019 (L1 colibrí, malla V2, ronda 2)

Escritor: `modeling-artist` (Claude Fable 5.2). 2026-12-09. Rama `feat/ES-0019-l1-colibri-modelado-v2`. **Exploración: nada aquí es el colibrí definitivo.** La V1 no se tocó. «Ronda 1» = commit c6c0e75, la que revisó Codex (veredicto: cambios).

## Qué cambió en la ronda 2

| Punto del veredicto | Qué se hizo | Estado |
|---|---|---|
| 1. Raíz del ala áspera (mancha en el visor) | **Causa:** la raíz enterrada se plegaba a 0,5 u bajo la piel del cuerpo; quedaban 239 y 237 caras por ala casi apoyadas en la piel (78 y 79 con la normal al revés) y 2 y 1 caras de área nula: dos superficies casi coincidentes que se pelean en pantalla con cualquier material. **Ahora** el ala atraviesa la piel sin plegarse y se ensancha en un acuerdo antes de entrar; queda 1 cara casi paralela por ala y 0 nulas | Corregido en la malla y en las láminas 03 y 04. **No lo he visto en el visor web** |
| 2. Hombro y cuello se deforman peor que en la V1 | Hombro rehecho: raíz delgada, filas densas en la zona que se dobla, bisagra a lo largo de la cuerda de la raíz y en el centro de esa zona. Cuello: la malla no cambia; se proponen dos articulaciones | Hombro: mejora medida, no llega a cero a 80°. **Cuello: no resuelto** |
| 3. Cristal «cerrado» que no lo era | Reproducida la medida de lookdev (15 abiertas, 7 de no variedad al soldar). El cristal se suelda y triangula antes de exportar | Cerrado al importar y soldar a 0,000001, 0,00001 y 0,0001 (las tres distancias ensayadas); ver condiciones abajo |
| 4. Muescas sin demostrar | Lámina 12 nueva, V1 y V2 de cerca con luz rasante | Hecho |
| 5 a 9. Documento | Corregido aquí y en `presupuestos-v2.md` | Hecho |

Sin tocar: tentáculo, cola, ventosas, UV, pose de reposo de perfil (sigue el isotipo).

## Qué se entrega

| Qué | Dónde |
|---|---|
| Scripts | `lab/l1-colibri/fuentes/modelado-v2/`: `v2_malla.py`, `v2_construir.py`, `v2_render.py`, `v2_medir_r1.py` (mide la ronda 1 con las pruebas nuevas), `v2_guardar_r1.py` (conserva la ronda 1) |
| Tabla medida | `presupuestos-v2.md`; cifras en `medidas.json`, `medidas_r1_misma_prueba.json`, `medidas_silueta.json`, `medidas_heroe.json` |
| Láminas 01 a 12 | `lab/l1-colibri/renders/malla-v2/` con su `LEEME.md` |
| GLB (no se versionan) | `~/.cache/expert-studio/jaulas/l1-modelado/v2/out/glb/`: `colibri_v2_heroe.glb`, `colibri_v2_movil.glb`, `colibri_v2_lejano.glb`, `colibri_v2_heroe_cristal.glb`. Los de la ronda 1 siguen ahí con sufijo `-r1` |
| `.blend` (no se versiona) | `~/.cache/expert-studio/jaulas/l1-modelado/v2/out/colibri_v2.blend` (ronda 1: `colibri_v2-r1.blend`) |
| Lámina 00 (lleva el isotipo) | Fuera del repositorio: `~/.cache/expert-studio/jaulas/l1-modelado/v2/out/renders/00-silueta-perfil-NO-VERSIONAR.png` |

## Regenerar desde el repositorio

Desde la raíz del repositorio, en zsh, de uno en uno y en este orden. Los `cp` y el `mkdir` los ejecuta quien regenera.

**Requisitos que no están en el repositorio:** el isotipo en `~/.cache/expert-studio/jaulas/l1-modelado/ref/` (`logoisotipo.svg` y `colibri-negro.png`; solo lectura, no se versiona) y, para las comparaciones con la ronda 1 (láminas 03 y 04, `v2_medir_r1.py`, fila «ronda 1» del cristal), las salidas de esa ronda en la jaula: `v2/out/colibri_v2-r1.blend` y `v2/out/glb/colibri_v2_heroe_cristal-r1.glb`. Sin ellas, `v2_construir.py` funciona igual y omite esa fila; `v2_render.py` y `v2_medir_r1.py` fallan.

1. La V1 (sus módulos los reutiliza la V2 y su `.blend` sale en las láminas):

```zsh
cp lab/l1-colibri/fuentes/modelado/colibri_geo.py lab/l1-colibri/fuentes/modelado/colibri_malla.py lab/l1-colibri/fuentes/modelado/01_construir.py ~/.cache/expert-studio/jaulas/l1-modelado/
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/01_construir.py
```

2. Los scripts de la V2:

```zsh
mkdir -p ~/.cache/expert-studio/jaulas/l1-modelado/v2
```

```zsh
cp lab/l1-colibri/fuentes/modelado-v2/v2_malla.py lab/l1-colibri/fuentes/modelado-v2/v2_construir.py lab/l1-colibri/fuentes/modelado-v2/v2_render.py lab/l1-colibri/fuentes/modelado-v2/v2_medir_r1.py ~/.cache/expert-studio/jaulas/l1-modelado/v2/
```

3. El módulo de la ronda 1, con el nombre que espera `v2_medir_r1.py`. (Si además faltan las salidas de la ronda 1, hay que reconstruirlas con los tres scripts de ese commit y guardarlas con `v2_guardar_r1.py` antes de copiar los de ahora; no lo he probado desde cero.)

```zsh
git show c6c0e75:lab/l1-colibri/fuentes/modelado-v2/v2_malla.py > ~/.cache/expert-studio/jaulas/l1-modelado/v2/v2_malla_r1.py
```

4. Construir, medir y renderizar:

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_construir.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_medir_r1.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_render.py
```

Solo algunas láminas (`silueta`, `giro`, `frente`, `union`, `cebra`, `alambre`, `ventosas`, `heroe`, `aleteo`, `flexion`, `uv`, `muescas`):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_render.py -- union cebra
```

**Qué ejecuté yo y qué no.** Los tres comandos del paso 4 y el de «solo algunas láminas», tal cual, con salida 0 (17 s, unos segundos y 41 s). **No ejecuté** los `cp`, el `mkdir`, el `git show` ni el paso 1: no tengo esas órdenes permitidas; en mi jaula los archivos ya estaban. Las salidas de la ronda 1 las guardé con `v2_guardar_r1.py` antes de regenerar. Las copias de los scripts al repositorio las hizo un subagente con Write, comparadas con `git diff --no-index`.

## Cómo está hecha

- **Jaula de cuadriláteros + subdivisión Catmull-Clark.** Héroe, móvil y lejano son la misma jaula a 2, 1 y 0 subdivisiones. Dentro de cada pieza la superficie es suave. **La unión ala–cuerpo no es una superficie única:** son dos mallas que se cruzan a lo largo de una línea, con poco ángulo y con las normales fundidas para que el sombreado no salte.
- **Cuerpo = una sola piel** del pico a la punta del tentáculo, que se bifurca en la estación 18,7 en tentáculo y cola, y la cola en dos plumas.
- **Profundidad sin tocar el perfil.** El tentáculo deriva hasta +40 u hacia la izquierda del ave; la cola hacia −10 u y sus plumas a −44 u y +22 u; las alas abren 28° con 12° de abanico.
- **Unión ala–cuerpo (nueva).** La raíz del ala sale por el hombro (a 16 u del plano medio en su arranque; antes a 3 u). A menos de 12 u de la piel, cada vértice del ala se aparta a lo largo de la piel hasta 10 u: el ala se ensancha como un acuerdo y cruza la piel con poca pendiente. Por dentro sigue su camino, lejos de la piel. La normal del ala se funde con la normal suave del cuerpo junto al cruce.
- **Hombro (nuevo).** Raíz delgada (semiespesor de diseño 3,8 u; antes 9), 5 filas de control en el tramo de raíz concentradas donde el ala sale y se dobla, aproximadamente paralelas a la bisagra.
- **Ventosas hundidas, compensación del encogimiento:** como en la ronda 1.

## Interfaz para rig, lookdev y visor

- **Ejes y escala:** en Blender +X pico, +Z arriba, +Y izquierda del ave; glTF con **Y arriba**. Envergadura 1,025 unidades, largo 0,892, alto 0,917. Origen y escala de la V1 (centro del viewBox, 400 u = 1).
- **Nodos del GLB:** `cuerpo`, `ala_izq`, `ala_der`, `pivote_ala_izq`, `pivote_ala_der`. `cola` y `ventosas` no existen como mallas: son parte de `cuerpo`.
- **Materiales:** `mat_colibri` y `mat_tentaculo` (segunda primitiva de `cuerpo`: tentáculo y ventosas).
- **Pivotes de ala — cambian respecto a la ronda 1.** Posición en Blender (−0,0238, ±0,1088, 0,0386): a 43,5 u del plano medio, 87 u entre los dos (*derivado*). **El eje de aleteo ya no es el +X del mundo: es el +X local del vacío**, que va girado y apunta a (0,503, 0, 0,864) en Blender, la cuerda de la raíz. El ala izquierda baja con giro negativo alrededor de ese eje; la derecha, con giro positivo. Quien use el +X del mundo obtiene otro movimiento y peores cifras.
- **Peso de aleteo recomendado** (grupo `prueba_aleteo`, solo en el `.blend`): 0 hasta 22 u de la línea de raíz, 1 desde 70 u, transición suave; la bisagra queda en el medio (46 u) y 3 u por debajo de la hoja. Distancia a la raíz de un punto (X, Z) de Blender: 400 · [−0,8642 · (X − 0,0725) + 0,5031 · (Z + 0,0175)].
- **Cuello, propuesta:** dos articulaciones en el plano medio, en Blender (0,1411, 0, 0,0421) para el cuello y (0,2153, 0, 0,0870) para la cabeza; grupos `prueba_cuello` y `prueba_cabeza`.
- **Otros grupos (solo en el `.blend`):** `prueba_tentaculo`, `cola`, `ventosas`.
- **Anillos:** cuello 5, pecho 4, tentáculo 14 más la punta, cola 5 más 5 por pluma; ala 10 filas a lo largo (5 en la raíz, 5 en la pluma) y 2 por pluma a lo ancho en la jaula.
- **Pose de reposo:** de perfil coincide con el isotipo (IoU 0,945); en profundidad ya está abierta. La propuesta del rig de modelar más abierto **sigue sin decidir**: se regenera cambiando `DIEDRO`, `ABANICO`, `Y_IN`, `LAT_TENT`, `LAT_COLA`, `LAT_EXT` y `LAT_INT` en `v2_malla.py`, sin cambiar topología ni UV de los tubos.

## Qué pidieron los demás y cómo queda

| Pedido | Estado |
|---|---|
| lookdev: cada pieza cerrada | 0 abiertas y 0 de no variedad en Blender; y 0 y 0 importando el GLB y soldando a 0,000001, 0,00001 y 0,0001 (tres valores ensayados). Sin soldar, ningún GLB es cerrado (costuras de UV y normales) |
| lookdev: sin caras internas a través de vidrio | Solo en `colibri_v2_heroe_cristal.glb` (un volumen, no animable). En el héroe la raíz del ala sigue dentro del cuerpo |
| lookdev: material propio en el tentáculo | Ranura `mat_tentaculo` |
| visor: mancha clara en la raíz del ala | Causa corregida; **falta verla en el visor** |
| rig: manguito con anillos o que no se pliegue bajo la piel | Las dos cosas. Mi prueba: 0 aristas fuera de ±25 % a ±40°, 2 a 60°, 47 a 80° con un hueso (antes 45, 80 y 113). **El rig no se ha vuelto a pasar** |
| rig y previs: cuello | **No resuelto.** 178–191 aristas fuera con dos articulaciones; con una, como antes |
| rig: triángulos que se perdían al importar | Corregido (esquinas de la raíz del ala) |
| rig: holgura cola–tentáculo | Sin cambios: curva de −40° a +30° libre; +40° corta 6 pares |
| previs: alas que se cruzan entre sí | Siguen cruzándose al subir: libres de −30° a +90° |
| previs: ala con espesor | La raíz es más delgada que en la ronda 1 (semiespesor de diseño 3,8 u frente a 9): es lo que permite doblarla; junto al cuerpo el volumen lo da el acuerdo |

## Autocrítica (lectura propia de las láminas; nadie la ha contrastado)

- **Unión ala–cuerpo** (`03`, `04`): desaparece la zona áspera y las franjas cruzan la raíz. Queda un quiebro pequeño en la esquina delantera de la raíz, junto al cuello. Sigue siendo un cruce de dos mallas, no una piel soldada.
- **Frente y espalda** (`02`): las alas nacen de los hombros; de espaldas el lomo entre ellas queda algo cuadrado. El cuerpo sigue esbelto frente a la envergadura.
- **Muescas** (`12`): en la V1 acaban en un surco con pliegue; en la V2, en membrana lisa.
- **Aleteo** (`09`): a −70° las alas se atraviesan; se muestra a propósito.
- **Ventosas, tentáculo en plano héroe, lejano facetado:** como en la ronda 1.

## Límites conocidos

- Las cifras de movimiento son giros por código con pesos de prueba, no un esqueleto.
- Cuello sin resolver; ±70° simétrico de aleteo no cabe; tentáculo enroscado +40° se corta.
- El acuerdo del ala y sus normales están calculados para el reposo.
- UV sin densidad uniforme, 29,4 % de ocupación, solape dentro de un mismo objeto no medido.
- Los GLB de esta ronda no han pasado el validador de Khronos ni se han abierto en el visor.
- El cristal es todo triángulos y no sirve para animar las alas.
- Sin ojo, sin patas. Anatomía de memoria, sin fuente verificada.
- En la ronda 1 listé la jaula con `ls` en un comando compuesto, contra las reglas. En esta ronda, solo `jaula.sh` y git.

## Procedencia

Geometría, scripts y renders propios, con Blender 5.1.2 y su exportador glTF integrado. Referencia: isotipo oficial, solo lectura desde `/work/ref/`; no entra al repositorio. Sin recursos de terceros, descargas ni dependencias nuevas.

## Siguiente responsable

- **Orquestador:** copiar y retirar las láminas (lista en el cierre), pasar el validador de Khronos a los cuatro GLB nuevos y abrir el héroe en el visor.
- **rig (ES-0023):** volver a pasar el rig con el eje local del pivote; decidir si el hombro lleva dos huesos.
- **lookdev (ES-0020):** `heroe` para laca, `heroe_cristal` para vidrio (soldar a 0,0001 como mucho).
