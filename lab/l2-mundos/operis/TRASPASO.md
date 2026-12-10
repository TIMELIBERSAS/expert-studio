# TRASPASO · ES-0030 · mundo de Operis

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `mundo.js` | El módulo. `crearMundo({ THREE, calidad, movimientoReducido? }) → { grupo, actualizar(t, progreso), liberar(), anclajes, presupuesto }` |
| `index.html` | Banco de pruebas del módulo: recorrido de llegada, órbita libre, calidad, pausa |
| `bocetos.js` | Las tres direcciones en boceto (`?boceto=a|b|c`) |
| `mundo.md` | La idea, la elección, el presupuesto y lo provisional |
| `capturas/` | 9 PNG (≈ 1,1 MB) y el JSON de cada tanda |
| `medidas/` | JSON de medición por nivel (`alto`, `medio`, `bajo`, `reducido`); sus PNG no se versionan |
| `capturar.mjs` | Herramienta del orquestador, sin editar |

## Cómo abrirlo

Desde la raíz del repositorio: `python3 -m http.server 8140 --bind 127.0.0.1 --directory lab` y abrir `http://127.0.0.1:8140/l2-mundos/operis/`. Hace falta `lab/l1-colibri/visor/node_modules/three` (Three.js 0.187.0; se instala según `lab/l1-colibri/visor/LEEME.md`). Para capturar: Node 22 y Chromium en `/usr/bin/chromium`.

Parámetros: `calidad=alto|medio|bajo` (sin él: bajo en táctil o pantalla pequeña, alto en el resto) · `p=0…1` progreso inicial · `boceto=a|b|c` · `ui=0` sin panel · `t=segundos` congela el tiempo · `evidencia=N` lienzo a 1/N de resolución ampliado sin suavizar (solo para capturas ligeras).

La página expone `window.__listo`, `window.__irA(p)`, `window.__medidas` y `window.__liberar()`.

## Contrato del módulo

- Volumen: ±10 unidades locales (el halo se desvanece antes; la esfera envolvente declarada es de radio 12,5).
- No toca cámara, fondo, niebla ni mapeo de tonos de quien lo aloja. Lee la cámara solo dentro de los sombreadores.
- `progreso` (0–1): revela el abanico (0 → 0,42), enciende las marcas de paso (0,4 → 0,9), apaga el halo lejano y, desde 0,62, hunde lo lejano en la oscuridad.
- `t` en segundos. Con movimiento reducido (parámetro o preferencia del sistema) el mundo se congela en un instante compuesto e ignora `t`.
- 4 llamadas de dibujo, 0 texturas, todo aditivo sin escribir profundidad (un colibrí opaco lo tapa correctamente).
- El grosor mínimo de los filamentos se mide en píxeles: el módulo lee el tamaño del lienzo en `onBeforeRender`.
- Supone escala uniforme del grupo. Semilla fija (`SEMILLA = 30`); no usa `Math.random()`.
- Three.js 0.187.0 por mapa de importación hacia `lab/l1-colibri/visor/node_modules/three`. Ninguna dependencia nueva, ninguna petición fuera de 127.0.0.1.

## Regenerar

```zsh
node --check lab/l2-mundos/operis/mundo.js
node --check lab/l2-mundos/operis/bocetos.js
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&boceto=a&evidencia=2" --salida lab/l2-mundos/operis/capturas --perfiles escritorio --pasos 0.5 --etiqueta boceto-a --gpu
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&boceto=b&evidencia=2" --salida lab/l2-mundos/operis/capturas --perfiles escritorio --pasos 0.5 --etiqueta boceto-b --gpu
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&boceto=c&evidencia=2" --salida lab/l2-mundos/operis/capturas --perfiles escritorio --pasos 0.5 --etiqueta boceto-c --gpu
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&calidad=alto&t=20.2&evidencia=2" --salida lab/l2-mundos/operis/capturas --perfiles escritorio --pasos 0,0.5,1 --etiqueta mundo --gpu
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&calidad=bajo&t=20.2&evidencia=1.5" --salida lab/l2-mundos/operis/capturas --perfiles movil --pasos 0,0.5,1 --etiqueta mundo-bajo --gpu
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&calidad=alto" --salida lab/l2-mundos/operis/medidas --perfiles escritorio,movil --pasos 0,0.5,1 --etiqueta alto --gpu --medir
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&calidad=medio" --salida lab/l2-mundos/operis/medidas --perfiles escritorio,movil --pasos 0,0.5,1 --etiqueta medio --gpu --medir
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&calidad=bajo" --salida lab/l2-mundos/operis/medidas --perfiles escritorio,movil --pasos 0,0.5,1 --etiqueta bajo --gpu --medir
node lab/l2-mundos/operis/capturar.mjs --raiz lab --pagina "l2-mundos/operis/index.html?ui=0&calidad=bajo" --salida lab/l2-mundos/operis/medidas --perfiles movil --pasos 0.5,1 --etiqueta reducido --gpu --movimiento-reducido --medir
```

## Límites

- **Las capturas versionadas no son lo que ve un visitante:** van a media resolución y sin suavizar (`evidencia`) para caber en 2 MB. A resolución real, la vista interior pesa 1,1 MB en escritorio y 2 MB en móvil; salen con los comandos de medición en `medidas/` (no versionadas).
- **Medidas:** Chromium sin pantalla con GPU física y, en móvil, emulación. Ninguna es equipo real. Se tomaron con el equipo saturado (carga ≈ 39): no permiten afirmar que ningún nivel sostenga 60 c/s. `medidas/alto-capturas.json` es anterior al ajuste de brillo por nivel, que no cambia el nivel alto.
- Sin probar: lector de pantalla, teclado sobre el lienzo (la órbita es solo de puntero; el deslizador y los botones sí son de teclado), pérdida de contexto WebGL, montaje y desmontaje repetido de `liberar()`.
- `capturar.mjs`: las ramas `--gpu`, `--movimiento-reducido` y `window.__irA` funcionaron sin fallos.
- El módulo se probó solo en su banco; no se ha alojado junto al colibrí ni junto a otro mundo.

## Procedencia

Todo el código es propio de este encargo. Three.js 0.187.0 (MIT) ya auditado en ES-0021; `OrbitControls` es del mismo paquete. Generador de azar: mulberry32 (dominio público, sin fuente verificada en esta sesión). Sin imágenes, fuentes ni modelos externos.
