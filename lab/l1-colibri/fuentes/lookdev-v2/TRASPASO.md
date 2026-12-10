# TRASPASO · look development V2 · ES-0020

2026-12-09 · escritor único: `lookdev-artist` (Anthropic, Claude Fable 5.2) · rama `feat/ES-0020-l1-colibri-lookdev-v2`. **Exploración sobre recursos provisionales** (malla B V1): nada es dirección definitiva.

## Qué entrega

| Archivo | Qué es |
|---|---|
| `lookdev-v2.md` | Qué se ve, defectos, tabla de portabilidad, autoevaluación |
| `v2_comun.py` | Materiales, repartos, luces, zonas, medidas, lectura de GLB. Importa `comun.py` (ES-0016) y `malla_comun.py` (ES-0018) |
| `v0_sonda.py`, `v3_exportar_glb.py` … `v9_resumen.py` | Un guion por punto del encargo |
| `../../renders/lookdev-v2/*.png` | Doce imágenes: diez láminas y dos planos héroe a tamaño completo |
| `../../renders/lookdev-v2/*.json` | Medidas (lista en `lookdev-v2.md`) |

Los PNG y JSON los copia el orquestador desde la jaula (lista al final). Mis commits traen guiones y documentos.

No se versionan y quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out/glb/`: ocho GLB (`colibri_B_heroe_<material>.glb` y `colibri_B_movil_<material>.glb` con `<material>` = `laca`, `cristal`, `hibrido-alas`, `hibrido-nucleo`) y `prueba-extensiones.glb`.

## Cómo regenerar

**Preparación (la hace el orquestador).** La jaula `~/.cache/expert-studio/jaulas/l1-lookdev/` debe tener en la raíz `comun.py` y `malla_comun.py`, en `malla/` las mallas de modelado (`colibri_B_heroe.glb`, `colibri_B_movil.glb`) y en `v2/` los ocho `.py` de esta carpeta. Los guiones crean `v2/out/`, `v2/out/glb/` y `v2/tmp/`.

Desde la raíz del repositorio, en zsh, un comando cada vez y en este orden. Los ejecuté así, tal cual, con código de salida 0.

```zsh
# 0. sonda.json (piezas, aristas abiertas, UV)
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v0_sonda.py

# 1. Ocho GLB, prueba-extensiones.glb y portabilidad.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v3_exportar_glb.py

# 2. Láminas 01 y 04, heroe-16x9-*.png, heroes-16x9.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v4_comparativa.py -- 16x9

# 3. Láminas 02 y 03, heroe-9x16-*.png, heroes-9x16.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v4_comparativa.py -- 9x16

# 4. Lámina 06 y luz-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v5_luz_y_reflejos.py -- luz

# 5. Lámina 05 y reflejos-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v5_luz_y_reflejos.py -- reflejos

# 6. Escalas en 16:9: renders y escalas-16x9.json (dos ejecuciones para no pasar de 600 s) y lámina 07
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- 16x9 30
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- 16x9 11 4
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- 16x9 lamina

# 7. Escalas en 9:16: renders y escalas-9x16.json y lámina 08
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- 9x16 30
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- 9x16 11 4
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v6_escalas.py -- 9x16 lamina

# 8. Lámina 09 y giro-hibrido-alas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v7_giro.py -- hibrido-alas

# 9. Lámina 10 y riesgos-medidas.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v8_riesgos.py

# 10. resumen-medidas.json (no renderiza)
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v9_resumen.py
```

Los pasos 6 y 7 acumulan en `escalas-<formato>.json`; al repetirlos, cada clave se sobrescribe, así que no hace falta borrar nada antes.

## Qué falta

- **Ver los GLB en un navegador.** Nada de la tabla de portabilidad está comprobado fuera de Blender: lo verifica ES-0021.
- **Validador de Khronos** sobre los ocho GLB: no lo ejecuté (no tengo esa herramienta en mi jaula). En la V1 lo hizo el orquestador con `tools/gltf/validar.mjs`.
- **Repetir los planos clave sobre la malla V2** (ES-0019): no me llegó aviso de que estuviera lista.
- **Tentáculo translúcido dentro de la pieza del cuerpo:** en la malla V1 el tentáculo es parte del cuerpo; separarlo pide una textura de transmisión sobre las UV del cuerpo o una pieza aparte. No se hizo.
- **Rugosidad variable y oclusión horneadas:** no se horneó nada. Las ventosas siguen sin UV.
- **Color medido contra los tokens a la salida** (AgX altera el color): sin medir.
- Las medidas son indicadores de contraste: no validan silueta ni parecido con el isotipo.

## Qué decide el fundador

Ver el final de `lookdev-v2.md`.

## Siguiente responsable

- `technical-artist` (ES-0021): abrir los ocho GLB en Three.js y completar la columna «sin verificar en navegador»; medir el costo de la transmisión en móvil.
- `modeling-artist` (ES-0019): cerrar el cuerpo (316 aristas abiertas en B héroe), fundir alas y cuerpo, tentáculo como pieza o con UV que permitan enmascararlo.
- `lookdev-artist`: repetir 01, 04, 06 y 09 sobre la malla V2 cuando exista.

## Procedencia

Malla: `colibri_B_heroe.glb` y `colibri_B_movil.glb` de `modeling-artist` (ES-0015), leídas de la jaula sin modificar; el núcleo del híbrido C2 es una copia retraída del cuerpo generada por `v2_comun.crear_nucleo`. Materiales, luces y láminas: propios, por guion. Sin HDRI ni recursos de terceros: el entorno son paneles de luz y un degradado procedural. Colores de `packages/timeliber-marca/tokens/tokens.json` (solo lectura). El isotipo oficial no se copió ni se modificó. Para saber en qué condiciones el exportador escribe cada extensión leí su código (complemento integrado `io_scene_gltf2` de Blender 5.1.2, licencia Apache-2.0) volcándolo a `v2/tmp/` con un guion auxiliar que no se versiona.
