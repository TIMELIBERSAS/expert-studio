# TRASPASO · apariencia · ES-0016

2026-12-09 · escritor único: `lookdev-artist` (Anthropic, Claude Fable 5.2) · rama `feat/ES-0016-l1-colibri-lookdev`. Exploración sobre un objeto sustituto: **nada es dirección definitiva**.

## Qué entrego

| Archivo | Qué es |
|---|---|
| `lookdev.md` | Conclusiones y tabla de portabilidad |
| `comun.py` | Objeto sustituto, seis familias sobre Principled BSDF, esquemas de luz, render, hojas de contacto e indicadores |
| `00_sonda.py` … `05_propuestas.py` | Un guion por punto del encargo |
| `export-extensiones.json` | Lo que el exportador glTF integrado escribió, leído del GLB |
| `../../renders/referencia/01…07-*.png` | Siete hojas de contacto (≤ 640 px) |
| `../../renders/referencia/luces-medidas-laca.json`, `luces-medidas-iridiscente.json`, `propuestas-medidas.json`, `horneado-medidas.json` | Indicadores calculados por los guiones |

## Cómo regenerar

Desde la raíz del repositorio, en zsh, un comando cada vez y en este orden. El `cp` del paso 1 y los pasos 2 a 7 se ejecutaron así, tal cual, en la ronda de correcciones (código de salida 0). No ejecuté el `mkdir` (la carpeta ya existía) ni el paso 8: esa copia la hizo el orquestador.

```zsh
# 1. Guiones a la carpeta de jaula
mkdir -p ~/.cache/expert-studio/jaulas/l1-lookdev
cp lab/l1-colibri/fuentes/lookdev/*.py ~/.cache/expert-studio/jaulas/l1-lookdev/

# 2. Hojas 01 y 02
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/01_materiales.py -- todo

# 3. export-familias.glb y export-extensiones.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/02_exportar_glb.py

# 4. Hojas 03 y 04 y luces-medidas-laca.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/03_luces.py -- laca

# 5. luces-medidas-iridiscente.json (sus hojas se llaman luces-iridiscente*.png: no pisan las 03 y 04)
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/03_luces.py -- iridiscente

# 6. Hoja 05, las cuatro MatCap y horneado-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/04_horneado.py

# 7. Hojas 06 y 07 y propuestas-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/05_propuestas.py

# 8. Resultados de vuelta al worktree, después de mirarlos
cp ~/.cache/expert-studio/jaulas/l1-lookdev/out/0[1-7]-*.png ~/.cache/expert-studio/jaulas/l1-lookdev/out/*-medidas*.json lab/l1-colibri/renders/referencia/
cp ~/.cache/expert-studio/jaulas/l1-lookdev/out/export-extensiones.json lab/l1-colibri/fuentes/lookdev/
```

Duración: **estimación** de 4 a 5 minutos en total, sumando las marcas de tiempo que imprime Blender en dos pasadas con la CPU compartida; ningún guion la calcula ni queda registro versionado.

No se versionan y quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/out/`: `export-familias.glb`, `matcap-*.png` (cuatro MatCap de 256 px) y `luces-iridiscente*.png`.

## Límites conocidos

- **Objeto sustituto**, no el colibrí: no permite afirmar nada sobre fidelidad al isotipo. No hay `.blend` derivado; queda pendiente para cuando exista `fuentes/modelado/`.
- **Sin visor ni navegador.** El GLB solo se inspeccionó como JSON. No se construyó la página Three.js. Los costos en móvil son de memoria, sin fuente verificada.
- **«Contraste de borde» no valida la silueta.** Compara la luma de una banda de 3 px junto al borde con el fondo; cuenta también bordes más oscuros y no mide continuidad ni reconocimiento. La cenital puntúa 70 % sin tentáculo.
- **La comparación de horneado no demuestra equivalencia ni costo.** La oclusión sale del nodo AO de Cycles, no de una textura, y todo se renderizó en Cycles. Las diferencias medidas están en `horneado-medidas.json`.
- **Defectos visibles en las propuestas:** uniones y parte baja del tentáculo muy oscuras, ventosas confusas; en gris la segunda pierde borde y ala.
- **Color sin medir contra los tokens a la salida.** Las entradas son los tokens; AgX altera el color final.
- **Dispersión no ensayada:** el Principled de 5.1.2 no la ofrece.
- 32 muestras con reducción de ruido: el detalle fino del vidrio está suavizado.
- El relieve de la lámina solo sirve para probar la respuesta a la rugosidad: no es una propuesta de plumaje.
- `export-extensiones.json` no cambió en git tras la segunda pasada, que imprimió las mismas extensiones por material; no comprobé si el archivo se volvió a copiar o si salió idéntico.

## Qué decide el fundador

1. **Lima sobre el colibrí.** En la marca el lima es el acento del registro *persona* y el colibrí es de la *empresa*, cuyo acento es el azul vivo. ¿Autoriza el lima en esta pieza como excepción, o el acento debe ser el azul vivo? Las hojas usan lima en las ventosas (0,3 % del encuadre en las propuestas).
2. **Dirección de material.** ¿Una materia oscura y pulida (propuesta 1, laca), color estructural como el del colibrí real (propuesta 2, iridiscente), o ninguna de las dos? Elegir la segunda para todo el cuerpo implica aceptar que no se exporta desde Blender.
3. **Alcance.** ¿Debe verse igual en imagen fija y video que en la web? Si solo vive en tiempo real, vidrio y subsuperficie quedan prácticamente fuera.

## Siguiente responsable

- `modeling-artist`: entregar la malla en `fuentes/modelado/`. Sobre el sustituto no se puede avanzar más.
- `lookdev-artist` (tarea nueva, citando el commit fusionado de modelado): `.blend` derivado que enlace la malla, repetir las hojas con la dirección que elija el fundador y hornear la oclusión a textura.
- `technical-artist`: página de comparación referencia–navegador y medición en móvil, que es lo único que puede confirmar o corregir la columna de costos.

## Procedencia

Todo es propio, generado por estos guiones. Sin recursos externos, sin HDRI de archivo, sin texturas de terceros. Rótulos con la fuente integrada de Blender. Colores tomados de `packages/timeliber-marca/tokens/tokens.json` (solo lectura). El isotipo oficial se consultó como referencia: no se copió al repositorio ni se modificó.
