# TRASPASO — ES-0028 · mundo de Gastro

Rama `feat/ES-0028-l2-mundo-gastro`. Todo vive en `lab/l2-mundos/gastro/`. Exploración; nada toca producción, marca ni otros repositorios.

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `mundo.js` | El módulo. Sin importaciones: recibe `THREE`. |
| `index.html`, `principal.js` | Banco de pruebas: fondo, cámara, órbita libre, recorrido de llegada, medidas. |
| `bocetos.js` | Las tres direcciones en boceto de puntos (`?boceto=a|b|c`). |
| `mundo.md` | Idea, elección, presupuesto, anclajes, qué es provisional. |
| `capturas/` | 7 PNG (1,29 MB) y los JSON de `capturar.mjs`. |
| `medidas/medio-capturas.json` | Medición del nivel medio. |
| `medidas/reducido-capturas.json` | Pasada con movimiento reducido (escritorio, un paso). |
| `capturar.mjs` | Del orquestador, versionado tal cual, sin editar. |

## Contrato del módulo

```js
import { crearMundo } from './mundo.js';
const mundo = crearMundo({ THREE, calidad: 'alto' | 'medio' | 'bajo' }); // opcionales: semilla, movimientoReducido
escena.add(mundo.grupo);
mundo.actualizar(t, progreso); // t en segundos; progreso 0 (lejos) … 1 (dentro)
mundo.anclajes;                // [{ nombre, posicion, direccion, nota, naturaleza }]
mundo.presupuesto;             // triángulos, puntos, llamadas
mundo.liberar();
```

- Cabe en ±10 unidades. No toca cámara, fondo, niebla ni renderizador (solo lee el tamaño del búfer en `onBeforeRender`).
- Mezcla aditiva, sin escribir profundidad, con prueba de profundidad: un objeto opaco del anfitrión lo tapa bien.
- `actualizar` no guarda estado: mismo `t` y `progreso` → mismo cuadro. Si el anfitrión no avanza `t`, el mundo se detiene.
- Movimiento reducido: el módulo lo detecta (o se le pasa `movimientoReducido`) y fija el tiempo; sigue respondiendo a `progreso`.
- Determinista: generador propio con semilla (28 por defecto), sin `Math.random()`. **No comprobado por hash.**
- Otras utilidades: `puntoCelda(ρ, y, φ)`, `puntoLocal(x, y, z)`, `presupuesto(calidad)`, `NIVELES`, `PALETA`.

## Cómo abrirlo

Desde la raíz del repositorio:

```sh
python3 -m http.server 8140 --bind 127.0.0.1 --directory lab
```

y abrir `http://127.0.0.1:8140/l2-mundos/gastro/`.

Requisitos: `lab/l1-colibri/visor/node_modules/three` (Three.js 0.187.0, no versionado; la página lo importa por ruta relativa). Para capturar, además, Node 22 y `/usr/bin/chromium`.

Parámetros: `?calidad=alto|medio|bajo`, `?p=0…1`, `?boceto=a|b|c`, `?panel=0`, `?llegar=0`.
Arrastrar orbita; rueda o pinza acercan; el deslizador recorre la llegada; con el foco en el lienzo, flechas, `+`, `-` e Inicio.

## Cómo regenerar (desde la raíz del repositorio, en zsh)

```sh
node lab/l2-mundos/gastro/capturar.mjs --raiz lab --pagina "l2-mundos/gastro/index.html?panel=0" --salida lab/l2-mundos/gastro/capturas --perfiles escritorio,movil --pasos 0,0.5,1 --gpu --medir
node lab/l2-mundos/gastro/capturar.mjs --raiz lab --pagina "l2-mundos/gastro/index.html?panel=0&calidad=medio" --salida lab/l2-mundos/gastro/medidas --perfiles escritorio,movil --pasos 0,0.5,1 --etiqueta medio --gpu --medir
node lab/l2-mundos/gastro/capturar.mjs --raiz lab --pagina "l2-mundos/gastro/index.html?panel=0" --salida lab/l2-mundos/gastro/medidas --perfiles escritorio --pasos 0.5 --etiqueta reducido --gpu --medir --movimiento-reducido
node lab/l2-mundos/gastro/capturar.mjs --raiz lab --pagina "l2-mundos/gastro/index.html?panel=0&boceto=a" --salida lab/l2-mundos/gastro/capturas --perfiles escritorio --pasos 0.5 --etiqueta boceto-a --gpu
node lab/l2-mundos/gastro/capturar.mjs --raiz lab --pagina "l2-mundos/gastro/index.html?panel=0&boceto=b" --salida lab/l2-mundos/gastro/capturas --perfiles escritorio --pasos 0.5 --etiqueta boceto-b --gpu
node lab/l2-mundos/gastro/capturar.mjs --raiz lab --pagina "l2-mundos/gastro/index.html?panel=0&boceto=c" --salida lab/l2-mundos/gastro/capturas --perfiles escritorio --pasos 0.5 --etiqueta boceto-c --gpu
```

Sin parámetro de calidad la página elige: escritorio → alto, móvil emulado → bajo.

## Qué se ve en cada captura versionada

- `boceto-a|b|c-escritorio-p050.png`: las tres direcciones, solo puntos y valores.
- `escritorio-p000.png`, `movil-p000.png`: lejano (alto y bajo).
- `escritorio-p050.png`, `movil-p050.png`: medio (alto y bajo).

## Límites y cosas que no funcionaron

- **Las dos capturas «dentro» no están versionadas:** pesan 1,68 MB (escritorio) y 2,10 MB (móvil, 1170×2532) y el tope es 2 MB en total. Están en disco, ignoradas por git: `lab/l2-mundos/gastro/capturas/escritorio-p100.png` y `lab/l2-mundos/gastro/capturas/movil-p100.png`. Hay que reducirlas para versionarlas; yo no tengo herramienta permitida para hacerlo.
- Medidas: Chromium sin pantalla con GPU física y, en «movil», emulación. Ninguna es equipo real. Una sola pasada por nivel, en un equipo compartido: sin repeticiones versionadas.
- `capturar.mjs`: `--gpu`, `--medir` y `window.__irA` quedan respaldados por `capturas/capturas.json` y `medidas/medio-capturas.json` (0 errores de consola, 0 peticiones externas). `--movimiento-reducido` queda respaldado por `medidas/reducido-capturas.json` (escritorio, paso 0,5: 0 errores, y la página informa `movimiento_reducido: true`). Esa pasada prueba que la página arranca y pinta con la preferencia activa; **no** prueba por sí sola que el cuadro esté quieto (haría falta comparar dos capturas separadas en el tiempo).
- La primera versión salió casi neón y con el calor violeta; se corrigió bajando la base, estrechando cintas y haciendo corta la transición azul→brasa. Queda a juicio del fundador si el cobre es el acento correcto.
- Sin comprobar: lector de pantalla, pérdida de contexto WebGL, equipos sin WebGL2 (índices de 32 bits), fugas tras muchos cambios de calidad.
- Los bocetos B y C son deliberadamente toscos; no son alternativas terminadas.

## Procedencia

Código propio de este encargo. Three.js 0.187.0 ya auditado, importado de `lab/l1-colibri/visor/node_modules/three` (no versionado). Sin recursos externos, sin fuentes remotas, sin dependencias nuevas. La función de corriente es el vórtice esférico de Hill, citado de memoria: **sin fuente verificada**.
