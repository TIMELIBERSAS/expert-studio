# TRASPASO — ES-0029 · Mundo de Travel («Telar de noches»)

Rama `feat/ES-0029-l2-mundo-travel`. Todo vive en `lab/l2-mundos/travel/`. Exploración: nada es definitivo.

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `mundo.js` | El módulo integrable. `crearMundo({ THREE, calidad, movimientoReducido }) → { grupo, actualizar(t, progreso), liberar(), anclajes, presupuesto }`. También exporta `anclajes` y `medidasDelMundo`. |
| `index.html` + `pagina.js` | Banco de pruebas: cámara, fondo, órbita libre y recorrido de llegada. Expone `window.__listo`, `window.__irA(p)`, `window.__medidas`. |
| `bocetos.js` | Las tres direcciones en boceto rápido (`?boceto=a|b|c`). |
| `mundo.md` | Idea espacial, elección, presupuesto y qué es provisional. |
| `capturar.mjs` | Herramienta del orquestador (la actualizó él en la ronda 2: la salida queda limitada a la raíz). |
| `capturas/` | 8 PNG versionados + JSON de cada pasada. |
| `medidas/` | JSON de las pasadas de medición (sus PNG no se versionan). |

## Cómo abrirlo

Desde la raíz del repositorio: `python3 -m http.server 8140 --bind 127.0.0.1 --directory lab` y abrir `http://127.0.0.1:8140/l2-mundos/travel/`. Hace falta `lab/l1-colibri/visor/node_modules/three` (Three.js 0.187.0; se instala según `lab/l1-colibri/visor/LEEME.md`).

Para repetir las capturas: Node 22 y Chromium en `/usr/bin/chromium`. `capturar.mjs` solo escribe en `--salida`, que debe estar dentro de `--raiz`; su perfil temporal de navegador va al directorio temporal del sistema y se borra al terminar.

- `?calidad=alto|medio|bajo` — sin él: bajo en pantallas táctiles o estrechas, alto en el resto.
- `?p=0…1` — progreso inicial (0 lejos · 0,5 silueta · 1 dentro). Sin él, la llegada se recorre sola en 16 s.
- `?boceto=a|b|c` — uno de los tres bocetos. `?mandos=0` — sin rótulo ni mandos.
- Arrastrar orbita; rueda o pellizco acercan; con el foco en el lienzo, flechas orbitan y `+`/`−` avanzan la llegada. «Detener el movimiento» congela el tiempo.

## Cómo integrarlo

```js
import { crearMundo } from './mundo.js';
const mundo = crearMundo({ THREE, calidad: 'medio' });
escena.add(mundo.grupo);                 // colocar, girar y escalar el grupo es cosa de quien lo aloja
mundo.actualizar(segundos, progreso);    // cada cuadro
mundo.liberar();                         // al desmontar
```

- Cabe en ±10 unidades (radio envolvente 9,6). No toca cámara, fondo, renderizador ni niebla.
- Cinco objetos, todos con mezcla aditiva, sin escribir ni comprobar profundidad: **se pintan encima de lo que haya detrás y delante**. Si el colibrí debe tapar el tejido, hay que pintarlo después o activar `depthTest` en los materiales del mundo.
- Las lecturas de distancia (halo lejano, engorde de cintas) se calculan en el sombreador con la posición de la cámara; suponen escala uniforme del grupo.
- `progreso` solo abre un poco el tejido y hace aparecer las celdas de cada noche; no mueve nada más.
- Movimiento reducido: por defecto lee `prefers-reduced-motion`; se puede forzar con `movimientoReducido`. El mundo queda en una fase fija.
- Three.js 0.187.0 de `lab/l1-colibri/visor/node_modules/three`. Sin dependencias nuevas ni recursos externos.

## Regenerar capturas y medidas (desde la raíz del repositorio, en orden)

```sh
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&calidad=alto" --salida lab/l2-mundos/travel/capturas --perfiles escritorio --pasos 0,0.5,1 --gpu --medir --etiqueta alto
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&calidad=bajo" --salida lab/l2-mundos/travel/capturas --perfiles movil --pasos 0,0.5,1 --gpu --medir --etiqueta bajo
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&boceto=a" --salida lab/l2-mundos/travel/capturas --perfiles escritorio --pasos 0.5 --gpu --etiqueta boceto-a
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&boceto=b" --salida lab/l2-mundos/travel/capturas --perfiles escritorio --pasos 0.5 --gpu --etiqueta boceto-b
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&boceto=c" --salida lab/l2-mundos/travel/capturas --perfiles escritorio --pasos 0.5 --gpu --etiqueta boceto-c
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&calidad=medio" --salida lab/l2-mundos/travel/medidas --perfiles escritorio,movil --pasos 0,0.5,1 --gpu --medir --etiqueta medio
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&calidad=bajo" --salida lab/l2-mundos/travel/medidas --perfiles movil --pasos 0.5,1 --medir --etiqueta bajo-software
node lab/l2-mundos/travel/capturar.mjs --raiz lab --pagina "l2-mundos/travel/index.html?mandos=0&calidad=alto" --salida lab/l2-mundos/travel/medidas --perfiles escritorio --pasos 1 --gpu --movimiento-reducido --etiqueta reducido
```

## Qué muestra cada captura versionada

| Archivo | Contenido |
|---|---|
| `boceto-a/b/c-escritorio-p050.png` | Las tres direcciones, mismo encuadre y mismo nivel de acabado. |
| `alto-escritorio-p000 / p050 / p100.png` | La elegida en lejano, medio y dentro, escritorio 1440×900. |
| `bajo-movil-p000 / p100.png` | Lejano y dentro, móvil **emulado** 390×844 (capturado a 1170×2532). |

## Límites y cosas que no salieron

- **Falta una captura versionada**: `capturas/bajo-movil-p050.png` (silueta en móvil, 400 kB) se generó y está en disco, pero no se añadió al commit: con ella los 9 PNG suman 2,19 MB y el tope es 2 MB. Sin ella, 8 PNG y 1,79 MB. El orquestador decide si entra.
- **La medición de «medio» no vale como comparación**: dos pasadas, las dos con el equipo saturado (carga 37–48 en 16 núcleos). Repetir en reposo.
- Ninguna cifra es equipo real ni móvil real: Chromium sin pantalla; el perfil móvil es emulación.
- Por software (SwiftShader) el nivel bajo va a 2,6 c/s y deja 5 avisos de consola que no se leyeron uno a uno. No hay alternativa estática para equipos sin GPU.
- Las tres ramas que el orquestador marcó sin probar funcionaron aquí: `--gpu`, `--movimiento-reducido` y `window.__irA`. De movimiento reducido solo se comprobó que carga sin errores; no que la imagen quede quieta.
- No probado: montar y desmontar varias veces (`liberar()` está escrito pero sin medir), escala no uniforme del grupo, mapeo de tonos de quien lo aloje, teclado y lector de pantalla.
- El determinismo viene de una semilla fija y no hay `Math.random()`, pero no se comprobó por hash.
- La chispa lima de llegada no aparece en ninguna captura fija.

## Procedencia

Todo el código de `mundo.js`, `bocetos.js`, `pagina.js` e `index.html` está escrito para este encargo. Three.js 0.187.0 (MIT), ya auditado en ES-0021, incluido `OrbitControls` de su carpeta de ejemplos. `capturar.mjs` es del orquestador, derivado de `lab/l1-colibri/visor/medir.mjs`. Sin imágenes, fuentes ni datos de terceros. El reparto de estancias es sintético.
