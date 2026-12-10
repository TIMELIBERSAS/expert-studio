# ES-0021 · traspaso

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
node lab/l1-colibri/visor/medir.mjs --color --materiales glb,laca --capturar estudio:agx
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
