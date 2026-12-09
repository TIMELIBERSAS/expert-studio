# TRASPASO · apariencia · ES-0016

2026-12-09 · escritor único: `lookdev-artist` (Anthropic, Claude Fable 5.2) · rama `feat/ES-0016-l1-colibri-lookdev`.

## Qué entrego

| Archivo | Qué es |
|---|---|
| `lookdev.md` | Conclusiones y tabla de portabilidad |
| `comun.py` | Objeto sustituto, seis familias sobre Principled BSDF, esquemas de luz, render, hojas de contacto y medición de contorno |
| `00_sonda.py` … `05_propuestas.py` | Un guion por punto del encargo |
| `export-extensiones.json` | Lo que el exportador glTF integrado escribió de verdad, leído del GLB |
| `../../renders/referencia/01…07-*.png` | Siete hojas de contacto (≤ 640 px) |
| `../../renders/referencia/*-medidas*.json` | Mediciones de contorno, vacío y lima |

## Cómo regenerar

Copiar los `.py` a la carpeta de jaula y ejecutar, de uno en uno, desde la raíz del repositorio:

```
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/01_materiales.py -- todo
… -P /work/02_exportar_glb.py
… -P /work/03_luces.py -- laca
… -P /work/04_horneado.py
… -P /work/05_propuestas.py
```

Salida en `/work/out/`. Tiempo total medido: unos 5 minutos en CPU compartida. No se versionan y quedan en la jaula: `out/export-familias.glb` (1,1 MB) y `out/matcap-*.png` (cuatro MatCap de 256 px).

## Límites conocidos

- **Objeto sustituto**, no el colibrí. No hay `.blend` derivado: todo se regenera por guion; cuando exista `fuentes/modelado/` habrá que enlazar la malla y repetir las hojas.
- **Sin comparación en navegador.** No se construyó la página Three.js: no se sabe cómo lee cada extensión el motor. Los costos en móvil son de memoria, sin fuente verificada.
- **La oclusión no se horneó a textura**: la versión barata usa el nodo AO de Cycles, de aspecto equivalente.
- **Color sin medir contra los tokens a la salida.** Las entradas son los tokens; AgX altera el color final. La versión barata usa vista Standard, como haría el navegador con una textura sRGB.
- **Dispersión no ensayada:** el Principled de 5.1.2 no la ofrece.
- 32 muestras con reducción de ruido: los detalles finos del vidrio están suavizados.
- El relieve de barbas de la lámina es solo para probar la respuesta a la rugosidad: no es una propuesta de plumaje.
- «Contorno legible» cuenta también el borde más oscuro que el fondo, y da bien a esquemas que pierden una parte entera (cenital).

## Procedencia

Todo es propio, generado por estos guiones. Sin recursos externos, sin HDRI de archivo, sin texturas de terceros. Rótulos con la fuente integrada de Blender. Colores tomados de `packages/timeliber-marca/tokens/tokens.json` (solo lectura); el isotipo se consultó como referencia y no se copió ni se modificó.
