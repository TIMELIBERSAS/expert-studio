# ES-0026 · traspaso

2026-12-10 · escritor único de `lab/l1-colibri/visor/`: `lookdev-artist` (Claude Fable 5.2) · rama `feat/ES-0026-l1-material-n`, sin push. **Exploración: nada es dirección definitiva.** Resultados en `material-n.md`.

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `luz-experiencia.js` | Luz de la experiencia. API en la cabecera: `montarLuzExperiencia(renderer, escena, opciones)` |
| `materiales.js` | Trajes por piezas `n` (base), `laca` (segura) y `nucleo` (secundaria): `vestir(raiz, clave, opciones)` |
| `visor.js`, `principal.js`, `index.html`, `visor.css` | Entorno «experiencia», cámara por ángulos, barrido de niveles, tarjeta de resultado |
| `lamina.html`, `laminas.js` | Láminas comparativas (cada celda es el visor en un iframe) |
| `medir.mjs`, `medicion.js` | Modos `--laminas`, `--servir`, `--inspeccionar`; croma, quemado y percentiles en la medida de imagen |
| `capturas/lamina-*.png` (8), `capturas/movil-gpu-n-barrido-auto-alto-n.png`, `estatico/colibri-n.png` | Diez PNG, 1,06 MB en total |
| `medidas/2026-12-10-*.json` (5) | Láminas, láminas en gris, barrido en escritorio y en móvil emulado, comprobaciones |
| `material-n.md`, `LEEME.md` | Resultados y procedimiento de la medición real |

## Para el prototipo del sitio (ES-0027)

Servir desde `lab/` con «three» en el importmap y, desde una carpeta hermana del visor:

```js
import { montarLuzExperiencia } from '../visor/luz-experiencia.js';
import { vestir } from '../visor/materiales.js';

const luz = montarLuzExperiencia(renderer, escena);       // entorno, fondo #05070b, AgX y exposición 1
const traje = vestir(gltf.scene, 'n');                    // sin transmisión, con capa: la N base
// nivel bajo: vestir(gltf.scene, 'n', { capa: false })
// al cambiar de modelo o salir: traje.liberar(); luz.liberar();
```

- `vestir()` reconoce las piezas por nombre: nodos que contengan `ala_` y materiales `mat_colibri` / `mat_tentaculo`. Probado en `colibri_v2r2_heroe`, `colibri_v2_movil`, `colibri_v2_lejano` y, con esqueleto, `colibri_v2_rig_heroe` (clip «aleteo», sin errores de consola; esa prueba quedó en `borrador/`, sin versionar).
- La luz no anima nada ni añade objetos. `luz.orientar(radianes)` la gira alrededor del eje vertical.
- `materiales.js` importa solo «three». No importar `visor.js`: es la página del laboratorio.

## Comandos (zsh, desde la raíz del repositorio, de uno en uno y en este orden)

Los ejecuté así, con código de salida 0. Todos necesitan `modelos/` y `node_modules/three` (no versionados).

```
node lab/l1-colibri/visor/medir.mjs --estatico --gpu --etiqueta n --param modelo=colibri_v2r2_heroe --param material=n --param entorno=experiencia --param vista=inicio --param azimut=25 --param distancia=0.62
node lab/l1-colibri/visor/medir.mjs --laminas todas --gpu
node lab/l1-colibri/visor/medir.mjs --laminas angulos --gpu --param gris=1
node lab/l1-colibri/visor/medir.mjs --gpu --perfiles escritorio --modelos auto --materiales n --calidades alto --param entorno=experiencia --param barrido=1 --etiqueta n-barrido --capturas ninguna
node lab/l1-colibri/visor/medir.mjs --gpu --perfiles movil --modelos auto --materiales n --calidades alto --param entorno=experiencia --param barrido=1 --etiqueta n-barrido --capturas todas
node lab/l1-colibri/visor/medir.mjs --comprobar --gpu
```

`modelos.json` se regeneró una vez con `node lab/l1-colibri/visor/medir.mjs --manifiesto` porque `modelos/` traía `colibri_v2r1_heroe.glb` y `colibri_v2r2_heroe.glb` sin listar. Los JSON llevan la fecha del día; las capturas y la imagen fija **se sobrescriben**. `--borrador` manda todo a `borrador/`.

Medición real (no ejecutada; la hace el orquestador): `node lab/l1-colibri/visor/medir.mjs --servir` y el procedimiento de `LEEME.md`.

## Qué cambió de lo anterior

- **`?material=laca` ya no es la laca reconstruida de ES-0021**: ahora es el traje por piezas. La antigua se llama `laca-v1`. El comando de color de más abajo está corregido.
- `auto` sobre un GLB gris resuelve a `laca-v1` (antes `laca`); se ve igual.
- La medida de imagen añade campos; los que había no cambian. `window.__medidas.encargo` dice ahora `ES-0026`.
- `--comprobar` pasa de nueve a doce pruebas: trajes que liberan lo que crean, imagen fija de la N y servidor de medición real.

## Límites

- **Nada es equipo real**, y el equipo estaba saturado (carga ≈ 35 sobre 16 núcleos): las cifras de cuadros no ordenan los niveles.
- **El tiempo de GPU no se mide**: solo `render()` en el hilo principal y el intervalo entre cuadros.
- **`--servir` no se ha usado con un navegador de verdad ni con un teléfono.** Lo comprobado es el servidor (acepta su origen, rechaza el resto) y el visor con `barrido=1` sin pantalla. El envío desde la página (`enviar=1`) no se ha ejercitado de extremo a extremo. `adb reverse` no se probó: no hubo teléfono.
- La N refinada no existe en Blender ni en ningún GLB: vive en `materiales.js` y depende de los nombres internos de los sombreadores de Three.js 0.187.
- El núcleo de la transmisión real se genera en el navegador con un cálculo cuadrático que bloquea la página entre 0,8 y 1,9 s. Es para comparar, no para producir.
- Medio y bajo usan `colibri_v2_movil` y `colibri_v2_lejano`: la segunda pasada de malla solo existe a nivel héroe con ese nombre.
- Sin probar: lector de pantalla, Firefox y Safari, pérdida de contexto con un traje puesto.
- No usé Blender ni la jaula.

## Procedencia

Luz, trajes, láminas y medición: escritos en este encargo. Three.js 0.187.0 (MIT) del paquete ya auditado; sin dependencias nuevas, sin CDN, sin fuentes ni imágenes externas. Mallas de ES-0019 (V2 y su segunda pasada) y ES-0023 (esqueleto), leídas de `modelos/` sin modificar. Valores de partida de la N y de la laca: `lab/l1-colibri/fuentes/lookdev-v2/`. Azules de `packages/timeliber-marca/tokens` (solo lectura). El isotipo no se tocó.

---

# ES-0021 · traspaso (ronda anterior, se conserva)

2026-12-09 · `creative-developer` (Claude Fable 5.2) · rama `feat/ES-0021-l1-visor-web`, sin push.

## Qué se entrega

Todo en `lab/l1-colibri/visor/`: el visor (`index.html`, `visor.css`, `principal.js`, `visor.js`, `materiales.js`, `entorno.js`, `medicion.js`, `glb-seguro.js`), `medir.mjs`, `estatico/colibri.png`, `medidas/` (13 JSON), `capturas/` (12 PNG), `LEEME.md`, `informe.md` y este archivo. `modelos.json` y `auditoria-three.txt` los mantiene el orquestador desde su commit `c4fa920`.

Ronda 2 (veredicto de Codex, `veredicto-ES-0021-r1.md`): rechazo de GLB con recursos externos, servidor que resuelve la ruta real, limpieza de Chromium ante fallos, liberación de texturas y esqueletos, `--help` y error ante opciones desconocidas, y correcciones de `LEEME.md` e `informe.md`. `--comprobar` pasa nueve de nueve. **Las medidas de cuadros no se repitieron**: son las de la ronda 1.

## Comandos (zsh, desde la raíz del repositorio, en este orden)

Ver el visor:

```
python3 -m http.server 8137 --bind 127.0.0.1 --directory lab/l1-colibri/visor
```

y abrir `http://127.0.0.1:8137/` (medición manual: `http://127.0.0.1:8137/?auto=1` y «Copiar medidas»).

Ayuda del guion (no mide nada): `node lab/l1-colibri/visor/medir.mjs --help`. Sin argumentos lanza la matriz completa por software.

Regenerar todo lo medido. Cada línea es independiente; ejecutarlas de una en una, no en paralelo:

```
node lab/l1-colibri/visor/medir.mjs --estatico --gpu
node lab/l1-colibri/visor/medir.mjs --comprobar
node lab/l1-colibri/visor/medir.mjs --gpu
node lab/l1-colibri/visor/medir.mjs --capturas ninguna
node lab/l1-colibri/visor/medir.mjs --gpu --perfiles escritorio --modelos colibri_B_heroe_cristal,colibri_B_heroe_hibrido-alas,colibri_B_heroe_hibrido-nucleo,prueba-extensiones --calidades alto,bajo --capturas naturales --etiqueta transmision
node lab/l1-colibri/visor/medir.mjs --color --materiales glb,laca-v1 --capturar estudio:agx
node lab/l1-colibri/visor/medir.mjs --color --gpu --etiqueta gpu
node lab/l1-colibri/visor/medir.mjs --color --modelo colibri_B_heroe_laca-v1 --entornos estudio --etiqueta laca-v1
node lab/l1-colibri/visor/medir.mjs --gpu --modelos estados --calidades alto,bajo --capturas todas --param pelicula=1 --param avance=0.5 --etiqueta pelicula
node lab/l1-colibri/visor/medir.mjs --gpu --modelos colibri_rig_heroe,colibri_rig_movil --calidades alto,bajo --capturas todas --param clip=aleteo --param avance=0.4 --etiqueta esqueleto
```

Los JSON de `medidas/` llevan la fecha del día: una ejecución posterior escribe archivos nuevos y no pisa los del 2026-12-09. Las capturas y `estatico/colibri.png` no llevan fecha y **sí se sobrescriben**. `--borrador` manda todo a `borrador/` (no versionado).

`node lab/l1-colibri/visor/medir.mjs --manifiesto` reescribe `modelos.json` a partir de `modelos/`. No va en la lista: el manifiesto vigente es el que confirmó el orquestador; solo se regenera si cambia el contenido de `modelos/`.

## Límites

- **Nada de lo medido es equipo real.** Chrome con pantalla y teléfono físico: sin medir.
- El equipo estaba saturado (carga a 1 minuto de 33 a 44): las cifras de cuadros no valen como rendimiento del visor.
- `--gpu` depende de que Chromium acepte `--use-angle=gl --enable-gpu --ignore-gpu-blocklist` en este equipo (dato del orquestador, confirmado aquí por el renderizador que informa cada JSON).
- `modelos/` y `node_modules/` no se versionan: sin ellos el visor no carga nada. Instalar `node_modules/` requiere red y no es parte del uso del visor (ver `LEEME.md` y `auditoria-three.txt`).
- Las dos últimas líneas de comandos producen más capturas de las versionadas; solo se añadieron al commit `escritorio-gpu-pelicula-estados-alto.png` y `escritorio-gpu-esqueleto-rig_heroe-alto.png`.
- `--comprobar` crea y borra un enlace simbólico de prueba en `borrador/enlace-de-prueba.json` y lanza una vez Chromium con un fallo provocado.

## Procedencia

- Three.js 0.187.0 (MIT), del paquete fijado por el orquestador; se usan `GLTFLoader`, `DRACOLoader` y su descodificador, `OrbitControls`, `RoomEnvironment`. Nada de CDN ni fuentes remotas.
- GLB: de ES-0015, ES-0018, ES-0020, ES-0022 y ES-0023, copiados por el orquestador a `modelos/`.
- Esquema de luz, cámara héroe y valores de la laca: leídos de `lab/l1-colibri/fuentes/lookdev/comun.py` y `lab/l1-colibri/fuentes/lookdev-malla/malla_comun.py`.
- `estatico/colibri.png`: captura del propio visor (laca refinada, cámara héroe, 1280×720). No es el isotipo.
- Código del visor y de la medición: escrito en este encargo.
