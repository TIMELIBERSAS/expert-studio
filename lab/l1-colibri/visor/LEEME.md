# Visor experimental del colibrí (ES-0021)

Página estática aislada del Laboratorio 1. No es el sitio, no toca producción y no lleva marca. Three.js 0.187.0 fijado y servido en local; no carga nada de la red.

## Arrancar

Desde la raíz del repositorio:

```
npm ci --ignore-scripts --prefix lab/l1-colibri/visor
python3 -m http.server 8137 --bind 127.0.0.1 --directory lab/l1-colibri/visor
```

Abrir <http://127.0.0.1:8137/>. La primera línea solo hace falta si no existe `node_modules/`. Los GLB van en `modelos/` (no versionada); al añadir o quitar alguno:

```
node lab/l1-colibri/visor/medir.mjs --manifiesto
```

## Parámetros de la URL

| Parámetro | Valores | Qué hace |
|---|---|---|
| `modelo` | nombre del GLB sin extensión | Fuerza el modelo. Sin él, lo elige la calidad (familia B, variante laca) |
| `calidad` | `alto`, `medio`, `bajo` | Fuerza el nivel y apaga el descenso automático |
| `material` | `auto`, `glb`, `laca`, `cristal`, `hibrido` | Material del GLB o reconstruido en Three.js |
| `entorno` | `estudio`, `sala` | Paneles del esquema de Blender o RoomEnvironment |
| `tono` | `ninguno`, `aces`, `agx`, `neutral` | Mapeo de tonos (por defecto `agx`) |
| `exposicion`, `luz` | número | Exposición e intensidad del entorno (por defecto 1) |
| `fondo=1` | | Entorno visible y desenfocado como fondo |
| `vista=heroe` | | Cámara del plano héroe de Blender |
| `auto=1` | | Ejecuta la prueba sola; al acabar `window.__listo === true` y el resultado está en `window.__medidas` |
| `imagen=1` | | Añade la medida de la imagen (vacío, luma, fundido) |
| `estatico=1` | | Imagen fija en lugar del 3D |
| `pelicula=1` | | Reproduce `estados.glb` (animación y cámara horneadas) con el deslizador de avance; `avance=0..1` |
| `panel=0` | | Oculta cabecera y panel |

## Medir en un equipo real (categoría a)

Abrir `http://127.0.0.1:8137/?auto=1` en el navegador con pantalla, esperar a que el estado diga «medido» y pulsar **Copiar medidas**. El JSON incluye el renderizador WebGL: si dice SwiftShader o llvmpipe, es software y no vale como equipo real. Para un teléfono físico hay que servir la carpeta en la red local; eso no se ha hecho.

## Medición automática

`node lab/l1-colibri/visor/medir.mjs` levanta un servidor en 127.0.0.1, abre `/usr/bin/chromium` sin pantalla y escribe `medidas/` y `capturas/`. Modos y opciones, en la cabecera del guion. Nada de lo que produce es «equipo real».

## Archivos

| Archivo | Contenido |
|---|---|
| `index.html`, `visor.css` | Página y estilos |
| `principal.js` | Arranque: lee la URL, decide 3D o imagen fija, importa el 3D tras la primera pintura |
| `visor.js` | Escena, modelos, calidad, prueba, panel |
| `materiales.js` | Materiales reconstruidos y lectura del GLB |
| `entorno.js` | Entornos de luz generados en local |
| `medicion.js` | Estadística de cuadros y medida de la imagen |
| `medir.mjs` | Medición automática y manifiesto |
| `modelos.json` | Manifiesto de `modelos/` |
| `estatico/colibri.png` | Imagen de la alternativa estática, capturada del propio visor |
| `informe.md`, `TRASPASO.md` | Resultados y entrega |
