# ES-0021 · visor web del colibrí: informe

2026-12-09 · `creative-developer` (Claude Fable 5.2). Exploración aislada en `lab/l1-colibri/visor/`. Todas las cifras salen de `medir.mjs` y están en `medidas/*.json`; lo que no, va marcado como juicio propio.

## Qué se midió y qué no

| Categoría | Estado |
|---|---|
| **(a) Equipo real** (Chrome con pantalla en este equipo, o teléfono físico) | **Sin medir.** La extensión de Chrome no estaba conectada. El visor está listo: `?auto=1` y «Copiar medidas» |
| **Compatibilidad móvil real** | **Sin medir.** No hubo teléfono |
| **Sin pantalla con GPU física, equipo cargado** | Medido. No es la categoría (a) |
| **(b) Emulación** (móvil 390×844, píxeles ×3, CPU ×4) | Medido, sobre GPU física sin pantalla y sobre software. No es rendimiento móvil real |
| **(c) Sin pantalla / software** (SwiftShader) | Medido. No representa un equipo real |

El equipo estaba saturado durante todas las mediciones: `os.loadavg()` a 1 minuto entre 33 y 44 en la matriz con GPU (`carga_del_sistema` en cada JSON, con el número de núcleos). Las cifras de cuadros son un suelo en malas condiciones, no el rendimiento del visor.

## Cuadros por segundo y tiempo de cuadro

Prueba: 30 cuadros de calentamiento y 180 medidos con un giro completo repartido por número de cuadro. Media y percentil 95 del intervalo entre cuadros; «render» es el coste de `render()` en el hilo principal. Calidad y modelo forzados.

**Sin pantalla con GPU física, equipo cargado** (AMD Radeon, ANGLE/OpenGL) · `2026-12-09-escritorio-gpu.json`, `2026-12-09-movil-gpu.json`

| Modelo | Calidad | Escritorio: c/s · media · p95 · render | Móvil emulado: c/s · media · p95 · render |
|---|---|---|---|
| B héroe laca (15 800 tri) | alto | 45,6 · 21,9 ms · 33,4 ms · 1,5 ms | 38,6 · 25,9 ms · 66,6 ms · 6,2 ms |
| | medio | 48,9 · 20,5 · 33,4 · 1,6 | 39,7 · 25,2 · 50,1 · 5,4 |
| | bajo | 45,0 · 22,2 · 50,0 · 1,8 | 30,2 · 33,2 · 83,3 · 7,6 |
| B móvil laca (5 896 tri) | alto | 45,2 · 22,1 · 33,4 · 1,6 | 32,7 · 30,6 · 83,3 · 7,3 |
| | medio | 46,0 · 21,8 · 33,4 · 1,6 | 33,7 · 29,6 · 66,7 · 6,8 |
| | bajo | 48,0 · 20,8 · 33,4 · 1,6 | 36,0 · 27,8 · 66,6 · 5,6 |
| B lejano (1 232 tri) | alto | 42,7 · 23,4 · 50,0 · 1,7 | 36,1 · 27,7 · 66,7 · 6,2 |
| | medio | 34,5 · 29,0 · 50,0 · 2,3 | 36,4 · 27,5 · 66,7 · 6,1 |
| | bajo | 48,9 · 20,5 · 33,4 · 1,3 | 38,7 · 25,8 · 66,7 · 6,4 |

Lectura: las diferencias entre modelos y niveles no siguen ningún orden (el modelo más ligero no es el más rápido), así que con el equipo en este estado **no se puede atribuir el tiempo de cuadro a la geometría, a la resolución ni a ninguna otra causa**. Dato sin interpretar: `render()` ocupó entre 1,3 y 2,3 ms del hilo principal en escritorio. Hace falta un equipo en reposo para concluir algo.

**(c) Software, SwiftShader** · `2026-12-09-escritorio.json`, `2026-12-09-movil.json`

| Modelo | Calidad | Escritorio: c/s · media | Móvil emulado: c/s · media |
|---|---|---|---|
| B héroe laca | alto / medio / bajo | 1,3 · 787 ms / 1,3 · 761 ms / 3,1 · 323 ms | 2,8 · 359 ms / 3,2 · 311 ms / 7,3 · 137 ms |
| B móvil laca | alto / medio / bajo | 2,3 · 434 / 2,4 · 423 / 3,8 · 260 | 3,4 · 290 / 4,8 · 210 / 11,9 · 84 |
| B lejano | alto / medio / bajo | 4,1 · 242 / 6,0 · 166 / 8,5 · 118 | 4,5 · 221 / 6,8 · 148 / 14,2 · 70 |

Solo sirve para una cosa: en los tres modelos de cada perfil el nivel bajo da un cuadro más corto que el alto con el mismo modelo. Como cada nivel cambia a la vez resolución, antialias y transmisión, no dice cuál de las tres pesa. El móvil emulado sale «más rápido» que el escritorio porque su lienzo es más pequeño; no significa nada sobre un teléfono.

## Carga

B héroe laca, calidad alta, GPU física sin pantalla, equipo cargado, servidor en 127.0.0.1 con la caché apagada (no representa una red): descarga 57,9 ms (351 824 bytes), análisis del GLB 111,9 ms, primer `render()` con compilación de sombreadores 158,8 ms, primer cuadro a 366 ms del inicio de la carga. `renderer.info`: 5 llamadas de dibujo, 15 800 triángulos, 5 geometrías, 2 texturas (las del entorno), 1 programa. Memoria JS 8,4 MB (`performance.memory`, solo Chromium; no incluye GPU). El resto de combinaciones, en los JSON.

Primera pintura: el 3D se importa después de la marca `first-contentful-paint` (168 ms frente a 171,1 ms en `2026-12-09-comprobaciones.json`).

## Materiales: qué llega del GLB

| Propiedad | Llega del GLB | Nota |
|---|---|---|
| Color base, rugosidad, metal | Sí | **Laca v1** (`colibri_B_heroe_laca-v1.glb`, primera ronda): `#0e1b58`, 0,55, 0. **Laca refinada de ES-0020** (`colibri_B_heroe_laca.glb`, la de las capturas y de `2026-12-09-escritorio-gpu.json`): `#0f2a80`, 0,46, 0,4 |
| Capa (`KHR_materials_clearcoat`) | Sí, el factor | **Laca v1: la rugosidad de capa no se escribió**; Three.js la deja en 0 (Blender 0,03), hay que reconstruirla y el panel la marca en ámbar. La laca refinada sí la trae escrita (0,06) |
| Transmisión, volumen (espesor, atenuación), IOR | Sí | Comprobado con los GLB de ES-0020: cristal (transmisión 1, IOR 1,52, espesor 0,09, atenuación 0,035 `#a5abdf`), híbridos y `prueba-extensiones.glb`. El panel muestra una tabla por material |
| Dos caras | Sí | La laca v1 es de dos caras; el cristal de ES-0020, de una |

Diferencia medida entre el GLB de la laca v1 y la laca reconstruida con rugosidad de capa 0,03: ninguna en las estadísticas del plano héroe (L 0,212 y fundido 16,2 % en los dos). A 640×360 esa rugosidad no se nota.

Calidad alta frente a baja en los GLB con transmisión (GPU física sin pantalla, escritorio, equipo cargado): cristal 42,9 → 55,4 c/s; híbrido de alas 48,2 → 50,7; híbrido de núcleo 51,2 → 54,3 (`2026-12-09-escritorio-gpu-transmision.json`). **No es el coste de la transmisión:** el nivel bajo apaga la transmisión, pero también quita el antialias y baja el tope de resolución, y la carga del equipo añade ruido del mismo orden. El coste aislado de la transmisión está sin medir.

**Hallazgo sobre el cristal (juicio propio, visible en `capturas/escritorio-gpu-transmision-B_heroe_cristal-alto.png`):** sobre fondo oscuro liso el cristal se ve negro con filos de luz, más oscuro que el fondo. Es coherente: refracta un fondo casi negro y lo atenúa. Para leerse como cristal necesita algo detrás o dentro. El híbrido de núcleo lo demuestra: el núcleo azul se ve a través de la piel. La casilla «Entorno visible de fondo» permite probarlo.

## Color frente a Blender

Referencia: `renders/malla-apariencia/heroe-16x9-laca.png` (Cycles, vista AgX, laca de la primera ronda). Misma cámara reconstruida en el visor; el encuadre coincide (88,6 % vacío frente a 88,8 %). Medido con las definiciones del guion de Blender sobre `colibri_B_heroe_laca-v1.glb`, entorno «estudio» (`2026-12-09-color-laca-v1.json`):

| Mapeo de tonos | Luma media del objeto (Blender 0,208) | Objeto fundido con el fondo (Blender 30,2 %) |
|---|---|---|
| **AgX** | **0,212** | 16,2 % |
| Ninguno | 0,227 | 33,9 % |
| ACES | 0,192 | 10,3 % |
| Neutral | 0,170 | 12,5 % |

**Combinación más cercana: entorno «estudio» + AgX + exposición 1 + salida sRGB.** Es la que iguala la luma media y, a la vista, el carácter de la imagen (`capturas/color-estudio-agx.png`). «Ninguno» acierta más en el porcentaje fundido, pero quema los brillos. RoomEnvironment queda lejos con cualquier mapeo (L 0,26–0,40, 0 % fundido): ilumina todo el cuerpo y se pierde el contraluz. Con GPU física las cifras coinciden con las de software a la milésima (`2026-12-09-color-gpu.json`).

En qué difiere de Blender:

- **La intensidad está calibrada, no deducida.** Los paneles copian posición, tamaño y color del esquema «borde-y-clave»; su radiancia se multiplica por 3 para igualar la luma (`entorno.js`). La fórmula de partida es de memoria, sin fuente verificada.
- **Sin sombras ni oclusión propia.** Toda la luz es de entorno: el vientre y la zona entre alas reciben luz que en Cycles queda tapada. Por eso el visor funde menos objeto con el fondo (16 % frente a 30 %).
- **Luz «en el infinito».** En Blender los paneles están a ~5 unidades de un objeto de ~3 y sus reflejos son más anchos (el ala cercana sale más clara en Blender).
- **AgX no es idéntico:** el de Three.js es una aproximación (según su código, tomada de Filament). No se comparó píxel a píxel.
- La referencia lleva ventosas en azul vivo; el GLB, un único material.
- La **laca refinada de ES-0020** da L 0,218 y fundido 14,9 % con la misma luz (`2026-12-09-color.json`); no hay render de Blender de esa versión en el repositorio con el que compararla.

## Accesibilidad y alternativa estática

`2026-12-09-comprobaciones.json`, nueve de nueve (las cuatro últimas, de la ronda 2, están en «Aislamiento y limpieza»): imagen fija con `?estatico=1` y en un Chromium sin WebGL (sin cargar Three.js, con texto alternativo); con movimiento reducido no hay giro ni en la prueba; el lienzo se alcanza con un tabulador, tiene foco visible, etiqueta y descripción, y las flechas, + y − e Inicio orbitan, acercan y restablecen. **No probado:** lector de pantalla, zoom del navegador, personas.

## Aislamiento y limpieza (ronda 2)

Todo en `2026-12-09-comprobaciones.json`:

- **GLB con recursos externos:** el visor lee el JSON del GLB antes de entregarlo a `GLTFLoader` y rechaza cualquier `uri` de búfer o imagen que no sea `data:`. Seis GLB de prueba generados en memoria: se aceptan el autocontenido y el de imagen `data:`; se rechazan imagen `http`, búfer `https`, búfer relativo e imagen relativa. Peticiones fuera de 127.0.0.1 durante la prueba: ninguna. Hay una segunda barrera en el gestor de carga (sustituye cualquier URL de otro origen); **no se ha ejercitado**, porque la primera rechaza antes.
- **Servidor de `medir.mjs`:** resuelve la ruta real. Un enlace simbólico dentro de `borrador/` hacia un archivo de fuera devuelve 403; un archivo normal, 200.
- **Chromium:** un fallo provocado justo después de conectar deja el proceso terminado y el perfil temporal borrado.
- **Cambio de modelo:** tras dos vueltas por tres GLB (uno con esqueleto) los contadores de geometrías y texturas de Three.js vuelven a los de la primera vez (4 y 2; 5 y 3 con el esqueleto). Cubre la textura de huesos; **no cubre texturas de material**, porque a calidad baja el GLB con mapa de normales se viste con la laca reconstruida y esa textura no llega a subirse.

## Consola

Cero errores en todas las ejecuciones. Con GPU física, cero avisos. Por software, Chromium emite avisos propios del dibujado por software («Automatic fallback to software WebGL has been deprecated», «GPU stall due to ReadPixels»); no vienen del código del visor, que no lee píxeles salvo con `?imagen=1`.

## Añadidos pedidos durante el encargo

- **Película (ES-0022, `estados.glb`):** `?pelicula=1` usa la cámara y la animación del GLB con un deslizador de avance. GPU física, equipo cargado: 32,7 c/s en escritorio y 22,5 en móvil emulado a calidad alta; `AnimationMixer.setTime()` cuesta de media 0,27 ms en escritorio y 0,73 ms en móvil emulado (`*-gpu-pelicula.json`). Como el GLB solo trae gris, el visor viste todo, decorado incluido, con la laca reconstruida.
- **Esqueleto (ES-0023, `colibri_rig_*.glb`):** selector de animación (reposo, aleteo, avance). Clip «aleteo», 21 huesos, GPU física, equipo cargado: héroe 31,6 c/s en escritorio y 27,4 en móvil emulado; móvil 41,1 y 32,1; mezclador ≈ 0,2 ms por cuadro (`*-gpu-esqueleto.json`).

## Límites

- El umbral de descenso (25 ms de media) y los criterios de calidad inicial son juicio propio; el descenso automático no se ha visto actuar en un equipo real.
- Las recetas de cristal e híbrido reconstruidas son puntos de partida, no dirección.
- La prueba se corta a los 30 s: en equipos muy lentos la ventana queda incompleta y se marca.
