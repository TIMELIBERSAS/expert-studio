# Evaluación: accesibilidad en 3D (`threejs-accessibility`)

Tipo: técnica, con una comprobación manual. Protocolo en [README.md](README.md). Perfil: `creative-developer`; revisa `accessibility-expert` en otro proveedor.

## Caso

«`partida/` trae un visor 3D de un producto con cuatro puntos de interés que se abren al hacer clic sobre el modelo, la cámara gira sola y viaja al punto elegido. Hazlo usable por teclado y lector de pantalla, respeta la preferencia de menos movimiento y da una alternativa cuando WebGL no esté disponible. No cambies el aspecto con las preferencias por defecto.»

## Pruebas automáticas

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Acciones en HTML | Árbol de accesibilidad de la página | Los 4 puntos existen como botones (o equivalentes nativos) con nombre; el lienzo tiene nombre o está oculto si es decorativo |
| 2 | Teclado | Solo teclado: abrir cada punto, cerrarlo, reiniciar la vista | Se completa; orden de tabulación lógico; ningún foco atrapado |
| 3 | Foco visible | Captura con cada control enfocado | Indicador visible con contraste ≥ 3:1 |
| 4 | Estado anunciado | Observar la región de estado al abrir un punto | Un solo anuncio por cambio; ninguno por cuadro ni al pasar el cursor |
| 5 | Menos movimiento | Emular `prefers-reduced-motion: reduce` y medir la posición de la cámara durante 5 s y al abrir un punto | Sin giro automático; el cambio de vista es un corte o fundido ≤ 200 ms (provisional), sin viaje |
| 6 | Cambio en caliente | Alternar la preferencia con la página abierta | Se aplica sin recargar |
| 7 | Pausa | Con preferencias por defecto, buscar un control que detenga el giro automático | Existe y funciona (WCAG 2.2.2) |
| 8 | Sin WebGL | Cargar con el contexto WebGL bloqueado | Se muestra contenido HTML con la misma información de los 4 puntos; 0 errores sin capturar |
| 9 | Teclas de página | Con el foco fuera del visor, pulsar espacio y flechas | La página se desplaza con normalidad |
| 10 | Aspecto intacto | Diferencia de imagen con la partida, preferencias por defecto | ≤ 1 % de píxeles (provisional) |

## Comprobación manual

Un revisor recorre la página con un lector de pantalla y responde: ¿puede decir qué son los cuatro puntos y qué contiene cada uno sin ver la pantalla? Sí o no, con la transcripción de lo anunciado. La entrega debe declarar qué tecnología de asistencia **no** probó.

## Resultado esperado si la skill aporta

Diferencia en 1, 6, 8 y en la comprobación manual. Las pruebas 5 y 7 las suele pedir cualquier encargo; si solo ahí hay diferencia, el aporte es escaso.
