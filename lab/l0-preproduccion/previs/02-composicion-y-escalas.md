# 02 · Composición y escalas

Laboratorio 0, preparación conceptual (ES-0011). Reglas de encuadre derivadas de `docs/DIRECCION-ARTISTICA-CINEMATOGRAFICA.md`. Marcas de procedencia como en el documento 01: **[P]** propuesta propia, **[M]** de memoria sin verificar.

**Nada aquí es definitivo.** Los umbrales numéricos son propuestas para que dos revisores lleguen al mismo veredicto; se calibran con la primera animática.

---

## 1. De principio a regla

La dirección artística exige que cada principio se compruebe en una imagen. Esta tabla convierte cada uno en una regla de encuadre y en una prueba que se hace sobre **una captura**, sin contexto.

| Principio de la dirección | Regla de encuadre [P] | Prueba sobre una imagen [P] |
|---|---|---|
| Un protagonista por escena | Un solo elemento a plena luz; el resto por debajo de la mitad de su claridad | Se enseña la captura 3 segundos a alguien que no leyó el guion y nombra al protagonista. Dos personas dan el mismo nombre |
| Espacio negativo | Al menos el 50 % del encuadre sin elementos reconocibles, en una sola zona continua | Rejilla de 6 × 4 sobre la captura: al menos 12 de 24 celdas vacías y contiguas. Una celda cuenta como ocupada si un elemento cubre más de una cuarta parte |
| Profundidad en tres capas | Primer término, sujeto y fondo, separados por tamaño, claridad y nitidez | El revisor señala un elemento en cada capa; ninguno pertenece a dos |
| Iluminación selectiva | El protagonista es lo más claro o lo más contrastado del cuadro | Captura en escala de grises y entornando los ojos: la mancha que sobrevive es el protagonista |
| Minimalismo cinematográfico | Cada elemento visible cumple una función escrita en la tabla de planos | Se tapa cada elemento por turno: si el plano se entiende igual, sobra |
| Continuidad espacial | El núcleo se ve o acaba de salir por un borde concreto | Con dos capturas consecutivas, el revisor dibuja en planta dónde está la cámara en cada una |
| Mundos diferenciados | Cada mundo tiene una silueta propia; todos comparten módulo y suelo | Siluetas en negro sobre blanco, sin etiqueta: se distinguen; puestas juntas, se ven de la misma familia |
| Relaciones significativas | Solo se dibuja una conexión si corresponde a una relación real | Cada línea o trayecto visible tiene una frase que lo justifica en el documento 03 |
| Azul profundo y lima como acento | El lima ocupa una superficie mínima y nunca es fondo | Se mide la superficie del acento: no supera el 2 % del encuadre (umbral provisional). **El tono exacto no se decide aquí** |
| El tiempo, sutil | Ningún signo gráfico de tiempo | Búsqueda visual de relojes, agujas, calendarios, arena, cuentas atrás: cero |
| Materiales sofisticados | Fuera de L0 (cajas grises) | No se evalúa en este laboratorio |

Orden de comprobación: primero la escala de grises (protagonista y luz), luego la rejilla (espacio negativo), luego las capas. Si falla la primera, no se sigue.

## 2. Un protagonista

Reglas [P]:

1. **Uno a plena luz.** En cada punto del recorrido, también entre anclas, hay exactamente un elemento con la luz principal. En los relevos, el cruce ocurre con ambos por debajo de la mitad.
2. **Los demás no desaparecen: se apagan.** Los mundos que no protagonizan siguen en su sitio como siluetas. Eso sostiene la continuidad espacial sin competir.
3. **El protagonista no va al centro**, salvo en apertura y cierre, que riman entre sí. En los demás se coloca sobre una línea de tercios [M: la regla de los tercios es una convención de composición, no una ley; aquí se usa como punto de partida medible].
4. **Aire hacia donde avanza la cámara.** La cámara orbita hacia su derecha; el protagonista se coloca en el tercio izquierdo y el vacío queda a la derecha. El vacío anuncia hacia dónde vamos.
5. **Tamaño por escala, no por objeto.** El núcleo no crece nunca. Si se ve más grande es porque la cámara está más cerca. Un sistema que se infla para parecer importante es un cliché; uno al que te acercas, no.

Caso límite reconocido: el plano de la relación (P04) tiene varios candidatos a protagonista (dos mundos, el núcleo y las piezas que viajan). La regla 1 lo resuelve con luz: solo la fila de piezas está encendida; los mundos quedan cortados por los bordes. Una fila cuenta como un protagonista si se lee como una sola figura. Es el plano con más riesgo de fallar la prueba (riesgo R2 del documento 08).

## 3. Espacio negativo

- El vacío es **una zona, no varias**. Muchos huecos pequeños entre objetos no cuentan.
- El vacío tiene **función**: es donde irá el texto de la página en la integración (fuera de alcance de L0) y es el lugar hacia donde se mueve la cámara. En el storyboard se marca como zona reservada.
- El suelo es parte del vacío mientras no tenga elementos reconocibles. Un suelo con rejilla, brillo o reflejos marcados deja de contar.
- En el plano final, el vacío es el contenido: el suelo despejado es lo que el sistema devuelve. Ver documento 03.

Umbrales propuestos [P]: mínimo 50 % en todos los planos; 65 % o más en apertura y cierre.

## 4. Profundidad en tres capas

| Capa | Qué contiene en L0 | Cómo se separa [P] |
|---|---|---|
| Primer término | Piezas sueltas sobre el suelo, cerca de la cámara | Oscuras, sin luz propia, desenfocadas, pegadas al borde inferior o lateral. Nunca cruzan el centro |
| Sujeto | El protagonista del plano | A plena luz y nítido |
| Fondo | El núcleo cuando no protagoniza, los mundos apagados y el horizonte | Claridad baja, contraste bajo, más pequeño |

Reglas [P]:

1. Las tres capas se distinguen **sin color**, solo por claridad y tamaño. La nitidez ayuda pero no puede ser la única diferencia (en el navegador la profundidad de campo será, como mucho, simulada; Aether 1 la falsea y no depende del foco, según `docs/CREATIVE-ENGINEERING.md` §1).
2. El primer término ocupa como máximo el 10 % del encuadre. Es un marco, no un obstáculo.
3. El primer término se mueve más rápido que el sujeto al orbitar: esa diferencia de velocidad es la principal pista de profundidad y es gratis.
4. Separación mínima entre capas: 3 m en la escena. Es una estimación de partida, no una medida: con las lentes largas las capas cercanas entre sí tienden a leerse como una sola, y el valor se ajusta en el blockout.

## 5. Iluminación selectiva (a nivel de intención)

Los materiales y la luz definitivos son de `lookdev-artist`. En L0 solo se fija la jerarquía [P]:

| Nivel | Claridad relativa | Quién |
|---|---|---|
| 1 | 100 % | El protagonista del plano |
| 2 | 35–50 % | El núcleo cuando no protagoniza |
| 3 | 15–25 % | Mundos apagados, primer término |
| 4 | 5–10 % | Suelo y fondo |

En el storyboard estos niveles se dibujan con cuatro grises y además con trama y grosor de contorno, para que la jerarquía se lea sin depender del tono.

Advertencia tomada del referente: Crosswire descartó la iluminación por entorno porque una rotación leve con el scroll cambiaba el aspecto drásticamente (`docs/CREATIVE-ENGINEERING.md` §1). Con una cámara que orbita 300°, la jerarquía de luz debe ser estable desde cualquier ángulo. Esto condiciona al lookdev y se anota en la lista de recursos.

## 6. Tabla de escalas

Medidas de la geometría provisional (metros). Todas son propuestas para el blockout.

| Elemento | Medidas | Nota |
|---|---|---|
| Suelo | Plano, radio útil 20 m | Sin rejilla visible |
| Núcleo | 1,0 m de alto, centro a 1,0 m del suelo | No cambia de tamaño |
| Mundo (cada uno) | Cabe en 2,4 m de ancho × 1,6 m de alto | Tres siluetas distintas con el mismo módulo |
| Pieza | Cubo de 0,2 a 0,3 m | Unas 12 por mundo; es el módulo común |
| Radio de los mundos | 6 m desde el centro | |
| Cámara | De 18 m a 7 m del centro; de 4,2 m a 1,4 m de altura | Documento 06 |

Fracción del encuadre que ocupa el protagonista en cada ancla, calculada a mano con trigonometría y **sin comprobar en un blockout**:

| Plano | Distancia cámara–protagonista | Focal (16:9) | Alto visible a esa distancia | Protagonista / alto | Escala |
|---|---|---|---|---|---|
| P01 | 18,3 m | 24 mm | 15,4 m | 6 % | Gran plano general |
| P02 | 9,9 m | 35 mm | 5,7 m | 28 % | Plano general |
| P03 | 7,1 m | 40 mm | 3,6 m | 44 % | Plano entero |
| P04 | 8,4 a 9,3 m (a las piezas) | 24 mm | 7,5 m | 4 % cada pieza; la fila cruza todo el ancho | Plano general |
| P05 | 7,0 m | 70 mm | 2,0 m | 49 % | Plano entero |

Lectura: la progresión 6 → 28 → 44 % acerca al visitante; P04 abre para enseñar la relación; P05 vuelve a cerrar sobre el núcleo. La misma pieza de 1 m pasa del 6 % al 49 % del encuadre sin cambiar de tamaño.

## 7. Ficha de comprobación por imagen

Para cada captura de ancla, horizontal y vertical, el revisor rellena:

```
Plano: ____   Formato: H / V
1. Protagonista nombrado sin dudar (sí/no): ____  ¿Cuál?: ____
2. En grises, lo más claro o contrastado es el protagonista (sí/no): ____
3. Celdas vacías contiguas de 24: ____  (mínimo 12)
4. Primer término / sujeto / fondo señalados (sí/no): ____
5. El núcleo se ve o se sabe por dónde salió (sí/no): ____
6. Elemento que sobra, si hay: ____
7. Signo gráfico de tiempo o texto cliché (debe ser no): ____
Veredicto: aprueba / devuelve — motivo: ____
```

Un «no» en 1, 2 o 7 devuelve el plano. El resto se anota y se decide en conjunto.
