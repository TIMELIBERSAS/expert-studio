# ES-0021 · traspaso

2026-12-09 · `creative-developer` (Claude Fable 5.2) · rama `feat/ES-0021-l1-visor-web`, sin push.

## Qué se entrega

Todo en `lab/l1-colibri/visor/`: el visor (`index.html`, `visor.css`, `principal.js`, `visor.js`, `materiales.js`, `entorno.js`, `medicion.js`), `medir.mjs`, `modelos.json` (34 GLB), `estatico/colibri.png`, `medidas/` (13 JSON), `capturas/` (12 PNG), `LEEME.md`, `informe.md` y este archivo.

## Comandos (zsh, desde la raíz del repositorio, en este orden)

Ver el visor:

```
python3 -m http.server 8137 --bind 127.0.0.1 --directory lab/l1-colibri/visor
```

y abrir `http://127.0.0.1:8137/` (medición manual: `http://127.0.0.1:8137/?auto=1` y «Copiar medidas»).

Regenerar todo lo medido. Cada línea es independiente; ejecutarlas de una en una, no en paralelo:

```
node lab/l1-colibri/visor/medir.mjs --manifiesto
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

Los nombres de archivo llevan la fecha del día: una ejecución posterior escribe archivos nuevos, no pisa los del 2026-12-09. `--borrador` manda todo a `borrador/` (no versionado).

## Límites

- **Nada de lo medido es equipo real.** Chrome con pantalla y teléfono físico: sin medir.
- El equipo estaba saturado (carga a 1 minuto de 33 a 44): las cifras de cuadros no valen como rendimiento del visor.
- `--gpu` depende de que Chromium acepte `--use-angle=gl --enable-gpu --ignore-gpu-blocklist` en este equipo (dato del orquestador, confirmado aquí por el renderizador que informa cada JSON).
- `modelos/` y `node_modules/` no se versionan: sin ellos el visor no carga nada. `modelos.json` describe lo que había el 2026-12-09.
- Las dos últimas líneas de comandos producen más capturas de las versionadas; solo se añadieron al commit `escritorio-gpu-pelicula-estados-alto.png` y `escritorio-gpu-esqueleto-rig_heroe-alto.png`.
- Quedan en `capturas/` sin versionar, para borrar: `escritorio-B_heroe_laca-alto.png`, `escritorio-B_movil_laca-medio.png`, `escritorio-B_lejano-bajo.png` (primera pasada por software), y las capturas de película y esqueleto no elegidas. No tengo permiso de borrado.

## Procedencia

- Three.js 0.187.0 (MIT), del paquete fijado por el orquestador; se usan `GLTFLoader`, `DRACOLoader` y su descodificador, `OrbitControls`, `RoomEnvironment`. Nada de CDN ni fuentes remotas.
- GLB: de ES-0015, ES-0018, ES-0020, ES-0022 y ES-0023, copiados por el orquestador a `modelos/`.
- Esquema de luz, cámara héroe y valores de la laca: leídos de `lab/l1-colibri/fuentes/lookdev/comun.py` y `lab/l1-colibri/fuentes/lookdev-malla/malla_comun.py`.
- `estatico/colibri.png`: captura del propio visor (laca refinada, cámara héroe, 1280×720). No es el isotipo.
- Código del visor y de la medición: escrito en este encargo.
