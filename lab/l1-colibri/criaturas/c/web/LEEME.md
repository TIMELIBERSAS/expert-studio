# Plumaje en tiempo real — prueba de viabilidad (ES-0034, entregable 7)

Página de prueba, no producto. Three.js 0.187.0 ya auditado (`lab/l1-colibri/visor/node_modules/three`, no versionado);
ninguna dependencia nueva, ninguna petición fuera de 127.0.0.1. Todo se genera en código: no hay modelos ni imágenes.

## Abrir

```
python3 -m http.server 8141 --bind 127.0.0.1 --directory lab
```

y abrir `http://127.0.0.1:8141/l1-colibri/criaturas/c/web/`.

| Parámetro | Qué hace |
|---|---|
| `?nivel=heroe\|medio\|modesto\|pila` | héroe y medio: escamas instanciadas; modesto: malla lisa con mapa de normales; pila: tarjetas superpuestas |
| `?material=pelicula\|iridiscencia\|plano` | sombreado propio, `iridescence` de `MeshPhysicalMaterial`, o control sin efecto |
| `?vista=matriz` | los tres niveles con los dos sombreados en una sola imagen |
| `?vista=khr` | `iridescence` a seis grosores de película (150–500 nm) |
| `?vista=barrido` | mide las doce configuraciones y las deja en `window.__medidas` |
| `?p=0…1` | fija el ángulo (−35° a +35°); sin él gira por tiempo, y se detiene con movimiento reducido |
| `?grosor=`, `?grosor_khr=`, `?pila=` | nm de la película propia, nm de `iridescence`, número de tarjetas |

## Qué hay en la muestra

- **Garganta**: casquete cubierto de escamas pequeñas y redondeadas en filas alternas (`InstancedMesh`, una llamada).
- **Primaria**: una pluma larga con raquis y barbas estriadas (mapa de normales y de dirección de barbas generados en
  código); en el nivel modesto es una tarjeta de dos triángulos recortada con `alphaTest` + `alphaToCoverage`.
- **Sombreado propio** (`pelicula.js`): base casi negra, reflejo de lóbulo estrecho y anisótropo siguiendo las barbas,
  color por interferencia que va de cian-cobalto de frente a ultramar y violeta en rasante, lámina inclinada ~20°
  («persiana») con variación por pluma para que el destello se rompa, puntas que viran a violeta. Sin emisión.

## Qué mide y qué no

- `llamadas_de_dibujo` y `triangulos`: `renderer.info` de un cuadro.
- `sobredibujado`: la escena dibujada con un material aditivo plano y leída de vuelta; capas por píxel con y sin
  prueba de profundidad.
- `ms_por_cuadro_forzado`: cuarenta cuadros seguidos y una lectura que obliga a la GPU a terminar. Sirve para comparar
  materiales y niveles **entre sí en un mismo equipo**. No es fps ni rendimiento de un equipo real.
