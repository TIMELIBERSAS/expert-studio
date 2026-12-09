# Traspaso de la etapa de previs · Laboratorio 0

Etapa: previs. Único escritor: `cinematic-designer` (Claude Fable 5.2, vía Herdr). Tarea: ES-0011, ronda 3. Fecha: 2026-12-09.
Conforme a `docs/CONTRATO-PAQUETE-ARTISTICO.md`, sección «Propiedad y traspaso».

**Nada es definitivo.** Tema sintético («un sistema que libera tiempo a negocios pequeños»), geometría de cajas grises, sin isotipo ni signos de tiempo. No es la maqueta corporativa.

**Estado: scripts ejecutados dos veces en la jaula el 2026-12-09, todos con código 0; la segunda, con el código de la ronda 3** (registro en [`EJECUCION.md`](EJECUCION.md)). El especialista no ejecuta Blender; lo hizo el orquestador. Los binarios generados no se versionan: se entregan al fundador en un zip y quedan en la carpeta de la jaula.

**Regenerado con la ronda 3.** `blockout.blend`, `camaras.*`, las animáticas y los fotogramas que existen hoy corresponden a este código (segunda ejecución en `EJECUCION.md`): 52 comprobaciones bien. **Queda por revisar:** la animática en movimiento por una persona ajena al equipo, y en particular el cruce del dintel de C ante el núcleo hacia el fotograma 540.

## 1. Qué entrega

### Documentos

| Archivo | Contenido |
|---|---|
| `01-gramatica-cinematografica.md` | Planos, lentes, eje, transiciones y su traducción a scroll, con fuentes |
| `02-composicion-y-escalas.md` | Reglas de encuadre y prueba por imagen |
| `03-representacion-de-relaciones.md` | Tres alternativas para relaciones y tiempo; se recomienda «decantación» |
| `04-tabla-de-planos.md` | Guion de intención, cinco planos, continuidad y lista de recursos |
| `05-storyboard.html` | Storyboard autónomo: planta, cinco planos en 16:9 y 9:16; el plano 4 vertical en tres tiempos |
| `06-trayectorias-de-camara.md` | Geometría, exportación y verificación |
| `07-adaptacion-movil.md` | Versión vertical |
| `08-riesgos-y-preguntas-al-fundador.md` | Estado, riesgos, límites y cinco preguntas de dirección |

### Código

| Archivo | Qué hace | Dónde corre |
|---|---|---|
| `trayectoria.py` | Fuente única de la fórmula: posición, punto de mira, lente, orientación y proyección de la cámara; y de la escena que se mide contra ella: mundos, pórtico C, piezas de cada mundo, relevo y despeje | Python puro |
| `blockout.py` | Construye la escena en grises con lo que dice `trayectoria.py`, las dos cámaras con una clave por fotograma y las anclas; guarda `blockout.blend` | Blender |
| `exportar.py` | Escribe `camaras.glb` y `camaras.json` | Blender |
| `animatica.py` | Renderiza la animática y un fotograma por plano | Blender |
| `verificar.py` | Comprueba `camaras.json` y `camaras.glb` contra la fórmula, la llegada a C del plano 4 vertical y el despeje de 1,5 m; sale con 1 si falla | Python puro |
| `prueba_previs.py` | Pruebas de `trayectoria.py` y `verificar.py` con datos sintéticos | Python puro |

### Productos generados (no versionados)

| Archivo | Lo genera |
|---|---|
| `blockout.blend` | `blockout.py` |
| `camaras.glb`, `camaras.json` | `exportar.py` |
| `animatica-16x9.mp4` (480 × 270), `animatica-9x16.mp4` (270 × 480) | `animatica.py` |
| `planos/L0-P01-16x9.png` … `L0-P05-16x9.png` (5) | `animatica.py --formato 16x9` |
| `planos/L0-P01-9x16.png` … `L0-P05-9x16.png`, más `L0-P04a-9x16.png` y `L0-P04c-9x16.png` (7) | `animatica.py --formato 9x16` |

**Binarios.** `.gitignore` de esta carpeta excluye `*.blend`, `*.glb`, `*.mp4`, `*.png` y `planos/`. No se versionan hasta que se revisen y se decida la política de binarios (regla 6 del contrato). `camaras.json` es texto y no está excluido, pero tampoco se versiona en esta entrega: se regenera con `exportar.py` (365 KB) y queda en la carpeta de la jaula.

### Nombres que son interfaz

Cámaras `CAM_recorrido_H` y `CAM_recorrido_V`; vacíos `MIRA_H`, `MIRA_V`, `LENTE_H`, `LENTE_V` (campo vertical en radianes en la traslación X) y `ANCLA_P01` a `ANCLA_P05`; clip único de 0 a 24 s a 24 fotogramas por segundo. Renombrar es cambio mayor de versión (regla 2).

## 2. Cómo regenerarlo

Dentro de la jaula, con `lab/l0-preproduccion/` montado en `/work`. En este orden; cada línea es una ejecución.

```
blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/blockout.py -- --formato 16x9
blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/exportar.py
python3 /work/previs/verificar.py
blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/animatica.py -- --formato 16x9
blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/animatica.py -- --formato 9x16
```

Notas:

- Los scripts escriben junto a sí mismos: no llevan rutas fijas ni personales, ni leen variables de entorno.
- `blockout.py --formato` solo decide qué cámara queda activa en el `.blend`; el archivo contiene siempre las dos. No hace falta ejecutarlo dos veces.
- `animatica.py` va una vez por formato para no pasar del límite de 30 minutos.
- `animatica.py` admite `--motor auto|workbench|cycles` (por defecto `auto`: prueba Workbench con un fotograma y, si no sirve, usa Cycles en CPU con 8 muestras), `--paso N` (uno de cada N fotogramas, misma duración) y `--solo-planos` (sin vídeo). **Si Workbench hace caer a Blender en lugar de dar error, repetir añadiendo `--motor cycles`.**
- `verificar.py` admite `--sin-glb` para revisar solo el JSON.
- Determinismo: semilla fija, sin fecha ni hora en los datos, sin red. No se ha comprobado que dos ejecuciones den archivos idénticos byte a byte.

Fuera de la jaula, sin Blender, desde la raíz del repositorio:

```
python3 -m unittest discover -s lab/l0-preproduccion/previs -p "prueba_*.py"
```

Resultado en esta entrega: 18 pruebas, todas pasan. Dos de ellas no afirman nada: imprimen dónde cae cada cosa en cada encuadre y el informe del verificador con datos sintéticos.

`verificar.py` da 52 comprobaciones bien (eran 43): seis de la llegada a C, dos de despeje y una más de encuadre. Es la cuenta real de la segunda ejecución con los datos exportados, y coincide con la de los datos sintéticos.

## 3. Qué está comprobado y qué no

| Afirmación | Estado |
|---|---|
| La fórmula coincide con la tabla de anclas del documento 06 | Comprobado (prueba automática) |
| La orientación calculada mira al punto de mira y no tiene alabeo | Comprobado (prueba automática) |
| El verificador acepta datos correctos y rechaza posición desplazada, claves simplificadas, archivo ausente, llegada a C mal encuadrada y cámara a menos de 1,5 m de un volumen | Comprobado con datos sintéticos |
| El centro del protagonista cae en cuadro en los doce encuadres | Comprobado por proyección con la fórmula |
| En la llegada a C (9:16, fotograma 461) caben el pórtico entero, su hueco, la pieza que llega y el núcleo | Comprobado con la cámara exportada (sección F, segunda ejecución) y visto en el fotograma |
| La cámara no pasa a menos de 1,5 m de ningún volumen (mínimo 2,09 m, al Mundo C, fotograma 566) | Comprobado con las posiciones exportadas en los 577 fotogramas de cada formato (sección G, segunda ejecución) |
| Ninguna proyección informada es `NaN` ni infinita; detrás de la cámara se informa «fuera de cuadro» | Comprobado (prueba automática) |
| Error de interpolación entre muestras: 0,19 mm; 0,12 px en horizontal y 0,31 px en vertical | Medido sobre un GLB **sintético**, no sobre el exportado por Blender |
| `blockout.py`, `exportar.py` y `animatica.py` funcionan | **Comprobado** con el código de la ronda 3 (código 0; Workbench sin pantalla) |
| El GLB exportado por Blender pasa el verificador | **Comprobado** con la ronda 3: 52 bien, 0 fallos; validador de Khronos sin errores |
| El pórtico C se reconoce en el fotograma y las piezas se ven encajar | **Comprobado en imagen fija** por el orquestador y por el revisor (ronda 4): pórtico entero y piezas ante su hueco. El encaje en movimiento, sin comprobar |
| La animática se entiende sin texto; el plano 4 vertical se lee | **Sin comprobar**: regenerada; falta que la lea alguien ajeno al equipo |

## 4. Límites conocidos

**Puntos donde los scripts podrían fallar en otra máquina o versión.** Se escribieron sin poder probarlos y después corrieron con código 0 en Blender 5.1.2 las dos veces; donde había duda se usó la forma más conservadora y se envolvió en un aviso en lugar de un error. Siguen siendo los puntos frágiles:

1. *Exportador glTF.* Los nombres de sus opciones cambian entre versiones. `exportar.py` filtra las que el exportador instalado no conoce y las lista en un aviso. Si falta `export_animation_mode`, pueden salir varias animaciones en vez de una; `verificar.py` busca los canales en todas.
2. *Cámaras en glTF.* `verificar.py` supone que el exportador convierte a Y arriba y que el nodo de cámara mira por −Z local. Si el exportador pone la cámara en un nodo hijo con una rotación de corrección, lo tiene en cuenta. Si aun así falla la orientación del GLB y no la del JSON, el error está en esa suposición, no en la trayectoria.
3. *Campo de visión en el GLB.* No se comprueba el `yfov` de la cámara exportada (depende de la resolución activa al exportar); la referencia es `LENTE_*` y `camaras.json`.
4. *Workbench sin pantalla.* Ver nota del motor.
5. *Nombre del vídeo.* Si Blender añade el rango de fotogramas al nombre, `animatica.py` lo renombra.
6. *Salida de vídeo.* En Blender 5 hay que elegir tipo de medio antes del formato; el script lo hace si la propiedad existe.
7. *Interpolación de claves.* Se pide lineal por preferencia; como hay una clave por fotograma en cámaras y miras, no afecta a la trayectoria. Sí podría redondear ligeramente los relevos de gris.

**Límites de diseño.**

- Los encuadres del storyboard son dibujos. Los centros coinciden con la proyección; tamaños, contornos y primer término son estimación.
- Primer término débil: desde la altura de la cámara el suelo cercano no entra en cuadro. El plano 5 no tiene primer término.
- Tangencias conocidas: núcleo contra A en el plano 2 vertical; A detrás de B en el primer tiempo del plano 4 vertical; y, nueva en la ronda 3, C pegado al núcleo en el borde izquierdo del plano 2. La de C detrás de B en el plano 3 debería haber desaparecido (C se ve de canto, a la izquierda de la torre); por confirmar en el fotograma.
- Entre los planos 4 y 5, hacia el fotograma 540, el pórtico C cruza por delante de la cámara a 2,3 m y su dintel tapa un momento al núcleo. Es el barrido de primer término previsto; hay que verlo en la animática.
- El despeje se mide contra cajas y esferas envolventes y contra las posiciones de `trayectoria.py`, no contra la malla de `blockout.blend`: vale mientras `blockout.py` construya la escena con esas mismas funciones. El suelo no cuenta (la cámara termina a 1,4 m de altura).
- El Mundo C no sigue la regla de A y B: está a 4,2 m del centro y su cara mira al azimut 186°. El motivo está en `06-trayectorias-de-camara.md`, §3.
- La comprobación del pórtico en cuadro es de un fotograma (461). Según la fórmula está entero del 461 al 480; en el 492, cuando encaja la última pieza, su pilar derecho ya sale.
- La jerarquía de luz es un gris por objeto, con tres soles fijos. No es iluminación: es un diagrama.
- No hay verificación en navegador (Laboratorio 2).
- El blockout no es un entregable de modelado: son primitivas para encuadrar.

Lista completa de riesgos en `08-riesgos-y-preguntas-al-fundador.md`.

## 5. Procedencia

- **Todo lo de esta carpeta es propio**, generado en esta tarea. No hay recursos externos, texturas, modelos, fuentes tipográficas ni código de terceros.
- Dependencias de ejecución: Blender 5.1 con su exportador glTF incluido y su codificador FFmpeg integrado; Python estándar. No se instala nada.
- Referentes estudiados, no copiados: Aether 1 (OFF+BRAND.) y Crosswire (Unseen Studio), por sus casos de estudio en Codrops. De ellos se toma el principio de hornear la cámara y exportarla en el archivo, y el uso de vacíos animados como conductores; no su estética ni sus trayectorias.
- Fuentes de cada dato externo: al final de `01-gramatica-cinematografica.md` y `06-trayectorias-de-camara.md`, con marca de lo no verificado.

## 6. Revisión

Ronda 1: Codex (GPT-6), veredicto «cambios». Los seis hallazgos se atienden en esta ronda:

| Hallazgo | Qué se hizo |
|---|---|
| P1 · Entrega incompleta | Scripts de blockout, exportación, animática y verificación, ejecutados (`EJECUCION.md`) |
| P2 · Falta el traspaso contractual | Todo movido a `previs/`; este archivo |
| P2 · Cálculo móvil incorrecto | Corregido en `07` §1 (factor 256/81); revisadas las conclusiones en `04`, `05` y `07` |
| P2 · P04 vertical no demuestra la intención | Paneo en tres tiempos: `07` §5, `06` §4, dibujado en `05`. Lectura pendiente de la animática vertical |
| P2 · Preguntas de ejecución al fundador | Retiradas tres; corregida la afirmación sobre `AGENTS.md` en `08` §3 |
| P3 · Garantía técnica exagerada | `06` §6.2: cita literal de la especificación, hipótesis, tolerancia y medición |

Ronda 2: un hallazgo P2 sobre los fotogramas de la primera ejecución, más tres condiciones del orquestador. Se atienden en la ronda 3:

| Hallazgo o condición | Qué se hizo |
|---|---|
| P2 · El destino de P04 vertical no se lee: C es un bloque cortado, no se reconoce el pórtico ni dónde encajan las piezas | C pasa a ser un pórtico delgado, girado de cara a la cámara del fotograma 461 y a 4,2 m del centro; las piezas entran de frente y llenan su hueco; punto de mira nuevo en el 461, con el núcleo aún en cuadro. `verificar.py`, sección F, lo comprueba con la cámara exportada |
| Ninguna cámara a menos de 1,5 m de ningún volumen | Antes pasaba a 0,35 m de C. Ahora el mínimo es 2,09 m; `verificar.py`, sección G, con las posiciones exportadas |
| Sin `NaN` ni divisiones por cero | `trayectoria.py` no proyecta lo que queda detrás del plano cercano; se informa «fuera de cuadro» |
| Si 16:9 cambia, decirlo | Cambia, porque C es el mismo objeto en los dos formatos: fichas de P01 a P05 en `04` y dibujos en `05`. La cámara horizontal (posición, punto de mira, lente) no se tocó |

El veredicto de cada ronda queda en el PR, no en este archivo.
