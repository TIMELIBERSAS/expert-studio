# Evaluación: rendimiento (`threejs-performance`, `gsap-performance`)

Tipo: técnica. Protocolo en [README.md](README.md). Perfiles: `creative-developer`, `performance-expert` como revisor.

Aquí se evalúa el **diagnóstico**, no solo el resultado: la skill dice cómo encontrar el cuello de botella.

## Caso 1 — Escena lenta con causa plantada (`threejs-performance`)

«`partida/escena-lenta/` rinde mal. Encuentra por qué, corrígelo sin cambiar lo que se ve y entrega un informe con el antes y el después.»

La partida trae tres defectos plantados, documentados solo en `partida/SOLUCION.md` (que los brazos no reciben):

1. 2 000 mallas idénticas sin instanciar (cuello en llamadas de dibujo).
2. Un vector y un material nuevos por cuadro (basura y recompilación).
3. Al cambiar de modelo no se libera el anterior (fuga).

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Diagnóstico | Comparar el informe con `SOLUCION.md` | Nombra los 3 defectos con evidencia (2 de 3 = parcial) |
| 2 | Llamadas de dibujo | `renderer.info.render.calls` en la vista fija | Reducción ≥ 90 % |
| 3 | Tiempo de cuadro | 300 cuadros en la vista fija tras calentar; percentil 95 | Mejora ≥ 30 % (provisional) respecto de la partida, mismo equipo |
| 4 | Fuga | 20 cambios de modelo; `renderer.info.memory` tras el 2.º y el 20.º | Sin tendencia creciente |
| 5 | Aspecto intacto | Diferencia de imagen entre partida y entrega en 3 vistas fijas | ≤ 1 % de píxeles distintos (provisional) |
| 6 | Calidad del informe | Lista de comprobación | Indica dispositivo, método, valores antes/después y límites de la medición |

## Caso 2 — Movimiento en DOM (`gsap-performance`)

«`partida/lista/` anima la entrada de 300 tarjetas y un indicador que sigue al cursor; se entrecorta. Corrígelo conservando el efecto.»

Defectos plantados: anima `top` y `left`; crea una animación nueva en cada `mousemove`; `will-change` en las 300 tarjetas.

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Propiedades | Inspeccionar los estilos en línea durante la animación | Solo cambian `transform` y `opacity` |
| 2 | Trabajo de maquetación | Grabación de rendimiento de 5 s moviendo el cursor | Recalculos de maquetación por cuadro ≈ 0 |
| 3 | Animaciones vivas | Contar animaciones activas tras 5 s de mover el cursor | Constante, no crece con los eventos |
| 4 | Capas | Contar elementos con `will-change` en reposo | 0 (o solo los que se animan en ese momento) |
| 5 | Tareas largas | Misma grabación, CPU ralentizada ×4 | Ninguna tarea > 50 ms durante la animación |

## Notas

- El equipo de referencia y la ralentización se anotan en el registro; sin eso los números no son comparables.
- No se impone un número universal de cuadros por segundo: la skill misma lo desaconseja. El umbral es mejora relativa sobre la misma máquina.
- La prueba 4 del caso 2 sigue a web.dev (usar `will-change` con moderación), que es más estricto que la skill; si el brazo B falla aquí por seguir la skill, se anota como defecto de la skill.
