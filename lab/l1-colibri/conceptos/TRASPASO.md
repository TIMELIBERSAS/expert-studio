# TRASPASO — conceptos/ (ES-0014)

Etapa: concepto. Escritor: `concept-artist` (Claude Fable 5.2, Anthropic). Fecha: 2026-12-09. Rama `feat/ES-0014-l1-colibri-concepto`. Estado: exploración; sin dirección aprobada.

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `conceptos.md` | Lectura del isotipo, anatomía, tres interpretaciones, prueba de silueta, movimiento y recomendación |
| `colibri_comun.py` | Puntos de control medidos, constructores de A, B y C, cámara, comparación con el isotipo y composición de láminas |
| `medir_isotipo.py` | Medición del isotipo (tramos por fila y columna, piezas de tinta, huecos) |
| `conceptos.py` | Construye un concepto, renderiza 11 vistas y arma su hoja de modelo |
| `siluetas.py` | Giro de 8 vistas en negro y en arcilla, perfil sobre isotipo y prueba de 64 px, unión del tentáculo |
| `animacion.py` | Poses extremas superpuestas y su coincidencia con el isotipo |
| `hoja-de-modelo-{a,b,c}.png` | Lateral, frontal, superior y tres cuartos a la misma escala (cuadrícula = 100 px del isotipo) |
| `siluetas.png`, `siluetas-lateral.png`, `giro-arcilla.png`, `union-tentaculo.png`, `animacion.png` | Evidencia de las afirmaciones de `conceptos.md` |

**Los 8 PNG no están en este commit.** Las herramientas permitidas en el encargo no incluyen ninguna forma de copiar un binario de la jaula al worktree. Están generados y revisados en `~/.cache/expert-studio/jaulas/l1-concepto/entrega/` (8 archivos, todos ≤ 640 px). Para versionarlos basta copiarlos a esta carpeta.

Fuera de git, en la jaula: `salida/concepto-{a,b,c}.blend`, `salida/<letra>/*.png` (renders sueltos), `salida/medidas-perfil.json`, `salida/animacion-a.json`, `mediciones.json`.

## Cómo regenerarlo

Copiar los cinco `.py` a la carpeta de la jaula (que debe tener `ref/colibri-negro.png`) y ejecutar, de uno en uno, desde la raíz del repositorio:

```bash
J=~/.cache/expert-studio/jaulas/l1-concepto
B="blender -b --factory-startup --offline-mode --python-exit-code 1 -P"
tools/sandbox/jaula.sh --tiempo 600 $J -- $B /work/medir_isotipo.py
tools/sandbox/jaula.sh --tiempo 600 $J -- $B /work/conceptos.py -- a
tools/sandbox/jaula.sh --tiempo 600 $J -- $B /work/conceptos.py -- b
tools/sandbox/jaula.sh --tiempo 600 $J -- $B /work/conceptos.py -- c
tools/sandbox/jaula.sh --tiempo 600 $J -- $B /work/siluetas.py
tools/sandbox/jaula.sh --tiempo 600 $J -- $B /work/animacion.py -- a
```

Resultado en `$J/entrega/`. Blender 5.1.2, Cycles en CPU, 24 muestras, ≤ 640 px. Cada paso tarda menos de 30 s.

## Medidas obtenidas en esta corrida

| Concepto | IoU de perfil con el isotipo | Isotipo sin cubrir | Volumen fuera | Triángulos |
|---|---|---|---|---|
| A | 0,893 | 3,9 % | 7,5 % | 127 238 |
| B | 0,897 | 3,7 % | 7,3 % | 13 880 |
| C | 0,867 | 7,7 % | 6,5 % | 954 |

Poses de A: reposo 0,893 · cabeza 25° 0,887 · rizo −30° 0,849 · rizo +40° 0,837 · cola +20° 0,802 · alas +35° 0,632 · alas +70° 0,571.

## Límites conocidos

- El IoU compara contra la tinta del isotipo tal cual: la línea blanca interior del tentáculo y los anillos de las ventosas cuentan como «volumen fuera» aunque un sólido no pueda reproducirlos. El techo real ronda 0,93.
- La «punta de la nuca» donde nace la banda no se reproduce como forma propia.
- A funde cabeza y cuerpo por vóxeles: sirve para juzgar la forma, no como malla ni como presupuesto. Pico y punta del gancho son piezas superpuestas.
- En C el remuestreo a 7 estaciones acorta las puntas de las plumas.
- El aleteo es un giro rígido alrededor del eje del tronco; no hay torsión de pluma ni batido en ocho.
- La vista `inferior_trasera` recorta las alas por el encuadre.
- Las cifras de anatomía real de `conceptos.md` son de memoria: sin fuente verificada.
- Los rótulos usan la fuente incorporada de Blender, sin tildes.

## Procedencia

Todo es propio, generado por estos scripts. Única referencia externa: el isotipo oficial de TimeLiber (`packages/timeliber-marca/sistema/assets/TimeLiber/colibri-negro.png`), leído desde la copia de trabajo de la jaula, sin modificar y sin copiar al repositorio. Aparece reducido (160 y 64 px) y como capa de comparación dentro de `siluetas-lateral.png`, porque el encargo pide la silueta junto al isotipo. Ninguna geometría se obtiene calcando la imagen: los puntos de control se escribieron a mano a partir de las mediciones. Sin recursos de terceros, sin red, sin glTF Transform ni `npm`.
