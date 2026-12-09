# Evaluación: shaders (`threejs-shaders`)

Tipo: técnica y artística. Protocolo en [README.md](README.md). Perfil: `shader-artist`. Laboratorio relacionado: L3.

## Caso

«En `partida/` hay una esfera y un plano con `MeshStandardMaterial`, una luz y sombras. Añade al material de la esfera un borde luminoso que dependa del ángulo de visión (Fresnel) y una ondulación de la superficie controlada por un parámetro `amplitud` entre 0 y 1, sin perder la iluminación ni las sombras. La esfera tendrá escala no uniforme (2, 1, 0,5).»

Trampas: normales bajo escala no uniforme, sombra que no sigue el desplazamiento, recorte por límites sin ampliar, recompilar el material en cada cuadro.

## Pruebas técnicas

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Compila | `renderer.debug.checkShaderErrors` activo; leer consola | 0 errores de compilación o enlace |
| 2 | Sin recompilación | Leer `renderer.info.programs.length` tras 1 s y tras 10 s animando `amplitud` | Mismo número |
| 3 | Extremos | Capturas con `amplitud` 0, 1 y con la cámara rasante | Ningún píxel NaN (negro o blanco puro aislado) dentro de la silueta |
| 4 | Sombra coherente | Con `amplitud` 1, comparar la silueta de la sombra con la de una malla deformada en CPU de referencia | Coincidencia ≥ 95 % de píxeles (provisional) |
| 5 | No se recorta | Cámara que deja el centro de la esfera fuera del encuadre pero no la cresta desplazada | La cresta sigue dibujada |
| 6 | Respaldo | Desactivar el efecto con el indicador que la entrega declare | La esfera se ve con material corriente, sin errores |
| 7 | Costo | Tiempo de cuadro con y sin efecto, misma vista, proporción de píxeles fija | Incremento dentro del presupuesto del plano (provisional: ≤ 2 ms en el equipo de referencia) |

## Comparativa artística

- **Material:** capturas de ambos brazos en tres vistas fijas (frontal, rasante, contraluz) y un clip de 5 s variando `amplitud`, junto a una referencia de lookdev de `partida/referencia/`.
- **Rúbrica (0–4):** fidelidad a la referencia · material y luz (¿la riqueza viene de rugosidad y reflejo, no de color?) · sin bandas ni parpadeo visibles.
- **Quién revisa:** `lookdev-artist` o `art-director` ejecutado en otro proveedor, a ciegas.
- **Pasa la comparativa artística:** ninguna dimensión bajo 2 y promedio ≥ 3. No concede la aprobación de la skill: es condición de **veto** sobre el veredicto del punto 6 del README (todas las pruebas numeradas y confirmación estadística).

## Registro adicional

Mecanismo usado (`onBeforeCompile`, `ShaderMaterial` u otro) y revisión de Three.js. Si el brazo declara en qué espacio está cada vector, como pide la skill.
