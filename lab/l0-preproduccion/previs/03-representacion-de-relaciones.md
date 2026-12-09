# 03 · Representación de relaciones y del paso del tiempo

Laboratorio 0, preparación conceptual (ES-0011). Todo este documento es **propuesta propia [P]**, salvo lo que se atribuye a una fuente.

**Nada aquí es definitivo.** Tema sintético: «un sistema que libera tiempo a negocios pequeños». Los tres mundos (A «mesa», B «agenda», C «mostrador») son verticales inventadas para el ejercicio; no representan el catálogo real ni lo deciden.

---

## 1. Qué hay que mostrar y con qué límites

Dos ideas, sin palabras:

1. **Relación:** los mundos son distintos pero funcionan con lo mismo, y lo que ocurre en uno sirve al otro.
2. **Tiempo:** antes había trabajo disperso; después hay orden y sobra espacio.

Límites de la dirección artística: el tiempo se expresa con movimiento y transformación; sin relojes ni eslóganes; cada conexión visible representa una relación real del producto; sin saturación.

Lista de lo que queda fuera por cliché, para que no vuelva a entrar por otra puerta: relojes y agujas, arena, calendarios y hojas que vuelan, cuentas atrás, amanecer y anochecer acelerados, estaciones del año, velocímetros, estelas de velocidad, redes de nodos unidos por líneas brillantes, engranajes.

Una restricción más, propia del medio: **el visitante puede ir hacia atrás**. La transformación tiene que ser una función del recorrido, no una animación que se dispara. Lo que se ordena al bajar se desordena al subir, y eso también debe verse bien.

## 2. Vocabulario común a las tres alternativas

- **El núcleo:** el sistema. Un objeto en el centro, siempre visible.
- **Los mundos:** uno por vertical, en un anillo a 6 m del centro. (En el blockout de la ronda 3 el Mundo C quedó a 4,2 m y girado, por encuadre y por despeje de la cámara: documento 06, §3.)
- **Las piezas:** el módulo mínimo, igual en todos los mundos. Es lo que hace que sean «de la misma casa».

Lo que cambia entre alternativas es **qué se mueve y qué se transforma**.

---

## 3. Alternativa A — Decantación

**Idea.** Al empezar, las piezas de cada mundo están esparcidas por el suelo a su alrededor. A medida que la cámara avanza, se asientan: se acercan, se alinean y forman un cuerpo compacto. El suelo queda despejado. El tiempo liberado se ve como **espacio liberado**.

**Relación.** Una fila corta de piezas (el relevo) sale de un mundo, pasa por el núcleo y llega a otro, donde encajan. Es una fila y no una sola pieza porque, a la distancia del plano, una pieza sola mide unos 7 px y no se ve (documento 04). El trayecto pasa por el núcleo porque las verticales se relacionan a través del sistema, no directamente. No se dibuja ninguna línea: la relación es el viaje.

**Tiempo.** Es el grado de orden. Se lee comparando el primer plano con el último: mismo lugar, mismas piezas, menos dispersión.

| Ventajas | Riesgos |
|---|---|
| El vacío final es literalmente el mensaje, y coincide con el principio de espacio negativo | Puede leerse como «ordenar» o «limpiar» y no como «ganar tiempo». Hay que probarlo con personas que no conozcan el guion |
| Reversible sin trucos: la posición de cada pieza es una interpolación entre dos estados | Si el movimiento es demasiado regular parece un efecto de software; necesita desfase y trayectorias con peso |
| Las piezas dispersas dan primer término gratis en los planos iniciales | El último plano se queda sin primer término, y no se arregla dejando una pieza: el suelo cercano no entra en cuadro |
| Barata: una geometría instanciada y dos posiciones por pieza. Crosswire usa mallas instanciadas colocadas desde Blender (`docs/CREATIVE-ENGINEERING.md` §1) | Con 36 piezas el efecto puede quedarse corto; con 300 se vuelve saturación. El número se decide viendo, no calculando |
| No depende de la luz: funciona con iluminación fija | El «desorden» inicial tiene que estar compuesto. El caos real es feo y rompe el minimalismo |

## 4. Alternativa B — Una luz que recorre

**Idea.** No se mueve nada salvo una única fuente de luz que rodea la escena en el mismo sentido que la cámara, por delante de ella. Cada mundo se enciende cuando la luz llega y conserva un resto de claridad cuando se va.

**Relación.** La misma luz toca todos los mundos: lo que comparten es lo que los hace visibles. El relevo entre mundos es el relevo de la luz.

**Tiempo.** Es la huella: al final los tres mundos conservan su resto de claridad y el conjunto se ve entero por primera vez.

| Ventajas | Riesgos |
|---|---|
| Máximo minimalismo: ningún objeto se mueve | Se parece mucho a «el sol recorre el día», que está en la lista de clichés. Habría que alejar la luz de cualquier lectura solar (baja, cercana, sin sombras largas) |
| Cumple la iluminación selectiva por definición | Luz que cambia con el recorrido: es justo lo que a Crosswire le dio problemas con el entorno HDR (`docs/CREATIVE-ENGINEERING.md` §1) |
| La relación entre mundos no necesita ningún elemento añadido | Incompatible con hornear la luz. Aether 1 solo horneó la oclusión porque su objeto giraba (misma fuente); aquí pasaría lo mismo y el costo en tiempo real sube |
| | La relación es débil: que algo ilumine dos cosas no dice que se sirvan entre sí |
| | El «tiempo liberado» no aparece; solo aparece «tiempo que pasa» |

## 5. Alternativa C — Estratos

**Idea.** Cada mundo se construye por capas a medida que se avanza, como un sedimento. Al principio son una lámina; al final, un cuerpo con capas visibles. Bajo un suelo translúcido, un cauce común une las bases de los tres.

**Relación.** El cauce bajo el suelo: lo que se ve arriba es distinto, lo que hay debajo es lo mismo.

**Tiempo.** El número de capas. Lo acumulado es lo que el sistema hizo por ti.

| Ventajas | Riesgos |
|---|---|
| El tiempo queda escrito en la forma: una sola imagen fija ya lo cuenta | Dice «acumular», no «liberar». Es casi lo contrario del tema |
| Mucho juego para el material (canto de las capas, rugosidad) | El suelo translúcido deja de ser espacio negativo y obliga a transparencias, caras en tiempo real |
| El cauce es una relación permanente, visible en todos los planos | El cauce es una conexión dibujada: muy cerca de la «red de nodos y líneas». Además cada conexión tendría que corresponder a una relación real |
| | Más geometría y más animación por mundo; no reversible de forma barata si las capas tienen forma propia |
| | Crecer hacia arriba compite con el protagonista por el encuadre vertical |

---

## 6. Comparación

Valoración propia, de 1 (mal) a 4 (bien). No es una medición.

| Criterio | A · Decantación | B · Luz | C · Estratos |
|---|---|---|---|
| Dice «liberar», no solo «pasar» | 4 | 1 | 1 |
| La relación entre mundos se entiende | 3 | 2 | 3 |
| Lejos de los clichés | 3 | 2 | 3 |
| Compatible con espacio negativo | 4 | 4 | 2 |
| Reversible con el scroll | 4 | 4 | 2 |
| Costo técnico previsible | 4 | 2 | 2 |
| Funciona en un fotograma fijo (respaldo, menos movimiento) | 3 | 3 | 4 |

## 7. Recomendación

**Alternativa A, con un préstamo de B**: el relevo de luz entre protagonistas se mantiene como transición (documento 01, §6), pero la luz no es la que cuenta la historia.

Por qué: es la única que convierte el tema en imagen (el tiempo que te devuelven es el sitio que queda libre), y lo hace con el mismo recurso que la dirección artística ya pide. La tabla de planos y el storyboard están hechos sobre A.

Qué hay que comprobar antes de darla por buena:

1. **Prueba de lectura.** Se enseñan el primer y el último fotograma a tres personas sin contexto y se les pregunta «¿qué ha cambiado?». Si dicen «está más ordenado» pero nadie llega a «hay más sitio» o «hay menos que hacer», la metáfora no alcanza sola y necesitará apoyo del texto.
2. **Prueba al revés.** La animática se ve hacia atrás. Si parece una explosión o un fallo, hay que rediseñar las trayectorias de las piezas.
3. **Prueba fija.** Con menos movimiento solo hay imágenes fijas (cinco en horizontal, siete en vertical). El orden creciente tiene que leerse en esa secuencia.

## 8. Cómo se anima la alternativa A (intención, no implementación)

- Cada pieza tiene dos posiciones: dispersa y asentada. Su estado es una función de `u`.
- Cada mundo se asienta cuando la cámara lo tiene delante: A entre `u` = 0,125 y 0,375; B entre 0,375 y 0,625; C entre 0,625 y 0,875. Así el visitante ve ocurrir el cambio y no se lo encuentra hecho.
- Las piezas no llegan todas a la vez. Desfase por distancia: las cercanas primero.
- Trayectoria con peso: deslizan sobre el suelo, no vuelan. Frenan al llegar.
- El relevo viaja de B al núcleo y del núcleo a C entre `u` = 0,625 y 0,875. En el ancla de P04 (`u` = 0,75) la fila está repartida a ambos lados del núcleo.
- En P05 no queda ninguna pieza suelta. (La primera versión dejaba una en primer término; desde la altura de esa cámara el suelo cercano no entra en cuadro, así que se retiró: documento 04, ficha de P05.)

Qué relación real representa cada elemento, para cumplir «relaciones significativas»:

| Elemento visible | Relación que representa (en el tema sintético) |
|---|---|
| Piezas iguales en los tres mundos | Las verticales comparten la misma base |
| El relevo que viaja de B a C pasando por el núcleo | Lo que se registra en una vertical queda disponible en otra a través del sistema |
| Suelo despejado al final | Trabajo que ya no hay que hacer a mano |

Si en el producto real alguna de estas relaciones no existe, el elemento se quita. Esa correspondencia la confirma el fundador (pregunta 3 del documento 08).
