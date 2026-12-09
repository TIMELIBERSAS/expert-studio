# L1 colibrí — conceptos de volumen (ES-0014)

2026-12-09 · `concept-artist` (Claude Fable 5.2). Preproducción: **nada aquí es dirección aprobada**. Son bloques de arcilla gris para decidir, no modelos finales. El isotipo no se modifica ni se copia al repositorio; solo se mide.

**Pregunta:** ¿cómo se convierte el isotipo plano en un volumen que siga leyéndose como el colibrí de TimeLiber desde cualquier ángulo?
**Respuesta corta:** el perfil se puede clavar (coincidencia 0,87–0,90 con el isotipo en los tres conceptos), pero **ninguno se lee como «el colibrí de TimeLiber» de frente ni desde atrás**: el pico desaparece y queda una figura alada genérica. La identidad vive en un arco de unos ±45° alrededor del perfil.

## 1. Qué dice el isotipo (medido sobre la imagen de 1024 px, `medir_isotipo.py`)

| Rasgo | Medida | ¿Irrenunciable? |
|---|---|---|
| Dos piezas de tinta separadas por la banda: manto (ala + cola, 61 %) y cuerpo (cabeza + tronco + tentáculo, 39 %) | banda de 20–25 px, abierta en la nuca | La lectura en dos masas sí; que sea un hueco real, a decidir |
| Pico recto y horizontal | 157 px (16 % del ancho); 23 → 5 px de grosor; inclinación < 1° | Sí |
| Cabeza sin ojo | ~118 px de alto; pico ≈ 1,3 cabezas | Sí (sin rostro) |
| Ala en tres plumas, hacia atrás y arriba | 680 px de raíz a punta (4,3 picos), 42° sobre la horizontal; puntas en (36,15), (51,220), (212,440) | Sí: tres, escalonadas |
| Tronco y tentáculo son una sola curva | 135 px en el pecho, 124 px a media altura, 100 px antes del gancho: no hay escalón | Sí: continuidad, sin costura |
| Ventosas | 7 anillos y un punto; 25–33 px, las mayores en el centro | Subordinadas: la versión simplificada funciona sin ellas |
| Cola de dos plumas | puntas en (98,984) y (200,972) | Sí como gesto; el número es flexible |
| Envergadura, ancho del cuerpo, vista frontal y superior | **no definidos** por el isotipo | Es el espacio de diseño |

## 2. Anatomía real frente a isotipo (afirmaciones de anatomía: sin fuente verificada)

Coincide: pico largo y fino, cabeza pequeña, cuerpo erguido de vuelo estacionario, ala larga y estrecha llevada hacia atrás. Se aparta a propósito: el abdomen se prolonga en un tentáculo; la cola cuelga del manto y no del final del cuerpo; no hay ojo ni patas. Lo mínimo que hubo que inventar para el frente y la planta: dos alas simétricas, cuerpo de sección casi circular (profundidad ≈ 0,92 del grosor de perfil), cola en V abierta 35°, y alas que giran alrededor del eje del tronco con 24° de apertura (envergadura ≈ 7,5 unidades = 0,78 del ancho del isotipo). Con el giro alrededor del eje longitudinal, las alas quedaban de canto en la vista frontal; por eso se descartó.

## 3. Tres interpretaciones

| | A · Escultórica | B · Lámina plegada | C · Facetas y segmentos |
|---|---|---|---|
| Idea | Una sola piel continua de la nuca al gancho; plumas de sección de lente fundidas al hombro | Hoja con pliegue dorsal (sección en V invertida) y plumas-placa en abanico | Pocos planos, alas flotantes y tentáculo en 7 cuentas + garra |
| Banda | Surco en el hombro; hueco real entre cola y tentáculo | Ranura real | Aire entre piezas |
| Ventosas | 7 anillos de bajo relieve por flanco | 7 perforaciones pasantes | Las propias cuentas |
| Perfil frente a isotipo (IoU) | 0,89 | 0,90 | 0,87 |
| Hoja | `hoja-de-modelo-a.png` | `hoja-de-modelo-b.png` | `hoja-de-modelo-c.png` |

## 4. Prueba de silueta (`siluetas.png`, `siluetas-lateral.png`, `giro-arcilla.png`, `union-tentaculo.png`)

- **0° y 180° (perfil):** los tres se leen; a 64 px A y B se confunden con el isotipo, C enseña muescas en el tentáculo.
- **45°, 135°, 225°, 315°:** A y C siguen siendo colibrí (pico, V de alas, gancho). B se lee, pero el cuerpo adelgaza y las placas se abren en púas.
- **90° y 270° (frente y espalda): no se lee en ninguno.** Sin pico visible queda una gota con dos alas; en B, además, una estrella de púas con el cuerpo casi de canto (riesgo «logo extruido»).
- **Planta:** se lee «ave en flecha», pero el tentáculo queda oculto bajo el cuerpo.
- **Unión cuerpo–tentáculo desde atrás y abajo:** en A no se localiza; en B se ve el interior de la hoja; en C el tentáculo se lee como cola de crustáceo o escorpión.

## 5. Movimiento (medido sobre A, `animacion.png`; IoU del perfil con el isotipo, reposo = 0,89)

| Parte | Rango probado | Efecto en el perfil |
|---|---|---|
| Cabeza (giro lateral) | ±25° | 0,89: no se nota |
| Tentáculo (rizo en su plano) | −30° a +40° | 0,85 / 0,84: seguro; es el mejor candidato a movimiento continuo |
| Cola (apertura) | +20° | 0,80: tolerable |
| Alas (barrido alrededor del tronco) | +35° / +70° | 0,63 / 0,57: **cualquier aleteo amplio rompe el perfil**; el reposo del isotipo es el extremo trasero del batido |

## 6. Recomendación (propuesta, no decisión)

**A como base.** Es la única que cumple a la vez continuidad del tentáculo y volumen en tres cuartos, y admite el territorio «objeto tallado» de los criterios de dirección. De B tomaría el abanico (aperturas distintas por pluma) para dar ancho a la vista frontal; de C, nada para el héroe: segmentar el tentáculo lo vuelve otra criatura. Pendiente en A: unir pico y cabeza en una malla limpia (ahora es fusión por vóxeles, 127 000 triángulos, no vale como presupuesto), decidir si las ventosas van en los dos flancos o en uno, y probar un aleteo corto (±8°, sin medir todavía).

Autoevaluación con la rúbrica de ES-0017 (criterios 1–4, opinión propia, no veredicto): A 3·3·3·3; B 3·2·2·3; C 3·2·3·2.
