# TRASPASO · apariencia sobre la malla real · ES-0018

2026-12-09 · escritor único: `lookdev-artist` (Anthropic, Claude Fable 5.2) · rama `feat/ES-0018-l1-colibri-apariencia-malla`, apilada sobre ES-0016. **Exploración: nada es dirección definitiva.**

## Qué entrega

| Archivo | Qué es |
|---|---|
| `apariencia-malla.md` | Qué se ve, mediciones, defectos y autoevaluación |
| `malla_comun.py` | Carga de la malla, las tres propuestas, cámara héroe e indicadores. Importa `../lookdev/comun.py` (ES-0016) |
| `../lookdev/comun.py` | Un cambio en la ronda 1: `etiqueta()` ya no renderiza rótulos por encima de 640 px (antes, al doble del ancho de la lámina). Las láminas de ES-0016 en `renders/referencia/` **no** se regeneraron con este cambio |
| `m0_inspeccion.py` … `m4_exportar_glb.py` | Un guion por punto del encargo |
| `../../renders/malla-apariencia/*.png` | Trece imágenes (siete láminas y seis planos héroe a tamaño completo) |
| `../../renders/malla-apariencia/*.json` | `malla-inspeccion`, `heroes-medidas-16x9`, `heroes-medidas-9x16`, `giro-medidas`, `primer-plano-medidas`, `glb-laca-informe` |
| `../../renders/malla-apariencia/validacion-khronos.txt` | No es mío: lo generó el orquestador al validar los dos GLB (ver «Validación de los GLB») |

Los PNG y JSON los copia el orquestador desde la jaula: mis commits traen guiones y documentos.

No se versionan y quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/out/`: `colibri_B_heroe_laca.glb` (351 772 bytes), `colibri_B_movil_laca.glb` (135 128 bytes) y `malla-inspeccion.png`.

## Cómo regenerar

**Preparación (la hace el orquestador; el especialista no copia archivos).** La carpeta de jaula `~/.cache/expert-studio/jaulas/l1-lookdev/` debe contener `comun.py` (de `fuentes/lookdev/`), los seis `.py` de `fuentes/lookdev-malla/` y, en `malla/`, las cuatro mallas de modelado. Yo escribí los guiones en la jaula directamente con la herramienta de edición.

**Salida (la copia el orquestador).** Los guiones escriben en `out/` dentro de la jaula; de ahí el orquestador copia los PNG y JSON a `lab/l1-colibri/renders/malla-apariencia/`.

Desde la raíz del repositorio, en zsh, un comando cada vez y en este orden. Los seis comandos los ejecuté así, tal cual, con código de salida 0. Tras el cambio de rótulos de la ronda 1 volví a ejecutar los pasos 2 a 5; el 1 y el 6 no (el 1 solo produce una lámina que no se entrega; el 6 no usa rótulos).

```zsh
# 1. malla-inspeccion.json y malla-inspeccion.png
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m0_inspeccion.py

# 2. Láminas 01 y 04, heroe-16x9-*.png y heroes-medidas-16x9.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m1_heroes.py -- 16x9

# 3. Láminas 02, 03 y 07, heroe-9x16-*.png y heroes-medidas-9x16.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m1_heroes.py -- 9x16

# 4. Lámina 05 y giro-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m2_giro.py

# 5. Lámina 06 y primer-plano-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m3_primer_plano.py

# 6. Los dos GLB con laca y glb-laca-informe.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m4_exportar_glb.py
```

Duración: **estimación** de unos 5 minutos en total, sumando las marcas de tiempo que imprime Blender; ningún guion la calcula.

## Validación de los GLB

La ejecutó **el orquestador**, no yo, después de mi cierre, con `tools/gltf/validar.mjs` en la jaula `l0`, una vez por archivo (`colibri_B_heroe_laca.glb` y `colibri_B_movil_laca.glb`):

```zsh
tools/sandbox/jaula.sh --tiempo 120 ~/.cache/expert-studio/jaulas/l0 -- /usr/bin/node /work/gltf/validar.mjs /work/l1-glb/<archivo>.glb
```

Resultado en `../../renders/malla-apariencia/validacion-khronos.txt`: validador 2.0.0-dev.3.10, 0 errores, 0 advertencias y 4 notas informativas en cada uno. Yo no repetí la ejecución; cito ese archivo.

## Qué falta

- **Ver los GLB fuera de Blender.** Están validados (arriba), pero no se abrieron en visor ni navegador. No hay comparación referencia–navegador ni medición en móvil.
- **Cita de la etapa anterior.** El encargo no trae el commit ni el PR fusionado de modelado; trabajé sobre los archivos que había en la jaula.
- **`.blend` derivado** que enlace la malla: no se guardó; todo se regenera por guion.
- **Horneado:** ni oclusión ni texturas. Las ventosas no tienen UV.
- **Calidad de las UV** de las otras piezas: solo comprobé que existen.
- **Mallas A héroe y B sin ventosas:** inspeccionadas, sin renderizar con material.
- **Iridiscente y tallado no se exportaron.** El tallado es Principled sin extensiones propias; cómo viaja no está comprobado.
- **Color sin medir contra los tokens a la salida** (AgX altera el color).
- El «contraste de borde» y el «fundido» son indicadores de contraste: no validan la silueta ni el parecido con el isotipo.

## Qué decide el fundador

1. **Dirección de material.** Laca azul tinta, iridiscente contenido o materia tallada casi negra. Aquí solo se comparan.
2. **Acento de las ventosas.** La lima no está autorizada sobre el colibrí. Datos para decidir: la máscara de lima ocupa menos del 0,05 % del encuadre en las tres propuestas, y cambiar el acento (lima frente a «sin lima») altera entre el 0,05 % y el 0,11 % del encuadre (`heroes-medidas-*.json`). La superficie visible del azul vivo no está medida aparte; a la vista, sobre el iridiscente no lo distingo del cuerpo (láminas 04 y 07).
3. **Si el tentáculo debe leerse en el plano héroe.** Hoy se descubre solo de cerca. Hacerlo visible pide cambiar la malla o la cámara.
4. **Tamaño del sujeto.** El ave ocupa el 11 % del encuadre en 16:9 y el 8 % en 9:16. ¿Ese vacío es el deseado?
5. **Una pieza o varias.** Las alas son piezas aparte y se nota; fundirlas con el cuerpo es una tarea nueva de modelado.

## Siguiente responsable

- `modeling-artist` (tarea nueva, sube versión): hendidura ala–cuerpo, pliegues en las muescas del ala, ventosas hundidas y sin UV, frente y espalda delgadas. Evidencia: láminas 05 y 06.
- `technical-artist`: abrir los dos GLB con laca (ya validados por el orquestador), comparación en navegador y medición en móvil.
- `lookdev-artist` (tarea nueva, cuando el fundador elija y exista malla corregida): `.blend` derivado, luz que cierre vientre y tentáculo, oclusión horneada.

## Procedencia

Malla: entregada por `modeling-artist`, leída de la jaula sin modificar. Materiales, luces y láminas: propios, generados por estos guiones y por `comun.py` de ES-0016. Sin recursos externos ni HDRI de archivo. Colores de `packages/timeliber-marca/tokens/tokens.json` (solo lectura). El isotipo oficial no se copió al repositorio ni se modificó.
