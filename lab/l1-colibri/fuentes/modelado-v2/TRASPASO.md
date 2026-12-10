# TRASPASO · modelado · ES-0019 (L1 colibrí, malla V2)

Escritor: `modeling-artist` (Claude Fable 5.2). 2026-12-09. Rama `feat/ES-0019-l1-colibri-modelado-v2`. **Exploración: nada aquí es el colibrí definitivo.** La V1 no se tocó.

## Qué se entrega

| Qué | Dónde |
|---|---|
| Scripts | `lab/l1-colibri/fuentes/modelado-v2/`: `v2_malla.py` (jaulas, pesos de prueba, atlas UV), `v2_construir.py` (niveles, GLB, medidas, poses), `v2_render.py` (láminas). Reutilizan `colibri_geo.py` y `colibri_malla.py` de la V1, que ya están en la raíz de la jaula |
| Tabla medida | `presupuestos-v2.md`; cifras en bruto en `medidas.json`, `medidas_silueta.json`, `medidas_heroe.json` |
| Láminas 01 a 12 | `lab/l1-colibri/renders/malla-v2/` con su `LEEME.md` |
| GLB (no se versionan) | `~/.cache/expert-studio/jaulas/l1-modelado/v2/out/glb/`: `colibri_v2_heroe.glb`, `colibri_v2_movil.glb`, `colibri_v2_lejano.glb`, `colibri_v2_heroe_cristal.glb` |
| `.blend` (no se versiona) | `~/.cache/expert-studio/jaulas/l1-modelado/v2/out/colibri_v2.blend`: colecciones `V2_heroe`, `V2_movil`, `V2_lejano`, `V2_cristal`, `V2_jaula` y seis `V2_pose_*` |
| Lámina 00 (lleva el isotipo) | Fuera del repositorio: `~/.cache/expert-studio/jaulas/l1-modelado/v2/out/renders/00-silueta-perfil-NO-VERSIONAR.png` |

## Regenerar

Desde la raíz del repositorio, en zsh, de uno en uno. Los tres scripts deben estar en `~/.cache/expert-studio/jaulas/l1-modelado/v2/` y la jaula debe conservar la V1 (`colibri_geo.py`, `colibri_malla.py`, `ref/`, `out/colibri_l1.blend`).

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_construir.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_render.py
```

Solo algunas láminas (`silueta`, `giro`, `frente`, `union`, `cebra`, `alambre`, `ventosas`, `heroe`, `aleteo`, `flexion`, `uv`, `niveles`):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_render.py -- giro union
```

Los tres los ejecuté tal cual, con salida 0 (47 s y ≈ 2 min). Las copias del repositorio las hizo un subagente con Write y las comparó con `git diff --no-index`; no usé `cp`.

## Cómo está hecha

- **Jaula de cuadriláteros + subdivisión Catmull-Clark.** Héroe, móvil y lejano son la misma jaula a 2, 1 y 0 subdivisiones: la superficie es continua por construcción y no hay aristas vivas.
- **Cuerpo = una sola piel** del pico a la punta del tentáculo. En el tronco la sección incluye el lomo; en la estación 18,7 el anillo de 20 vértices se **bifurca** en dos de 12 (tentáculo por el vientre, cola por el lomo) con un vértice puente en la entrepierna; la cola se bifurca otra vez en dos plumas de 8. No hay piezas pegadas entre cuerpo, cola y tentáculo.
- **Profundidad sin tocar el perfil.** Todo lo que da volumen se desplaza en el eje lateral: el tentáculo deriva hasta +40 u (hacia la izquierda del ave) y se enrosca en profundidad; la cola va hacia −10 u y sus plumas se abren en V (−44 u y +22 u); las alas abren 30° con 12° de abanico entre la pluma de ataque y la de salida.
- **Unión ala–cuerpo.** El ala es pieza aparte (lente cerrada, borde de ataque grueso, membrana en las muescas). Lo que queda dentro del cuerpo se pliega 0,5 u bajo su piel; lo que está a menos de 18 u se acerca a ella y nace casi tangente; la normal del ala se funde con la del cuerpo junto a la costura (normales personalizadas, exportadas en el GLB). Los vértices plegados pierden su peso de aleteo: se quedan con el cuerpo, como un manguito.
- **Ventosas hundidas.** 16 (dos filas de 8 en la cara ventral del tentáculo). El cuerpo lleva un cuenco de 0,5 radios de fondo y dentro va un aro cerrado cuya cresta queda a ras de la piel y cuyo faldón se entierra 0,3 radios.
- **Compensación.** La subdivisión encoge la jaula; se corrige dos vueltas para que la superficie pase cerca de los puntos diseñados (residuo en `medidas.json`).

## Interfaz para rig, lookdev y visor

- **Ejes y escala:** en Blender +X pico, +Z arriba, +Y izquierda del ave; el exportador lo pasa a **Y arriba** en glTF. Envergadura 1,024 unidades, largo 0,891, alto 0,914. Mismo origen y escala que la V1 (centro del viewBox, 400 u = 1).
- **Nodos del GLB:** `cuerpo`, `ala_izq`, `ala_der`, `pivote_ala_izq`, `pivote_ala_der` (vacíos). **Cambios respecto a la V1 que el rig debe saber:** ya no existen `cola` ni `ventosas` como mallas; son parte de `cuerpo`. Hay que ajustar `CONFIG` en `rig_comun.py`.
- **Materiales:** `mat_colibri` y `mat_tentaculo`. El tentáculo y sus ventosas son la segunda primitiva de `cuerpo`: admite material propio sin costura geométrica (el corte cae en el anillo de la horquilla).
- **Grupos de vértices (solo en el `.blend`; el GLB va sin esqueleto):** `prueba_aleteo` en las alas; en el cuerpo `prueba_cuello`, `prueba_tentaculo` (0 en la horquilla, 1 en la punta), `cola` y `ventosas`. Son pesos de prueba, no un rig.
- **Pivotes de ala:** a 18,2 u del plano medio cada uno, 36,5 u entre los dos (*derivado* de `S_PIVOTE`, `Y_IN` y `DIEDRO`; posición exacta en `pivotes_escena` de `medidas.json`). El aleteo de prueba gira alrededor del eje +X del vacío.
- **Anillos:** cuello 5 (estaciones 9,4 a 13,3), pecho 4 (14,3 a 17,6), tentáculo 14 más la punta, cola 5 más 5 por pluma; ala 10 filas a lo largo y 2 por pluma a lo ancho en la jaula (40 y 8 en héroe).
- **Pose de reposo:** de perfil coincide con el isotipo (IoU 0,948); en profundidad ya está abierta. La propuesta del rig de modelar con las alas más abiertas y el tentáculo más separado **no está decidida**: la malla se regenera con otra pose cambiando `DIEDRO`, `ABANICO`, `LAT_TENT`, `LAT_COLA`, `LAT_EXT` y `LAT_INT` en `v2_malla.py`, sin cambiar la topología ni el UV de los tubos. Separar tentáculo y cola también de perfil exigiría mover `COLA` y cedería silueta: eso no está hecho.

## Qué pidieron los demás y cómo quedó

| Pedido | Estado |
|---|---|
| lookdev: cada pieza cerrada | Hecho: 0 aristas abiertas y 0 no variedad en todas las piezas y niveles. Queda 1 cara de área cero en `ala_izq` héroe |
| lookdev: solape mínimo, sin caras internas a través de vidrio | A medias: el solape baja de 28,3 u a 0,5 u bajo la piel, pero sigue siendo una lámina doble. Para vidrio, usar `colibri_v2_heroe_cristal.glb` (un solo volumen; no animable) |
| lookdev: material propio en el tentáculo | Hecho: ranura `mat_tentaculo` |
| lookdev: proporción | Perfil 0,975 (ancho/alto), frente 1,120 |
| previs: anillos de cuello | Hecho (5); con los pesos de prueba el cabeceo aún estira mucho |
| previs y rig: raíz del ala con volumen, hombros separados | Hecho el manguito y la separación (36,5 u). Las alas se tocan entre sí por arriba desde −50° |
| previs: ala con espesor y anillos | Hecho: lente de hasta 9 u de semiespesor en la raíz; no probé torsión |
| previs: densidad en el pecho | 4 anillos de 20 vértices; no probé hincharlo |
| rig: holgura cola–tentáculo | Curva de −40° a +30° sin cruces; +40° corta 6 pares |
| rig: ventosas soldadas o enterradas, menos mallas | Enterradas (faldón 0,3 radios) y unidas a `cuerpo`: 3 mallas |

## Autocrítica (lectura propia de las láminas; nadie la ha contrastado)

- **Frente y espalda** (`02`): ya no es una lámina recortada: pecho, V de alas, V de cola y tentáculo que sale hacia un lado. El cuerpo sigue siendo esbelto frente a la envergadura.
- **Unión ala–cuerpo** (`03`): desaparece la hendidura negra de la V1 y el ala nace del lomo. **No está limpia:** donde salen las plumas traseras queda una zona áspera, y en el espejo (`04`) las franjas se rompen en toda la raíz. En cabeza, pecho, tentáculo y cola las franjas corren seguidas.
- **Muescas** (`05`, `12`): sin pliegue; la membrana baja suave hasta la muesca.
- **Ventosas** (`06`): se leen como cuencos con aro. Los aros tienen 10 lados y de muy cerca se nota.
- **Tentáculo en plano héroe** (`07`, `08`): el gancho se distingue con el ave al 10 % del cuadro.
- **Lejano:** es la jaula sin subdividir; se ve facetado de cerca (`12`).

## Límites conocidos

- Las cifras de movimiento son giros por código con pesos de prueba, no un esqueleto. Estiramientos grandes en hombro y cuello (ver tabla 6 de `presupuestos-v2.md`).
- UV sin densidad uniforme y con 29,5 % de ocupación; solape dentro de un mismo objeto no medido.
- Las normales personalizadas de las alas están calculadas para el reposo.
- El validador de Khronos no se ha pasado a estos GLB.
- La variante «cristal» tiene polígonos irregulares en la costura de la booleana.
- Sin ojo, sin patas. Anatomía de memoria, sin fuente verificada.
- Me salí de una regla al empezar: listé la jaula con `ls` en un comando compuesto. No volví a hacerlo.

## Procedencia

Geometría, scripts y renders propios, generados con Blender 5.1.2 y su exportador glTF integrado. Referencia: isotipo oficial, solo lectura desde `/work/ref/`; no entra al repositorio. Sin recursos de terceros, descargas ni dependencias nuevas.

## Siguiente responsable

- **Orquestador:** copiar las láminas y los JSON (lista en el cierre) y pasar el validador de Khronos.
- **rig (ES-0023):** rehacer sobre la V2 con los nombres nuevos; afinar pesos de hombro y cuello; decidir el reparto del batido.
- **lookdev (ES-0020):** `heroe` para laca, `heroe_cristal` para vidrio.
- **modeling-artist (siguiente pasada):** limpiar la raíz trasera del ala, uniformar el texel, nivel lejano suavizado.
