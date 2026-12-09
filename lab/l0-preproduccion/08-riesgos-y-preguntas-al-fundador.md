# 08 · Riesgos y preguntas al fundador

Laboratorio 0, preparación conceptual (ES-0011).

**Nada aquí es definitivo.** Esta entrega es la preparación conceptual del Laboratorio 0, no su ejecución.

---

## 1. Estado frente al encargo del laboratorio

`lab/l0-preproduccion/ENCARGO.md` pide siete entregables. Esto es lo que hay y lo que falta.

| Entregable del laboratorio | Estado | Dónde |
|---|---|---|
| 1. Guion de intención por tramo | Propuesto | `04-tabla-de-planos.md` §1 |
| 2. Storyboard en fotogramas | Propuesto, dibujado a mano desde cálculo | `05-storyboard.html` |
| 3. Tabla de planos | Propuesta | `04-tabla-de-planos.md` |
| 4. Blockout: `.blend` y su script | **No hecho.** Bloqueado: el aislamiento de Blender no está verificado | — |
| 5. Trayectorias de cámara exportables | Descritas; **no exportadas** | `06-trayectorias-de-camara.md` |
| 6. Animática horizontal y vertical | **No hecha.** Depende del blockout | — |
| 7. Nota de ritmo y continuidad; lista de recursos | Propuestas | `04-tabla-de-planos.md` §3, §5 y §6 |

Criterios de aceptación del laboratorio que **todavía no se pueden evaluar**: que un revisor de otro proveedor describa la animática sin leer el guion; que el script regenere el blockout con código 0; que la versión vertical mantenga al protagonista en cuadro en movimiento.

No se han registrado tiempo ni tokens de esta sesión con herramienta: el encargo del laboratorio lo pide y no hay medición fiable que anotar. Vueltas de refinamiento del ciclo de Blender consumidas: cero de cinco.

## 2. Riesgos

Probabilidad e impacto son estimación propia, no medición.

| Id | Riesgo | Prob. | Impacto | Cómo se detecta | Qué se haría |
|---|---|---|---|---|---|
| R1 | La metáfora «orden = tiempo liberado» se lee solo como «ordenar» | Media | Alto | Prueba de lectura del documento 03, §7, con tres personas | Apoyarla con el texto de la página, o cambiar de alternativa |
| R2 | P04 no pasa la prueba de un protagonista: fila, núcleo y tres mundos en el mismo cuadro | Alta | Alto | Ficha del documento 02 sobre la captura | Apagar más los mundos; sacar el Mundo A del cuadro; como último recurso, partir P04 en dos planos |
| R3 | P04 vertical no cuenta la relación porque no caben los dos mundos | Alta | Alto | Animática vertical vista por alguien sin contexto | Paneo que siga a la fila, o segunda curva para ese tramo |
| R4 | La lente se abre de 40 a 24 mm entre P03 y P04 mientras la cámara se acerca: puede parecer un efecto de zoom | Media | Medio | Animática | Repartir la apertura en todo el intervalo; o quedarse en 28 mm y aceptar menos marco |
| R5 | Tangencias: C detrás de B en P03; núcleo contra A en P02 vertical | Alta | Bajo | Blockout | Mover puntos de mira o el azimut de C |
| R6 | La cámara pasa a 0,35 m del Mundo C antes de P05 | Media | Medio | Blockout | Mover C; con él se mueve el ancla P04 |
| R7 | Los números de encuadre están calculados a mano; el blockout puede contradecirlos | Media | Medio | Primera vuelta del blockout | Corregir tabla y storyboard; para eso existe la previs |
| R8 | La cámara exportada no coincide con la de Blender | Media | Alto | Verificación del documento 06, §7 | Está previsto: niveles 0 y 1 |
| R9 | El campo de visión no se puede animar con glTF básico y la solución con vacíos resulta frágil | Media | Medio | Laboratorio 2 | Tabla JSON aparte |
| R10 | La jerarquía de luz no se sostiene en 300° de órbita | Media | Alto | Lookdev (Laboratorio 3) | Crosswire tuvo este problema con el entorno HDR y lo resolvió con MatCaps (`docs/CREATIVE-ENGINEERING.md` §1) |
| R11 | Sin movimiento, las cinco imágenes no cuentan la historia | Media | Alto | Enseñar solo las cinco imágenes | Añadir una imagen intermedia; reforzar con texto |
| R12 | El recorrido de 400 alturas de pantalla resulta largo o corto | Media | Medio | Prueba con personas en teléfono | Calibrar; el reparto relativo se mantiene |
| R13 | El ritmo 3-6-6-6-3 resulta monótono | Media | Bajo | Animática | Variar la duración de los planos centrales |
| R14 | La escena sintética se toma por la maqueta corporativa | Baja | Alto | — | Cada documento lo dice arriba; mantener el aviso |
| R15 | El núcleo se interpreta como sustituto del isotipo | Baja | Alto | Revisión de dirección | Es un rombo de caja gris sin relación con la marca; su forma definitiva es decisión aparte (pregunta 4) |
| R16 | Fuentes de gramática débiles: Wikipedia y memoria | Segura | Bajo | Revisión | Cada dato está marcado; contrastar con bibliografía si se va a citar fuera |

## 3. Límites de esta entrega

- **No hay imagen en movimiento.** Todo lo que depende del ritmo, de los relevos de luz y de la continuidad en movimiento es hipótesis.
- **Los encuadres son dibujos**, no vistas de cámara. Las posiciones salen de trigonometría hecha a mano; hay aproximaciones.
- **No se abrió el storyboard en un navegador** ni se pasó por un validador de HTML o de accesibilidad: no hay herramienta autorizada para ello en esta sesión. Está escrito para ser accesible (texto alternativo por dibujo, descripción en texto, niveles distinguibles sin color), pero eso no está comprobado.
- **La especificación de glTF se leyó solo en parte** (los esquemas JSON sí, completos para lo citado). **WCAG 2.2 también en parte**: los nombres y niveles de los criterios citados vienen de un resumen automático.
- **Las páginas de oficio no se consultaron de nuevo**; lo de ScreenSkills viene de `docs/CREATIVE-ENGINEERING.md`, que ya advierte que no se pudieron abrir.
- **La revisión por otro proveedor no se ha hecho.**

## 4. Preguntas al fundador

Solo dirección, marca y alcance. Las de detalle (lentes, píxeles, tolerancias) las decide el especialista y no están aquí.

| N.º | Pregunta | Por qué es suya | Recomendación | Qué pasa si no se decide |
|---|---|---|---|---|
| 1 | ¿Vale «el tiempo liberado se ve como espacio liberado» como idea central (alternativa A), o prefiere explorar otra? | Es la decisión de dirección de la que cuelga todo lo demás | A, con la prueba de lectura antes de darla por buena | Se sigue con A como hipótesis de laboratorio |
| 2 | ¿La película tiene un centro (un objeto que representa al sistema) o los mundos se bastan? | Decide qué protagoniza la apertura y el cierre | Con centro: da un ancla de orientación y un protagonista claro | Se sigue con centro |
| 3 | ¿Qué relaciones reales entre verticales debe mostrar la película? | La dirección exige que cada conexión visible sea una relación real del producto; solo usted sabe cuáles lo son | Confirmar o corregir las tres de la tabla del documento 03, §8 | El plano P04 se queda con una relación genérica |
| 4 | El centro, ¿puede llegar a ser un recurso inspirado en la marca (por ejemplo el colibrí del Laboratorio 1) o debe ser un objeto abstracto? | Roza la marca. El isotipo no se toca en ningún caso | No decidir hasta ver el Laboratorio 1 | El núcleo sigue siendo una caja gris |
| 5 | ¿Cuántas verticales y cuáles aparecen? | Es alcance y es estrategia comercial | Tres en la maqueta; la estructura admite más alargando la espiral | Se sigue con tres mundos inventados |
| 6 | ¿La versión para teléfono es igual de importante que la de escritorio, o una adaptación suficiente? | Si es igual de importante, P04 necesita solución propia (R3) y sube el costo | Decidir después de ver la animática vertical | Se trata como adaptación, con R3 abierto |
| 7 | ¿Autoriza definir y probar la receta de aislamiento de Blender para ejecutar el laboratorio? | AGENTS.md: ninguna herramienta sin autorización y auditoría. Sin esto no hay blockout ni animática | Sí: es lo único que bloquea el resto del Laboratorio 0 | El laboratorio queda en preparación conceptual |
| 8 | ¿Quién revisa esta entrega? | El encargo pide un revisor de otro proveedor | El que usted indique según cupo | Queda sin revisar |

## 5. Siguiente paso propuesto

1. Revisión de estos ocho archivos por otro proveedor, con la ficha del documento 02 sobre los diez dibujos del storyboard.
2. Respuestas a las preguntas 1, 3 y 7.
3. Con el aislamiento aprobado: blockout, corrección de la tabla con las medidas reales, animática horizontal y vertical.
4. Prueba de lectura con tres personas (R1) y descripción a ciegas por el revisor.
