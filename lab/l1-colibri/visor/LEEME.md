# Visor experimental del colibrí (ES-0021)

Página estática aislada del Laboratorio 1. No es el sitio, no toca producción y no lleva marca. Three.js 0.187.0 fijado y servido en local; no carga nada de la red.

## Arrancar

Desde la raíz del repositorio:

```
python3 -m http.server 8137 --bind 127.0.0.1 --directory lab/l1-colibri/visor
```

Abrir <http://127.0.0.1:8137/>. Usar el visor no instala nada ni sale a la red: necesita que ya existan `node_modules/three` y `modelos/` (ninguna de las dos se versiona).

**La instalación no forma parte del uso del visor.** `node_modules/` lo dejó instalado el orquestador. Reproducir esa instalación (`npm ci --ignore-scripts` en esta carpeta, contra `package-lock.json`, que fija three 0.187.0 con su huella de integridad) **requiere red** y solo la ejecutan el orquestador o el fundador; ni el visor, ni `medir.mjs`, ni un especialista lo hacen. La evidencia de la auditoría de ese paquete está en `auditoria-three.txt` (la ejecutó y la añadió el orquestador: `npm audit` sin vulnerabilidades, sin dependencias, sin scripts de instalación, integridad fijada).

Los GLB van en `modelos/`. El visor solo acepta GLB autocontenidos: rechaza cualquiera cuyos búferes o imágenes apunten fuera del archivo (`glb-seguro.js`). Al añadir o quitar alguno:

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

`node lab/l1-colibri/visor/medir.mjs` levanta un servidor en 127.0.0.1, abre `/usr/bin/chromium` sin pantalla y escribe `medidas/` y `capturas/`. **Sin argumentos lanza la matriz completa**; modos y opciones con `node lab/l1-colibri/visor/medir.mjs --help`. Una opción desconocida es un error y no mide nada. Nada de lo que produce es «equipo real».

## Archivos

| Archivo | Contenido |
|---|---|
| `index.html`, `visor.css` | Página y estilos |
| `principal.js` | Arranque: lee la URL, decide 3D o imagen fija, importa el 3D tras la primera pintura |
| `visor.js` | Escena, modelos, calidad, prueba, panel |
| `materiales.js` | Materiales reconstruidos y lectura del GLB |
| `glb-seguro.js` | Rechazo de GLB con recursos externos |
| `auditoria-three.txt` | Evidencia de la auditoría de three 0.187.0 (del orquestador) |
| `entorno.js` | Entornos de luz generados en local |
| `medicion.js` | Estadística de cuadros y medida de la imagen |
| `medir.mjs` | Medición automática y manifiesto |
| `modelos.json` | Manifiesto de `modelos/` |
| `estatico/colibri.png` | Imagen de la alternativa estática, capturada del propio visor |
| `informe.md`, `TRASPASO.md` | Resultados y entrega |
