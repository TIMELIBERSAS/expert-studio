# TRASPASO — conceptos/ (ES-0014)

Etapa: concepto. Escritor: `concept-artist` (Claude Fable 5.2, Anthropic). Fecha: 2026-12-09. Rama `feat/ES-0014-l1-colibri-concepto`. Estado: exploración; **nada es dirección definitiva**.

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `conceptos.md` | Lectura del isotipo, anatomía, tres interpretaciones, prueba de silueta, movimiento y recomendación |
| `colibri_comun.py` | Puntos de control, constructores de A, B y C, cámara, comparación con el isotipo y composición de láminas |
| `medir_isotipo.py` | Medición del isotipo: tramos, piezas de tinta, huecos y medidas derivadas con su regla |
| `conceptos.py` | Construye un concepto, renderiza 11 vistas y arma su hoja de modelo |
| `siluetas.py` | Giro de 8 vistas en negro y en arcilla, perfil sobre isotipo y prueba de 64 px, unión del tentáculo |
| `animacion.py` | Poses extremas superpuestas y su coincidencia con el isotipo |
| `medir_volumen.py` | Solo números: caja de cada concepto, coincidencia a 64 px y barridos de pose paso a paso |
| `laminas/hoja-de-modelo-{a,b,c}.png` | Lateral, frontal, superior y tres cuartos a la misma escala (cuadrícula = 100 px del isotipo) |
| `laminas/siluetas.png`, `laminas/giro-arcilla.png`, `laminas/union-tentaculo.png`, `laminas/animacion.png` | Evidencia de `conceptos.md` |

**Fuera del repositorio a propósito:** `siluetas-lateral.png` (perfil de A, B y C superpuesto al isotipo y comparación a 64 px) contiene el isotipo oficial, que no entra al repositorio. La genera `siluetas.py` en `entrega/` de la jaula.

Las siete láminas versionadas las copió el orquestador desde la jaula; no se han vuelto a generar después. Fuera de git, en la jaula: `salida/concepto-{a,b,c}.blend`, `salida/<letra>/*.png`, `salida/barrido/*.png`, `salida/medidas-perfil.json`, `salida/medidas-volumen.json`, `salida/animacion-a.json`, `mediciones.json`.

## Cómo regenerarlo

Desde la raíz del repositorio, de uno en uno (comandos completos; funcionan igual en zsh y en bash). La carpeta de la jaula debe tener `ref/colibri-negro.png`.

```zsh
cp lab/l1-colibri/conceptos/colibri_comun.py lab/l1-colibri/conceptos/medir_isotipo.py lab/l1-colibri/conceptos/conceptos.py lab/l1-colibri/conceptos/siluetas.py lab/l1-colibri/conceptos/animacion.py lab/l1-colibri/conceptos/medir_volumen.py "$HOME/.cache/expert-studio/jaulas/l1-concepto/"
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/medir_isotipo.py
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/conceptos.py -- a
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/conceptos.py -- b
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/conceptos.py -- c
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/siluetas.py
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/animacion.py -- a
tools/sandbox/jaula.sh --tiempo 600 "$HOME/.cache/expert-studio/jaulas/l1-concepto" -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/medir_volumen.py
```

Las láminas quedan en `$HOME/.cache/expert-studio/jaulas/l1-concepto/entrega/`, incluida `siluetas-lateral.png` (la escribe el sexto comando; no copiarla al repositorio). Blender 5.1.2, Cycles en CPU, ≤ 24 muestras, ≤ 640 px.

Qué se ejecutó de verdad: las siete órdenes de `jaula.sh` desde la sesión del especialista, con `~` en lugar de `"$HOME"` (la última de `medir_isotipo.py`, además, con `--log-level 0`). La línea `cp` **no se ejecutó** (el encargo no permite copiar): los scripts se escribieron en la jaula y en el repositorio por separado, y se comprobó con `git diff --no-index` que cinco son idénticos y que `colibri_comun.py` solo difiere en un espacio y un comentario. La secuencia completa de principio a fin, en una carpeta limpia, no se ha repetido.

## Medidas de esta corrida

| Concepto | IoU de perfil (640 px) | IoU a 64 px | Isotipo sin cubrir | Volumen fuera | Triángulos | Envergadura (u. de 100 px) |
|---|---|---|---|---|---|---|
| A | 0,893 | 0,908 | 3,9 % | 7,5 % | 127 238 | 7,49 |
| B | 0,897 | 0,908 | 3,7 % | 7,3 % | 13 880 | 6,52 |
| C | 0,867 | 0,876 | 7,7 % | 6,5 % | 954 | 8,50 |

Origen: `salida/<letra>/medida.json` y `salida/medidas-perfil.json` (IoU, porcentajes, triángulos), `salida/medidas-volumen.json` (64 px, envergadura y barridos de pose, transcritos en `conceptos.md` §5), `mediciones.json` → `derivadas` (isotipo; techo de IoU de un sólido = 0,964).

## Límites conocidos

- El IoU compara contra la tinta del isotipo tal cual: la línea blanca interior del tentáculo y los anillos de las ventosas cuentan como «volumen fuera».
- La raíz del ala (540,470), las puntas de las plumas 2 y 3 y la segunda punta de la cola se leyeron a mano; están marcadas así en `conceptos.md`.
- La lectura por ángulos es del propio autor sobre las láminas; no hubo prueba con terceros ni se ensayaron ángulos entre los ocho del giro.
- El movimiento se midió solo en el perfil y en poses rígidas de A; no hay animación, ni torsión de pluma, ni medida desde otras vistas.
- La «punta de la nuca» donde nace la banda no se reproduce como forma propia.
- A funde cabeza y cuerpo por vóxeles: sirve para juzgar la forma, no como malla ni como presupuesto. Pico y punta del gancho son piezas superpuestas.
- En C el remuestreo a 7 estaciones acorta las puntas de las plumas.
- Defectos de las láminas: alas recortadas en los tres cuartos de A y C y en `union-tentaculo.png`; ventosas de A casi ilegibles a este tamaño; perforaciones de B demasiado dominantes.
- La anatomía real citada en `conceptos.md` es de memoria: sin fuente verificada.
- Los rótulos usan la fuente incorporada de Blender, sin tildes.

## Qué decide el fundador

Preguntas abiertas; ninguna está resuelta por esta entrega.

1. **Distancia respecto al isotipo.** De frente y de espalda ninguno de los tres se lee como el isotipo. ¿Se acepta y la cámara se queda cerca del perfil, o se exige identidad también de frente, aunque obligue a apartarse más de la silueta oficial?
2. **Banda blanca.** El isotipo son dos piezas de tinta separadas. ¿Hueco real (alas y cola separadas del cuerpo) o surco sobre una sola pieza, como en A?
3. **Papel del movimiento.** En las poses medidas, mover las alas ya a ±10° baja la coincidencia del perfil (0,77–0,82). ¿Ser que aletea, u objeto casi quieto en el que se mueven tentáculo y cabeza?
4. **Tentáculo segmentado (C).** ¿Se descarta como «otra criatura» o interesa como variante para otros mundos?
5. **Base.** La propuesta es A; elegir base es decisión de dirección, no del concepto.

## Siguiente responsable

1. **Revisor independiente** (otro proveedor): segunda ronda sobre este commit.
2. **Fundador**, con el `art-director`: las cinco preguntas de arriba. Sin esa respuesta no hay concepto aprobado.
3. Después, según `docs/CONTRATO-PAQUETE-ARTISTICO.md`: **`cinematic-designer`** (previs) recibe `conceptos/` como solo lectura, y **`modeling-artist`** construye el bloque a partir de la hoja elegida. Si la base es A, la hoja necesita antes una pasada de `concept-artist` para valores y materiales, que aquí no se hicieron.

## Procedencia

Todo es propio, generado por estos scripts. Única referencia externa: el isotipo oficial de TimeLiber (`packages/timeliber-marca/sistema/assets/TimeLiber/colibri-negro.png`), leído desde la copia de trabajo de la jaula, sin modificar. **No está en el repositorio**, ni entero ni dentro de ninguna lámina versionada. Ninguna geometría se obtiene calcando la imagen: los puntos de control se escribieron a mano a partir de las mediciones. Sin recursos de terceros, sin red, sin glTF Transform ni `npm`.
