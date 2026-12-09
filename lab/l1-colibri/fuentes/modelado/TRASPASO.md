# TRASPASO · modelado · ES-0015 (L1 colibrí, primera malla)

Escritor: `modeling-artist` (Claude Fable 5.2). Fecha: 2026-12-09. Rama `feat/ES-0015-l1-colibri-modelado`.
Es una **malla de aprendizaje** hecha desde el isotipo, sin hoja de concepto: se rehace cuando el fundador elija concepto. No es dirección artística.

## Qué se entrega

| Qué | Dónde |
|---|---|
| Scripts que regeneran todo | `lab/l1-colibri/fuentes/modelado/`: `colibri_geo.py` (lectura del SVG y geometría 2D), `colibri_malla.py` (variantes A y B), `01_construir.py` (mallas, GLB, medidas), `02_render.py` (láminas) |
| Tabla medida | `lab/l1-colibri/fuentes/modelado/presupuestos.md` |
| `.blend` (no se versiona) | `~/.cache/expert-studio/jaulas/l1-modelado/out/colibri_l1.blend` — 11 colecciones: `A_heroe`, `A_movil`, `A_lejano`, `B_heroe`, `B_movil`, `B_lejano`, `B_heroe_instancias`, `B_heroe_normal`, `B_heroe_sin_ventosas`, `B_pose_abre`, `B_pose_cierra` |
| `.glb` (no se versionan) | `~/.cache/expert-studio/jaulas/l1-modelado/out/glb/` — 20 archivos: `colibri_<variante>_<nivel>.glb` y su `_draco.glb`, más las cuatro estrategias de ventosas |
| Medidas en bruto | `~/.cache/expert-studio/jaulas/l1-modelado/out/medidas.json` |
| Láminas (9 PNG, ≤ 640 px, 1,44 MB) | `~/.cache/expert-studio/jaulas/l1-modelado/out/renders/` — **pendientes de copiar** a `lab/l1-colibri/renders/malla/` (ver «Lo que falta») |

## Regenerar

Copiar los cuatro scripts a la carpeta de la jaula y ejecutar, de uno en uno, desde la raíz del repositorio:

```bash
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/01_construir.py
tools/sandbox/jaula.sh --tiempo 900 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/02_render.py
```

Requiere en la jaula `/work/ref/logoisotipo.svg` y `/work/ref/colibri-negro.png` (copia de trabajo de la marca; no se versiona). Código de salida 0 en ambas; 11,6 s y ≈ 40 s. `02_render.py -- silueta giro` regenera solo esas láminas.

## Cómo está hecha

- **Contorno:** el SVG sí contiene el colibrí completo en dos trazados (ala + cola; cuerpo + pico + tentáculo, con las ocho ventosas como subtrazados). El importador SVG de Blender funcionó pero devolvió una sola curva sin separar piezas, así que los trazados se leen con un analizador propio de 60 líneas (`colibri_geo.aplanar`). No hizo falta trazar el PNG.
- **A, extrusión con bisel:** relleno triangulado de cada pieza e inflado según la distancia al borde.
- **B, piel sobre secciones (la candidata):** el cuerpo es un solo tubo del pico a la punta del tentáculo, sin costura; las secciones salen de emparejar el lomo y el vientre del contorno. Ala y cola son tiras de cuadriláteros por pluma, soldadas en la raíz.
- **Interfaz provisional de nombres:** `colibri_cuerpo_*`, `colibri_ala_izq_*`, `colibri_ala_der_*`, `colibri_cola_*`, `colibri_ventosas_*`; material `mat_colibri`. El sufijo de variante y nivel desaparecerá cuando quede una sola malla.
- **Escala y origen:** el viewBox de 400 unidades mide 1 unidad de escena y su centro es el origen; +X hacia el pico, +Z arriba. No es escala biológica.

## Dónde irían huesos y claves de forma

- **Tentáculo:** cadena de 6 a 8 huesos sobre la línea media desde la sección `j0` (donde empieza, punto (292, 272) del SVG) hasta la punta. Cada anillo de la malla es perpendicular a esa línea, así que los pesos se pueden asignar por número de anillo, sin pintar.
- **Alas:** un hueso de hombro en (279, 237) con el eje de bisagra perpendicular a la envergadura, y uno o dos más a lo largo para la flexión; o dos claves de forma (arriba y abajo) si el aleteo es cíclico. Las tiras ya corren a lo largo de cada pluma.
- **Cola y pico:** rígidos en esta pasada.
- La demostración (`09-poses.png`, tabla 4 de `presupuestos.md`) usa esas mismas bisagras como funciones, no huesos reales: no hay esqueleto ni pesos en el `.blend`.

## Autocrítica contra los criterios del art-director (ES-0017)

Es mi lectura, no un veredicto.

| Criterio | Dónde mirar | Cómo lo veo |
|---|---|---|
| 1 Silueta | `01-silueta-perfil.png` | Se reconoce a 64 px; IoU 0,973. Las ventosas no perforan la silueta, como en la versión simplificada del isotipo |
| 2 Unidad colibrí–tentáculo | `06-union-tentaculo.png` | Un solo tubo: no hay costura ni cambio de material. Sí se nota dónde empieza el festón ventral |
| 3 Volumen | `05-giro-8-vistas.png` | De frente y de espaldas es la vista débil: cuerpo estrecho y alas como hojas |
| 4 Economía | `07-ventosas.png` | 16 ventosas literales más el festón: probablemente sobra una de las dos cosas |
| 7 Presupuesto | `presupuestos.md` | Dentro, con margen; falta comparar contra una referencia de alta calidad |
| Sin rostro | todas | Sin ojo |

## Límites conocidos

- La variante A es, por construcción, un logo extruido: de frente es una lámina (`02-variantes-A-B.png`, abajo a la izquierda). Sirve de comparación y de respaldo barato, no de héroe.
- Las alas nacen detrás del cuello y no están unidas al cuerpo: son piezas aparte que se tocan. La raíz del ala y la cola se adelgazan hasta filo donde se cortó el trazado.
- El isotipo dibuja un ala; aquí hay dos, simétricas, abiertas 12° en reposo. Esa apertura es la principal causa de la diferencia de silueta.
- Las secciones del cuerpo se abren en abanico en el codo cabeza–pecho (hasta 56° de desvío): es donde peor deformaría.
- En B las ventosas quedan medio hundidas junto al festón; en A se leen mejor.
- UV provisional: cilíndrico en el cuerpo de B, proyección plana en lo demás (las dos caras de alas y cola se solapan). Sin damero ni horneado.
- El mapa de normales es dibujado por fórmula, no horneado; su signo y su intensidad no se verificaron en un motor en tiempo real.
- No se pasó el validador de Khronos (glTF Transform y `npm` no están aprobados para esta ronda). Los conteos del GLB salen de leer su cabecera JSON.
- Sin fuente verificada (de memoria): que un colibrí real mida unos 10 cm, y la anatomía usada para decidir dos alas y una cola centrada.

## Lo que falta

**Las láminas no están en el repositorio.** Con las herramientas permitidas en esta ronda no puedo copiar binarios de la jaula al worktree. Quien tenga permiso:

```bash
mkdir -p lab/l1-colibri/renders/malla && cp ~/.cache/expert-studio/jaulas/l1-modelado/out/renders/0*.png lab/l1-colibri/renders/malla/
```

## Procedencia

- Geometría, scripts, renders y mapa de normales: propios, generados aquí con Blender 5.1.2 (GPL; se usa como herramienta) y su exportador glTF y Draco integrados.
- Referencia: isotipo oficial de `timeliber-marca` (`logoisotipo.svg`, `colibri-negro.png`), solo lectura. No se copia al repositorio ni se modifica; el contorno se lee en tiempo de ejecución desde `/work/ref/`. Los 13 puntos de anclaje de `colibri_malla.py` son coordenadas leídas de ese SVG.
- Ningún recurso de terceros, ninguna descarga, ninguna dependencia nueva.

## Validación posterior (orquestador, 2026-12-09)

El especialista no pasó el validador porque las herramientas glTF aún no estaban aprobadas. Tras fusionarse ES-0012, el orquestador pasó `tools/gltf/validar.mjs` (validador de Khronos 2.0.0-dev.3.10) en la jaula a los 20 GLB de `out/glb/`: **0 errores en los 20**. Una advertencia en las dos variantes con mapa de normales; ninguna en las demás. Los triángulos que cuenta el validador coinciden con la tabla de `presupuestos.md` en los seis niveles de A y B. En las variantes con instancias el validador cuenta la malla una sola vez (13 640 triángulos, 5 primitivas), no lo dibujado, así que no sirve para confirmar ni desmentir las 20 llamadas de dibujo de esa fila.
