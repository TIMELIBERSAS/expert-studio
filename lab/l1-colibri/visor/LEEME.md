# Visor experimental del colibrí (ES-0021, ES-0026)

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
| `material` | `auto`, `glb`, `n`, `laca`, `nucleo`, `laca-v1`, `cristal`, `hibrido` | `n`, `laca` y `nucleo` son los trajes por piezas de ES-0026 (eligen la malla V2); `laca-v1`, `cristal` e `hibrido`, las recetas de un solo material de ES-0021 |
| `transmision` | `real`, `barata` | Solo trajes: piel de cristal con núcleo generado, o sustituto sin pase extra. Sin él, lo decide la calidad (hoy, `barata` en los tres niveles) |
| `capa=0` | | Solo trajes: fuerza el sombreador estándar, sin capa transparente (lo que hace el nivel bajo) |
| `entorno` | `estudio`, `sala`, `experiencia` | Paneles del esquema de Blender, RoomEnvironment o la luz de la experiencia (`luz-experiencia.js`) |
| `giro_luz` | grados | Gira la luz de la experiencia alrededor del eje vertical |
| `azimut`, `elevacion` | grados | Cámara: 0 = lateral, 45 = tres cuartos, 90 = frontal, 270 = posterior |
| `distancia`, `objetivo_y` | número | Distancia relativa (1 = encuadre inicial; 3,2 = pequeño) y desplazamiento vertical del punto de mira |
| `barrido=1` | | Con `auto=1`: tras la prueba mide los niveles uno a uno (alto con transmisión real, alto, medio, bajo) |
| `enviar=1` | | Con `auto=1`: envía el resultado a `medir.mjs --servir`, que lo guarda en `medidas/` |
| `tarjeta=0` | | No muestra la tarjeta de resultado |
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

La hace el orquestador con el fundador. Nada de lo que hay en `medidas/` es todavía equipo real.

**Qué hace la URL.** `?auto=1&entorno=experiencia&material=n` elige la calidad como lo haría el sitio, ejecuta la prueba (un giro completo, 180 cuadros) y, si va lenta, baja de nivel y repite. Al acabar aparece la tarjeta **Resultado de la prueba** (equipo, calidad, cuadros por segundo, cuadro medio y p95, lienzo, modelo) con el botón **Copiar resultado**, que copia el JSON completo. Con `&barrido=1` mide además los cuatro escalones uno a uno (también desde el botón **Medir niveles**). Con `&enviar=1` el resultado se guarda solo en el equipo, sin copiar nada.

### Chrome con pantalla, en este equipo

1. En una terminal, desde la raíz del repositorio:
   ```
   node lab/l1-colibri/visor/medir.mjs --servir
   ```
   Sirve el visor en `http://127.0.0.1:8137/` (solo 127.0.0.1) y se queda esperando; Ctrl+C para terminar.
2. Cerrar lo que cargue el equipo. Abrir en Chrome, con la ventana visible y a pantalla completa:
   ```
   http://127.0.0.1:8137/?auto=1&barrido=1&enviar=1&entorno=experiencia&material=n
   ```
3. No tocar nada hasta que la tarjeta muestre la tabla de cuatro filas y diga «Guardado en el equipo: medidas/AAAA-MM-DD-recibido-HHMMSS.json». La terminal imprime el mismo resumen.
4. Comprobar en la tarjeta que «Equipo (WebGL)» nombra la GPU real. Si dice SwiftShader o llvmpipe es dibujado por software y **no vale**.

Sin `medir.mjs` también sirve `python3 -m http.server 8137 --bind 127.0.0.1 --directory lab/l1-colibri/visor`, quitando `&enviar=1` y usando **Copiar resultado**.

### Teléfono Android por USB (sin exponer el servidor a la red)

El servidor sigue escuchando solo en 127.0.0.1 del equipo; `adb reverse` hace que el 127.0.0.1:8137 del teléfono llegue a él por el cable. El teléfono no necesita wifi.

1. En el teléfono: activar las opciones de desarrollador y la **depuración USB**; conectarlo por cable y aceptar la huella del equipo.
2. En el equipo, con el servidor del paso 1 de arriba en marcha:
   ```
   adb devices
   adb reverse tcp:8137 tcp:8137
   ```
   `adb devices` debe listar el teléfono como `device` (no `unauthorized`).
3. En el Chrome del teléfono, con el brillo normal, sin ahorro de batería y sin otras aplicaciones delante, abrir:
   ```
   http://127.0.0.1:8137/?auto=1&barrido=1&enviar=1&entorno=experiencia&material=n
   ```
4. Esperar a la tabla de cuatro filas y al aviso «Guardado en el equipo». Si el envío falla, **Copiar resultado** deja el JSON en el portapapeles del teléfono.
5. Repetir una vez en vertical y otra en horizontal. Al terminar: `adb reverse --remove tcp:8137` y Ctrl+C en el servidor.

Los archivos `medidas/*-recibido-*.json` llevan el agente de usuario y el renderizador WebGL; quien mide anota a mano qué equipo era. `adb` es una herramienta del sistema del orquestador: este visor no la instala ni la invoca.

## Medición automática

`node lab/l1-colibri/visor/medir.mjs` levanta un servidor en 127.0.0.1, abre `/usr/bin/chromium` sin pantalla y escribe `medidas/` y `capturas/`. **Sin argumentos lanza la matriz completa**; modos y opciones con `node lab/l1-colibri/visor/medir.mjs --help`. Una opción desconocida es un error y no mide nada. Nada de lo que produce es «equipo real».

## Archivos

| Archivo | Contenido |
|---|---|
| `index.html`, `visor.css` | Página y estilos |
| `principal.js` | Arranque: lee la URL, decide 3D o imagen fija, importa el 3D tras la primera pintura |
| `visor.js` | Escena, modelos, calidad, prueba, panel |
| `materiales.js` | Trajes por piezas (`n`, `laca`, `nucleo`) con `vestir()`, materiales reconstruidos y lectura del GLB |
| `luz-experiencia.js` | Luz de la experiencia: `montarLuzExperiencia(renderer, escena, opciones)`; la API está en su cabecera |
| `lamina.html`, `laminas.js` | Láminas comparativas: cada celda es el visor en un iframe (`lamina.html?id=angulos`) |
| `material-n.md` | ES-0026: N refinada, transmisión, niveles y alternativas |
| `glb-seguro.js` | Rechazo de GLB con recursos externos |
| `auditoria-three.txt` | Evidencia de la auditoría de three 0.187.0 (del orquestador) |
| `entorno.js` | Entornos de luz generados en local |
| `medicion.js` | Estadística de cuadros y medida de la imagen |
| `medir.mjs` | Medición automática y manifiesto |
| `modelos.json` | Manifiesto de `modelos/` |
| `estatico/colibri.png`, `estatico/colibri-n.png` | Imágenes de la alternativa estática (laca de ES-0021 y N en la luz de la experiencia), capturadas del propio visor |
| `informe.md`, `TRASPASO.md` | Resultados y entrega |
