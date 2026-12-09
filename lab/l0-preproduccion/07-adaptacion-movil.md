# 07 · Adaptación a móvil y pantalla vertical

Laboratorio 0, preparación conceptual (ES-0011). Marcas de procedencia como en el documento 01.

**Nada aquí es definitivo.** Los encuadres verticales están dibujados a partir de cálculo a mano (`05-storyboard.html`); no se han visto en un teléfono.

---

## 1. El problema, en una cifra

En three.js el campo de visión de la cámara es **vertical** [F6]. Si se mantiene el mismo valor al girar la pantalla, el campo horizontal se desploma:

| Lente | Campo horizontal en 16:9 | Campo horizontal en 9:16 con el mismo campo vertical |
|---|---|---|
| 35 mm (32,3° vertical) | 54,4° | 18,5° |

Es decir, sin hacer nada el encuadre vertical enseña un tercio de lo que enseña el horizontal a lo ancho. Un mundo que ocupaba el 24 % del ancho pasaría a desbordar la pantalla. **La versión vertical no es un recorte: es otro encuadre.**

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

Misma focal, encuadre girado 90°: el campo que en horizontal era el ancho pasa a ser el alto. A partir de ahí se corrige plano a plano.

| Plano | Horizontal | Vertical | Corrección respecto a la regla | Protagonista en cuadro |
|---|---|---|---|---|
| P01 | 24 mm | 24 mm | Ninguna | Sí. Los tres mundos caben por poco; C toca el borde |
| P02 | 35 mm | 35 mm | El mundo pasa del tercio izquierdo al centro | Sí. Ocupa el 42 % del ancho |
| P03 | 40 mm | 35 mm | Se abre la lente; el mundo pasa al centro | Sí. Ocupa el 58 % del ancho |
| P04 | 24 mm | 24 mm | Se sube el punto de mira | Parcial: se ven cuatro de las cinco piezas y ningún mundo de origen o destino |
| P05 | 70 mm | 70 mm | Se sube un poco el punto de mira | Sí. Es el plano que mejor se adapta |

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

## 5. Problemas encontrados al dibujar

| Plano | Problema | Gravedad | Salida propuesta |
|---|---|---|---|
| P04 | No caben B y C. Se ve una fila que pasa bajo el núcleo de izquierda a derecha, pero no de dónde viene ni adónde va | Alta: es el plano que cuenta la relación | Confiar en el movimiento: el visitante ve salir la fila de B antes del ancla y llegar a C después. Solo se puede juzgar con la animática. Si no basta: paneo explícito que siga a la fila, o segunda curva para este tramo |
| P05 | No entra ningún mundo: el fondo es solo el horizonte | Media: la tercera capa queda débil | Aceptar, o bajar a 50 mm y comprobar si entra el borde de un mundo |
| P02 | El núcleo roza la esquina del Mundo A | Baja | Desplazar el punto de mira en el blockout |
| P03 | El Mundo C queda en tangencia sobre B (también en horizontal) | Baja | Igual |
| P01 | El Mundo C toca el borde izquierdo | Baja | Aceptar: está apagado y cortarlo ayuda a que no compita |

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
| `prefers-reduced-motion: reduce` | Los cinco encuadres fijos del formato que corresponda, con el mismo texto. Sin recorrido de cámara ni piezas en movimiento |
| Sin WebGL o fallo al cargar | Lo mismo |
| Equipo modesto | Por decidir en los laboratorios de integración. L0 solo aporta un dato: la escena cabe en una geometría instanciada y cinco objetos |

Consecuencia para el diseño: **las cinco imágenes fijas tienen que contar la historia solas**. Es la misma prueba que la del storyboard. El plano P04 vertical es el que peor la pasa (§5).

El respaldo va a `respaldo/` del paquete artístico: diez imágenes, cinco por formato.

## 9. Criterio de aceptación de la versión vertical

Del encargo del laboratorio: «la versión vertical mantiene al protagonista en cuadro». Se concreta así [P]:

1. En cada ancla, el protagonista está entero dentro del cuadro con el margen de la regla 4.
2. En todo el intervalo de cada plano, no solo en el ancla, al menos el 80 % del protagonista está en cuadro.
3. La ficha de comprobación del documento 02 se rellena también para las cinco capturas verticales.
4. Un revisor que solo ve la animática vertical describe lo mismo que uno que solo ve la horizontal.

Estado actual frente a estos criterios, según el dibujo: P01, P02, P03 y P05 cumplirían el 1; P04 no (el protagonista es la fila y entra parcialmente). El 2 y el 4 no se pueden evaluar sin animática.

## Fuentes

Claves del documento 01: **F1** Aether 1, **F2** Crosswire, **F6** código fuente de three.js, **F8** WCAG 2.2 (lectura parcial: nombres y niveles de los criterios citados vienen de un resumen automático y hay que comprobarlos), **F9** MDN `prefers-reduced-motion`.
