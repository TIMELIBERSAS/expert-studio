# ES-0039 · Variante «universo de la lámina»

Rama `feat/ES-0039-l2-universo-lamina`, apilada sobre el PR #29. Solo se escribió en
`lab/l2-sitio/`. Sin dependencias nuevas. **Nada de esto se ha ejecutado**: en este encargo no
había permiso para lanzar node, así que ni la variante ni el arreglo del cambio de nivel se han
visto en pantalla ni han pasado `node --check`. Las órdenes para comprobarlo están abajo.

## Cómo se activa

`http://127.0.0.1:8141/l2-sitio/?universo=lamina`. Sin el parámetro la página es la de siempre:
`universo-lamina.js` no se descarga y el bloque `universos` de `escena.json` no se lee.

| Pieza | Qué hace | Dónde se ajusta |
|---|---|---|
| Fondo | Azul noche `#05071c` (fondo y niebla) | `universos.lamina.fondo` |
| Cintas | Bandas violeta y azul lejos del recorrido, con un hilo fino dentro; se apagan cerca de la cámara | `…cintas` |
| Destellos | Puntos ámbar que laten despacio | `…destellos` |
| Polvo y relaciones | El módulo de relaciones de siempre, con paleta violeta y filamentos más finos. El lima no se toca | `…polvo`, `…relaciones` |
| Cúpula de Gastro | Esfera de falso cristal de radio 9,5 alrededor del mundo actual | `…cupulas.gastro` |

La cúpula es **falso cristal, sin refracción**: fresnel frío, filo luminoso violeta, un reflejo
procedural (dos luces fijas respecto a la cámara; no muestrea el entorno real) y un velo ámbar que
hace de interior cálido y se templa al llegar el colibrí. Al cruzarla se apaga y vuelve, y desde
dentro tiñe de ámbar todo el plano. En `bajo`: una sola capa, sin reflejo, 520 triángulos, y
desde dentro no se dibuja. El mundo de Gastro no se editó: sus colores propios siguen dentro.

## Cambio de nivel en mitad de una transición (reserva de Codex en el PR #29)

No se pudo ejecutar; lo que sigue sale de leer `pelicula.js`. Había cuatro fallos y están
corregidos:

1. **El plano se vaciaba.** Al bajar de nivel se liberaban mundos y filamentos y se volvían a
   montar: lo que estaba en cuadro desaparecía mientras tanto. Ahora lo visible se queda como
   relevo hasta que su sustituto está listo.
2. **La transición se cortaba.** El montaje terminaba con un salto al avance final. Ahora, si
   solo cambia la calidad, el avance sigue suavizándose.
3. **El colibrí volvía a despegar** en pleno vuelo al cambiar de GLB (alto → medio). El nuevo
   hereda la fase de vuelo (`colibri.js`, una línea).
4. **Descensos encadenados y montajes repetidos.** El tirón del propio montaje contaba como
   cuadros lentos, y un cambio de formato durante un montaje encolaba uno por cuadro. Ahora la
   vigilancia se detiene mientras se monta y las peticiones en espera se funden en una.

Para ejercitarlo hay un parámetro de ensayo: `?descenso=0.45,0.65` baja un nivel al pasar por
cada avance (queda anotado en `__medidas.calidad.descensos` con motivo «ensayo»).

## Comprobaciones y capturas pendientes (las lanza el orquestador)

Desde la raíz del repositorio. Las cuatro primeras son las capturas pareadas del entregable
(apertura, Gastro y conjunto; calidad automática: `alto` en escritorio, `medio` en móvil emulado).

```
ORDEN: node --check lab/l2-sitio/universo-lamina.js
ORDEN: node --check lab/l2-sitio/pelicula.js
ORDEN: node --check lab/l2-sitio/arranque.js
ORDEN: node --check lab/l2-sitio/colibri.js
ORDEN: node --check lab/l2-sitio/polvo.js
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html" --salida lab/l2-sitio/capturas-universo --perfiles escritorio,movil --pasos 0,0.4,1 --espera-ms 900 --etiqueta defecto --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina" --salida lab/l2-sitio/capturas-universo --perfiles escritorio,movil --pasos 0,0.4,1 --espera-ms 900 --etiqueta lamina --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina&calidad=bajo" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0.4,0.5 --espera-ms 900 --etiqueta lamina-bajo --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina&calidad=alto" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 0.3,0.5 --espera-ms 900 --etiqueta lamina-dentro --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?calidad=alto&descenso=0.45,0.65" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 0.4,0.5,0.7,1 --espera-ms 900 --etiqueta descenso --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina&calidad=alto&descenso=0.45,0.65" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0.4,0.5,0.7,1 --espera-ms 900 --etiqueta descenso-lamina --gpu --medir
```

Qué mirar: 0 errores y 0 peticiones externas en todas; en las de `descenso`, dos entradas en
`descensos`, nivel final `bajo`, y en p 0,5 Gastro y Travel en cuadro (no un plano vacío). El
guion salta a cada paso, así que **no demuestra la suavidad del relevo**: eso solo se ve
desplazando a mano con `?descenso=` puesto. Las capturas de móvil salen a 1170×2532: las doce de
`capturas-universo/` no cabrán en el tope de 2 MB sin reducir además de pasar a paleta.

## Qué gana y qué pierde cada gramática

Juicio de diseño, sin haber visto la variante dibujada; hay que confirmarlo con las capturas.
**Formas de luz (lo actual)**: cada mundo tiene silueta propia y se reconoce de lejos, el colibrí
lo atraviesa sin frontera y casi todo el coste es geometría del mundo; a cambio el conjunto es
frío y monocromo, los tres acentos cálidos se pierden a distancia y nada dice «esto es un lugar».
**Cúpulas de cristal (la lámina)**: el contraste universo frío / interior cálido se lee de un
vistazo, la burbuja da escala y un «dentro» claro, y el cierre ganaría tres focos cálidos; a
cambio las tres siluetas se igualan en una esfera (se distinguirían solo por el interior), el
cristal compite con el colibrí por el brillo, y los mundos actuales no son escenas cálidas con
arquitectura: aquí el ámbar lo pone el cristal, no el contenido, así que para que la lámina sea
verdad habría que rehacer los interiores. **Coste añadido** (por construcción, no medido): la
cúpula es 1 llamada de dibujo y 2 976 triángulos en `alto`, 1 344 en `medio` y 520 en `bajo`; el
ambiente son 2 llamadas más (784 / 560 / 336 triángulos de cintas y 70 / 44 / 20 puntos). El
coste real es de relleno: dos capas aditivas que en la parada cubren buena parte de la pantalla
(una en `bajo`). Aún no hay tiempos de cuadro, y cuando salgan de las órdenes de arriba no serán
fiables: el equipo está compartido y en pasadas anteriores estaba saturado.
