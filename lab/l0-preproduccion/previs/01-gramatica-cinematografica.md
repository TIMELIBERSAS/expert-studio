# 01 · Gramática cinematográfica para una película gobernada por scroll

Laboratorio 0, preparación conceptual (ES-0011). Autor: `cinematic-designer`, bajo `docs/DIRECCION-ARTISTICA-CINEMATOGRAFICA.md`.

**Nada aquí es definitivo.** El tema es sintético («un sistema que libera tiempo a negocios pequeños», mundos diferenciados por vertical). No es la maqueta corporativa ni la decide: esa la valida el fundador.

Cómo leer las marcas de procedencia:

- **[F n]** dato leído en la fuente n durante esta sesión (lista al final).
- **[M]** conocimiento de oficio citado de memoria, **no verificado en esta sesión**. Se indica la obra donde habría que comprobarlo.
- **[P]** propuesta propia de este laboratorio. No es un hecho: es una decisión de diseño por validar.

---

## 1. Qué cambia cuando el montaje lo gobierna el visitante

En cine el director controla el tiempo. Aquí el visitante controla el avance, la velocidad, las pausas y el retroceso. Tres consecuencias [P]:

1. **Todo plano debe aguantar parado.** El visitante se detiene donde quiere. Cada punto del recorrido es un fotograma posible, no solo las anclas.
2. **Todo plano debe aguantar al revés.** Al subir con el scroll la película se reproduce hacia atrás. Nada puede depender de una causa que solo se entiende hacia adelante.
3. **La duración no es tiempo, es distancia.** Un plano «largo» es un tramo largo de scroll. El ritmo se diseña en distancia y se comprueba con una animática a velocidad de referencia.

## 2. Escalas de plano

La escala depende de dos cosas: la distancia de la cámara al sujeto y la longitud focal [F4]. Las escalas clásicas se definen sobre el cuerpo humano [F4]; aquí el protagonista es un objeto o un mundo, así que se traducen a **fracción del alto del encuadre que ocupa el protagonista** [P].

| Escala | Definición de la fuente [F4] | Traducción a esta película [P] | Para qué sirve [P] |
|---|---|---|---|
| Gran plano general | «epic views and panoramas» | Protagonista ≤ 10 % del alto | Situar: dónde estamos, qué tamaño tiene el espacio |
| Plano general | «shows the environment around the subjects»; suele ser plano de situación | 10–35 % | Presentar un mundo entero con su entorno |
| Plano entero | El sujeto cabe completo, justo | 35–60 % | Presentar un objeto completo |
| Plano medio | El encuadre corta cerca de la cintura | 60–100 %, se ve una parte que representa al todo | Mostrar cómo funciona algo |
| Primer plano | Se ve la línea de los hombros | El protagonista desborda el encuadre | Materia y detalle |
| Plano detalle | Encuadre de barbilla a frente | Un rasgo llena el encuadre | Reservado: no se usa en L0 |

Regla de uso [P]: una película de tres a cinco planos no admite más de **tres escalas distintas**. La progresión de L0 es de lejos a cerca (general → entero), con un solo retroceso a plano general en el plano de la relación.

## 3. Lentes y su efecto

### 3.1 Lo que hace la lente y lo que hace la distancia

- La distorsión de perspectiva tiene dos formas: de extensión (gran angular) y de compresión (teleobjetivo). En la primera, lo cercano a la lente se ve anormalmente grande frente a lo lejano; en la segunda, los objetos lejanos parecen de tamaño similar y las distancias se aplastan [F5].
- **La causa es la distancia, no la lente**: «linear perspective changes are caused by distance, not by the lens per se»; dos tomas desde la misma distancia tienen la misma geometría de perspectiva con cualquier lente [F5]. La lente solo decide cuánto de esa vista se recorta.

Consecuencia práctica [P]: la sensación de profundidad se decide con **la posición de la cámara**; la lente decide **el recorte**. Por eso en L0 la curva de cámara es una sola y se acerca de forma continua, y las focales solo ajustan el encuadre.

### 3.2 Focales de L0

Las focales se expresan en milímetros equivalentes sobre un sensor de 36 mm en el lado largo del encuadre. **Lo que se entrega al navegador son grados**, no milímetros, porque cada herramienta mide distinto: en three.js `fov` es el campo vertical en grados y el ancho de película por defecto es 35 mm [F6]; en glTF el campo es `yfov`, vertical y en radianes [F7]. El valor por defecto del sensor de Blender (36 mm) se cita de memoria [M].

Campo de visión = 2·atan(lado / (2·focal)) [M: fórmula estándar del ángulo de visión; la fuente consultada F5 no la incluye].

| Focal | Campo en el lado largo | Campo en el lado corto (16:9) | Efecto buscado [P] |
|---|---|---|---|
| 24 mm | 73,7° | 45,8° | Mucho espacio, protagonista pequeño; exige cámara lejos para no deformar |
| 35 mm | 54,4° | 32,3° | Mundo con entorno; neutra |
| 40 mm | 48,5° | 28,4° | Aísla un mundo dejando aire alrededor |
| 70 mm | 28,8° | 16,5° | Aísla un objeto; fondo comprimido y vacío |

En horizontal (16:9) el campo vertical es el del lado corto; en vertical (9:16) el campo vertical es el del lado largo. Ver `07-adaptacion-movil.md`.

### 3.3 Cambio de focal durante el recorrido

Cambiar la focal mientras la cámara se mueve hacia el sujeto produce el efecto de travelling compensado (*dolly zoom*) [M]. Es llamativo y aquí está **prohibido como efecto** [P]: la focal cambia despacio, siempre en el mismo sentido que el acercamiento (cámara más cerca y lente más larga), salvo en el plano de la relación, donde se abre a propósito. Ese es el único punto donde el cambio de lente se nota, y hay que vigilarlo (riesgo R4 en el documento 08).

## 4. Eje y continuidad

- Regla de los 180°: la cámara se mantiene a un lado de un eje imaginario entre dos sujetos, de modo que su relación izquierda-derecha en pantalla no cambie; cruzarlo por corte invierte el orden y puede desorientar [F3].
- Formas aceptadas de cruzar: mostrar en pantalla el movimiento de cámara que pasa de un lado al otro («arching from one side of the line to the other») o intercalar un plano sobre la propia línea como amortiguador [F3]. La evidencia empírica sobre la regla es «limited» según la misma fuente [F3].
- Regla de los 30° (entre dos planos consecutivos del mismo sujeto por corte, la cámara debe moverse lo bastante para que no parezca un salto) [M: la fuente F3 solo la enlaza; comprobar en Katz, *Film Directing Shot by Shot*].
- Raccord de movimiento y de dirección: lo que sale por un lado del cuadro entra por el contrario; un movimiento mantiene su sentido entre planos [M: Bordwell y Thompson, *Film Art*].

Traducción a L0 [P]:

1. **No hay cortes.** Una sola cámara recorre una sola curva. La continuidad espacial queda garantizada por construcción: el visitante ve cómo la cámara llega a cada sitio. Esto es justo la forma aceptada de cambiar de lado [F3].
2. **El sentido de giro no cambia nunca.** La cámara orbita siempre hacia su derecha. Resultado constante: lo que está delante del objetivo cruza el cuadro de derecha a izquierda y lo que está detrás deriva de izquierda a derecha. Invertir el giro a mitad de la película sería el equivalente a saltar el eje.
3. **Un ancla fija de orientación.** El núcleo (el objeto central) se ve en todos los planos. Es la referencia que responde «dónde está la cámara» sin texto.
4. **Dirección de lectura.** El movimiento con significado (una pieza que viaja entre mundos) va de izquierda a derecha en pantalla, y no cambia.

## 5. Movimientos de cámara

La fuente consultada solo describe en su cuerpo el travelling (*dolly*): la cámara se acerca o se aleja de su sujeto [F4]. El resto se cita de memoria [M: Mascelli, *The Five C's of Cinematography*; Katz, obra citada].

| Movimiento | Qué es | Uso en L0 [P] |
|---|---|---|
| Travelling de avance | La cámara se desplaza hacia el sujeto [F4] | Sí: componente radial de la curva |
| Órbita (arco) | La cámara rodea al sujeto [M] | Sí: componente angular de la curva |
| Grúa (descenso) | La cámara cambia de altura [M] | Sí: componente vertical, 2,8 m en todo el recorrido |
| Paneo / inclinación | La cámara gira sobre su eje sin desplazarse [M] | Solo el que resulta de seguir al objetivo; en vertical, un paneo explícito en el plano 4 |
| Zoom | Cambia la focal sin desplazarse [M] | No como recurso; la focal cambia lenta y acompañando |
| Cámara en mano, sacudidas | — | No |

Los tres primeros ocurren a la vez y en proporción fija: la curva es una espiral que avanza, baja y se cierra de forma lineal (documento 06). Un solo gesto de cámara para toda la película.

## 6. Transiciones

En cine: corte, fundido, encadenado, cortinilla, corte por analogía de forma o de movimiento [M: Bordwell y Thompson; Murch, *In the Blink of an Eye*, para el criterio de cuándo cortar].

En una película de una sola cámara no hay cortes que elegir. La transición es **el tramo de recorrido entre dos anclas**, y su carácter se decide con cuatro variables [P]:

| Variable | Qué hace | Equivalente clásico aproximado |
|---|---|---|
| Relevo del objetivo | El punto al que mira la cámara pasa de un protagonista al siguiente | Paneo de un sujeto a otro |
| Relevo de la luz | El protagonista saliente se apaga mientras el entrante se enciende | Encadenado |
| Barrido de primer término | Un elemento oscuro cercano cruza el cuadro y tapa parte de la imagen | Cortinilla natural |
| Cambio de focal | La lente se cierra o se abre | Cambio de escala |

Reglas [P]:

- Como mucho **dos variables por transición**. Las cuatro a la vez es saturación.
- El relevo de la luz nunca deja dos protagonistas a plena luz: el cruce ocurre por debajo de la mitad de intensidad de ambos.
- Toda transición es reversible: se ve igual de bien subiendo que bajando.
- Fundidos a negro, destellos y cortinillas gráficas: no.

Qué hicieron los referentes, como dato y no como modelo: en Aether 1 un controlador propio decide qué escena se dibuja y las transiciones se gobiernan con valores animados; la escena principal es un bucle [F1]. El artículo de Crosswire no describe sus transiciones [F2]. L0 no usa bucle ni cambio de escena.

## 7. Del scroll al fotograma

### 7.1 Lo que enseñan los referentes

- Aether 1: casi toda la animación, cámara incluida, se horneó y se exportó a `.glb`; en el navegador se reproduce según el avance del scroll con `AnimationMixer` [F1].
- Aether 1: una sola cámara, con dos trayectorias circulares de centro y tamaño distintos y un objeto nulo como objetivo [F1].
- Aether 1: siete anclas donde el recorrido descansa al soltar el scroll, con 200 fotogramas clave entre cada una para poder partir la animación [F1].
- Aether 1: objetos vacíos animados en la línea de tiempo sirven de disparadores de eventos [F1].
- Aether 1: desplazamiento suavizado con Lenis; su opción de bucle infinito se descartó por poco fiable [F1].
- Crosswire: no describe trayectoria de cámara ni cómo se liga al scroll [F2]. Sí cuenta que una iluminación por entorno HDR cambiaba drásticamente con una rotación leve al hacer scroll, y que la sustituyeron por MatCaps fundidas según la cámara [F2].
- Ninguno de los dos artículos trata accesibilidad, respaldo ni menos movimiento [F1][F2].

### 7.2 Modelo propuesto para L0 [P]

```
scroll (píxeles)  →  p = avance normalizado 0..1 de la sección
p  →  u = recorrido 0..1 (misma escala; el suavizado vive aquí, no en la curva)
u  →  fotograma f = u · 576   (24 fotogramas por segundo, 24 s nominales)
f  →  posición de cámara, punto de mira, campo de visión, estado de luz y de piezas
```

| Concepto de cine | Traducción |
|---|---|
| Plano | Intervalo de `u` con un ancla dentro |
| Duración | Longitud de scroll del intervalo (en alturas de pantalla) y segundos nominales a velocidad de referencia |
| Ancla | Valor de `u` donde el encuadre es el del storyboard y donde el recorrido puede descansar |
| Ritmo | Reparto de distancia entre planos; planos de situación y de cierre más cortos |
| Pausa dramática | Tramo donde la cámara casi no se mueve y solo cambia la escena (luz, piezas) |
| Corte | No existe; relevo de objetivo y de luz |
| Elipsis | No existe: lo que pasa entre anclas se ve. El paso del tiempo se cuenta con transformación (documento 03) |

Decisiones de detalle [P]:

- **La curva es lineal en `u`.** Aceleraciones y frenadas se aplican al convertir scroll en `u`. Así la curva se puede verificar contra una fórmula (documento 06).
- **Descanso en anclas opcional y suave.** Imponer el salto al ancla quita control al visitante; se propone solo una atracción leve cuando el scroll se detiene cerca. A validar con personas.
- **Teclado.** Cada ancla es un destino enfocable; avanzar y retroceder de ancla en ancla con teclado es obligatorio (operable por teclado es criterio que bloquea en `docs/CREATIVE-ENGINEERING.md` §8; WCAG 2.1.1, nivel A [F8]).
- **Menos movimiento.** Con `prefers-reduced-motion: reduce` (el usuario pidió minimizar el movimiento no esencial [F9]) la película se sustituye por los cinco encuadres fijos, uno por ancla, con el mismo texto. No hay recorrido de cámara.
- **Sin WebGL.** Mismo respaldo: imágenes fijas, cinco en horizontal y siete en vertical (`respaldo/` del paquete artístico; ver documento 07, §8).

## 8. Lista de comprobación de gramática

1. ¿El plano tiene una escala de la tabla y un propósito escrito?
2. ¿Parado en cualquier punto del intervalo, el encuadre sigue teniendo un solo protagonista?
3. ¿Reproducido hacia atrás se entiende igual?
4. ¿El núcleo está en cuadro o acaba de salir por un borde identificable?
5. ¿El giro mantiene su sentido?
6. ¿La transición usa como mucho dos variables?
7. ¿La focal cambia en el sentido del acercamiento, o el cambio contrario está justificado por escrito?

---

## Fuentes

Leídas el 2026-12-09 mediante consulta web delegada. Donde la lectura fue parcial se indica.

- **F1** Codrops, «Building Aether 1: Sound Without Boundaries» (OFF+BRAND.), https://tympanus.net/codrops/2025/08/06/building-aether-1-sound-without-boundaries/
- **F2** Codrops, «Case Study: Crosswire» (Unseen Studio), https://tympanus.net/codrops/2023/04/04/case-study-crosswire/
- **F3** Wikipedia, «180-degree rule», https://en.wikipedia.org/wiki/180-degree_rule
- **F4** Wikipedia, «Shot (filmmaking)», https://en.wikipedia.org/wiki/Shot_(filmmaking)
- **F5** Wikipedia, «Perspective distortion», https://en.wikipedia.org/wiki/Perspective_distortion (leído el cuerpo principal; el final de la página no)
- **F6** three.js, código fuente de `PerspectiveCamera` y `AnimationMixer` (rama `dev`), https://raw.githubusercontent.com/mrdoob/three.js/dev/src/cameras/PerspectiveCamera.js y https://raw.githubusercontent.com/mrdoob/three.js/dev/src/animation/AnimationMixer.js
- **F7** Khronos, esquemas JSON de glTF 2.0 (`camera.perspective`, `animation.channel.target`, `animation.sampler`), https://github.com/KhronosGroup/glTF/tree/main/specification/2.0/schema
- **F8** W3C, WCAG 2.2, https://www.w3.org/TR/WCAG22/ (lectura parcial: solo el criterio 1.1.1 se leyó literal; nombres y niveles de los demás vienen de un resumen automático de la misma página y hay que comprobarlos al citar)
- **F9** MDN, `prefers-reduced-motion`, https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion

Wikipedia es una fuente terciaria: sirve para fijar vocabulario, no como autoridad. Las obras marcadas [M] (Bordwell y Thompson; Katz; Mascelli; Murch) no se consultaron en esta sesión y no se copia texto de ellas.
