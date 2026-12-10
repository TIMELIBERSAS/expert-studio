# TRASPASO · ES-0031 · Relaciones

Rama `feat/ES-0031-l2-relaciones`. Todo vive en `lab/l2-relaciones/`. Exploración: nada es definitivo.

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `relaciones.js` | Módulo integrable: `crearRelaciones({ THREE, puntos, calidad })` → `{ grupo, actualizar(t, progreso), liberar() }` |
| `index.html`, `principal.js` | Página con los cuatro estudios y la síntesis (`?estudio=filamentos\|profundidad\|particulas\|campo\|sintesis`) |
| `relaciones.md` | Informe: propuesta, tabla real/artística, hallazgos, niveles, coste y límites |
| `capturas/` | 12 PNG (1,86 MB) y el JSON de cada tanda (0 errores de consola, 0 peticiones externas) |
| `medidas/` | 7 JSON de medición con GPU física sin pantalla (los PNG de esa carpeta no se versionan) |
| `capturar.mjs` | Guion del orquestador, versionado tal cual |

## Cómo abrirlo

Servir la carpeta `lab/` en 127.0.0.1 (cualquier servidor estático) y abrir
`l2-relaciones/index.html?estudio=sintesis`. Three.js 0.187.0 se importa de
`../l1-colibri/visor/node_modules/three` (no versionado; ya está en el worktree).

Parámetros de URL: `calidad=alto|medio|bajo` · `p=` progreso inicial · `t=` congela el tiempo ·
`mr=1` movimiento reducido (también se activa solo con la preferencia del sistema) · `semilla=` ·
`limpio=1` sin rótulos ni mandos · `n=` partículas creadas · `crece=`, `retira=` (estudio de
filamentos) · y cualquier clave de `PARAMETROS` en `relaciones.js` (`grosor`, `niebla`, `atenua`,
`foco`, `apertura`, `atraccion`, `estira`, `fuerzaEstela`…).

La página expone `window.__listo`, `window.__irA(p)` y `window.__medidas`.

## Comandos para regenerar (desde la raíz del worktree, de uno en uno)

Capturas:

```
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=filamentos&t=4" --salida lab/l2-relaciones/capturas --perfiles escritorio --pasos 0.3,0.6,0.9 --etiqueta filamentos --espera-ms 400
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=profundidad&t=4" --salida lab/l2-relaciones/capturas --perfiles escritorio --pasos 0.5 --etiqueta profundidad --espera-ms 400
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=particulas&t=4" --salida lab/l2-relaciones/capturas --perfiles escritorio --pasos 0,1 --etiqueta particulas --espera-ms 400
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=campo&t=9.5" --salida lab/l2-relaciones/capturas --perfiles escritorio --pasos 0.1,0.9 --etiqueta campo --espera-ms 400
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=sintesis&t=4" --salida lab/l2-relaciones/capturas --perfiles escritorio --pasos 0.35,1 --etiqueta sintesis --espera-ms 400
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=sintesis&t=4" --salida lab/l2-relaciones/capturas --perfiles movil --pasos 1 --etiqueta sintesis-vertical --espera-ms 400
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=sintesis&calidad=bajo" --salida lab/l2-relaciones/capturas --perfiles movil --pasos 1 --etiqueta bajo-reducido --espera-ms 400 --movimiento-reducido
```

Mediciones (cambiar `estudio` y `calidad`; la síntesis se midió en los tres niveles y con los dos
perfiles, los demás estudios en alto y escritorio):

```
node lab/l2-relaciones/capturar.mjs --raiz lab --pagina "l2-relaciones/index.html?estudio=sintesis&calidad=alto" --salida lab/l2-relaciones/medidas --perfiles escritorio,movil --pasos 0.6 --etiqueta gpu-sintesis-alto --espera-ms 600 --medir --gpu
```

Comprobación de sintaxis: `node --check lab/l2-relaciones/relaciones.js` y
`node --check lab/l2-relaciones/principal.js`.

## Cómo integrarlo

```js
import { crearRelaciones } from './relaciones.js';
const rel = crearRelaciones({ THREE, puntos: [colibri, gastro, travel, operis], calidad: 'medio',
  vigores: [1, 1, 0.6], movimientoReducido });
escena.add(rel.grupo);
rel.ajustar({ foco: distanciaAlProtagonista });
// en cada cuadro:
rel.actualizar(tiempoEnSegundos, progresoDelScroll, { ave: posicionDelColibri });
// al desmontar:
rel.liberar();
```

- `puntos[0]` es el colibrí; por defecto sale un filamento hacia cada uno de los demás.
- Para dirigir cada filamento por separado (un protagonista por encuadre):
  `actualizar(t, p, { crecimientos: [g0, g1, g2], retiros: [r0, r1, r2] })`.
- Los anclajes son fijos: si el colibrí se desplaza lejos, hay que recrear el módulo o darle un
  anclaje que no se mueva. Mecerse unos centímetros no se nota.
- Colores en valores de pantalla, sin conversión de espacio de color; mezcla aditiva: pensado para
  fondo oscuro. Con posprocesado o mapeo de tonos habrá que revisarlo.

## Límites conocidos

- Tiempos de cuadro no concluyentes: equipo saturado durante la medición (ver `relaciones.md`).
  Ninguna cifra es de equipo real ni de móvil real.
- Juzgado solo en imagen fija; el movimiento está sin ver.
- Colibrí y mundos son volúmenes de relleno; no se cargó ningún GLB.
- Lima y azules provisionales (tokens de marca sin leer en este encargo).
- Sin prueba automática de determinismo por hash.
- Avisos de consola en las capturas: son del propio Chromium sin pantalla (lectura de píxeles y
  renderizado por software), no de la página.

## Procedencia

- Código propio, escrito para este encargo. Sin dependencias nuevas, sin recursos externos, sin
  fuentes remotas (pila tipográfica del sistema).
- Three.js 0.187.0, ya auditado en ES-0021 (`lab/l1-colibri/visor/auditoria-three.txt`).
- Técnicas citadas de memoria, sin fuente verificada: campo ABC (Arnold–Beltrami–Childress) y
  generador mulberry32.
- La tabla real/artística sale solo de dos documentos de `timeliber-workspace`, leídos sin copiar
  secretos ni detalles de seguridad: `docs/03_REFERENCE/verticales.md` y
  `docs/comunicacion-entre-verticales/ESPEC_COMUNICACION.md`.

## Carpetas que no se versionan

`pruebas/` (capturas de trabajo) y `medidas/*.png`. Se pueden borrar.
