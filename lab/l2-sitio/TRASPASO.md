# Traspaso — ES-0035 · prototipo cinematográfico integrado (L2)

Rama `feat/ES-0035-l2-prototipo-integrado`, con `origin/main` (374c0ca) ya fusionado. Solo se
escribió en `lab/l2-sitio/`. `lab/l2-mundos/`, `lab/l2-relaciones/`, `lab/l1-colibri/` y
`capturar.mjs` quedan **exactamente como en main** (`git diff origin/main` vacío en esas rutas).
Sin dependencias nuevas.

## Abrirlo

```
python3 -m http.server 8141 --bind 127.0.0.1 --directory lab
```

http://127.0.0.1:8141/l2-sitio/ · parámetros: `?calidad=alto|medio|bajo`, `?reducido=1`,
`?estatico=1`, `?luz=es-0026`, `?material=es-0026`.

**Hace falta** copiar los GLB temporales (no se versionan) a `lab/l1-colibri/visor/modelos/`:
`colibri_v2_rig_heroe.glb` y `colibri_v2_rig_movil.glb`.

## Qué cambió respecto a ES-0027

| Archivo | Cambio |
|---|---|
| `escena.json` | Mundos y relaciones reales; por mundo: `vista`, `progreso`, `anclaje_relacion`, `vigor`. Luz por `luz.usar` entre `luz.opciones`. Enchufe del material de ES-0026 |
| `camino.js` | Reescrito: paradas, travesía «dentro», momentos de cada mundo, cuándo crece y se retira cada filamento, giro del colibrí en paradas y cierre. **Aquí se retoca el encuadre** |
| `pelicula.js` | Monta cada mundo por tramo, lo congela fuera de él, un haz de relaciones por parada y uno de cierre; publica mundos y relaciones en `window.__medidas` |
| `mundos.js` (nuevo) | Carga un mundo, lo orienta hacia la cámara de su parada y traduce sus anclajes al espacio de la escena |
| `luz-es0026.js` (nuevo) | Adaptador de `luz-experiencia.js` al contrato `crearLuz` del sitio |
| `colibri.js` | Gancho opcional `vestir()` de ES-0026. El modelo no se tocó: sustituirlo sigue siendo cambiar `colibri.archivos` |
| `arranque.js`, `sitio.css` | `?luz`, `?material`; columna de texto de los mundos más estrecha. Se conserva el corte seco de la ronda 2 de main |

Fusión con main: en `camino.js` y `pelicula.js` main no había cambiado nada desde la base, queda
esta versión. De la ronda 2 se conservan el corte seco (`alCortar` vacío, sin `@keyframes`) y la
retirada de `colibri.material.modulo`; el enchufe del material vive ahora en
`colibri.material.enchufe_es_0026.usar`, que `colibri.js` sí usa (apagado por defecto).

## Coste por tramo y nivel

Fuente: `medidas/{alto,medio,bajo}-capturas.json` (`renderer_info` del último cuadro: lo que se
dibuja, no lo que hay montado). Escritorio, **Chromium sin pantalla con GPU física**. Llamadas de
dibujo iguales en los tres niveles; cambian los triángulos.

| p | Qué se dibuja | Llamadas | Triángulos alto | medio | bajo |
|---|---|---|---|---|---|
| 0 | colibrí y polvo | 5 | 29 690 | 6 862 | 6 862 |
| 0,2 | + Gastro lejos | 9 | 137 342 | 56 914 | 24 594 |
| 0,4 | Gastro + filamento | 11 | 137 982 | 57 154 | 24 690 |
| 0,5 | dentro de Gastro, Travel lejos | 13 | 151 008 | 64 024 | 27 556 |
| 0,6 | Travel + filamento | 12 | 44 124 | 14 340 | 10 048 |
| 0,7 | dentro de Travel, Operis lejos | 14 | 117 070 | 49 718 | 23 906 |
| 0,8 | Operis + filamento | 11 | 103 916 | 42 720 | 20 912 |
| 0,86 | dentro de Operis | 11 | 103 916 | 42 720 | 20 912 |
| 1 | los tres + haz de cierre | 20 | 226 642 | 100 490 | 41 926 |

- El plano más caro es el cierre. Móvil emulado en `bajo`: mismas cifras salvo p 0,2 (5 llamadas,
  6 862: en vertical Gastro aparece más tarde) y p 0,5 (14 llamadas, 27 684).
- Calidad automática (`medidas/capturas.json`): escritorio en `alto`, móvil emulado en `medio`,
  `descensos: []`. **El descenso automático sigue sin demostrar**, como en main.
- **Tiempos de cuadro: no fiables.** El equipo estaba saturado (carga 23–39 con 16 núcleos) y el
  cuadro medio de un mismo paso osciló entre 17 y 40 ms según la pasada. Ninguna cifra es de un móvil real ni de un
  equipo con pantalla; el perfil móvil es emulación (la GPU no se emula).
- 0 errores de consola, 0 avisos y 0 peticiones fuera de 127.0.0.1 en todas las pasadas.

## Probado y no probado

- Probado con el guion de capturas, sin fallos: los tres niveles, calidad automática, escritorio y
  móvil emulado, `--movimiento-reducido` (seis estados fijos), `?estatico=1`, y
  `?luz=es-0026&material=es-0026` (monta la luz y la N de ES-0026: `luz: "es-0026"`,
  `material: "es-0026:n"`).
- Ronda 1 (P2): medio y bajo comparten GLB pero no opciones de material. `colibri.revestir(nivel)`
  reaplica el traje de ES-0026 cuando cambia su configuración, liberando el anterior, y
  `pelicula.js` lo llama al cambiar de nivel sin cambiar de GLB. Comprobado por nivel con
  `?material=es-0026&calidad=…`: `__medidas.colibri.material` da `capa: true` en medio y
  `capa: false` en bajo. **La transición en marcha (medio → bajo) no se ejercitó**: no hay banco de
  pruebas en `lab/l2-sitio/` y el guion de capturas no puede forzar un descenso.
- **No probado**: el botón «Detener animaciones» y el teclado con los módulos reales (el código no
  cambió, pero no los ejercité); el descenso de calidad en marcha; la pérdida de contexto; scroll
  humano y el recorrido en movimiento (solo fotogramas con `__irA`); Safari, Firefox, táctil real,
  lector de pantalla; el signo del giro de la luz de ES-0026 con `sigue: "camara"`.

## Límites declarados

1. **Capturas.** Los 6 PNG de `capturas/` los pasó el orquestador a paleta para dejarlos bajo el
   tope de 2 MB (ronda 1 de revisión). Las de móvil (3,8 MB) siguen en `capturas-movil/`,
   ignoradas por git: sin ellas, la alternativa estática en móvil muestra solo el texto.
2. **Adaptación desde el sitio** (sin tocar módulos ajenos): `mundos.js` pone `toneMapped = false`
   y `depthTest = true` en los materiales de los mundos, para que el AgX del sitio no los lave y
   para que el colibrí los tape cuando pasa por delante.
3. **Con la luz de ES-0026 el colibrí deja de lavarse por detrás, pero queda oscuro** en la
   película (juicio propio, `borrador/e26-*`). Por eso sigue la luz provisional por defecto.
4. Los mundos no se liberan en marcha (ver guion.md): la memoria crece hasta el cierre.
5. En p 0,86 Operis se dibuja (103 916 triángulos en `alto`) aunque en cuadro apenas se ve.

## Peticiones a los autores de los módulos

- **Mundos**: unificar los anclajes. Gastro usa `nombre` y `Vector3`; Travel y Operis, `id` y
  arrays. `mundos.js` acepta las dos formas.
- **Travel**: su material trae `depthTest: false`; el colibrí no lo tapaba. Declararlo o cambiarlo.
- **Travel y Operis**: incluyen `tonemapping_fragment`; Gastro no. Que los tres hagan lo mismo.
- **Travel**: un anclaje en el borde visible desde fuera; `esta-noche` deja el filamento corto.
- **Operis**: el acento arena casi no se percibe a distancia de parada (ver guion.md).
- **Relaciones**: un origen móvil (el colibrí en vuelo) y parámetros por filamento dentro de un
  mismo haz; hoy hay un haz por parada con origen fijo y `ajustar()` es global.

## Para el orquestador

- **Copiar**: los dos GLB con rig a `lab/l1-colibri/visor/modelos/`.
- Ya hecho por el orquestador en la ronda 1: retirados los tres marcadores y el `relaciones.js`
  del sitio; capturas de escritorio bajo 2 MB.
- **Solo ocupan disco** (ignorados): `borrador/`, `medidas/*.png`, `capturas-movil/*.png`.

## Lo que decide el fundador

1. **Dirección**: ¿sirve la gramática lejano → medio → dentro, con el colibrí atravesando cada
   mundo, o los mundos deben verse solo desde fuera?
2. **Dirección**: en las paradas y en el cierre el colibrí se vuelve hacia el visitante en vez de
   mirar al mundo. ¿Así, o debe seguir «guiando» de espaldas?
3. **Marca**: cobre y ámbar se distinguen de cerca y se acercan de lejos; la arena de Operis casi
   no se ve. ¿Se dejan así o se piden acentos más separados? (No se cambió ningún color.)
4. **Dirección**: ¿se pasa a la luz y la N de ES-0026 aunque el colibrí quede más oscuro, o se pide
   antes un ajuste de intensidad a su autor?
5. **Marca y alcance**: los textos siguen siendo provisionales; las relaciones son un gesto
   artístico, no una integración entre productos.
