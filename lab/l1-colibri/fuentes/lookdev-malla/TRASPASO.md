# TRASPASO · apariencia sobre la malla real · ES-0018

2026-12-09 · escritor único: `lookdev-artist` (Anthropic, Claude Fable 5.2) · rama `feat/ES-0018-l1-colibri-apariencia-malla`, apilada sobre ES-0016. **Exploración: nada es dirección definitiva.**

## Qué entrega

| Archivo | Qué es |
|---|---|
| `apariencia-malla.md` | Qué se ve, mediciones, defectos y autoevaluación |
| `malla_comun.py` | Carga de la malla, las tres propuestas, cámara héroe e indicadores. Importa `../lookdev/comun.py` (ES-0016), que no se modifica |
| `m0_inspeccion.py` … `m4_exportar_glb.py` | Un guion por punto del encargo |
| `../../renders/malla-apariencia/*.png` | Doce imágenes (seis láminas y seis planos héroe a tamaño completo) |
| `../../renders/malla-apariencia/*.json` | `malla-inspeccion`, `heroes-medidas-16x9`, `heroes-medidas-9x16`, `giro-medidas`, `primer-plano-medidas`, `glb-laca-informe` |

Los PNG y JSON los copia el orquestador desde la jaula: este commit trae guiones y documentos.

No se versionan y quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/out/`: `colibri_B_heroe_laca.glb` (351 772 bytes), `colibri_B_movil_laca.glb` (135 128 bytes) y `malla-inspeccion.png`.

## Cómo regenerar

Desde la raíz del repositorio, en zsh, un comando cada vez y en este orden. Requiere las cuatro mallas de modelado en `~/.cache/expert-studio/jaulas/l1-lookdev/malla/` (las puso el orquestador). Los pasos 2 a 7 los ejecuté así, tal cual, con código de salida 0. El paso 1 no lo ejecuté: escribí los guiones en la jaula directamente y comprobé con `git diff --no-index` que son idénticos a los versionados, incluido `comun.py`.

```zsh
# 1. Guiones a la carpeta de jaula
mkdir -p ~/.cache/expert-studio/jaulas/l1-lookdev
cp lab/l1-colibri/fuentes/lookdev/comun.py lab/l1-colibri/fuentes/lookdev-malla/*.py ~/.cache/expert-studio/jaulas/l1-lookdev/

# 2. malla-inspeccion.json y malla-inspeccion.png
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m0_inspeccion.py

# 3. Láminas 01 y 04, heroe-16x9-*.png y heroes-medidas-16x9.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m1_heroes.py -- 16x9

# 4. Láminas 02 y 03, heroe-9x16-*.png y heroes-medidas-9x16.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m1_heroes.py -- 9x16

# 5. Lámina 05 y giro-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m2_giro.py

# 6. Lámina 06 y primer-plano-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m3_primer_plano.py

# 7. Los dos GLB con laca y glb-laca-informe.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m4_exportar_glb.py
```

Duración: **estimación** de unos 5 minutos en total, sumando las marcas de tiempo que imprime Blender; ningún guion la calcula.

## Qué falta

- **Ver los GLB fuera de Blender.** No se abrieron en visor ni navegador ni pasaron por el validador. No hay comparación referencia–navegador ni medición en móvil.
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
2. **Acento de las ventosas.** La lima no está autorizada sobre el colibrí. Dato para decidir: con cualquier acento ocupa menos del 0,05 % del encuadre y casi no se ve; con azul vivo sobre el iridiscente desaparece.
3. **Si el tentáculo debe leerse en el plano héroe.** Hoy se descubre solo de cerca. Hacerlo visible pide cambiar la malla o la cámara.
4. **Tamaño del sujeto.** El ave ocupa el 11 % del encuadre en 16:9 y el 8 % en 9:16. ¿Ese vacío es el deseado?
5. **Una pieza o varias.** Las alas son piezas aparte y se nota; fundirlas con el cuerpo es una tarea nueva de modelado.

## Siguiente responsable

- `modeling-artist` (tarea nueva, sube versión): hendidura ala–cuerpo, pliegues en las muescas del ala, ventosas hundidas y sin UV, frente y espalda delgadas. Evidencia: láminas 05 y 06.
- `technical-artist`: abrir y validar los dos GLB con laca, comparación en navegador y medición en móvil.
- `lookdev-artist` (tarea nueva, cuando el fundador elija y exista malla corregida): `.blend` derivado, luz que cierre vientre y tentáculo, oclusión horneada.

## Procedencia

Malla: entregada por `modeling-artist`, leída de la jaula sin modificar. Materiales, luces y láminas: propios, generados por estos guiones y por `comun.py` de ES-0016. Sin recursos externos ni HDRI de archivo. Colores de `packages/timeliber-marca/tokens/tokens.json` (solo lectura). El isotipo oficial no se copió al repositorio ni se modificó.
