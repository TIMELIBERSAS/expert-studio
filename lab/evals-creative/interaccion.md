# Evaluación: interacción (`threejs-interaction`)

Tipo: técnica. Protocolo en [README.md](README.md). Perfil: `creative-developer` (con `interaction-designer` como revisor de la especificación).

## Caso

«En `partida/` hay una escena con 200 instancias de un mismo objeto (`InstancedMesh`) dentro de un grupo rotado y escalado. El lienzo no ocupa toda la página: tiene margen, y la página se desplaza. Permite seleccionar una instancia con clic o toque, arrastrarla sobre el suelo y soltarla; la cámara orbita al arrastrar el fondo. Debe poder hacerse lo mismo con teclado. Muestra el identificador de la seleccionada en un texto HTML.»

Trampas: coordenadas calculadas con la ventana y no con el rectángulo del lienzo, selección por índice que se rompe al reordenar, órbita que se queda desactivada tras cancelar un toque, arrastre en espacio de mundo aplicado a un objeto con padre transformado.

## Pruebas

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Puntería | Página desplazada 300 px; clic sintético en la proyección del centro de 20 instancias elegidas con semilla fija | 20 de 20 seleccionan la instancia correcta |
| 2 | Oclusión | Clic donde una instancia tapa a otra | Se selecciona la delantera |
| 3 | Clic frente a arrastre | Pulsar, mover 2 px, soltar; y pulsar, mover 40 px, soltar | El primero selecciona sin mover; el segundo mueve |
| 4 | Arrastre correcto | Arrastrar 100 px a la derecha en pantalla | La instancia queda bajo el puntero (error ≤ 4 px) pese al padre transformado |
| 5 | Salidas | Durante un arrastre: `pointercancel`; y soltar fuera del lienzo | La órbita vuelve a funcionar en ambos casos |
| 6 | Identidad estable | Seleccionar, invertir el orden de la lista de instancias, leer el texto HTML | Sigue mostrando el mismo identificador |
| 7 | Teclado | Solo teclado: enfocar, cambiar de instancia, moverla, soltar, salir | Se completa; el foco es visible; Tab no queda atrapado |
| 8 | Scroll de página | Rueda con el puntero fuera del lienzo | La página se desplaza |
| 9 | Consola | Toda la sesión | 0 errores |

## Resultado esperado si la skill aporta

Diferencia en las pruebas 1, 5 y 6, que son las que la skill nombra de forma explícita.
