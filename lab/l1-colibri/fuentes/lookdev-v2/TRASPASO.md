# TRASPASO · look development V2 · ES-0020

2026-12-09 · escritor único: `lookdev-artist` (Anthropic, Claude Fable 5.2) · rama `feat/ES-0020-l1-colibri-lookdev-v2`. **Exploración sobre recursos provisionales** (malla B V1): nada es dirección definitiva.

## Qué entrega

| Archivo | Qué es |
|---|---|
| `lookdev-v2.md` | Qué se ve, defectos, tabla de portabilidad, autoevaluación |
| `v2_comun.py` | Materiales, repartos, luces, zonas, medidas, lectura de GLB. Importa `comun.py` (ES-0016) y `malla_comun.py` (ES-0018) |
| `v0_sonda.py`, `v3_exportar_glb.py` … `v9_resumen.py` | Un guion por punto del encargo |
| `../../renders/lookdev-v2/*.png` | Doce imágenes: seis láminas de la primera parte y seis de la segunda |
| `../../renders/lookdev-v2/*.json` | Medidas |

Los PNG y JSON los copia el orquestador desde la jaula; la lista exacta está en «Archivos por copiar», al final. Mis commits traen guiones y documentos.

**Límite de imágenes.** El encargo fija un máximo de 12 PNG y se mantiene: hay 12 versionados entre las dos partes. Otros seis de la primera parte se retiraron del repositorio y quedan en la jaula (lista al final).

No se versionan y quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out/glb/`: ocho GLB (`colibri_B_heroe_<material>.glb` y `colibri_B_movil_<material>.glb` con `<material>` = `laca`, `cristal`, `hibrido-alas`, `hibrido-nucleo`) y `prueba-extensiones.glb`.

## Cómo regenerar

**Preparación (la hace el orquestador).** La jaula `~/.cache/expert-studio/jaulas/l1-lookdev/` debe tener en la raíz `comun.py` y `malla_comun.py`, en `malla/` las mallas de modelado (`colibri_B_heroe.glb`, `colibri_B_movil.glb`) y en `v2/` los nueve `.py` de la primera parte: `v2_comun.py`, `v0_sonda.py`, `v3_exportar_glb.py`, `v4_comparativa.py`, `v5_luz_y_reflejos.py`, `v6_escalas.py`, `v7_giro.py`, `v8_riesgos.py` y `v9_resumen.py`. Los guiones crean `v2/out/`, `v2/out/glb/` y `v2/tmp/`.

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
- **Repetir los planos clave sobre la malla V2** (ES-0019): hecho en la segunda parte, ver «Sobre la malla V2».
- **Tentáculo translúcido dentro de la pieza del cuerpo:** en la malla V1 el tentáculo es parte del cuerpo; separarlo pide una textura de transmisión sobre las UV del cuerpo o una pieza aparte. No se hizo.
- **Rugosidad variable y oclusión horneadas:** no se horneó nada. Las ventosas siguen sin UV.
- **Color medido contra los tokens a la salida** (AgX altera el color): sin medir.
- Las medidas son indicadores de contraste: no validan silueta ni parecido con el isotipo.

## Qué decide el fundador

Ver el final de `lookdev-v2.md`.

## Siguiente responsable

- `technical-artist` (ES-0021): abrir los GLB en Three.js y cerrar la lista «sigue sin verificar en navegador» de `lookdev-v2.md`; medir el costo de la transmisión en móvil.
- `modeling-artist` (ES-0019): hecho en la malla V2 (ver abajo). Las 316 aristas abiertas que anoté en el cuerpo V1 eran costuras sin soldar, no agujeros.

## Sobre la malla V2 (segunda parte)

Malla en `malla-v2/` de la jaula (`colibri_v2_heroe.glb`, `colibri_v2_heroe_cristal.glb`, `colibri_v2_movil.glb`). Además de los nueve de la primera parte, en `v2/` van los seis `.py` de la segunda: `w_comun.py`, `w0_sonda_v2.py`, `w1_exportar_glb.py`, `w2_heroes.py`, `w3_giro.py` y `w4_cristal_absorcion.py`. Escriben en `v2/out-mallav2/`. Ejecutados así, con código de salida 0:

```zsh
# 11. sonda-v2.json (cierre, ranuras de material, UV)
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w0_sonda_v2.py

# 12. Once GLB y portabilidad-v2.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w1_exportar_glb.py

# 13. Láminas 11, 14, 15 y 16, heroe-v2-16x9-*.png, heroes-v2-16x9.json (la 15 lee heroe-16x9-*.png del paso 2)
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w2_heroes.py -- 16x9

# 14. Lámina 12, heroe-v2-9x16-*.png, heroes-v2-9x16.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w2_heroes.py -- 9x16

# 15. Lámina 13 y giro-v2-navegador.json
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w3_giro.py -- navegador

# 16. cristal-absorcion-v2.json (cristal B con absorción 0,065 y 0,025; no escribe láminas)
tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-lookdev -- blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w4_cristal_absorcion.py
```

Entrega: seis láminas (`11` a `16`) y seis JSON, que copia el orquestador a `../../renders/lookdev-v2/`; once GLB que no se versionan, en `v2/out-mallav2/glb/` (`colibri_v2_heroe_<material>.glb` y `colibri_v2_movil_<material>.glb`, con `<material>` = `laca`, `hibrido-alas`, `hibrido-nucleo`, `hibrido-tentaculo`, `navegador`, más `colibri_v2_heroe_cristal.glb`).

Qué falta:

- **N en el visor:** el orquestador abrió `navegador` y `laca` en el visor de ES-0021 (una vista de perfil, escritorio). N se lee azul y el tentáculo se distingue, pero hay un corte recto donde empieza el material del tentáculo y una mancha clara en la raíz del ala, que también sale en la laca. Detalle en `lookdev-v2.md`. Falta giro, móvil y medida.
- **El volumen de frente y de espalda sigue sin resolver** (lámina 13): estrechos, difíciles de reconocer, con brillos duros. La mejora de ocupación no lo demuestra.
- Cristal B en móvil: el volumen único solo llegó en héroe.
- El volumen único tiene 15 aristas abiertas y 7 de no variedad después de soldar: avisar a `modeling-artist`.
- Escalas, reflejos y riesgos no se repitieron sobre la V2; tampoco el validador de Khronos.
- La prueba «sin luz detrás» es un sustituto en Cycles, no una medida en navegador.

## Archivos por copiar

Los copia el orquestador. Los guiones ya están versionados en esta carpeta; para regenerar van de aquí a `~/.cache/expert-studio/jaulas/l1-lookdev/v2/` (los quince `.py` nombrados arriba).

**Primera parte.** Origen `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out/`, destino `lab/l1-colibri/renders/lookdev-v2/`:

| Tipo | Archivos |
|---|---|
| PNG (6) | `01-abc-16x9.png`, `04-hibridos-16x9.png`, `05-reflejos.png`, `06-luz-antes-despues.png`, `07-escalas-16x9.png`, `10-riesgos.png` |
| JSON (11) | `sonda.json`, `portabilidad.json`, `heroes-16x9.json`, `heroes-9x16.json`, `luz-medidas.json`, `reflejos-medidas.json`, `escalas-16x9.json`, `escalas-9x16.json`, `giro-hibrido-alas.json`, `riesgos-medidas.json`, `resumen-medidas.json` |

**Segunda parte.** Origen `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out-mallav2/`, mismo destino:

| Tipo | Archivos |
|---|---|
| PNG (6) | `11-v2-heroes-16x9.png`, `12-v2-heroes-9x16.png`, `13-v2-giro-navegador.png`, `14-v2-sin-fondo.png`, `15-v2-malla-antes-despues.png`, `16-v2-heroes-16x9-gris.png` |
| JSON (6) | `sonda-v2.json`, `portabilidad-v2.json`, `heroes-v2-16x9.json`, `heroes-v2-9x16.json`, `giro-v2-navegador.json`, `cristal-absorcion-v2.json` |

**Retirados del repositorio para no pasar de 12 PNG** (quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out/`): `02-abc-9x16-color.png`, `03-abc-9x16-gris.png`, `08-escalas-9x16.png`, `09-giro-hibrido-alas.png`, `heroe-16x9-hibrido-alas.png` y `heroe-9x16-hibrido-alas.png`. Sus medidas siguen versionadas (`heroes-9x16.json`, `escalas-9x16.json`, `giro-hibrido-alas.json`, `heroes-16x9.json`). Los comandos 3, 7 y 8 los regeneran en la jaula.

**No se copian al repositorio** (quedan en la jaula): los 9 GLB de `v2/out/glb/` (ocho más `prueba-extensiones.glb`), los 11 GLB de `v2/out-mallav2/glb/`, los demás `heroe-*.png` a tamaño completo y todo `v2/tmp/`.

## Procedencia

Malla: `colibri_B_heroe.glb` y `colibri_B_movil.glb` de `modeling-artist` (ES-0015), leídas de la jaula sin modificar; el núcleo del híbrido C2 es una copia retraída del cuerpo generada por `v2_comun.crear_nucleo`. Materiales, luces y láminas: propios, por guion. Sin HDRI ni recursos de terceros: el entorno son paneles de luz y un degradado procedural. Colores de `packages/timeliber-marca/tokens/tokens.json` (solo lectura). El isotipo oficial no se copió ni se modificó. Para saber en qué condiciones el exportador escribe cada extensión leí su código (complemento integrado `io_scene_gltf2` de Blender 5.1.2, licencia Apache-2.0) volcándolo a `v2/tmp/` con un guion auxiliar que no se versiona.
