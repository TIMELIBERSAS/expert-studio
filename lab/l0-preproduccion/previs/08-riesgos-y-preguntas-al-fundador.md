# 08 · Riesgos y preguntas al fundador

Laboratorio 0 (ES-0011), ronda 3.

**Nada aquí es definitivo.** Tema sintético y geometría provisional; no es la maqueta corporativa.

**Ronda 3.** El revisor dejó un hallazgo sobre los fotogramas de la primera ejecución: el destino del plano 4 vertical no se leía. Se cambiaron el Mundo C (pórtico delgado, girado y más cerca del centro), el recorrido de las piezas del relevo y el punto de mira del fotograma 461, y se añadió la regla de que la cámara no pase a menos de 1,5 m de ningún volumen. **Esos cambios ya se ejecutaron en Blender** (segunda ejecución en `EJECUCION.md`, 2026-12-09): blockout, cámaras, animáticas y fotogramas corresponden al código de la ronda 3, y el verificador da 52 de 52.

---

## 1. Estado frente al encargo del laboratorio

`lab/l0-preproduccion/ENCARGO.md` pide siete entregables. Todo lo de esta etapa está en `previs/`.

| Entregable del laboratorio | Estado | Dónde |
|---|---|---|
| 1. Guion de intención por tramo | Propuesto | `04-tabla-de-planos.md` §1 |
| 2. Storyboard en fotogramas | Dibujado; centros comprobados por proyección | `05-storyboard.html` |
| 3. Tabla de planos | Propuesta | `04-tabla-de-planos.md` |
| 4. Blockout: `.blend` y su script | **Generado** el 2026-12-09 (ver `EJECUCION.md`) | `blockout.py` |
| 5. Trayectorias de cámara exportables | **Exportadas y verificadas** (52 comprobaciones en la segunda ejecución; ver `EJECUCION.md`) | `trayectoria.py`, `exportar.py`, `06-trayectorias-de-camara.md` |
| 6. Animática horizontal y vertical | **Renderizadas**; falta la lectura por una persona ajena | `animatica.py` |
| 7. Nota de ritmo y continuidad; lista de recursos | Propuestas | `04-tabla-de-planos.md` §3, §5 y §6 |

Quién ejecuta: los scripts de Blender los corre el orquestador dentro de la jaula verificada en ES-0009; el especialista no ejecuta Blender. Comandos y orden en `TRASPASO.md`.

Qué está comprobado a día de hoy: `trayectoria.py` y `verificar.py` pasan dieciocho pruebas con datos sintéticos (`prueba_previs.py`), ya con los cambios de la ronda 3. Los tres scripts de Blender se ejecutaron en la jaula el 2026-12-09 con código 0 y lo exportado pasó el verificador (`EJECUCION.md`), la segunda vez ya **con el código de la ronda 3** (52 comprobaciones bien): los estados «Generado», «Exportadas y verificadas» y «Renderizadas» de la tabla valen para la versión actual. Sigue sin comprobar la lectura visual por alguien ajeno y la repetibilidad byte a byte.

Criterios de aceptación del laboratorio y su estado:

| Criterio | Estado |
|---|---|
| Un protagonista por plano, espacio negativo, continuidad espacial | Por evaluar sobre los fotogramas de `planos/` con la ficha del documento 02 |
| Un revisor de otro proveedor describe la animática sin leer el guion | Pendiente de la animática. El revisor es Codex |
| El script regenera el blockout con código 0, en segundo plano, aislado y sin red | Cumplido: código 0 en la jaula en las dos ejecuciones (`EJECUCION.md`) |
| La versión vertical mantiene al protagonista en cuadro | Centros comprobados por proyección en los doce encuadres; contornos y movimiento, pendientes de la animática |

Presupuesto del laboratorio. Criterio: una vuelta de refinamiento es un ciclo completo de ejecutar los scripts en Blender y revisar el resultado. **Consumidas: dos de cinco** (primera ejecución; segunda tras corregir el plano 4 vertical; ambas en `EJECUCION.md`). Las rondas de revisión que solo cambiaron documentos no cuentan como vuelta. Tiempo de máquina registrado: unos 9 minutos de Blender por vuelta. **Tokens y tiempo de los agentes: no se midieron** con ninguna herramienta; no hay cifra que anotar.

## 2. Riesgos

Probabilidad e impacto son estimación propia, no medición.

| Id | Riesgo | Prob. | Impacto | Cómo se detecta | Qué se haría |
|---|---|---|---|---|---|
| R1 | La metáfora «orden = tiempo liberado» se lee solo como «ordenar» | Media | Alto | Prueba de lectura del documento 03, §7, con tres personas | Apoyarla con el texto de la página, o cambiar de alternativa |
| R2 | P04 no pasa la prueba de un protagonista: fila, núcleo y tres mundos en el mismo cuadro | Alta | Alto | Ficha del documento 02 sobre el fotograma | Apagar más los mundos; sacar el Mundo A del cuadro; como último recurso, partir P04 en dos planos |
| R3 | P04 vertical: el paneo en tres tiempos no se lee como «de un mundo a otro por el centro». **Ocurrió en parte** en la primera ejecución: el tercer tiempo no dejaba reconocer el destino. Corregido en la ronda 3 (documento 07, §5); en el fotograma regenerado el pórtico se reconoce entero con las piezas ante su hueco (orquestador y revisor, ronda 4). Falta la lectura en movimiento | Media | Alto | Fotograma `L0-P04c-9x16.png` regenerado y animática vertical vista por alguien sin contexto | Si el pórtico aún no se lee: lente más cerrada en ese tiempo; después, segunda curva de cámara para ese tramo |
| R4 | La lente se abre de 40 a 24 mm entre P03 y P04 mientras la cámara se acerca: puede parecer un efecto de zoom | Media | Medio | Animática | Repartir la apertura en todo el intervalo; o quedarse en 28 mm y aceptar menos marco |
| R5 | Tangencias: núcleo contra A en P02 vertical; A detrás de B en el primer tiempo de P04 vertical; **nueva en la ronda 3**, C pegado al núcleo en el borde izquierdo de P02 (los dos formatos). La de C detrás de B en P03 debería haber desaparecido al mover C, por confirmar | Alta | Bajo | Fotogramas de `planos/` | Mover puntos de mira |
| R6 | La cámara pasaba a 0,35 m del Mundo C antes de P05. **Resuelto en la ronda 3**: C se movió (el ancla P04 no); el mínimo es 2,09 m y `verificar.py` falla si baja de 1,5 m | — | — | `verificar.py`, sección G | — |
| R21 | Al llegar a P05, hacia el fotograma 540, el pórtico C cruza por delante de la cámara y su dintel tapa un momento al núcleo (los dos formatos). Es el barrido previsto, pero ahora pasa por el centro del cuadro | Media | Medio | Animática | Girar unos grados el pórtico o adelantar su azimut para que cruce antes; el despeje y la llegada del plano 4 se comprueban solos |
| R22 | El Mundo C ya no sigue la regla de A y B (6 m, de cara al centro): está a 4,2 m y girado. Puede leerse como arbitrario en la planta | Baja | Bajo | Animática y plano P01 | Es geometría de blockout; la posición definitiva de los mundos se decide con la dirección artística |
| R7 | Tamaños, contornos y primer término del storyboard son estimación; el blockout puede contradecirlos | Alta | Medio | Comparar `planos/` con el storyboard | Corregir tabla y storyboard; para eso existe la previs |
| R8 | La cámara exportada no coincide con la fórmula | Media | Alto | `verificar.py` | Corregir `exportar.py`; el verificador dice en qué magnitud falla |
| R9 | El campo de visión no se puede animar con glTF básico y la solución con vacíos resulta frágil | Media | Medio | Laboratorio 2 | Tabla JSON aparte (`camaras.json` ya lleva el campo por fotograma) |
| R10 | La jerarquía de luz no se sostiene en 300° de órbita | Media | Alto | Lookdev (Laboratorio 3) | Crosswire tuvo este problema con el entorno HDR y lo resolvió con MatCaps (`docs/CREATIVE-ENGINEERING.md` §1) |
| R11 | Sin movimiento, las imágenes fijas no cuentan la historia | Media | Alto | Enseñar solo `planos/` | Añadir una imagen intermedia; reforzar con texto |
| R12 | El recorrido de 400 alturas de pantalla resulta largo o corto | Media | Medio | Prueba con personas en teléfono | Calibrar; el reparto relativo se mantiene |
| R13 | El ritmo 3-6-6-6-3 resulta monótono | Media | Bajo | Animática | Variar la duración de los planos centrales |
| R14 | La escena sintética se toma por la maqueta corporativa | Baja | Alto | — | Cada documento lo dice arriba; mantener el aviso |
| R15 | El núcleo se interpreta como sustituto del isotipo | Baja | Alto | Revisión de dirección | Es un rombo de caja gris sin relación con la marca; su forma definitiva es decisión aparte (pregunta 4) |
| R16 | Fuentes de gramática débiles: Wikipedia y memoria | Segura | Bajo | Revisión | Cada dato está marcado; contrastar con bibliografía si se va a citar fuera |
| R17 | Primer término débil: desde la altura de la cámara el suelo cercano no entra en cuadro (en P05, nada antes de 7 m) | Alta | Medio | Fotogramas de `planos/` | Elementos de primer término con altura, o aceptar dos capas en apertura y cierre |
| R18 | (No ocurrió) Los scripts de Blender podían fallar en la primera ejecución por estar escritos sin poder probarlos; corrieron con código 0 las dos veces. Queda el riesgo de otra máquina u otra versión de Blender | Baja | Bajo | Salida del orquestador | Corregir y repetir; cuenta como vuelta de refinamiento. Los puntos dudosos están listados en `TRASPASO.md` |
| R19 | Workbench no dibuja sin pantalla ni GPU dentro de la jaula | Media | Bajo | `animatica.py` avisa y pasa a Cycles; si Blender se cae, repetir con `--motor cycles` | Cycles en CPU con 8 muestras |
| R20 | La interpolación de rotaciones entre muestras difiere entre reproductores: glTF permite aproximarla | Baja | Medio | `verificar.py`, sección E; después, medición en navegador | Ya se exporta una muestra por fotograma; si no basta, más muestras en el paneo |

## 3. Límites de esta entrega

- **La imagen en movimiento existe pero nadie ajeno la ha juzgado.** Las dos animáticas están renderizadas; el ritmo, los relevos de luz y la continuidad siguen siendo hipótesis hasta que las vea alguien de fuera del equipo. A mirar en concreto: el cruce del dintel de C ante el núcleo hacia el fotograma 540.
- **Los encuadres del storyboard son dibujos.** Los centros coinciden con la proyección de la fórmula; lo demás es estimación.
- **Los scripts se han ejecutado dos veces, en una sola máquina** (Blender 5.1.2, jaula, sin GPU), siempre con código 0. No se ha probado en otra máquina ni otra versión.
- **No se abrió el storyboard en un navegador** ni se pasó por un validador de HTML o de accesibilidad. Está escrito para ser accesible (texto alternativo por dibujo, descripción en texto, niveles distinguibles sin color), pero no está comprobado.
- **Fuentes leídas en parte.** De glTF: los esquemas JSON citados y la sección de animaciones de la especificación, literales; el resto no. De WCAG 2.2: nombres y niveles de los criterios citados vienen de un resumen automático.
- **Lo de ScreenSkills** viene de `docs/CREATIVE-ENGINEERING.md`, que ya advierte que sus páginas no se pudieron abrir.
- **La verificación en navegador** (niveles 1 y 2 del documento 06) es del Laboratorio 2.

Sobre herramientas: `AGENTS.md` restringe instalaciones globales, dependencias y scripts externos sin autorización y auditoría. Esta entrega no instala nada ni trae código externo: los scripts son propios, usan solo Blender y su exportador glTF incluido, y Python estándar. La restricción que sí aplicaba a Blender era de aislamiento (`docs/CREATIVE-ENGINEERING.md` §6) y quedó resuelta en ES-0009.

## 4. Preguntas al fundador

Solo dirección, marca y alcance. Lo que es de ejecución lo decide el especialista y no está aquí: lentes, encuadres, tolerancias, la adaptación a móvil (se resuelve dentro del criterio aprobado de mantener al protagonista en cuadro) y la revisión (la hace otro proveedor, como pide el encargo).

| N.º | Pregunta | Por qué es suya | Recomendación | Qué pasa si no se decide |
|---|---|---|---|---|
| 1 | ¿Vale «el tiempo liberado se ve como espacio liberado» como idea central (alternativa A), o prefiere explorar otra? | Es la decisión de dirección de la que cuelga todo lo demás | A, con la prueba de lectura antes de darla por buena | Se sigue con A como hipótesis de laboratorio |
| 2 | ¿La película tiene un centro (un objeto que representa al sistema) o los mundos se bastan? | Decide qué protagoniza la apertura y el cierre | Con centro: da un ancla de orientación y un protagonista claro | Se sigue con centro |
| 3 | ¿Qué relaciones reales entre verticales debe mostrar la película? | La dirección exige que cada conexión visible sea una relación real del producto; solo usted sabe cuáles lo son | Confirmar o corregir las tres de la tabla del documento 03, §8 | El plano P04 se queda con una relación genérica |
| 4 | El centro, ¿puede llegar a ser un recurso inspirado en la marca (por ejemplo el colibrí del Laboratorio 1) o debe ser un objeto abstracto? | Roza la marca. El isotipo no se toca en ningún caso | No decidir hasta ver el Laboratorio 1 | El núcleo sigue siendo una caja gris |
| 5 | ¿Cuántas verticales y cuáles aparecen? | Es alcance y es estrategia comercial | Tres en la maqueta; la estructura admite más alargando la espiral | Se sigue con tres mundos inventados |

Ninguna de las cinco bloquea la ejecución del laboratorio.

## 5. Siguiente paso

1. Hecho: el orquestador volvió a ejecutar los scripts con el código de la ronda 3 (segunda ejecución en `EJECUCION.md`).
2. Se corrige lo que falle y se comparan los fotogramas de `planos/` con el storyboard (R3, R5, R7, R17, R21), empezando por `L0-P04c-9x16.png`.
3. Codex describe las dos animáticas sin leer el guion y rellena la ficha del documento 02.
4. Prueba de lectura con tres personas (R1).
