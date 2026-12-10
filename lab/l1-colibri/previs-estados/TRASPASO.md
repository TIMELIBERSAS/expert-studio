# TRASPASO · previs de estados · ES-0022 (L1 colibrí)

Escritor: `cinematic-designer` (Claude Fable 5.2). Fecha: 2026-12-09, ronda 2 tras la revisión de Codex (PR #19). Rama `feat/ES-0022-l1-colibri-previs-estados`. Parte de main en `40bb1b9` (ES-0018, PR #17); usa la malla V1 de ES-0015 (PR #14). **Exploración: nada es dirección definitiva.**

## Qué se entrega

| Qué | Dónde |
|---|---|
| Documento | `lab/l1-colibri/previs-estados/estados.md` |
| Scripts | `estados_comun.py` (fuente única, sin Blender), `e1_construir.py`, `e2_animatica.py`, `e3_lamina.py`, `e4_verificar.py`, `e5_necesidades.py`, `prueba_estados.py` |
| Láminas (8 PNG ≤ 640 px; las copia el orquestador) | `laminas/`: `hoja-E1-16x9.png`, `hoja-E2-16x9.png`, `hoja-E3-16x9.png`, `hoja-E1-9x16.png`, `hoja-E2-9x16.png`, `hoja-E3-9x16.png`, `trayectoria.png`, `necesidades.png` |
| Medidas (4 JSON; los copia el orquestador) | `medidas/`: `parametros-estados.json` (valores de diseño), `camaras-estados.json`, `verificacion-estados.json`, `necesidades-estados.json` |
| Animáticas (no se versionan) | `~/.cache/expert-studio/jaulas/l1-previs/out/estados-16x9.mp4` (640×360) y `estados-9x16.mp4` (360×640); 385 fotogramas, 24 fps, 16 s, Workbench |
| GLB y .blend (no se versionan) | `~/.cache/expert-studio/jaulas/l1-previs/out/estados.glb` (867 172 bytes) y `estados.blend` |

Origen de cada archivo por copiar: `~/.cache/expert-studio/jaulas/l1-previs/out/claves/<nombre>.png` → `laminas/`; `~/.cache/expert-studio/jaulas/l1-previs/out/<nombre>.json` → `medidas/`.

### Cambió en la ronda 2 (hay que volver a copiar)

- `out/estados.glb`: regenerado; cámara vertical con `aspectRatio` 0,5625. **`medidas/validacion-khronos.txt` corresponde al GLB anterior**: hay que volver a pasar el validador.
- `out/camaras-estados.json`, `out/verificacion-estados.json`, `out/necesidades-estados.json` → `medidas/` (sustituyen a los versionados).
- `out/parametros-estados.json` → `medidas/` (nuevo).
- `out/claves/necesidades.png` → `laminas/` (sustituye: ahora compara cuello en reposo y al cabecear).
- No cambiaron: las seis hojas, `trayectoria.png`, los dos mp4.

## Interfaz provisional de `estados.glb`

- Clip único `Scene`, 0–16 s; tiempo = fotograma / 24. Una muestra por fotograma, sin simplificar.
- `colibri_raiz` (traslación y rotación) → `colibri_armadura` (huesos `cuerpo`, `cabeza`, `tent_00`…`tent_07`) con `colibri_cuerpo` y `colibri_ventosas` pesados; `colibri_ala_izq`, `colibri_ala_der`, `colibri_cola` rígidos con el origen en su bisagra.
- `CAM_estados_H`: `aspectRatio` 1,7778. `CAM_estados_V`: `aspectRatio` **0,5625**. Posición y orientación horneadas. Comprobado leyendo el JSON del GLB (`e4_verificar.py`, sección A).
  - El exportador de Blender escribe en las dos cámaras la proporción de la única escena (1,7778). `e1_construir.py` reescribe el JSON del GLB tras exportar (`corregir_camaras`) y anota el antes y el después en `camaras-estados.json` → `formatos.<formato>.camara_en_el_glb`.
  - El `yfov` de cada cámara es el del **fotograma 0** y no se anima (glTF básico no lo permite). El consumidor debe fijar el campo vertical en cada fotograma desde la traslación X de `LENTE_H` / `LENTE_V` (grados) o desde `por_fotograma.campo_vertical_grados`, y la proporción desde su ventana.
- `MIRA_H` / `MIRA_V`: punto de mira (depuración). `MARCA_E1_inicio` … `MARCA_E3_fin`: nueve vacíos con `extras.fotograma` y `extras.tiempo_s`.
- `MUNDO1_*`, `MUNDO2_*`, `SUELO`: volúmenes neutros.

## Regenerar

Desde la raíz del repositorio, en zsh, de uno en uno y en este orden. La jaula debe tener `malla/colibri_B_heroe.glb`, `modelado/` y `ref/logoisotipo.svg`.

**Paso 0 · los ejecuta el orquestador** (el especialista no tiene `mkdir` ni `cp`; no los ejecuté):

```zsh
mkdir -p ~/.cache/expert-studio/jaulas/l1-previs/previs
```

```zsh
cp lab/l1-colibri/previs-estados/estados_comun.py lab/l1-colibri/previs-estados/e1_construir.py lab/l1-colibri/previs-estados/e2_animatica.py lab/l1-colibri/previs-estados/e3_lamina.py lab/l1-colibri/previs-estados/e4_verificar.py lab/l1-colibri/previs-estados/e5_necesidades.py ~/.cache/expert-studio/jaulas/l1-previs/previs/
```

**Paso 1 · pruebas sin Blender** (13 pruebas, «OK»):

```zsh
python3 -m unittest discover -s lab/l1-colibri/previs-estados -p "prueba_*.py"
```

**Paso 2 · construir y exportar** (termina en «CONSTRUIDO»; escribe el GLB, el .blend, `camaras-estados.json` y `parametros-estados.json`):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e1_construir.py
```

**Paso 3 · verificar** (termina en «VERIFICACIÓN: 35 bien, 0 fallos»):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e4_verificar.py
```

**Paso 4 · animática 16:9.** Primera pasada, una sola vez (borra fotogramas viejos y hace las hojas):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 16x9 --limpiar
```

Si la última línea útil es «FALTAN n», **repetir esta orden hasta leer «ANIMÁTICA»**; no seguir al paso 5 antes. Si la primera pasada ya imprimió «ANIMÁTICA», no hace falta:

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 16x9 --sin-claves
```

**Paso 5 · animática 9:16.** Igual: primera pasada una vez,

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 9x16 --limpiar
```

y, si imprimió «FALTAN n», **repetir esta hasta leer «ANIMÁTICA»**:

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 9x16 --sin-claves
```

**Paso 6 · lámina de trayectoria** («LÁMINA») **y necesidades** («NECESIDADES»):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e3_lamina.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e5_necesidades.py
```

Qué está probado de estos comandos:

- Los pasos 1 a 6 los ejecuté tal cual, con código 0. En la ronda 2 repetí los pasos 1, 2, 3 y el de necesidades; **no repetí** las animáticas ni la lámina de trayectoria.
- La pasada con `--limpiar` se detiene sola a los 470 s. En mi ejecución, con la CPU compartida, el 16:9 necesitó la primera pasada y una repetición; el 9:16 terminó en la primera. Con más carga pueden hacer falta más repeticiones: por eso la regla es repetir hasta «ANIMÁTICA».
- El paso 0 no lo ejecuté. Escribí cada script dos veces (jaula y repositorio) y comprobé con `git diff --no-index` que las copias son idénticas.
- No comprobado: que una segunda ejecución dé los mismos bytes.

## Límites conocidos

- **No he visto los vídeos en movimiento**; solo fotogramas sueltos y las hojas. Ritmo, continuidad percibida, suavidad del aleteo y del tentáculo: sin juzgar.
- Los mp4 y las seis hojas se renderizaron con el `.blend` de la ronda 1. En la ronda 2 no cambió ningún valor de animación ni de cámara (solo se nombraron tres constantes y se añadió la exportación de parámetros y la corrección del GLB): las medidas por estado del paso 2 salieron idénticas a las de la ronda 1. No volví a renderizar para confirmarlo píxel a píxel. Además, el 16:9 es anterior al último ajuste de la cámara vertical de la ronda 1, que solo tocó la pista 9:16.
- El GLB no se cargó en three.js. La sección B de la verificación reimporta con Blender, el mismo programa que exportó: un error simétrico de exportador e importador no se vería. La sección A (lectura directa del archivo) cubre cámaras, proporción, lente, piel y marcadores, no la deformación.
- La medida de cruces entre cuerpo y alas da 0 en todos los fotogramas y no la contrasté de otra forma: dato sin confirmar.
- Rig mínimo: pesos por cercanía a la línea media, sin pintar. No es el rig de ES-0023 y no debe heredarse.
- Aleteo estilizado a 4 batidos/s: valor de diseño, sin fuente verificada sobre la frecuencia real de un colibrí.
- Workbench sin sombras ni luz diseñada: la jerarquía (colibrí claro, mundo 2 apagado) está puesta con colores de objeto.
- Composición: el final vertical no está resuelto y el colibrí queda pequeño en E3 (ver `estados.md`).

## Qué decide el fundador

Las tres preguntas de `estados.md`: dónde reposa; si el colibrí sigue vivo al detener el avance; y qué hace la cámara vertical mientras no exista la espalda rediseñada de la malla V2. La espalda actual está rechazada y no se pregunta por ella.

## Siguiente responsable

- **Orquestador:** copiar los archivos de «Cambió en la ronda 2»; volver a pasar el validador de Khronos a `estados.glb`; ver los dos mp4.
- **`technical-artist` (ES-0023):** rig formal con cuello, hombro y raíz de ala; reutilizar `estados_comun.py` como guion de tiempos, no los pesos.
- **`cinematic-designer` (siguiente ronda):** sacar la cámara de la espalda en el final de E2 y en E3; soltarla del rumbo del colibrí para que viaje; acercar el colibrí en E3; en vertical, cruce lateral con el mundo 2 entrando por arriba salvo que el fundador decida otra cosa; quitar peso al pedestal en vertical.

## Procedencia

- Scripts, animación, cámaras y renders: propios, generados aquí con Blender 5.1.2 (GPL, usado como herramienta) y su exportador glTF integrado; la corrección de proporción es una reescritura del JSON del GLB con Python estándar.
- Malla: `colibri_B_heroe.glb` de ES-0015 (propia del laboratorio). Línea media del tentáculo: `colibri_malla.py` de ES-0015, que lee el isotipo oficial de `/work/ref/` en tiempo de ejecución; el isotipo no entra al repositorio ni se modifica.
- Método de cámara horneada y lente en un vacío: tomado de `lab/l0-preproduccion/previs/` (ES-0011).
- Ningún recurso de terceros, ninguna descarga, ninguna dependencia nueva.
