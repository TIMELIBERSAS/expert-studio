# TRASPASO · previs de estados · ES-0022 (L1 colibrí)

Escritor: `cinematic-designer` (Claude Fable 5.2). Fecha: 2026-12-09. Rama `feat/ES-0022-l1-colibri-previs-estados`. Parte de main en `40bb1b9` (ES-0018, PR #17); usa la malla V1 de ES-0015 (PR #14). **Exploración: nada es dirección definitiva.**

## Qué se entrega

| Qué | Dónde |
|---|---|
| Documento | `lab/l1-colibri/previs-estados/estados.md` |
| Scripts | `estados_comun.py` (fuente única, sin Blender), `e1_construir.py`, `e2_animatica.py`, `e3_lamina.py`, `e4_verificar.py`, `e5_necesidades.py`, `prueba_estados.py` |
| Láminas (8 PNG ≤ 640 px; las copia el orquestador) | `laminas/`: `hoja-E1-16x9.png`, `hoja-E2-16x9.png`, `hoja-E3-16x9.png`, `hoja-E1-9x16.png`, `hoja-E2-9x16.png`, `hoja-E3-9x16.png`, `trayectoria.png`, `necesidades.png` |
| Medidas (3 JSON; los copia el orquestador) | `medidas/`: `camaras-estados.json`, `verificacion-estados.json`, `necesidades-estados.json` |
| Animáticas (no se versionan) | `~/.cache/expert-studio/jaulas/l1-previs/out/estados-16x9.mp4` (640×360) y `estados-9x16.mp4` (360×640); 385 fotogramas, 24 fps, 16 s, Workbench |
| GLB y .blend (no se versionan) | `~/.cache/expert-studio/jaulas/l1-previs/out/estados.glb` (867 184 bytes) y `estados.blend` |

Origen de cada archivo por copiar: `~/.cache/expert-studio/jaulas/l1-previs/out/claves/<nombre>.png` → `laminas/`; `~/.cache/expert-studio/jaulas/l1-previs/out/<nombre>.json` → `medidas/`.

## Interfaz provisional de `estados.glb`

- Clip único `Scene`, 0–16 s; tiempo = fotograma / 24. Una muestra por fotograma, sin simplificar.
- `colibri_raiz` (traslación y rotación) → `colibri_armadura` (huesos `cuerpo`, `cabeza`, `tent_00`…`tent_07`) con `colibri_cuerpo` y `colibri_ventosas` pesados; `colibri_ala_izq`, `colibri_ala_der`, `colibri_cola` rígidos con el origen en su bisagra.
- `CAM_estados_H` (16:9) y `CAM_estados_V` (9:16): posición y orientación horneadas. La lente no es animable en glTF básico: el campo **vertical en grados** va en la traslación X de `LENTE_H` / `LENTE_V` y, por fotograma, en `camaras-estados.json`. `MIRA_H` / `MIRA_V` son el punto de mira (depuración).
- `MARCA_E1_inicio` … `MARCA_E3_fin`: nueve vacíos con `extras.fotograma` y `extras.tiempo_s`.
- `MUNDO1_*`, `MUNDO2_*`, `SUELO`: volúmenes neutros.

## Regenerar

Desde la raíz del repositorio, en zsh, de uno en uno. La jaula debe tener `malla/colibri_B_heroe.glb`, `modelado/` y `ref/logoisotipo.svg` (los dejó el orquestador).

```zsh
mkdir -p ~/.cache/expert-studio/jaulas/l1-previs/previs
```

```zsh
cp lab/l1-colibri/previs-estados/estados_comun.py lab/l1-colibri/previs-estados/e1_construir.py lab/l1-colibri/previs-estados/e2_animatica.py lab/l1-colibri/previs-estados/e3_lamina.py lab/l1-colibri/previs-estados/e4_verificar.py lab/l1-colibri/previs-estados/e5_necesidades.py ~/.cache/expert-studio/jaulas/l1-previs/previs/
```

```zsh
python3 -m unittest discover -s lab/l1-colibri/previs-estados -p "prueba_*.py"
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e1_construir.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e4_verificar.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 16x9 --limpiar
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 16x9 --sin-claves
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 9x16 --limpiar
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 9x16 --sin-claves
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e3_lamina.py
```

```zsh
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-previs -- blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e5_necesidades.py
```

Qué está probado de estos comandos:

- Todos los de la jaula y el de `unittest` los ejecuté tal cual, con código 0. Tiempos observados con la CPU compartida: construir ≈ 40 s; verificar ≈ 15 s; lámina ≈ 25 s; necesidades ≈ 50 s.
- **La animática no cabe en una ejecución.** El render es reanudable: la primera pasada (`--limpiar`) se detiene sola a los 470 s e imprime «FALTAN n»; la segunda (`--sin-claves`) completa y monta el mp4 («ANIMÁTICA»). En 16:9 la primera pasada hizo unos 250 fotogramas; en 9:16 bastó una, así que su segunda orden puede no hacer falta (si se lanza, solo vuelve a montar el vídeo). Si la máquina va más cargada puede hacer falta una tercera.
- `mkdir` y `cp` **no los ejecuté** (no tengo esas herramientas): escribí cada script dos veces y comprobé con `git diff --no-index` que las seis copias son idénticas.
- No comprobado: que una segunda ejecución dé los mismos bytes.

## Límites conocidos

- **No he visto los vídeos en movimiento**; solo fotogramas sueltos y las hojas. Ritmo, suavidad del aleteo y del tentáculo: sin juzgar.
- El 16:9 se renderizó antes del último ajuste de la cámara vertical. Ese ajuste solo toca la pista 9:16 de `estados_comun.py`; la cámara horizontal y el colibrí no cambiaron, pero no volví a renderizar el 16:9 para confirmarlo píxel a píxel.
- El GLB no se cargó en three.js ni pasó por el validador de Khronos (no lo tengo en la jaula). La verificación reimporta con Blender, que es el mismo programa que exportó: un error simétrico de exportador e importador no se vería. La sección A (lectura directa del archivo) cubre cámaras y lente, no la piel.
- La medida de cruces entre cuerpo y alas da 0 en todos los fotogramas. En los paneles las alas parecen apoyarse en la superficie sin atravesarla, pero no lo contrasté de otra forma: tómese como dato sin confirmar.
- Rig mínimo: pesos por cercanía a la línea media, sin pintar. No es el rig de ES-0023 y no debe heredarse.
- Aleteo estilizado a 4 batidos/s, sin fuente verificada sobre la frecuencia real de un colibrí.
- Workbench sin sombras ni luz diseñada: la jerarquía de luz (colibrí claro, mundo 2 apagado) está puesta con colores de objeto.
- El final de E3 en vertical no funciona (ver `estados.md`).

## Qué decide el fundador

Las tres preguntas de `estados.md`: dónde reposa, si el colibrí sigue vivo al detener el avance, y si se acepta la vista de espalda en móvil.

## Siguiente responsable

- **Orquestador:** copiar los 8 PNG y los 3 JSON; pasar el validador de Khronos a `estados.glb`; ver los dos mp4.
- **`technical-artist` (ES-0023):** rig formal con cuello, hombro y raíz de ala; reutilizar `estados_comun.py` como guion de tiempos, no los pesos.
- **`cinematic-designer` (siguiente ronda):** soltar la cámara del rumbo del colibrí en E3 para que viaje, y recomponer el final vertical según la respuesta 3.

## Procedencia

- Scripts, animación, cámaras y renders: propios, generados aquí con Blender 5.1.2 (GPL, usado como herramienta) y su exportador glTF integrado.
- Malla: `colibri_B_heroe.glb` de ES-0015 (propia del laboratorio). Línea media del tentáculo: `colibri_malla.py` de ES-0015, que lee el isotipo oficial de `/work/ref/` en tiempo de ejecución; el isotipo no entra al repositorio ni se modifica.
- Método de cámara horneada y lente en un vacío: tomado de `lab/l0-preproduccion/previs/` (ES-0011).
- Ningún recurso de terceros, ninguna descarga, ninguna dependencia nueva.
