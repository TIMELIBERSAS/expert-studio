# Traspaso — ES-0027 · prototipo cinematográfico del sitio (L2)

Rama `feat/ES-0027-l2-sitio-prototipo`. Todo vive en `lab/l2-sitio/`; nada se tocó en
`lab/l1-colibri/` ni en otro repositorio. Sin dependencias nuevas: Three.js 0.187.0 sale de
`lab/l1-colibri/visor/node_modules/three` por importmap.

## Abrirlo

```
python3 -m http.server 8140 --bind 127.0.0.1 --directory lab
```

http://127.0.0.1:8140/l2-sitio/ · parámetros: `?calidad=alto|medio|bajo`, `?reducido=1`, `?estatico=1`.

**Hace falta** que los GLB temporales estén en `lab/l1-colibri/visor/modelos/` (no se versionan):
`colibri_v2_rig_heroe.glb` y `colibri_v2_rig_movil.glb`. Sin ellos la página debería caer a la
alternativa estática (está escrito así; no lo he probado quitándolos).

## Qué hay

| Archivo | Para qué |
|---|---|
| `index.html`, `sitio.css` | Documento legible por sí solo; la clase `pelicula` lo convierte en la película |
| `arranque.js` | Arranque ligero: scroll → avance, texto, teclado, pausa, alternativa estática. Importa el 3D después del primer pintado |
| `pelicula.js` | Escena, calidad adaptativa, bucle, medidas (`window.__medidas`) |
| `camino.js` | Función pura de `p`: colibrí, cámara, lente, niebla, por formato. **Aquí se retoca el encuadre** |
| `colibri.js`, `luz.js`, `polvo.js`, `relaciones.js`, `mundos/marcador-*.js` | Piezas enchufables |
| `escena.json` | Manifiesto: modelo, clips, material, luz, mundos, relaciones |
| `guion.md` | Qué se ve en cada tramo |
| `capturar.mjs` | Herramienta del orquestador, versionada tal cual |
| `capturas/` | 6 PNG de escritorio + JSON · `capturas-movil/capturas.json` · `medidas/capturas.json` |

Ganchos: `window.__listo`, `window.__irA(p)` (promesa), `window.__medidas`.

## Cambiar piezas (una línea en `escena.json`)

- **Modelo V3**: `colibri.archivos` (y `colibri.base`). Debe traer los clips que nombra
  `colibri.clips`; el pico mira a +X. Se valida con `glb-seguro.js` (autocontenido, mismo origen).
- **Luz de ES-0026**: `luz.modulo` → `"../l1-colibri/visor/luz-experiencia.js"`. Contrato que espera
  la página: `crearLuz({THREE, renderer, escena, ajustes}) → {actualizar(camara, objetivo), liberar()}`.
  Si ES-0026 llega con otra firma, hará falta un adaptador de pocas líneas (no lo he podido probar:
  el archivo aún no existe).
- **Mundo**: `mundos[i].modulo`. Contrato: `crearMundo({THREE, calidad}) → {grupo, actualizar(t, progreso), liberar()}`,
  dentro de ±10 unidades. Su posición la pone `camino.js`.
- **Relaciones**: `relaciones.modulo`. Contrato: `crearRelaciones({THREE, puntos, calidad}) → {grupo, actualizar(t, progreso), liberar()}`.
- **Material**: `colibri.material` (valores lineales copiados de `portabilidad-v2.json`). Se cambian
  los valores; **no hay enchufe por módulo** para el material (el manifiesto anunciaba
  `colibri.material.modulo` sin que `colibri.js` lo usara: retirado en la ronda 2).

## Medidas

Categoría de todo lo que sigue: **Chromium sin pantalla con GPU física** (ANGLE, AMD Radeon
integrada); el perfil móvil es **emulación** (tamaño, relación de píxeles 3, CPU ×4; la GPU no se
emula). **Ninguna cifra es de un móvil real ni de un equipo con pantalla.** El equipo estaba
saturado durante las pasadas (carga media 24–46 con 16 núcleos), así que los tiempos de cuadro son
pesimistas y ruidosos. Fuente: los tres JSON versionados.

| | Escritorio, `alto` | Móvil emulado, `medio` |
|---|---|---|
| Modelo | `colibri_v2_rig_heroe.glb`, 29 690 triángulos, 1,13 MB | `colibri_v2_rig_movil.glb`, 6 862 triángulos, 0,33 MB |
| Llamadas de dibujo por cuadro | 5 (apertura) → 22 (cierre) | 5 → 22 |
| Triángulos por cuadro | 29 690 → 39 374 | 6 862 → 12 742 |
| Cuadro medio, por paso | 17,0–21,4 ms | 17,7–26,4 ms |
| Primer pintado con contenido | 680 ms | 672 ms |
| 3D listo | 2 673 ms | 2 827 ms |

- Calidad automática (`medidas/capturas.json`): escritorio se quedó en `alto`, móvil en `medio`,
  17,4–23,9 ms y 17,0–23,0 ms, con `descensos: []`. **El descenso automático de calidad queda sin
  demostrar**: ningún JSON del árbol lo registra. Solo hay un indicio fuera del árbol: el
  `capturas/capturas.json` del commit `50110b7` (sobrescrito después por la pasada con calidad
  fijada) anota dos descensos en escritorio, `alto` → `medio` → `bajo`, con el equipo saturado. Es
  una sola pasada, no reproducida a propósito, y no distingue una escena pesada de un equipo ocupado.
- 0 errores de consola, 0 avisos, 0 peticiones fuera de 127.0.0.1 en todas las pasadas.
- Probado y sin fallos: `--gpu`, `--medir`, `--movimiento-reducido`, `window.__irA` y `?estatico=1`
  (este último en GPU por software).

Reproducir:

```
node lab/l2-sitio/capturar.mjs --raiz lab --pagina 'l2-sitio/index.html?calidad=alto' --salida lab/l2-sitio/capturas --perfiles escritorio --pasos 0,0.2,0.4,0.6,0.8,1 --gpu --medir
node lab/l2-sitio/capturar.mjs --raiz lab --pagina 'l2-sitio/index.html?calidad=medio' --salida lab/l2-sitio/capturas-movil --perfiles movil --pasos 0,0.2,0.4,0.6,0.8,1 --gpu --medir
node lab/l2-sitio/capturar.mjs --raiz lab --pagina l2-sitio/index.html --salida lab/l2-sitio/medidas --perfiles escritorio,movil --pasos 0,0.2,0.4,0.6,0.8,1 --gpu --medir
```

## Límites y trucos declarados

1. **Las 6 capturas de móvil no están versionadas.** Salen a 1170×2532 y pesan 2,6 MB (con las de
   escritorio, 4,1 MB: el tope es 2 MB) y no tengo herramienta permitida para reducirlas. Están en
   disco en `capturas-movil/` (ignoradas por git). Sin ellas, la alternativa estática en móvil
   muestra solo el texto.
2. **Material N aproximado.** El GLB con rig no trae la malla del núcleo: el tentáculo es opaco,
   con el color del núcleo, media emisión y barniz. Juicio propio; no es el N de lookdev.
3. **La luz sigue a la cámara** (`luz.sigue_a_la_camara`): el entorno gira con ella para que haya
   reflejo en toda la vuelta. No es luz físicamente fija. El sentido del giro solo está comprobado
   a ojo.
4. **No hay clip de despegue**: es procedimental (1,5 s por tiempo, aleteo que acelera).
5. El antialias se decide al crear el contexto: si la calidad baja en marcha, no cambia.
6. Los fotogramas de la alternativa estática llevan el texto y el botón pintados dentro; el texto
   real sigue en el DOM, oculto a la vista.
7. No comprobado: lector de pantalla real, táctil real, Safari, Firefox, ni la página con scroll
   humano (solo con `__irA`). El recorrido intermedio lo he visto en fotogramas sueltos, no en
   movimiento.

## Para el orquestador

- **Copiar** al equipo donde se abra: los dos GLB con rig a `lab/l1-colibri/visor/modelos/`.
- **Reducir y versionar**, si se quiere la alternativa estática en móvil: `capturas-movil/*.png`
  (quitando entonces su línea de `.gitignore`).
- **Quitar** antes de fusionar, si no se quieren: `lab/l2-sitio/borrador/` y `medidas/*.png`
  (ya ignorados por git; solo ocupan disco).

## Lo que decide el fundador

1. **Dirección**: ¿sirve esta gramática (una sola toma que da la vuelta al colibrí y se cierra como
   empezó) o se quiere otra?
2. **Dirección**: en las paradas el colibrí se ve de espaldas. ¿Debe mirar el mundo (como ahora) o
   mostrarse de perfil o de frente, aunque deje de «guiar»?
3. **Marca**: el mensaje y los textos de los tres productos son provisionales; «TimeLiber» va en
   texto, sin logotipo.
4. **Alcance**: qué es cada mundo de verdad (hoy son marcadores abstractos) y si las relaciones
   deben significar algo más que un gesto artístico.
