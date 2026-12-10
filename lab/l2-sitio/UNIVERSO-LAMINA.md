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

Ronda 1 de revisión:

- **Dos descensos seguidos.** El segundo montaje soltaba los relevos antes de que existiera su
  sustituto y el plano volvía a vaciarse. Ahora un relevo solo se suelta cuando su sustituto está
  listo (o al cambiar de formato o de preferencia de movimiento, porque el camino es otro);
  también el haz de cierre.
- **Coste de la cúpula y de las cintas.** Three dibuja lo transparente de doble cara en dos
  pasadas. Las dos piezas llevan ahora `forceSinglePass`: la mezcla es aditiva (no depende del
  orden) y el sombreador distingue la cara, así que una pasada da la misma imagen. Las cifras de
  `info()` (1 llamada, triángulos contados una vez) pasan a ser las reales por construcción; hay
  que contrastarlas con `renderer_info` en las capturas. Los filamentos del módulo de relaciones
  (ajeno, doble cara) siguen en dos pasadas, igual que en la ruta por defecto.
- **Ruta por defecto.** Esta corrección de la transición **afecta a la ruta por defecto por
  diseño**: el fallo estaba ahí. Lo que no hace es crear nada de antemano: el mapa de relevos
  nace con el primer relevo, la lista de ensayo solo con `?descenso=`, y sin `?universo=` no se
  crean objetos de paleta ni de ajustes al montar relaciones.

Ronda 2 de revisión:

- **Relevo que deja de verse.** Con descensos durante el cierre, si el visitante retrocedía antes
  de que se montaran los tres sustitutos, el haz de cierre conservado quedaba invisible y sin
  liberar (su sustituto no se crea mientras el avance no vuelva a pedir los tres mundos). Ahora
  un relevo se libera en cuanto deja de verse, sin esperar al sustituto. Vale igual para los
  mundos: el relevo de un mundo (con su cúpula y su filamento de parada) se suelta cuando ni el
  mundo ni su filamento están en cuadro; antes esperaba a que el mundo dejara de estar pedido, y
  si el sustituto fallaba al montarse se quedaba para siempre.

Ronda 3 de revisión: las rondas 1 y 2 oscilaban entre liberar tarde (retención) y liberar pronto
(plano vacío si se vuelve a avanzar con el montaje pendiente). Queda una **regla única**, que
sustituye a lo dicho arriba sobre cuándo se suelta un relevo y vale igual para el mundo con su
cúpula, el filamento de parada y el filamento de cierre:

> Un relevo se conserva, aunque esté invisible, mientras haya algún montaje pendiente o en curso
> (de la escena o de un mundo); si vuelve a hacer falta antes de que exista su sustituto, se
> vuelve a mostrar. Se libera en exactamente dos momentos: (a) cuando su sustituto queda montado,
> o (b) cuando la cola de montajes queda vacía y el relevo no es visible.

La retención dura como mucho lo que duren los montajes y nunca hay plano vacío mientras exista
relevo. Se decide en un único punto, `soltarRelevosCumplidos()` en `pelicula.js`, una vez por
cuadro y después de pedir los montajes de ese cuadro. Aparte solo se sueltan todos de golpe al
cambiar de formato o de preferencia de movimiento, porque el camino es otro. Cada montaje que
termina (bien o mal) pide un cuadro más, para que la regla se aplique con la cola al día.

Ronda 4 de revisión: **tercer caso de la regla**, cuando el montaje de un sustituto falla
(`alFallarMontaje()` en `pelicula.js`):

> (c) Si el montaje del sustituto falla, el relevo se asciende a titular: vuelve a ser el mundo
> vigente, con su cúpula y su filamento de parada en el nivel anterior, sale del mapa de relevos y
> queda «listo». No hay relevo retenido ni plano vacío, y el siguiente cambio de nivel o de
> formato lo reintenta con normalidad.

- Sin relevo que ascender, la entrada se borra y el montaje perezoso de siempre lo reintenta.
  **Añadido propio**: tras 3 fallos seguidos queda «fallido» hasta el siguiente cambio de nivel o
  de formato; sin ese tope, un fallo permanente lanzaría un montaje por cuadro.
- Filamento de cierre: si con el ascenso vuelven a estar los tres mundos, se crea el nuevo; si
  crearlo falla, o si un mundo queda «fallido» y ya no habrá sustituto, el de cierre conservado
  asciende igual.
- El fallo se avisa una vez por mundo con `console.warn` (ya no con `console.error`) y queda en
  `__medidas.mundos.<id>`: `estado`, `nivel`, `ascendido_tras_fallo` y `fallos_de_montaje`.
- Ensayo: `?fallo=<id>` hace fallar el montaje de ese mundo después de un descenso. Solo se lee
  junto a `?descenso=`.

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
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina&calidad=alto&descenso=0.45,0.46" --salida lab/l2-sitio/borrador --perfiles escritorio,movil --pasos 0.4,0.5,1 --espera-ms 900 --etiqueta descenso-doble --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?calidad=alto&descenso=0.95,0.96" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 0.8,1 --espera-ms 900 --etiqueta descenso-cierre --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina&calidad=alto&descenso=0.95,0.96" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 1,0.5,1 --espera-ms 900 --etiqueta descenso-retroceso --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?universo=lamina&calidad=alto&descenso=0.39&fallo=gastro" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 0.3,0.4,1 --espera-ms 900 --etiqueta fallo-con-relevo --gpu --medir
CAPTURA: node lab/l2-sitio/capturar.mjs --raiz lab --pagina "l2-sitio/index.html?calidad=alto&descenso=0.05&fallo=gastro" --salida lab/l2-sitio/borrador --perfiles escritorio --pasos 0.1,0.4 --espera-ms 900 --etiqueta fallo-sin-relevo --gpu --medir
```

`fallo-con-relevo`: Gastro está en cuadro cuando llega el descenso y su sustituto falla. En
p 0,4 debe verse Gastro con su cúpula y su filamento; en `__medidas.mundos.gastro`,
`ascendido_tras_fallo: true`, `nivel: "alto"` (la escena ya está en `medio`) y
`fallos_de_montaje: 1`; un aviso de consola, 0 errores. En p 1, los tres mundos y el haz de
cierre. `fallo-sin-relevo`: el descenso llega antes de que Gastro exista; en p 0,4 Gastro no
se ve, `estado: "fallido"`, `fallos_de_montaje: 3`, un solo aviso y 0 errores.

`descenso-retroceso` va al cierre, baja dos niveles, retrocede a p 0,5 y vuelve (el guion
respeta el orden de `--pasos`; el segundo p 1 sobrescribe el PNG del primero, el JSON guarda los
tres). Comprueba que retroceder y volver tras los descensos no da errores y que `geometrias` en
`renderer_info` no crece entre el primer p 1 y el último. **No reproduce el caso exacto de la
ronda 2**: `__irA` espera a que terminen los montajes antes de devolver el control, así que el
guion nunca retrocede con los sustitutos a medio montar. Eso solo se ejercita a mano:
desplazar hasta el final con `?descenso=0.95,0.96` y subir enseguida.

Qué mirar: 0 errores y 0 peticiones externas en todas; en las de `descenso`, dos entradas en
`descensos`, nivel final `bajo`, y en p 0,5 Gastro y Travel en cuadro (no un plano vacío). En
`descenso-doble` los dos descensos caen en cuadros consecutivos, con el primer montaje aún en
marcha; en `descenso-cierre`, con los tres mundos y el haz de cierre en cuadro. Coste: en
`lamina` p 0,4 frente a `defecto` p 0,4, `renderer_info` debe subir 3 llamadas (cintas,
destellos, cúpula) y 2 976 + 784 triángulos en `alto`. El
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
