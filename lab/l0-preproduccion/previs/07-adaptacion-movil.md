# 07 · Adaptación a móvil y pantalla vertical

Laboratorio 0, preparación conceptual (ES-0011). Marcas de procedencia como en el documento 01.

**Nada aquí es definitivo.** Los encuadres verticales están dibujados a partir de cálculo a mano (`05-storyboard.html`); no se han visto en un teléfono.

---

## 1. El problema, en una cifra

En three.js el campo de visión de la cámara es **vertical** [F6]. Si se mantiene el mismo valor al girar la pantalla, el campo horizontal se desploma:

| Lente | Campo horizontal en 16:9 | Campo horizontal en 9:16 con el mismo campo vertical |
|---|---|---|
| 35 mm (32,3° vertical) | 54,4° | 18,5° |

Con el mismo campo vertical, el ancho visible pasa a ser 81/256 del original (0,32), así que todo lo que se mide a lo ancho se multiplica por 256/81 ≈ 3,16: tanto el tamaño de un objeto como su distancia al centro del cuadro.

> Corrección de la ronda 2. La primera versión decía que un mundo del 24 % del ancho «pasaría a desbordar la pantalla». Es falso: pasa a ocupar el 76 % y cabe. Lo que sigue está rehecho con la cifra correcta.

Qué le pasa a cada plano horizontal si solo se gira la pantalla, sin tocar punto de mira ni campo vertical [cálculo con `trayectoria.py`]:

| Plano | Protagonista en 16:9 | En 9:16 sin tocar nada | ¿Aguanta? |
|---|---|---|---|
| P01 | Núcleo centrado, muy pequeño | Sigue centrado; los mundos A y C salen de cuadro | Sí, y más limpio |
| P02 | Mundo A, 24 % del ancho, centro a un tercio del borde izquierdo | 76 % del ancho, pero su centro cae en el borde: medio mundo fuera | No por posición; sí por tamaño si se recentra |
| P03 | Mundo B, 38 % del ancho, sobre el tercio izquierdo | 118 %: desborda | No |
| P04 | Fila de cinco piezas de borde a borde | Solo entran dos piezas | No |
| P05 | Núcleo centrado, 22 % del ancho | 70 % del ancho, centrado | Sí, justo |

Conclusiones, ya con la cifra correcta:

1. **El tamaño no es el problema general.** Solo P03 desborda. El problema general es la composición: todo protagonista colocado sobre un tercio lateral se va al borde. Hay que recentrar.
2. **Recentrar basta en P02 y P05**, pero deja al protagonista con el 70–76 % del ancho, sin sitio para el fondo ni para el núcleo como referencia. Se puede; no se elige (§3).
3. **P03 y P04 necesitan además otra lente o movimiento propio.**

**La versión vertical no es un recorte: es otro encuadre**, pero por composición más que por tamaño.

Ninguno de los dos referentes explica cómo resuelve esto. El artículo de Aether 1 solo menciona un ajuste del desplazamiento táctil y que mantiene 60 cuadros en un iPhone SE de 2020, sin método de medida; el de Crosswire no menciona móviles [F1][F2].

## 2. Qué se mantiene y qué cambia

| Se mantiene | Cambia |
|---|---|
| La curva de posición de la cámara | El punto de mira (pista `MIRA_V`) |
| Las anclas y el reparto de scroll | La lente (pista `LENTE_V`) |
| El protagonista de cada plano | Dónde cae el protagonista: centrado en vez de sobre un tercio lateral |
| El sentido de giro y de lectura | Dónde está el vacío: arriba y abajo en vez de a un lado |
| El estado de la escena en cada `u` | Qué elementos de fondo entran |

Mantener la curva es deliberado: una sola película, dos encuadres. Si en la animática un plano vertical no se sostiene, la alternativa es una segunda curva, y eso duplica el trabajo de verificación (documento 06).

## 3. Regla de partida: girar el sensor

Hay dos formas de pasar a vertical: mantener el campo vertical (el protagonista crece 3,16 veces a lo ancho) o girar el sensor (misma focal, encuadre girado 90°: el campo que era el ancho pasa a ser el alto, y el protagonista ocupa a lo ancho 1,78 veces más que en horizontal). **Se elige girar el sensor**, y no porque la otra no quepa, sino por dos motivos:

- Deja aire: en P02 el mundo ocupa el 42 % del ancho en lugar del 76 %, y el núcleo sigue en cuadro como referencia de dónde está la cámara.
- Es una regla única y fácil de comprobar: misma focal en los dos formatos, salvo excepción escrita.

| Plano | Horizontal | Vertical | Corrección respecto a la regla | Protagonista en cuadro |
|---|---|---|---|---|
| P01 | 24 mm | 24 mm | Ninguna | Sí. Los tres mundos caben; el más justo es A, junto al borde derecho (desde la ronda 3 C ya no toca el izquierdo) |
| P02 | 35 mm | 35 mm | El mundo pasa del tercio izquierdo al centro | Sí. Ocupa el 42 % del ancho |
| P03 | 40 mm | 35 mm | Se abre la lente para que el núcleo no salga; el mundo pasa al centro | Sí. Ocupa el 58 % del ancho (con 40 mm ocuparía el 67 % y el núcleo quedaría en el borde) |
| P04 | 24 mm | 24 mm | **Movimiento propio: paneo en tres tiempos** (§5) | Sí, en cada tiempo |
| P05 | 70 mm | 70 mm | Se sube un poco el punto de mira | Sí. Ocupa el 39 % del ancho |

Campo vertical que se entrega en cada caso: documento 06, §5.

## 4. Composición en vertical

El encuadre vertical tiene poco ancho y mucho alto. Las tres capas de profundidad se apilan:

```
┌───────────┐
│           │  vacío: aquí va el texto
│           │
│───────────│  horizonte
│  fondo    │
│  SUJETO   │  franja central
│           │
│ 1.er term.│  borde inferior
└───────────┘
```

Reglas [P]:

1. **Protagonista centrado en horizontal.** No hay ancho para tercios laterales.
2. **Protagonista por debajo del centro.** El vacío queda arriba, donde se lee primero y donde no lo tapa el pulgar.
3. **El primer término va abajo**, nunca a los lados.
4. **Margen lateral del 8 %** a cada lado del protagonista en el ancla, para que el giro no lo saque de cuadro en los fotogramas vecinos.
5. **El núcleo puede quedar cortado por el borde**, pero no desaparecer sin haberse visto salir.

## 5. P04 en vertical: paneo en tres tiempos

**El problema.** Desde el ancla de P04, el Mundo B queda 37,6° a la izquierda del eje y el Mundo C 25,1° a la derecha: 62,7° entre sus centros, y el campo horizontal de un 9:16 con 24 mm es de 45,7°. Para que entren solo los centros haría falta un campo vertical de unos 95°, y más para verlos enteros: inaceptable. Ningún encuadre fijo desde esa curva enseña origen, centro y destino a la vez. (Hasta la ronda 2 C estaba también a 37,6° y la cifra era de más de 110°; acercar C al centro reduce el problema, no lo quita.)

**La solución.** En vertical, el plano 4 no es un encuadre: es un movimiento. El punto de mira acompaña al relevo, y la relación se cuenta en tres tiempos sin salir del plano ni tocar la curva de posición:

| Tiempo | Fotograma (`u`) | Qué se ve | Posición en el cuadro (x de −1 a +1) |
|---|---|---|---|
| a · Salida | 380 (0,66) | Mundo B a la izquierda, núcleo a la derecha; las primeras piezas van de uno a otro | B −0,66 · núcleo +0,58 · piezas −0,36 y +0,12 |
| b · Paso (ancla) | 432 (0,75) | Núcleo centrado; cuatro piezas cruzan por debajo; por el borde derecho asoma el primer pilar de C | núcleo 0,00 · piezas −0,82, −0,26, +0,24, +0,91 · C desde +0,68 (cortado) |
| c · Llegada | 461 (0,80) | Núcleo a la izquierda; **pórtico C entero y de frente** del centro a la derecha; dos piezas ya en su hueco, la tercera llegando ante el sitio que le toca, dos más en camino | núcleo −0,77 · C de −0,19 a +0,72 (hueco de −0,02 a +0,54) · piezas encajadas +0,47 y +0,36 · la que llega +0,24 · en camino −0,16 y −0,61 |

Las posiciones salen de proyectar con `trayectoria.py` (secciones D y F de `verificar.py`), no de dibujo a mano.

**Qué cambió en la ronda 3 en el tercer tiempo.** En el primer fotograma real, C ocupaba el borde derecho cortado por el cuadro, como un cubo liso: no se reconocía el pórtico ni dónde encajaban las piezas. Se cambiaron tres cosas (documento 06, §3 y §4):

1. *La forma y la posición de C.* Pórtico delgado, con la cara hacia la cámara de este instante, y a 4,2 m del centro en lugar de 6.
2. *El recorrido de las piezas.* Rodean el extremo del pórtico, entran de frente y llenan el hueco de derecha a izquierda. La última encaja en el fotograma 492, por el lado del pórtico que más tarda en salir de cuadro.
3. *El punto de mira del fotograma 461.* Ahora cabe el pórtico entero con margen, **sin sacar al núcleo**: no hizo falta la excepción al criterio «protagonista en cuadro» que el encargo permitía.

Cuánto dura: el pórtico está entero dentro del cuadro del fotograma 461 al 480 (del 446 al 461 entra por la derecha; en el 492 su pilar derecho ya sale, con las cinco piezas y el hueco aún dentro). En pantalla mide algo menos de la mitad del ancho y un 17 % del alto: en la animática de 270 × 480, unos 123 × 84 px, con un hueco de 76 × 58 px y piezas de unos 15 px.

Por qué funciona como relato:

- En cada tiempo hay **dos términos de la relación en cuadro**, y el núcleo está en los tres: origen y centro, centro solo, centro y destino.
- El sentido es siempre de izquierda a derecha, igual que en horizontal. El paneo va en el mismo sentido que el giro de la cámara.
- La lente no cambia durante los tres tiempos (24 mm); solo se mueve el punto de mira.
- En el tercero se ve el destino como lo que es: un hueco que se llena.

Qué cuesta:

- Dos claves más en la pista `MIRA_V` (fotogramas 380 y 461). Nada más: misma curva, mismas anclas.
- En el respaldo sin movimiento, el plano 4 vertical son **tres imágenes** en lugar de una (a, b, c). El respaldo vertical pasa de cinco a siete imágenes.
- El paneo es el tramo donde la orientación cambia más deprisa: es donde más error de interpolación hay (0,012° entre muestras con datos sintéticos; ver documento 06, §6.2).

Qué queda por comprobar, y solo la animática vertical puede hacerlo: que alguien sin contexto, viendo solo el vertical, diga que algo pasa de un mundo a otro a través del centro. Si no, el siguiente recurso es una segunda curva para ese tramo.

## 5 bis. Otros problemas encontrados al dibujar

| Plano | Problema | Gravedad | Salida propuesta |
|---|---|---|---|
| P05 | No entra ningún mundo: el fondo es solo el horizonte | Media: la tercera capa queda débil | Aceptar, o bajar a 50 mm y comprobar si entra el borde de un mundo |
| P02 | El núcleo roza la esquina del Mundo A | Baja | Desplazar el punto de mira en el blockout |
| P03 | El Mundo C quedaba en tangencia sobre B (también en horizontal). Desde la ronda 3 se ve de canto y cae a la izquierda de la torre de B, encima de su base | Baja | Confirmar en el fotograma |
| P02 | Nuevo en la ronda 3: el Mundo C entra por el borde izquierdo y queda pegado al núcleo (también en horizontal) | Baja | Verlo en el fotograma; si molesta, desplazar el punto de mira |
| P01 | El Mundo C tocaba el borde izquierdo. Desde la ronda 3 queda dentro (x −0,74 a −0,40) | Resuelto | — |
| P05 | Nuevo en la ronda 3: al llegar, hacia el fotograma 540, el dintel de C cruza por delante del núcleo | Media | Verlo en la animática: cortinilla o estorbo |

## 6. Proporciones intermedias

Dos encuadres no cubren todas las pantallas. Propuesta de partida [P]:

| Proporción de la ventana (ancho / alto) | Encuadre |
|---|---|
| 1,2 o más (monitores, portátiles, tableta apaisada) | Horizontal |
| 0,8 o menos (teléfonos, tableta en vertical) | Vertical |
| Entre 0,8 y 1,2 (ventanas casi cuadradas, plegables abiertos) | Por decidir: mezclar las dos pistas o elegir la horizontal con la lente algo más abierta |

Proporciones que habría que revisar en la animática o en capturas: 16:9, 4:3, 1:1, 3:4, 9:16 y 9:19,5. Las dos últimas son las que importan en teléfono; los teléfonos actuales son más altos que 9:16 [M].

Girar el dispositivo a mitad del recorrido no debe perder la posición: `u` se conserva y solo cambian punto de mira y lente. WCAG 1.3.4 (Orientación, nivel AA) pide no restringir el contenido a una sola orientación salvo que sea esencial [F8, criterio no leído literalmente].

## 7. Scroll y gesto en móvil

| Tema | Propuesta [P] | Por qué |
|---|---|---|
| Longitud del recorrido | Las mismas 400 alturas de pantalla, a calibrar | En móvil cada gesto recorre más o menos una pantalla; cinco anclas son unos cuatro gestos |
| Altura de pantalla | Usar la unidad de altura estable, no la que cambia cuando aparece o se oculta la barra del navegador | Si la altura de referencia cambia a mitad del gesto, `u` salta y la cámara da un tirón [M: comportamiento de las unidades de ventana dinámicas; comprobar] |
| Descanso en anclas | Atracción suave, nunca salto forzado | Con el dedo es fácil pasarse; forzar el salto se siente como perder el control |
| Inercia | Dejar la del sistema; no reescribir el scroll | Aether 1 usa una biblioteca de scroll suavizado y tuvo que ajustar el modo táctil [F1]. Es una decisión de integración, fuera de L0 |
| Avance sin scroll | Botones de plano siguiente y anterior, visibles y enfocables | Operable por teclado y con una mano. Tamaño mínimo de objetivo 24 × 24 px (WCAG 2.5.8, nivel AA) [F8, criterio no leído literalmente] |

## 8. Menos movimiento, sin WebGL y equipos modestos

`prefers-reduced-motion` detecta que el usuario activó en su dispositivo la opción de minimizar el movimiento no esencial; sus valores son `no-preference` y `reduce` [F9].

| Situación | Qué ve el visitante |
|---|---|
| `prefers-reduced-motion: reduce` | Los encuadres fijos del formato que corresponda (cinco en horizontal, siete en vertical), con el mismo texto. Sin recorrido de cámara ni piezas en movimiento |
| Sin WebGL o fallo al cargar | Lo mismo |
| Equipo modesto | Por decidir en los laboratorios de integración. L0 solo aporta un dato: la escena cabe en una geometría instanciada y cinco objetos |

Consecuencia para el diseño: **las imágenes fijas tienen que contar la historia solas**. Es la misma prueba que la del storyboard. Por eso el plano 4 vertical lleva sus tres tiempos como tres imágenes (§5).

El respaldo va a `respaldo/` del paquete artístico: doce imágenes, cinco en horizontal y siete en vertical. `animatica.py` ya las genera en `planos/` a baja resolución.

## 9. Criterio de aceptación de la versión vertical

Del encargo del laboratorio: «la versión vertical mantiene al protagonista en cuadro». Se concreta así [P]:

1. En cada ancla, el protagonista está entero dentro del cuadro con el margen de la regla 4.
2. En todo el intervalo de cada plano, no solo en el ancla, al menos el 80 % del protagonista está en cuadro.
3. La ficha de comprobación del documento 02 se rellena también para las siete capturas verticales.
4. Un revisor que solo ve la animática vertical describe lo mismo que uno que solo ve la horizontal.

Estado frente a estos criterios:

- **Criterio 1:** `verificar.py` (sección D) proyecta el centro de cada protagonista en cada ancla y apoyo y exige que caiga dentro del margen. Con la fórmula actual pasa en los doce encuadres. Comprueba centros, no contornos: que el protagonista esté *entero* lo dirán los fotogramas de `planos/`. La excepción es la llegada a C (fotograma 461): ahí la sección F sí comprueba el contorno, con la cámara exportada: los ocho vértices de la caja de C, las esquinas del hueco, la pieza que llega y su sitio.
- **Criterios 2 y 4:** necesitan la animática; `animatica.py` la genera.
- **Criterio 3:** pendiente del revisor.

## Fuentes

Claves del documento 01: **F1** Aether 1, **F2** Crosswire, **F6** código fuente de three.js, **F8** WCAG 2.2 (lectura parcial: nombres y niveles de los criterios citados vienen de un resumen automático y hay que comprobarlos), **F9** MDN `prefers-reduced-motion`.
