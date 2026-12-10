# L1 colibrí — criterios de dirección de arte (ES-0017)

Fecha: 2026-12-09. Autor: `art-director` (Claude Fable 5.2, solo lectura); archivado por el orquestador sin editar. **Son criterios de evaluación y preguntas, no una dirección aprobada.**

## 1. Qué dice el isotipo

Es un colibrí de perfil, detenido en el aire, hecho de tres gestos: un pico recto y horizontal, un ala en abanico que sube hacia atrás y un cuerpo en S que se bifurca abajo en una cola de pluma y un tentáculo enroscado con ventosas. La tensión es precisión contra alcance: el pico apunta a un solo lugar, mientras el tentáculo agarra y sostiene varias cosas. No es un híbrido monstruoso: el tentáculo nace de la misma curva que el cuerpo y en el isotipo plano se descubre en la segunda mirada (si en 3D debe ser así es la pregunta 2 al fundador). Promete ligereza que sostiene mucho por debajo, con carácter sobrio, gráfico y nada tierno. La versión simplificada confirma la jerarquía: sin ventosas sigue siendo él, así que la silueta manda sobre el detalle.

## 2. Irrenunciables del paso a 3D

| Irrenunciable | Cómo se verifica en una imagen |
|---|---|
| Silueta de perfil reconocible | Render en negro plano, perfil derecho, junto a `colibri-negro.png` a 64 px: un tercero dice «es el mismo» sin dudar |
| Tres gestos legibles: pico recto, ala ascendente, S que se bifurca | En esa silueta se señala cada gesto y ninguno se funde con otro |
| El tentáculo es continuidad del cuerpo, no un añadido | Vista de tres cuartos: no hay costura, cambio de material ni cambio de grosor brusco en la unión |
| A 64 px se lee «colibrí» antes que «tentáculo» | Silueta negra a 64 px mostrada a un tercero. Si el tentáculo debe además leerse siempre o descubrirse de cerca **no es un innegociable: es la pregunta 2 al fundador**, y hasta que responda se evalúan las dos alternativas |
| Sin rostro expresivo | Primer plano de cabeza: ojo ausente o mínimo, sin cejas, sin sonrisa, sin brillo de ojo de mascota |
| Pieza independiente, no logo extruido | Giro de 8 vistas: tiene volumen propio en todas, y en ninguna aparece junto al nombre ni como firma |
| Lima como señal, si el fundador la autoriza (pregunta 1) | Máscara de píxeles lima por debajo del 3 % del encuadre. El límite sale de `packages/timeliber-marca/tokens/tokens.json` en `timeliber-workspace`, donde la lima es el acento del registro *persona*, experimental |
| Sin relojes ni metáforas de tiempo | Inspección directa: ni agujas, ni esferas, ni engranajes, ni arena |

## 3. Rúbrica de evaluación

Escala de 1 a 4. Cada entrega se puntúa **solo en los criterios de su etapa** (entre paréntesis); los demás se anotan como «no aplica todavía». Esta primera ronda del Laboratorio 1 es paralela: concepto responde de 1, 2 y 4; modelado de 1, 2, 3, 4 y la parte de malla del 7; apariencia de 5 y 6 sobre un objeto sustituto. El plano héroe del criterio 6 y la comparación referencia/optimizado del 7 **no existen en esta ronda**: quedan pendientes de medición y no cuentan contra nadie. Para dar una etapa por buena: ningún criterio aplicable en 1 y, donde apliquen, los criterios 1 y 2 en 3 o más.

Cómo distinguir las notas altas. Criterio 2: se muestra el tres cuartos trasero a un tercero y se le pide señalar dónde termina el ave y empieza el tentáculo; es 3 si señala una zona, 4 si no logra señalar un punto ni hay cambio visible de grosor, pliegue o sombra. Criterio 4: se compara la lámina con y sin cada detalle (ventosas, surcos de pluma); es 3 si el detalle puede quitarse sin que cambie la silueta, 4 si al quitarlo se pierde uno de los tres gestos o la unión.

| # | Criterio (etapa) | 1 | 2 | 3 | 4 | Imagen |
|---|---|---|---|---|---|---|
| 1 | Fidelidad de silueta (concepto, malla) | Otro pájaro | Se reconoce con el isotipo al lado | Se reconoce solo | Se reconoce a 64 px y en escala de grises | Silueta negra de perfil a 64 y 512 px |
| 2 | Unidad colibrí–tentáculo (concepto, malla) | Dos criaturas pegadas | La unión se nota | Una sola curva | La unión no se puede localizar | Tres cuartos trasero e inferior |
| 3 | Volumen desde todos los ángulos (malla) | Plano extruido | Funciona solo de perfil | Una vista débil | Todas las vistas se sostienen | Giro de 8 vistas en arcilla gris |
| 4 | Economía de forma (concepto, malla) | Plumas y ventosas literales | Detalle que compite con la silueta | Detalle subordinado | Quitar cualquier cosa lo rompe | Arcilla con luz rasante |
| 5 | Riqueza por material, no por color (apariencia) | Arcoíris o cromo | Efecto visible como efecto | Rugosidad y reflejo dan la riqueza | Sigue siendo rico en escala de grises | Referencia en color y la misma desaturada |
| 6 | Luz selectiva y espacio negativo (apariencia) | Iluminación plana | Sujeto claro, fondo ruidoso | Sujeto dominante, más de la mitad vacía | El borde de luz dibuja la silueta del isotipo | Plano héroe 16:9 y 9:16 |
| 7 | Viabilidad dentro de presupuesto (malla, apariencia) | Sin medir | Medido y fuera de presupuesto | Dentro de presupuesto | Dentro y sin pérdida visible frente a la referencia | Comparación referencia/optimizado con cifras del manifiesto |

## 4. Riesgos de gusto

1. **Mascota.** Señal temprana: aparece un ojo con brillo, la cabeza crece respecto al cuerpo o alguien lo llama «tierno».
2. **Iridiscencia de catálogo** (pompa de jabón, holográfico). Señal: el material se describe por su efecto y la versión desaturada pierde todo interés.
3. **Criatura de fantasía.** Señal: las ventosas se leen antes que el pico, o hay más de un tentáculo.
4. **Neón tecnológico** (lima que emite, partículas, estelas, rejilla). Señal: el lima supera el 3 % o hay *bloom* visible en el primer render.
5. **Logo extruido y cromado.** Señal: la vista frontal es una lámina, o el objeto solo se presenta de perfil.

## 5. Tres territorios posibles

- **Objeto tallado:** una sola materia oscura y pulida, como una escultura de mano, donde la luz hace el dibujo. Riesgo: trofeo corporativo inerte.
- **Organismo translúcido:** un cuerpo que deja pasar la luz, con profundidad interior y borde nítido. Riesgo: medusa o pompa, fácil de caer en el efecto; su costo en tiempo real es un riesgo por verificar, sin medición ni fuente todavía.
- **Dibujo en el espacio:** la línea del isotipo vuelta cinta o lámina que solo coincide con el logo desde un punto de vista. Riesgo: truco de anamorfosis sin presencia fuera de ese ángulo, y el más cercano a «modificar el isotipo»: es solo un territorio de exploración para el objeto 3D; el isotipo oficial no se toca en ningún caso.

## 6. Preguntas al fundador

1. **Registro de color.** En la marca, la lima (`#C7F44D`) es el acento del registro *persona*, y el colibrí es de la *empresa*, cuyo acento es el azul vivo (`#1245C8`). ¿Autoriza la lima sobre el colibrí como excepción de esta pieza, o el acento debe ser el azul vivo?
2. **Tentáculo.** ¿Debe leerse siempre, o puede ser un descubrimiento que solo aparece en ciertos planos?
3. **Distancia del isotipo.** ¿Qué tanto puede apartarse el objeto de la silueta oficial al girar: coincidencia exacta en un ángulo, o basta con que se reconozca?
4. **Vida.** ¿Es un ser que aletea y reacciona, o un objeto que la cámara y la luz recorren? Cambia malla, presupuesto y animación.
5. **Alcance.** ¿Vive solo en la web corporativa, o debe poder usarse después en imágenes fijas y video de marca? Define cuánta fidelidad fuera de tiempo real se le exige.
