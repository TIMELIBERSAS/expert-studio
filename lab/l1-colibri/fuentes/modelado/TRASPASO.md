# TRASPASO · modelado · ES-0015 (L1 colibrí, primera malla)

Escritor: `modeling-artist` (Claude Fable 5.2). Fecha: 2026-12-09, ronda 2 tras la revisión de Codex. Rama `feat/ES-0015-l1-colibri-modelado`.
Es una **malla de aprendizaje** hecha desde el isotipo, sin hoja de concepto: se rehace cuando el fundador elija concepto. **Nada aquí es dirección definitiva.**

## Qué se entrega

| Qué | Dónde |
|---|---|
| Scripts que regeneran todo | `lab/l1-colibri/fuentes/modelado/`: `colibri_geo.py` (lectura del SVG y geometría 2D), `colibri_malla.py` (variantes A y B), `01_construir.py` (mallas, GLB, medidas), `02_render.py` (láminas y medida de silueta) |
| Tabla medida | `lab/l1-colibri/fuentes/modelado/presupuestos.md` |
| Salida del validador de Khronos | `lab/l1-colibri/fuentes/modelado/validacion-khronos.txt` (la generó el orquestador) |
| Láminas 02 a 09 (8 PNG, ≤ 640 px, 1 386 754 bytes) | `lab/l1-colibri/renders/malla/`, con su índice `LEEME.md` |
| Lámina 01 (silueta junto al isotipo) | **Fuera del repositorio**, porque contiene el isotipo oficial: `~/.cache/expert-studio/jaulas/l1-modelado/out/renders/01-silueta-perfil.png` |
| `.blend` (no se versiona) | `~/.cache/expert-studio/jaulas/l1-modelado/out/colibri_l1.blend` — 11 colecciones: `A_heroe`, `A_movil`, `A_lejano`, `B_heroe`, `B_movil`, `B_lejano`, `B_heroe_instancias`, `B_heroe_normal`, `B_heroe_sin_ventosas`, `B_pose_abre`, `B_pose_cierra` |
| `.glb` (no se versionan) | `~/.cache/expert-studio/jaulas/l1-modelado/out/glb/` — 20 archivos |
| Medidas en bruto | `~/.cache/expert-studio/jaulas/l1-modelado/out/medidas.json` y `medidas_silueta.json` |

Las láminas 02 a 09 del repositorio las copió el orquestador de la primera ejecución. En esta ronda no cambió la geometría (solo se añadieron comprobaciones y la medida de silueta), y solo volví a renderizar la 01.

## Regenerar

Desde la raíz del repositorio, en zsh, de uno en uno. Primero los scripts a la jaula:

```zsh
cp lab/l1-colibri/fuentes/modelado/colibri_geo.py lab/l1-colibri/fuentes/modelado/colibri_malla.py lab/l1-colibri/fuentes/modelado/01_construir.py lab/l1-colibri/fuentes/modelado/02_render.py ~/.cache/expert-studio/jaulas/l1-modelado/
```

Después construir y renderizar:

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/01_construir.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/02_render.py
```

Solo algunas láminas (nombres: `silueta`, `variantes`, `alambres`, `giro`, `union`, `ventosas`, `niveles`, `poses`):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-modelado -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/02_render.py -- silueta giro
```

Qué está probado de estos comandos:

- Los dos de la jaula los ejecuté tal cual en zsh, con código de salida 0. La construcción anotó 32,7 s; las 9 láminas, ≈ 40 s. Caben en 600 s (en la ronda 1 usé 900 para el render sin necesitarlo).
- El `cp` no lo ejecuté: no tengo esa herramienta en esta ronda. Escribí cada script dos veces y comprobé con `git diff --no-index` que la copia de la jaula y la del repositorio son idénticas.
- Hace falta que la jaula tenga `ref/logoisotipo.svg` y `ref/colibri-negro.png`. Esa copia la dejó el orquestador; no se versiona y no verifiqué de qué ruta del paquete de marca salió el SVG.

## Cómo está hecha

- **Contorno:** el SVG contiene el colibrí completo en dos trazados (ala + cola; cuerpo + pico + tentáculo, con las ocho ventosas como subtrazados). El importador SVG de Blender funcionó pero devolvió una sola curva sin separar piezas, así que los trazados se leen con un analizador propio (`colibri_geo.aplanar`). No hizo falta trazar el PNG.
- **A, extrusión con bisel:** relleno triangulado de cada pieza e inflado según la distancia al borde.
- **B, piel sobre secciones (la candidata):** el cuerpo es un solo tubo del pico a la punta del tentáculo; las secciones salen de emparejar el lomo y el vientre del contorno. Ala y cola son tiras de cuadriláteros por pluma, soldadas en la raíz.
- **Interfaz provisional de nombres:** `colibri_cuerpo_*`, `colibri_ala_izq_*`, `colibri_ala_der_*`, `colibri_cola_*`, `colibri_ventosas_*`; material `mat_colibri`. El sufijo de variante y nivel desaparecerá cuando quede una sola malla.
- **Escala y origen:** el viewBox de 400 unidades mide 1 unidad de escena y su centro es el origen; +X hacia el pico, +Z arriba. No es escala biológica.

## Dónde irían huesos y claves de forma

- **Tentáculo:** cadena de 6 a 8 huesos sobre la línea media, desde la sección `j0` (donde empieza, punto (292, 272) del SVG) hasta la punta. Los anillos están ordenados a lo largo de esa línea y no se cruzan, así que un primer reparto de pesos puede hacerse por número de anillo. **Los anillos no son perpendiculares a la línea media:** el desvío máximo medido en todo el cuerpo es 56,3° y no medí cuánto es solo en el tramo del tentáculo. Quien haga el rig debe medirlo ahí y corregir los pesos donde el anillo vaya oblicuo.
- **Alas:** un hueso de hombro en (279, 237) con el eje de bisagra perpendicular a la envergadura, y uno o dos más a lo largo para la flexión; o dos claves de forma si el aleteo es cíclico. Las tiras corren a lo largo de cada pluma.
- **Cola y pico:** rígidos en esta pasada. Ojo: al enroscar el tentáculo 30° atraviesa la cola (96 pares de caras), así que la cola tendrá que apartarse o el giro limitarse.
- La demostración (`09-poses.png`, sección 4 de `presupuestos.md`) usa esas bisagras como funciones, no huesos: no hay esqueleto ni pesos en el `.blend`. Lo comprobado se limita a dos poses.

## Autocrítica contra los criterios del art-director (ES-0017)

Es mi lectura, no un veredicto, y nadie más la ha contrastado.

| Criterio | Dónde mirar | Cómo lo veo |
|---|---|---|
| 1 Silueta | lámina 01 (en la jaula) | IoU 0,973 contra el contorno exterior y 0,939 contra el isotipo completo, a 320 px. A 64 px me parece reconocible; no hay prueba con un tercero |
| 2 Unidad colibrí–tentáculo | `06-union-tentaculo.png` | El tentáculo sí es el mismo tubo que el cuerpo. Pero la lámina muestra una hendidura marcada entre cuerpo y cola, y encuentros bruscos en hombro y raíz de alas: la unión se nota |
| 3 Volumen | `05-giro-8-vistas.png` | De frente y de espaldas es la vista débil: cuerpo estrecho y alas como hojas |
| 4 Economía | `07-ventosas.png` | 16 ventosas literales más el festón: sobra una de las dos cosas, y ninguna de las dos se lee bien |
| 7 Presupuesto | `presupuestos.md` | Triángulos y peso dentro del punto de partida; llamadas de dibujo sin medir; falta comparar contra una referencia |
| Sin rostro | todas | Sin ojo |

## Límites conocidos

- La variante A es, por construcción, un logo extruido: de frente es una lámina (`02-variantes-A-B.png`, abajo a la izquierda).
- **Hombro, alas y cola son piezas aparte que se tocan con el cuerpo, sin soldar.** En `06-union-tentaculo.png` eso se ve como una hendidura profunda entre el cuerpo y la cola y como cortes bruscos donde nacen las alas. La raíz del ala y la de la cola se adelgazan hasta filo donde corté el trazado.
- El isotipo dibuja un ala; aquí hay dos, simétricas, abiertas 12° en reposo.
- Las secciones del cuerpo se abren en abanico en el codo cabeza–pecho (hasta 56,3° de desvío).
- **Ventosas sin resolver** (`07-ventosas.png`): las de geometría quedan medio hundidas junto al festón y se leen como bultos pequeños e incompletos, no como anillos; el mapa de normales da anillos oscuros y prominentes, más fuertes que la geometría. Las dos versiones no son equivalentes en aspecto.
- UV provisional: cilíndrico en el cuerpo de B, proyección plana en lo demás (las dos caras de alas y cola se solapan). Sin damero ni horneado.
- El mapa de normales está dibujado por fórmula, no horneado; su signo y su intensidad no se verificaron en un motor en tiempo real. El validador da una advertencia en los dos GLB que lo llevan; no sé cuál es, porque la salida guardada solo trae el conteo.
- Las llamadas de dibujo no están medidas: solo primitivas y nodos del GLB.
- Sin fuente verificada (de memoria): que un colibrí real mida unos 10 cm, y la anatomía usada para decidir dos alas y una cola centrada.

## Validación con el validador de Khronos

Yo no lo ejecuté (en la ronda 1 las herramientas glTF no estaban aprobadas). Lo pasó el orquestador con `tools/gltf/validar.mjs` (2.0.0-dev.3.10) sobre los 20 GLB, y su salida está en `validacion-khronos.txt`:

- 0 errores en los 20. Una advertencia en `colibri_B_heroe_normal.glb` y en su versión Draco; ninguna en los demás.
- Sus triángulos y vértices coinciden con la tabla de `presupuestos.md` en los seis niveles de A y B (los vértices, con la columna «Vértices GPU»).
- En los GLB con instancias cuenta la malla una sola vez (13 640 triángulos, 5 en `drawCalls`), no los 16 nodos. Su `drawCalls` es un conteo de primitivas, no una medición en un motor.
- Esos GLB son los de la ronda 1. En la ronda 2 regeneré los GLB con el mismo código de geometría, pero no comprobé byte a byte que sean iguales. El orquestador volvió a pasar el validador a los 20 GLB regenerados: salida idéntica a `validacion-khronos.txt`. La única advertencia, en las dos variantes con mapa de normales, es `MESH_PRIMITIVE_GENERATED_TANGENT_SPACE`: el material pide espacio tangente y la malla no lo trae, así que cada motor lo generaría a su manera.

## Qué decide el fundador

Solo dirección, marca o alcance; el detalle lo decide el especialista.

1. **Fidelidad o volumen.** El isotipo dibuja un ala; en 3D hay dos, abiertas 12°, y por eso el perfil no coincide del todo. ¿Coincidencia exacta de perfil en un ángulo, o basta con que se reconozca?
2. **Ser vivo u objeto.** Si aletea y ondula, el camino es B y hay que resolver el choque del tentáculo con la cola. Si solo lo recorren la cámara y la luz, se puede simplificar mucho.
3. **Ventosas.** Hoy hay 16 literales más el festón del borde, y ninguna se lee bien. ¿Deben leerse siempre, o son un descubrimiento de cerca? De eso depende que sean geometría, textura o desaparezcan a distancia.
4. **Cuántas piezas es el animal.** El isotipo separa ala, cola y cuerpo con un surco blanco. ¿En 3D ese surco se conserva como hendidura, o el colibrí debe ser un solo cuerpo continuo?

## Siguiente responsable

- **Orquestador:** llevar las cuatro preguntas al fundador junto con las tres interpretaciones del `concept-artist`.
- **`modeling-artist` (tarea nueva, con concepto elegido):** rehacer la malla. Se puede reutilizar `colibri_geo.py` y el tubo del cuerpo; hay que resolver la unión de alas y cola, el codo cabeza–pecho y las ventosas.
- **`technical-artist`:** medir llamadas de dibujo, memoria de texturas y descompresión Draco en un navegador; aquí no hay nada de eso medido.
- **`lookdev-artist`:** no empezar sobre esta malla; el UV es provisional.
- **Revisor:** segunda ronda sobre este commit.

## Procedencia

- Geometría, scripts, renders y mapa de normales: propios, generados aquí con Blender 5.1.2 (GPL; se usa como herramienta) y su exportador glTF y Draco integrados.
- Referencia: isotipo oficial de `timeliber-marca` (`logoisotipo.svg`, `colibri-negro.png`), solo lectura. **No entra al repositorio** ni se modifica: el contorno se lee en tiempo de ejecución desde `/work/ref/`, y la única lámina que lo muestra (la 01) queda en la jaula. Los 13 puntos de anclaje de `colibri_malla.py` son coordenadas leídas de ese SVG.
- `validacion-khronos.txt`: salida del validador de Khronos ejecutado por el orquestador.
- Ningún recurso de terceros, ninguna descarga, ninguna dependencia nueva.
