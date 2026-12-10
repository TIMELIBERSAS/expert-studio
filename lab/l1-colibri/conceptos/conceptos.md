# L1 colibrí — conceptos de volumen (ES-0014)

2026-12-09 · `concept-artist` (Claude Fable 5.2). Preproducción: **nada aquí es dirección aprobada**. Son bloques de arcilla gris para decidir, no modelos finales. El isotipo no se modifica ni entra al repositorio; solo se mide.

**Pregunta:** ¿cómo se convierte el isotipo plano en un volumen que siga leyéndose como el colibrí de TimeLiber desde cualquier ángulo?
**Respuesta corta:** el perfil se puede clavar (coincidencia 0,87–0,90 con el isotipo en los tres conceptos), pero en las vistas ensayadas de frente (90°) y de espalda (270°) **ninguno se lee como «el colibrí de TimeLiber»**: el pico desaparece y queda una figura alada genérica. En el giro de 8 vistas, la identidad se sostiene en el perfil y en las vistas a 45° de él; no se ensayaron ángulos intermedios.

## 1. Qué dice el isotipo

Cifras de `medir_isotipo.py` (bloque `derivadas` de `mediciones.json`, imagen de 1024 px). La regla de cada una está escrita en el script.

| Rasgo | Medida (script) | ¿Irrenunciable? (opinión) |
|---|---|---|
| Dos piezas de tinta separadas por la banda | manto (ala + cola) 60,3 % · cuerpo (cabeza + tronco + tentáculo) 39,1 %; banda de 18–23 px entre las filas 480 y 580 | La lectura en dos masas sí; que sea un hueco real, a decidir |
| Pico recto y horizontal | 154 px (16 % del ancho de tinta), con base donde el grosor supera 25 px; 24 → 6 px de grosor; inclinación −0,8° | Sí |
| Cabeza sin ojo | corona en y = 357; ningún hueco blanco en la cabeza | Sí (sin rostro) |
| Ala hacia atrás y arriba | 679 px de la punta (36,15) a un punto de raíz **elegido a mano** (540,470): 4,4 picos, 42° sobre la horizontal | Sí |
| Tres plumas escalonadas | puntas en (36,15), (51,220) y (212,440); las dos últimas, **leídas a mano** de los tramos por fila | Sí: tres |
| Tronco y tentáculo, una sola curva | ancho horizontal 136 px en la fila 500 y 95 px en la 880 | Sí: continuidad, sin costura |
| Ventosas | 7 anillos y 1 punto (huecos cerrados clasificados por área); 26–35 px | Subordinadas: la versión simplificada del isotipo no las lleva |
| Cola de dos plumas | punta más baja en (99,984); la segunda, (200,972), **leída a mano** | Sí como gesto; el número es flexible |
| Envergadura, ancho del cuerpo, frente y planta | **no definidos** por el isotipo | Es el espacio de diseño |

## 2. Anatomía real frente a isotipo (anatomía: de memoria, sin fuente verificada)

Coincide: pico largo y fino, cabeza pequeña, cuerpo erguido, ala larga y estrecha llevada hacia atrás. Se aparta a propósito: el abdomen se prolonga en un tentáculo; la cola cuelga del manto y no del final del cuerpo; no hay ojo ni patas. Lo que hubo que inventar para el frente y la planta son parámetros de `colibri_comun.py`: dos alas simétricas, profundidad del cuerpo = 0,92 del grosor de perfil, cola en V a 35°, alas que giran alrededor del eje del tronco con 24° de apertura. Envergadura resultante (`medir_volumen.py`): A 7,49 · B 6,52 · C 8,50 unidades de 100 px, es decir 0,78 · 0,68 · 0,88 del ancho del isotipo. Un primer ensayo con las alas girando sobre el eje longitudinal las dejaba de canto en la vista frontal; se descartó.

## 3. Tres interpretaciones

| | A · Escultórica | B · Lámina plegada | C · Facetas y segmentos |
|---|---|---|---|
| Idea | Una sola piel continua de la nuca al gancho; plumas de sección de lente fundidas al hombro | Hoja con pliegue dorsal (sección en V invertida) y plumas-placa en abanico | Pocos planos, alas flotantes y tentáculo en 7 cuentas + garra |
| Banda | Surco en el hombro; hueco real entre cola y tentáculo | Ranura real | Aire entre piezas |
| Ventosas | 7 anillos de bajo relieve por flanco | 7 perforaciones pasantes | Las propias cuentas |
| Perfil frente a isotipo (IoU a 640 px / a 64 px) | 0,893 / 0,908 | 0,897 / 0,908 | 0,867 / 0,876 |
| Hoja de modelo | ![A](laminas/hoja-de-modelo-a.png) | ![B](laminas/hoja-de-modelo-b.png) | ![C](laminas/hoja-de-modelo-c.png) |

Referencia, no techo general: `medir_isotipo.py` da 0,964 para una máscara concreta, el isotipo con todos sus huecos cerrados rellenados. La cifra vale solo para esa máscara: no demuestra un máximo para ninguna familia de formas. Una silueta con perforaciones pasantes (como las de B) o con ranuras abiertas al exterior puede coincidir más.

## 4. Prueba de silueta

![Giro de 8 vistas en negro](laminas/siluetas.png)
![El mismo giro en arcilla](laminas/giro-arcilla.png)
![Unión cuerpo–tentáculo desde atrás y abajo](laminas/union-tentaculo.png)

La superposición de cada perfil con el isotipo y la comparación a 64 px (`siluetas-lateral.png`) **no se versiona porque contiene el isotipo**; se regenera con `siluetas.py` (ver `TRASPASO.md`). Sus cifras son las de la tabla anterior. Lectura propia de las láminas, no prueba con terceros:

- **0° y 180° (perfil):** los tres se leen. C enseña muescas en el tentáculo.
- **45°, 135°, 225°, 315°:** A y C siguen siendo colibrí (pico, V de alas, gancho). B se lee, pero el cuerpo adelgaza y las placas se abren en púas.
- **90° y 270°: no se lee en ninguno.** Sin pico visible queda una gota con dos alas; en B, además, una estrella de púas con el cuerpo casi de canto (riesgo «logo extruido»).
- **Planta** (solo en las hojas): se lee «ave en flecha», y el tentáculo queda oculto bajo el cuerpo en A y C.
- **Unión cuerpo–tentáculo:** en A no encuentro la costura; en B se ve el interior de la hoja; en C el tentáculo se lee como cola de crustáceo o escorpión.

**Defectos visibles en las láminas:** en las hojas de A y C el ala cercana se sale del encuadre en la vista de tres cuartos, y en `union-tentaculo.png` se recortan las alas de los tres. En A las ventosas apenas se distinguen en lateral y tres cuartos a este tamaño, y no se ven en la planta. En B las perforaciones son blancas y pasantes: dominan bastante más que los anillos finos del isotipo y compiten con el pico (riesgo «criatura de fantasía» de los criterios de dirección).

## 5. Movimiento (solo sobre A)

![Poses extremas superpuestas](laminas/animacion.png)

IoU del perfil con el isotipo en cada paso (`medir_volumen.py`; reposo = 0,893). Solo se midió la silueta de perfil de poses rígidas; no hay animación. `animacion.png` muestra además el barrido de alas desde arriba, pero esa vista solo se ilustra: no tiene medición.

| Parte | Pasos ensayados (grados desde el reposo) | IoU en cada paso | Mínimo |
|---|---|---|---|
| Cabeza, giro lateral | −25 · −12,5 · 12,5 · 25 | 0,887 · 0,892 · 0,892 · 0,887 | 0,887 |
| Tentáculo, rizo en su plano | −30 · −20 · −10 · 10 · 20 · 30 · 40 | 0,849 · 0,865 · 0,882 · 0,888 · 0,873 · 0,854 · 0,837 | 0,837 |
| Cola, apertura | −10 · 10 · 20 | 0,862 · 0,856 · 0,802 | 0,802 |
| Alas, barrido alrededor del tronco | −10 · 10 · 20 · 35 · 50 · 70 | 0,822 · 0,770 · 0,697 · 0,632 · 0,584 · 0,571 | 0,571 |

Lo que se puede decir con esto: en los pasos ensayados, cabeza y rizo son los que menos alteran el perfil y la caída es gradual; las alas son las que más, ya desde ±10°. No se ha probado que ningún rango sea «seguro» como movimiento continuo, ni cómo se ve fuera del perfil, ni un batido real (con torsión de pluma).

## 6. Recomendación (propuesta, no decisión)

**A como base.** De las tres, es la única en la que el tentáculo continúa el cuerpo sin costura visible y que mantiene volumen en las vistas a 45°. De B tomaría el abanico (aperturas distintas por pluma) para dar ancho a la vista frontal; de C, nada para el héroe: segmentar el tentáculo lo acerca a otra criatura. Pendiente en A: unir pico y cabeza en una malla limpia (ahora es fusión por vóxeles, 127 238 triángulos, no vale como presupuesto), decidir si las ventosas van en los dos flancos o en uno y hacerlas legibles sin que compitan con el pico.

Autoevaluación con la rúbrica de ES-0017 (criterios 1–4, opinión propia, no veredicto): A 3·3·3·3; B 3·2·2·3; C 3·2·3·2.
