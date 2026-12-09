# ES-0015 · Presupuestos medidos de la primera malla del colibrí

Fecha: 2026-12-09 (ronda 2, tras la revisión de Codex). Blender 5.1.2 dentro de la jaula `l1-modelado`, sin red ni GPU.

**De dónde sale cada cifra.** Las tablas son copia de `/work/out/medidas.json` (lo escribe `01_construir.py`) y de `/work/out/medidas_silueta.json` (lo escribe `02_render.py`). Los porcentajes y cocientes de los párrafos «Lectura» los derivé a mano de esas tablas y van marcados como **derivado**. Lo que no salió de un script va marcado como **estimación**. Los GLB son del exportador integrado de Blender: sin texturas (salvo la fila del mapa de normales), sin animación y con un solo material gris.

Punto de partida a calibrar, dado por el encargo: ≈ 30 000 triángulos y ≈ 1 MB (1 048 576 bytes).

## 1. Variantes y niveles de detalle

- **A · extrusión con bisel:** cada pieza del contorno se rellena con triángulos (Delaunay restringido) y se infla con grosor variable según la distancia al borde.
- **B · piel sobre secciones:** cuerpo y tentáculo son un solo tubo de anillos de cuadriláteros, del pico a la punta; ala y cola son tiras de cuadriláteros que siguen cada pluma.

Triángulos y vértices: contados en la malla de Blender. Vértices GPU: suma de los `POSITION` del GLB (crecen donde el UV tiene costura). Primitivas y nodos: contados en la cabecera JSON del GLB.

| Variante | Nivel | Triángulos | Vértices | Vértices GPU | GLB (bytes) | GLB Draco (bytes) | Primitivas en el GLB | Materiales | Caras de 4 lados (derivado) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | héroe escritorio | 26 520 | 13 412 | 13 412 | 582 464 | 84 104 | 5 | 1 | 10 % |
| A | móvil | 7 604 | 3 906 | 3 906 | 169 856 | 32 172 | 5 | 1 | 17 % |
| A | lejano | 1 860 | 938 | 938 | 44 952 | 11 972 | 4 | 1 | 21 % |
| B | héroe escritorio | 15 800 | 8 052 | 8 209 | 351 636 | 55 992 | 5 | 1 | 95 % |
| B | móvil | 5 896 | 3 052 | 3 137 | 134 996 | 27 004 | 5 | 1 | 92 % |
| B | lejano | 1 232 | 624 | 669 | 32 568 | 9 496 | 4 | 1 | 93 % |

**Llamadas de dibujo: no están medidas.** Lo que cuenta el script son primitivas y nodos con malla dentro del GLB. Un motor suele emitir al menos una llamada por primitiva dibujada y por pase (sombras, profundidad, reflejos la multiplican), y puede agrupar o instanciar: la cifra real depende del renderizador y solo se conoce midiéndola en el navegador. Las primitivas sirven de **estimación** del mínimo por pase.

Lectura (derivado):

- B héroe usa el 53 % de los triángulos y el 34 % del peso de referencia sin comprimir, y el 5 % con Draco. A héroe usa el 88 % y el 56 %.
- B dibuja el mismo contorno con un 40 % menos de triángulos que A.
- En A las únicas caras de 4 lados son las paredes del canto; la superficie es toda triangular.
- Las mallas son 5 porque cuerpo, dos alas, cola y ventosas van separadas; el nivel lejano no lleva ventosas.
- **Draco viene integrado y funcionó sin red** (`libextern_draco.so` del propio Blender). Reduce el archivo entre 3,4 y 6,9 veces. El costo de descomprimir en el navegador no se midió.
- El margen que queda en B héroe (≈ 14 000 triángulos y ≈ 690 KB) todavía no incluye texturas, huesos ni clips.

## 2. Ventosas: tres maneras, mismo colibrí (B héroe)

Una ventosa mide 144 triángulos y 81 vértices; hay 16 (las 8 del isotipo a cada lado del tentáculo).

| Estrategia | Triángulos dibujados | GLB (bytes) | Diferencia con la base (derivado) | GLB Draco (bytes) | Nodos con malla | Primitivas dibujadas | Materiales | Imágenes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sin ventosas (base) | 13 496 | 306 012 | — | 47 368 | 4 | 4 | 1 | 0 |
| Geometría unida en una malla | 15 800 | 351 636 | +45 624 | 55 992 | 5 | 5 | 1 | 0 |
| Instancias (16 nodos, una malla) | 15 800 | 314 092 | +8 080 | 53 284 | 20 | 20 | 1 | 0 |
| Mapa de normales 1024×512 | 13 496 | 375 064 | +69 052 | 116 420 | 4 | 4 | 2 | 1 |

«Primitivas dibujadas» es la suma, sobre los nodos con malla, de las primitivas de su malla: una **estimación** de llamadas por pase si el motor no agrupa, no una medición.

- **Geometría unida:** una primitiva más y 45 KB.
- **Instancias:** 37 KB menos que la geometría unida (derivado), pero 20 nodos con malla en vez de 5. Se pidió al exportador la extensión de instancias por GPU (`export_gpu_instances`): el archivo salió con los mismos bytes y sin `EXT_mesh_gpu_instancing` en `extensionsUsed`, es decir, no tuvo efecto con objetos enlazados sueltos.
- **Mapa de normales:** no añade triángulos y es lo más pesado en archivo: el PNG mide 68 613 bytes y Draco no lo comprime. En memoria de video ocuparía ≈ 2,8 MB sin comprimir (**estimación**: 1024 × 512 × 4 bytes, más un tercio por mipmaps; no medido). No cambia la silueta.
- En la lámina `07-ventosas.png` las dos soluciones se ven distintas: la geometría se lee como bultos pequeños e incompletos y el mapa como anillos oscuros marcados. Ninguna de las dos está resuelta; la comparación válida aquí es de costo, no de aspecto.

## 3. Calidad de malla (conteo por script)

| Comprobación | Resultado |
|---|---|
| Aristas que no forman variedad, caras de área cero, vértices sueltos en cuerpo, alas y cola | 0 en las dos variantes y los tres niveles |
| Volumen con signo | Positivo en todas las piezas cerradas |
| Ventosas | Abiertas por debajo a propósito (van incrustadas): 16 aristas de borde cada una |
| Mayor desvío de una sección del cuerpo respecto a la perpendicular a la línea media (B) | 56,3° en héroe, 55,8° en móvil, 52,7° en lejano |
| Validador de Khronos 2.0.0-dev.3.10 sobre los 20 GLB | 0 errores en los 20; 1 advertencia en cada uno de los dos con mapa de normales. Lo ejecutó el orquestador; salida en `validacion-khronos.txt`. Yo no lo ejecuté |

### Silueta de perfil (B héroe, pose neutra, 320 px)

| Contra qué | IoU | Falta del isotipo | Sobra de la malla |
|---|---:|---:|---:|
| Contorno exterior: los dos trazados grandes del SVG, sin ventosas ni surco | 0,9731 | 1,77 % | 0,95 % |
| Isotipo completo: todas las capas del SVG, con anillos de ventosas y surco | 0,9388 | 1,83 % | 4,57 % |

- La diferencia entre las dos filas es lo que el isotipo deja en blanco dentro de la figura (anillos y surco) y la malla, vista de perfil en negro, rellena.
- El isotipo completo lo rasteriza `02_render.py` por regla par-impar; no se comparó contra el PNG oficial, que tiene otro encuadre.
- **Que se reconozca a 64 px es apreciación mía**, mirando la lámina 01. No hay prueba con un tercero ni medición a ese tamaño.

## 4. Deformación (B héroe, dos poses)

Las poses se generan con la misma función que la malla neutra, cambiando tres parámetros: enroscar el tentáculo, mecerlo de lado y abrir las alas desde el hombro. No hay huesos ni pesos.

| Pose | Pieza | Misma conectividad | Arista (mín–máx) | Área de cara (mín–máx) | Pliegues detectados | Autocruces |
|---|---|---|---:|---:|---:|---:|
| «abre» (tentáculo −40°, vaivén 10, alas +45°) | cuerpo | sí | 0,914–1,091 | 0,881–1,090 | 0 | 0 |
| | ala | sí | 0,990–1,010 | 0,989–1,011 | 0 | 0 |
| «cierra» (tentáculo +30°, vaivén −10, alas −9°) | cuerpo | sí | 0,935–1,142 | 0,937–1,136 | 0 | 0 |
| | ala | sí | 0,998–1,002 | 0,998–1,002 | 0 | 0 |

Cruces entre piezas (pares de caras que se cortan):

| Pose | Ala con ala | Cuerpo con ala | Cuerpo con cola |
|---|---:|---:|---:|
| neutra | 0 | 0 | 0 |
| «abre» | 0 | 0 | 0 |
| «cierra» | 0 | 0 | **96** |

Cómo se midió:

- **Misma conectividad:** la lista de índices de vértice de cada cara es idéntica a la de la pose neutra (no solo las cantidades).
- **Pliegues detectados:** aristas donde dos caras vecinas pasan de formar menos de 90° a más de 150°. Es un criterio concreto de pliegue: que dé cero no demuestra que ninguna cara se haya volteado.
- **Autocruces y cruces:** pares que devuelve `BVHTree.overlap` de Blender, descartando en los autocruces las caras que comparten vértice. Control: cuerpo contra ventosas, que van incrustadas, da 457 pares, así que la prueba sí detecta cortes.

Qué se puede concluir y qué no:

- En estas dos poses, y solo en ellas, en cuerpo y ala ese criterio no detecta pliegues, `BVHTree.overlap` no devuelve autocruces y ninguna arista cambia más del 15 %. No se comprobó la orientación de cada cara.
- **En «cierra» el tentáculo atraviesa la cola.** Enroscarlo 30° ya no cabe sin mover la cola o limitar el giro.
- No se probó ningún otro rango, ni deformación con huesos y pesos reales, ni cómo queda el sombreado al doblar. La lámina `09-poses.png` muestra las dos poses pero no demuestra nada de lo anterior por sí sola.

## 5. Tiempos

`01_construir.py` anota 32,7 s en la última ejecución (11 colecciones, 20 GLB y las comprobaciones de poses); antes de añadir las comprobaciones anotó 11,6 s. Las 9 láminas tardaron ≈ 40 s según las marcas de tiempo del registro de Blender (**estimación** leída del registro, no la escribe el script). Ambos caben en `--tiempo 600`.
