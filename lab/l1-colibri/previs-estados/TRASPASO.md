# TRASPASO · previs de estados · ES-0022 (L1 colibrí)

Escritor: `cinematic-designer` (Claude Fable 5.2). Fecha: 2026-12-09, ronda 4 tras la tercera revisión de Codex (PR #19). Rama `feat/ES-0022-l1-colibri-previs-estados`. Parte de main en `40bb1b9` (ES-0018, PR #17); usa la malla V1 de ES-0015 (PR #14). **Exploración: nada es dirección definitiva.**

## Qué se entrega

| Qué | Dónde |
|---|---|
| Documento | `lab/l1-colibri/previs-estados/estados.md` |
| Scripts | `estados_comun.py` (fuente única, sin Blender), `e1_construir.py`, `e2_animatica.py`, `e3_lamina.py`, `e4_verificar.py`, `e5_necesidades.py`, `prueba_estados.py` |
| Láminas (8 PNG ≤ 640 px; las copia el orquestador) | `laminas/`: `hoja-E1-16x9.png`, `hoja-E2-16x9.png`, `hoja-E3-16x9.png`, `hoja-E1-9x16.png`, `hoja-E2-9x16.png`, `hoja-E3-9x16.png`, `trayectoria.png`, `necesidades.png` |
| Medidas (5 JSON; los copia el orquestador) | `medidas/`: `parametros-estados.json` (valores de diseño), `camaras-estados.json`, `verificacion-estados.json`, `necesidades-estados.json`, `animaticas-estados.json` |
| Animáticas (no se versionan) | `~/.cache/expert-studio/jaulas/l1-previs/out/estados-16x9.mp4` (640×360, 718 202 bytes) y `estados-9x16.mp4` (360×640, 650 863 bytes); 385 fotogramas, 24 fps, 16 s, Workbench. Tamaños: `animaticas-estados.json` → `animaticas.<formato>.bytes`, que escribe `e2_animatica.py` al montar |
| GLB y .blend (no se versionan) | `~/.cache/expert-studio/jaulas/l1-previs/out/estados.glb` (1 037 064 bytes: `verificacion-estados.json`, comprobación «cabecera») y `estados.blend` |

Origen de cada archivo por copiar: `~/.cache/expert-studio/jaulas/l1-previs/out/claves/<nombre>.png` → `laminas/`; `~/.cache/expert-studio/jaulas/l1-previs/out/<nombre>.json` → `medidas/`.

### Cambió en la ronda 4 (qué volver a copiar)

Cambiaron las dos cámaras entre f 84 y f 276 (para que el mundo 2 no quede cortado ni en E1 ni en E3). El colibrí y el escenario no cambiaron.

- `out/claves/hoja-E1-16x9.png`, `hoja-E2-16x9.png`, `hoja-E3-16x9.png`, `hoja-E1-9x16.png`, `hoja-E2-9x16.png`, `hoja-E3-9x16.png`, `trayectoria.png` → `laminas/`.
- `out/parametros-estados.json`, `out/camaras-estados.json`, `out/verificacion-estados.json`, `out/animaticas-estados.json` (nuevo) → `medidas/`.
- No cambian `necesidades.png` ni `necesidades-estados.json` (no dependen de las cámaras; no volví a ejecutar `e5_necesidades.py`).
- `out/estados.glb` y los dos mp4: regenerados. **`medidas/validacion-khronos.txt` corresponde a un GLB anterior**: hay que volver a pasar el validador.

## Interfaz provisional de `estados.glb`

- Clip único `Scene`, 0–16 s; tiempo = fotograma / 24. Una muestra por fotograma, sin simplificar. 144 canales: el exportador también da canales a los volúmenes quietos.
- `colibri_raiz` (traslación y rotación) → `colibri_armadura` (huesos `cuerpo`, `cabeza`, `tent_00`…`tent_07`) con `colibri_cuerpo` y `colibri_ventosas` pesados; `colibri_ala_izq`, `colibri_ala_der`, `colibri_cola` rígidos con el origen en su bisagra.
- `CAM_estados_H`: `aspectRatio` 1,7778. `CAM_estados_V`: `aspectRatio` **0,5625**. Posición y orientación horneadas. Comprobado leyendo el JSON del GLB (`e4_verificar.py`, sección A).
  - El exportador de Blender escribe en las dos cámaras la proporción de la única escena (1,7778). `e1_construir.py` reescribe el JSON del GLB tras exportar (`corregir_camaras`) y anota el antes y el después en `camaras-estados.json` → `formatos.<formato>.camara_en_el_glb`.
  - El `yfov` de cada cámara es el del **fotograma 0** y no se anima (glTF básico no lo permite). El consumidor debe fijar el campo vertical en cada fotograma desde la traslación X de `LENTE_H` / `LENTE_V` (grados) o desde `por_fotograma.campo_vertical_grados`, y la proporción desde su ventana.
- `MIRA_H` / `MIRA_V`: punto de mira (depuración). `MARCA_E1_inicio` … `MARCA_E3_fin`: nueve vacíos con `extras.fotograma` y `extras.tiempo_s`.
- Volúmenes neutros: `MUNDO1_pedestal`, `MUNDO1_peana`; `TRAMO_umbral_0`…`6` (franjas en el suelo) y `TRAMO_hito_0`…`4` (bloques bajos); `MUNDO2_base`, `MUNDO2_torre`, `MUNDO2_cuerpo`; `SUELO`. Los `MUNDO2_muro_*`, `MUNDO2_fondo` y `MUNDO2_escalon` de las rondas anteriores ya no existen.

## Regenerar

Desde la raíz del repositorio, en zsh, de uno en uno y en este orden. La jaula debe tener `malla/colibri_B_heroe.glb`, `modelado/` y `ref/logoisotipo.svg`.

**Paso 0 · preparar la jaula.** Quien regenere (orquestador o fundador) ejecuta estos dos comandos con normalidad:

```zsh
mkdir -p ~/.cache/expert-studio/jaulas/l1-previs/previs
```

```zsh
cp lab/l1-colibri/previs-estados/estados_comun.py lab/l1-colibri/previs-estados/e1_construir.py lab/l1-colibri/previs-estados/e2_animatica.py lab/l1-colibri/previs-estados/e3_lamina.py lab/l1-colibri/previs-estados/e4_verificar.py lab/l1-colibri/previs-estados/e5_necesidades.py ~/.cache/expert-studio/jaulas/l1-previs/previs/
```

Las restricciones de herramientas de `L2-comun.md` (sin `mkdir`, `cp` ni comandos compuestos) aplican a los especialistas mientras ejecutan un encargo; no a quien regenera después. El orquestador confirma esa lectura. Por esa restricción yo no ejecuté el paso 0: escribí cada script dos veces (jaula y repositorio) y comprobé con `git diff --no-index` que las copias son idénticas.

**Paso 1 · pruebas sin Blender** (20 pruebas, «OK»):

```zsh
python3 -m unittest discover -s lab/l1-colibri/previs-estados -p "prueba_*.py"
```

**Paso 2 · construir y exportar** (termina en «CONSTRUIDO»; escribe el GLB, el .blend, `camaras-estados.json` y `parametros-estados.json`):

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e1_construir.py
```

**Paso 3 · verificar** (termina en «VERIFICACIÓN: 47 bien, 0 fallos»):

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

- Los pasos 1 a 5 y la lámina de trayectoria los ejecuté tal cual en la ronda 4, con código 0, sobre la escena final. `e5_necesidades.py` lo ejecuté por última vez en la ronda 3, antes del cambio de cámaras, que no le afecta.
- Cada montaje reescribe `animaticas-estados.json` con el tamaño de los dos mp4 que haya en disco: si cambia la escena hay que montar los dos formatos para que el archivo sea coherente (así se hizo).
- En las rondas 3 y 4 las dos animáticas terminaron en la primera pasada («ANIMÁTICA»). En la ronda 1, con la CPU más cargada, el 16:9 necesitó una repetición: por eso la regla es repetir hasta «ANIMÁTICA». La pasada se detiene sola a los 470 s.
- El paso 0 no lo ejecuté yo (ver arriba).
- No comprobado: que una segunda ejecución dé los mismos bytes.
- La copia de `prueba_estados.py` que quedó en la jaula es de la ronda 1 y no se usa; la vigente es la del repositorio.

## Límites conocidos

- **No he visto los vídeos en movimiento**; solo fotogramas sueltos y las hojas. Ritmo, continuidad percibida, suavidad del aleteo y del tentáculo: sin juzgar.
- El tamaño del colibrí en E3 cumple el 6 % en los fotogramas clave; entre ellos baja hasta el 5,5 % en vertical al subir las alas. «6 % del encuadre» está medido como área de su caja envolvente.
- Que el mundo 2 esté en cuadro se mide proyectando las esquinas de sus cajas, sin oclusión. No prueba que se lea como destino.
- El GLB no se cargó en three.js. La sección B de la verificación reimporta con Blender, el mismo programa que exportó: un error simétrico de exportador e importador no se vería. La sección A (lectura directa del archivo) cubre cámaras, proporción, lente, piel y marcadores, no la deformación.
- La medida de cruces entre cuerpo y alas da 0 en todos los fotogramas y no la contrasté de otra forma: dato sin confirmar.
- Rig mínimo: pesos por cercanía a la línea media, sin pintar. No es el rig de ES-0023 y no debe heredarse.
- Aleteo estilizado a 4 batidos/s: valor de diseño, sin fuente verificada sobre la frecuencia real de un colibrí.
- Workbench sin sombras ni luz diseñada: la jerarquía está puesta con grises de objeto.
- El mundo 2 entra durante E2 y, mientras entra, un borde lo corta: f 127–148 en 16:9 y f 180–196 en 9:16. Fuera de esos tramos está o fuera de cuadro o entero; en E1 y en E3, cortado en 0 fotogramas. Medido con las esquinas de sus cajas, sin oclusión.

## Qué decide el fundador

Las tres preguntas de `estados.md`: dónde reposa; si el colibrí sigue vivo al detener el avance; y si el viaje se ve siempre de costado o la cámara debe ir detrás en algún momento (eso último necesita la espalda de la malla V2). La espalda actual está rechazada y no se pregunta por ella.

## Siguiente responsable

- **Orquestador:** copiar los archivos de «Cambió en la ronda 4»; volver a pasar el validador de Khronos a `estados.glb`; ver los dos mp4.
- **`technical-artist` (ES-0023):** rig formal con cuello, hombro y raíz de ala; reutilizar `estados_comun.py` como guion de tiempos, no los pesos.
- **Modelado V2:** grosor del ala vista de canto; espalda.
- **`cinematic-designer` (siguiente ronda):** ver en movimiento si la entrada del mundo 2 compite con el despegue; reforzar el fotograma decisivo de E3; quitar peso al pedestal en vertical; revisar en movimiento si los hitos rozan la silueta.

## Procedencia

- Scripts, animación, cámaras y renders: propios, generados aquí con Blender 5.1.2 (GPL, usado como herramienta) y su exportador glTF integrado; la corrección de proporción es una reescritura del JSON del GLB con Python estándar.
- Malla: `colibri_B_heroe.glb` de ES-0015 (propia del laboratorio). Línea media del tentáculo: `colibri_malla.py` de ES-0015, que lee el isotipo oficial de `/work/ref/` en tiempo de ejecución; el isotipo no entra al repositorio ni se modifica.
- Método de cámara horneada y lente en un vacío: tomado de `lab/l0-preproduccion/previs/` (ES-0011).
- Ningún recurso de terceros, ninguna descarga, ninguna dependencia nueva.
