# Traspaso — plumaje en tiempo real (ES-0034, entregable 7)

## Qué se entrega

| Archivo | Qué es |
|---|---|
| `index.html`, `principal.js`, `pelicula.js` | página de prueba: garganta de escamas instanciadas y una primaria, tres niveles, dos sombreados, medidas |
| `LEEME.md` | cómo abrirla y qué significa cada parámetro |
| `viabilidad.md` | conclusión: qué aguanta el tiempo real, qué pide prerender, qué falta medir |
| `capturas/matriz-*.jpg` + JSON | niveles × sombreados a tres ángulos (hechas por el orquestador, reducidas a 640 px) |
| `medidas/*.json` | barrido de medidas y prueba de grosores; sus PNG no se versionan (`.gitignore`) |

## Estado

- Capturas de la matriz y barrido de medidas: versión `5879041`, 0 errores y 0 avisos de consola.
- `medidas/khr-capturas.json` (prueba de grosores) es de la versión `83da96e`, con escamas pequeñas; no se repitió.
- Defectos conocidos: el parche queda cortado por la izquierda en las celdas de la matriz; el nivel modesto se lee
  como bandas; el filo lila de las escamas es demasiado claro. El modo de una sola vista y la pila no se han
  mirado en captura, solo medido.

## Comandos (los ejecuta el orquestador; desde la raíz del repositorio)

`capturar.mjs` NO está en esta rama: vive en `lab/l2-sitio/` de `main` desde el commit `374c0ca`. Las órdenes de abajo
valen tal cual en un árbol que contenga ese commit y esta rama (tras fusionar o rebasar sobre `main`); desde esta rama
sola hay que apuntar a un `capturar.mjs` de otro árbol de trabajo que tenga `main`.

```
node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l1-colibri/criaturas/c/web/index.html?vista=matriz" --salida lab/l1-colibri/criaturas/c/web/capturas --perfiles escritorio --pasos 0.15,0.5,0.85 --etiqueta matriz --gpu
node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l1-colibri/criaturas/c/web/index.html?vista=barrido" --salida lab/l1-colibri/criaturas/c/web/medidas --perfiles escritorio,movil --pasos 0.5 --medir --gpu --etiqueta barrido
```

Las capturas versionadas se hicieron con rutas absolutas en `--raiz` y `--salida`; las relativas de arriba no las he
ejecutado. Requiere `lab/l1-colibri/visor/node_modules/three` (0.187.0, ignorado por git).

## Límites

- Ninguna medida es de equipo real ni de móvil real; el perfil móvil es emulación y no emula la GPU.
- `ms_por_cuadro_forzado` compara materiales entre sí en un equipo; no es fps.
- Sin sombras, sin oclusión real, sin plumón, sin cuerpo: es una muestra de material, no un personaje.
- Grosor de película, índice y paleta: ajuste a ojo, sin cálculo por matriz de transferencia ni foto de contraste.
- El sombreado propio es `ShaderMaterial`: solo `WebGLRenderer`, no WebGPU.
- Nivel modesto: mapas generados en código al abrir (1024², sin comprimir).

## Procedencia

- Three.js 0.187.0, licencia MIT, copia ya auditada del visor; sin dependencias nuevas, sin recursos remotos.
- Todo el código, las geometrías y las texturas son propios y se generan en el navegador.
- Las láminas de referencia del fundador y los fotogramas de IA no están en el repositorio.

## Fuera del repositorio

Conceptos 5 y 6 (archivados): guiones y láminas en `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/c/`;
ver `../criaturas-c.md`.
