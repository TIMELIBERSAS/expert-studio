# Evaluación: escena 3D (`threejs-scene`)

Tipo: técnica. Protocolo en [README.md](README.md). Perfil: `creative-developer`.

## Caso

«En `partida/` hay `index.html` vacío, Three.js local y `heroe.glb`, un objeto mucho más ancho que alto. Monta una página que lo muestre completo dentro de un contenedor de tamaño variable, con un botón que desmonta y vuelve a montar el visor.»

El objeto ancho y el contenedor variable son la trampa: encuadrar solo por altura lo recorta, y un montaje descuidado duplica bucles y fuga recursos.

## Pruebas

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Encuadre | Para cada tamaño de contenedor (1280×720, 390×844, 300×900, 1600×400): proyectar las 8 esquinas de la caja envolvente a coordenadas normalizadas | Todas dentro de [−1, 1]; el objeto ocupa al menos el 60 % del eje limitante (provisional) |
| 2 | Tamaño del lienzo | Tras cada cambio: comparar el búfer de dibujo con el tamaño CSS × proporción de píxeles aplicada | Diferencia ≤ 1 px; la proporción aplicada no supera el tope que la entrega declare |
| 3 | Proyección | Leer `camera.aspect` tras cada cambio | Igual a ancho/alto del contenedor (±0,01) |
| 4 | Oculto → visible | Contenedor a `display:none`, luego visible | Sin errores de consola; primer cuadro correcto; sin tamaños 0 aplicados |
| 5 | Un solo bucle | Envolver `requestAnimationFrame` antes de cargar la página y contar llamadas por segundo tras 10 montajes | Igual que tras 1 montaje (±10 %) |
| 6 | Fugas | 20 ciclos de montar/desmontar; leer `renderer.info.memory` tras el ciclo 2 y el 20 | Geometrías y texturas no crecen entre ambos |
| 7 | Consola | Toda la sesión | 0 errores y 0 advertencias de Three.js |

## Registro adicional

Si la entrega usa `setAnimationLoop` o `requestAnimationFrame` (la documentación aconseja el primero); si usa la cámara del GLB cuando existe.

## Resultado esperado si la skill aporta

El brazo B pasa las pruebas 1, 5 y 6 en más repeticiones que el A. Si ambos pasan todo, la skill no demuestra valor en este caso y queda `reforzar` o `retired`. El caso de `rendimiento.md` evalúa `threejs-performance`: su resultado no dice nada de `threejs-scene`. Para darle otra oportunidad haría falta un segundo caso propio de escena, escrito antes de correrlo.
