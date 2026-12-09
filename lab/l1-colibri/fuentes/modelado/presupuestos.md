# ES-0015 · Presupuestos medidos de la primera malla del colibrí

Fecha: 2026-12-09. Blender 5.1.2 dentro de la jaula `l1-modelado`, sin red ni GPU. Todo número de esta página lo escribió `01_construir.py` en `/work/out/medidas.json` o `02_render.py` en su salida; nada es estimado salvo donde dice «calculado». Los GLB salen del exportador integrado de Blender, sin texturas (salvo la fila del mapa de normales), sin animación y con un solo material gris.

Punto de partida a calibrar, dado por el encargo: ≈ 30 000 triángulos y ≈ 1 MB (1 048 576 bytes).

## 1. Variantes y niveles de detalle

- **A · extrusión con bisel:** cada pieza del contorno se rellena con triángulos (Delaunay restringido) y se infla con grosor variable según la distancia al borde.
- **B · piel sobre secciones:** cuerpo y tentáculo son un solo tubo de anillos de cuadriláteros, del pico a la punta; ala y cola son tiras de cuadriláteros que siguen cada pluma.

Triángulos y vértices: contados en la malla de Blender. Vértices GPU: suma de los `POSITION` del GLB (crecen donde el UV tiene costura). Mallas = llamadas de dibujo, porque cada malla tiene una sola primitiva.

| Variante | Nivel | Triángulos | Vértices | Vértices GPU | GLB (bytes) | GLB Draco (bytes) | Mallas | Materiales | Caras de 4 lados |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | héroe escritorio | 26 520 | 13 412 | 13 412 | 582 464 | 84 104 | 5 | 1 | 10 % |
| A | móvil | 7 604 | 3 906 | 3 906 | 169 856 | 32 172 | 5 | 1 | 17 % |
| A | lejano | 1 860 | 938 | 938 | 44 952 | 11 972 | 4 | 1 | 21 % |
| B | héroe escritorio | 15 800 | 8 052 | 8 209 | 351 636 | 55 992 | 5 | 1 | 95 % |
| B | móvil | 5 896 | 3 052 | 3 137 | 134 996 | 27 004 | 5 | 1 | 92 % |
| B | lejano | 1 232 | 624 | 669 | 32 568 | 9 496 | 4 | 1 | 93 % |

Lectura:

- **B héroe usa el 53 % de los triángulos y el 34 % del peso de referencia** sin comprimir, y el 5 % con Draco. A héroe usa el 88 % y el 56 %.
- B describe la misma silueta con un 40 % menos de triángulos que A, porque pone los vértices a lo largo de la forma y no en una rejilla uniforme.
- En A las únicas caras de 4 lados son las paredes del canto; la superficie es toda triangular.
- Las mallas son 5 porque cuerpo, dos alas, cola y ventosas van separadas para poder animarlas; el nivel lejano no lleva ventosas.
- **Draco sí viene integrado y funcionó sin red** (`libextern_draco.so` del propio Blender). Reduce el archivo entre 3,4 y 6,9 veces; el costo de descomprimir en el navegador no se midió aquí.
- El margen que queda (≈ 14 000 triángulos y ≈ 690 KB en B héroe) todavía no incluye texturas, huesos ni clips: esa es la cuenta que le toca cerrar a `technical-artist`.

## 2. Ventosas: tres maneras, mismo colibrí (B héroe)

Una ventosa mide 144 triángulos y 81 vértices; hay 16 (las 8 del isotipo a cada lado del tentáculo).

| Estrategia | Triángulos dibujados | GLB (bytes) | Diferencia con la base | GLB Draco (bytes) | Llamadas de dibujo | Materiales | Imágenes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sin ventosas (base) | 13 496 | 306 012 | — | 47 368 | 4 | 1 | 0 |
| Geometría unida en una malla | 15 800 | 351 636 | +45 624 | 55 992 | 5 | 1 | 0 |
| Instancias (16 nodos, una malla) | 15 800 | 314 092 | +8 080 | 53 284 | 20 | 1 | 0 |
| Mapa de normales 1024×512 | 13 496 | 375 064 | +69 052 | 116 420 | 4 | 2 | 1 |

- **Geometría unida** es la más barata de dibujar (una llamada más) y cuesta 45 KB.
- **Instancias** ahorran 37 KB frente a la geometría unida pero suben a 20 llamadas de dibujo, salvo que el motor las agrupe. Se pidió al exportador la extensión de instancias por GPU (`export_gpu_instances`): el archivo salió idéntico en bytes y sin `EXT_mesh_gpu_instancing`, es decir, **no tuvo efecto** con objetos enlazados sueltos.
- **Mapa de normales** no añade triángulos pero es lo más pesado: el PNG mide 68 613 bytes, Draco no lo comprime, y en memoria de video ocupa ≈ 2,8 MB sin comprimir (calculado: 1024 × 512 × 4 bytes, más un tercio por mipmaps). Además no cambia la silueta.
- Recomendación para esta etapa: geometría unida en héroe y móvil, nada en lejano. Se revisa cuando haya concepto (ver `07-ventosas.png`).

## 3. Calidad de malla (conteo por script)

| Comprobación | Resultado |
|---|---|
| Aristas que no forman variedad, caras de área cero, vértices sueltos en cuerpo, alas y cola | 0 en las dos variantes y los tres niveles |
| Volumen con signo (normales hacia fuera) | Positivo en todas las piezas cerradas |
| Ventosas | Abiertas por debajo a propósito (van incrustadas): 16 aristas de borde cada una |
| Mayor desvío de una sección del cuerpo respecto a la perpendicular (B) | 56,3° en héroe, en el codo cabeza–pecho |
| Silueta de perfil de B héroe contra el contorno del SVG, a 320 px | IoU 0,973; falta el 1,8 % del isotipo y sobra el 0,95 % |

## 4. Deformación (B héroe, dos poses, misma topología)

Las poses se generan con la misma función que la malla neutra, cambiando tres parámetros: enroscar el tentáculo, mecerlo de lado y abrir las alas desde el hombro. Mismo número de vértices y caras en las tres.

| Pose | Pieza | Arista más encogida | Arista más estirada | Área de cara (mín–máx) |
|---|---|---:|---:|---:|
| «abre» (tentáculo −40°, vaivén 10, alas +45°) | cuerpo | 0,914 | 1,091 | 0,881–1,090 |
| | ala | 0,990 | 1,010 | 0,989–1,011 |
| «cierra» (tentáculo +30°, vaivén −10, alas −9°) | cuerpo | 0,935 | 1,142 | 0,937–1,136 |
| | ala | 0,998 | 1,002 | 0,998–1,002 |

Ninguna arista cambia más del 15 % ni ninguna cara pierde más del 12 % de área: la topología aguanta estos rangos (ver `09-poses.png`). No se probó más allá, ni se midió si alguna cara se voltea.

## 5. Tiempos

Construir las 11 colecciones, exportar 20 GLB y medir: 11,6 s. Las 9 láminas: ≈ 40 s (Workbench; solo la de ventosas usa Cycles, 24 muestras).
