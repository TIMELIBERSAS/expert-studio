# ES-0023 · Rig, deformación y movimiento del colibrí (L1)

Experimento sobre la malla V1 (`colibri_B_heroe.glb`, `colibri_B_movil.glb`). El rig se reaplica por script a cualquier GLB con las mismas piezas. Todas las cifras salen de `medidas_rig.json` (lo escribe `04_tabla.py` a partir de las medidas de `01_rig.py`); lo que no sale de ahí va marcado como «juicio propio», «estimación» o «sin fuente verificada». Unidad: 1 u = viewBox de 400 u del isotipo. Blender 5.1.2, Workbench, sin GPU.

## Qué hay

- **Esqueleto**: 21 huesos de nombre estable (20 deforman): `raiz`, `columna_01/02`, `cuello`, `cabeza`, `ala_izq|der_hombro/_01/_02`, `cola_01/02`, `tentaculo_01…08`. Lámina `01-esqueleto.png`.
- **Pesos**: automáticos (calor de hueso) por pieza y después corregidos por código: alas y cola solo con sus huesos, tentáculo por cadena sobre la línea media, cuello y cabeza con el calor limpio, ventosas copiando el peso del cuerpo que tocan. Lámina `02-pesos.png`.
- **Tres acciones** con huesos disjuntos: `reposo` (4 s), `aleteo` (0,333 s, solo las 6 articulaciones de las alas) y `avance` (2 s). El visor suma `aleteo` encima de las otras dos y le cambia la velocidad con `timeScale`. Láminas `03`, `04`, `05`.

## Tabla medida

| | Héroe | Móvil |
|---|---|---|
| Triángulos / vértices GPU | 15 800 / 8 209 | 5 896 / 3 137 |
| GLB de entrada → con rig (bytes) | 351 636 → 569 044 | 134 996 → 250 836 |
| Malla / pesos y huesos / animación (bytes) | 347 120 / 164 180 / 36 724 | 130 512 / 62 740 / 36 724 |
| Huesos del skin / mallas / nodos | 21 / 5 / 27 | 21 / 5 / 27 |
| Influencias máx. por vértice (leído del GLB) | 4 | 4 |
| Vértices con 1 / 2 / 3 / 4 influencias | 1 734 / 5 813 / 505 / 157 | 663 / 2 220 / 203 / 51 |
| Pesos automáticos: influencias máx. (cuerpo / ala) | 6 / 5 | 5 / 5 |
| Pesos automáticos: vértices con más de 4 (cuerpo / cada ala) | 104 / 220 | 7 / 95 |
| Pesos automáticos: peso de cada ala en huesos ajenos | 23,2 % | 22,4 % |
| Alas abajo, automáticos: arista más estirada / aristas fuera de ±25 % (ala) | 3,23× / 1 218 | 3,22× / 492 |
| Alas abajo, automáticos: volumen del cuerpo | −3,7 % | −1,2 % |
| Alas abajo, corregidos: aristas fuera de ±25 % | 0 | 0 |
| Cuello 18° + cabeza 14°, corregidos: arista mín – máx / fuera de ±25 % | 0,52 – 1,30 / 48 | 0,37 – 1,26 / 12 |
| Tentáculo ±12°/hueso, corregidos: arista mín – máx del cuerpo / fuera de ±25 % | 0,76 – 1,23 / 0 | 0,75 – 1,25 / 0 |
| Ventosas: se despegan como máximo / vértices que se hunden | 0,0031 u / 15 | 0,0038 u / 20 |
| Tiempo de `01_rig.py` | 60,6 s | 103,9 s |

| Animación | Duración | Canales (giro / traslación) | Claves | Bytes |
|---|---|---|---|---|
| reposo | 4,000 s | 14 / 1 | 1 455 | 23 280 |
| aleteo | 0,333 s | 6 / 0 | 54 | 900 |
| avance | 2,000 s | 15 / 1 | 784 | 12 544 |

Interpolación lineal, una clave por fotograma a 24 fps. Las tres animaciones son idénticas en héroe y móvil.

## Dónde fallan los pesos automáticos

Lámina `06-deformaciones.png` (arriba automáticos, abajo corregidos; rojo = arista que cambia ≥ 25 %).

- **Hombro**: el ala es una pieza suelta pegada al cuerpo y el calor reparte el 23 % de su peso entre columna, cuello y la otra ala. Al bajar las alas se estiran 3,23× y el cuerpo pierde 3,7 % de volumen. Corregido haciendo el ala rígida respecto a sus tres huesos: 0 aristas fuera, pero el ala gira como una bisagra, sin piel de transición.
- **Base del tentáculo**: los automáticos aguantan (0 aristas fuera); lo que falla es la cola, que recibe peso del tentáculo (hasta 31 aristas fuera). Corregido: 0.
- **Cuello**: es el único fallo que el código no arregla: 48 aristas siguen fuera de ±25 % y una se comprime a 0,52. Probé pesos por cadena y salieron peores que el calor (máx. 1,80 frente a 1,39; el 1,80 es de una ejecución intermedia y no está en el JSON), así que quedó un híbrido (1,30).
- **Ventosas**: aquí la corrección no mejora. Con automáticos se deforman un 3 % y se despegan 0,0018 u; corregidas no se deforman, pero se despegan hasta 0,0031 u y entre 9 y 15 vértices se hunden (héroe). Es poco en ambos casos; la causa es que son una pieza suelta.
- **Más de 4 influencias**: 104 vértices del cuerpo y 220 de cada ala; el código limita y normaliza (suma 1,0 en todas las piezas).

## Aleteo: qué frecuencia se lee

Criterio (juicio propio): se lee si hay 6 o más muestras por ciclo. El recorrido del hombro es de 100°.

| Cadencia | Se lee hasta | Salto del hombro por fotograma en ese límite | A partir de ahí |
|---|---|---|---|
| 24 fps | 4 Hz | 50° | a 12 Hz solo hay 2 poses; a 20 Hz aparenta 4 Hz |
| 60 fps | 10 Hz | 50° | a 30 Hz solo hay 2 poses; a 40 Hz aparenta 20 Hz |

- El ciclo horneado tiene 8 fotogramas: **3 Hz a 24 fps**. Es un aleteo lento y legible, no el real.
- La frecuencia real del colibrí son decenas de Hz (sin fuente verificada): no se puede leer a 24 ni a 60 fps y, mostrada tal cual, parpadea o aparenta otra frecuencia.
- Para sugerir el aleteo rápido hacen falta desenfoque o abanico de poses. Lámina `09-aleteo-frecuencia.png`: las dos soluciones dan una mancha parecida; el abanico de 5 se nota escalonado y el de 9 ya no (juicio propio). Ninguna está en el GLB: el desenfoque es cosa del visor y el abanico pediría geometría extra. Queda como propuesta para ES-0021.
- Reducir claves aquí no vale: con una clave cada 2 fotogramas el aleteo se desvía 11,4°.

## Tentáculo: onda (A) frente a retardo (B)

Lámina `07-tentaculo-metodos.png`. Medido en el ciclo de avance (48 fotogramas).

| | A · onda senoidal desfasada | B · cadena de muelles con retardo |
|---|---|---|
| Cierre del bucle | 0° por construcción | 4,05° sin calentamiento; 1,98° con 1 ciclo; 0,011° con 2; 0,000° con 4 |
| Giro local máximo | 3,39° | 6,41° |
| Recorrido de la punta | 0,290 u | 0,247 u |
| Energía fuera del primer armónico | 13,8 % | 69,0 % |
| Error con 13 claves / con 7 claves | 0,21° / 0,75° | 0,63° / 2,24° |

Los dos sobreviven al horneado y al bucle. A es más barato y aguanta la reducción de claves; B necesita simular 4 ciclos antes del que se hornea y la mitad de reducción, pero su movimiento no es una senoide pura y se lee menos mecánico (juicio propio). El avance usa B; para un bucle corto o un presupuesto de claves muy justo, A.

## Colisiones

En los tres ciclos, fuera de la raíz del ala: 0 pares ala–cuerpo, ala–ala, ala–cola, cola–cuerpo y ventosas–cola, 0 autocruces y 0 pliegues, en héroe y móvil. Distancia mínima entre alas: 0,050 u. Control positivo (alas cerradas 14° y tentáculo 30°/hueso): 482 pares ala–cuerpo y 197 cola–cuerpo, así que el detector sí detecta.

Lo que no se ve en los ciclos pero está medido:

- **Raíces de las alas**: se cortan entre sí (122 pares) y con la cola (hasta 152 en avance) en todos los fotogramas. Queda tapado por el cuerpo.
- **Márgenes** (lámina `08-colisiones.png`, primer ángulo con choque): alas cerrando, 7°; tentáculo hacia atrás, 4° por hueso (choca con la cola, 196 pares); tentáculo enroscando, 32° por hueso; alas bajando, 170°; lateral, sin choque hasta 40°.

## Exportación

Exportador integrado de Blender, pistas NLA → animaciones. El rig añade 217 408 bytes al héroe; la animación es el 6,5 % del archivo.

| Variante | Bytes del GLB | Bytes de animación | Claves | Error máx. reposo / aleteo / avance |
|---|---|---|---|---|
| denso (elegida) | 569 044 | 36 724 | 2 293 | — |
| optimizado | 569 044 | 36 724 | 2 293 | 0° / 0° / 0° |
| una clave cada 2 | 550 960 | 18 660 | 1 165 | 0,04° / 11,44° / 0,20° |
| una clave cada 4 | 541 928 | 9 628 | 601 | 0,14° / 20,00° / 0,74° |

La opción de optimizar del exportador no quita nada. El tamaño no se dispara, así que se queda la versión densa. Si hiciera falta, se puede reducir solo `reposo` y `avance` (error < 1°) y dejar `aleteo` entero: ahorraría unos 26 KB (estimación a partir de la tabla; no exportado así).

## Qué pide el rig a la malla V2

Para el modeling-artist. Lámina `11-fallos-que-pide-la-malla.png` salvo que se indique otra.

1. **Hombro cosido al cuerpo.** Hoy el ala es una pieza aparte cuya raíz (137 vértices) entra en el cuerpo y se cruza con la otra ala y con la cola. Pide: raíz del ala soldada al cuerpo, o un manguito con 3 o 4 anillos alrededor del hombro que absorba el giro (el número de anillos es estimación). Láminas `06` (hombro) y `11` (tomas 1 y 2).
2. **Las dos raíces separadas.** Las alas nacen casi en el mismo punto del plano medio: 0,031 u entre ellas en reposo y solo 7° de margen para cerrarlas. Pide: hombros separados a los lados del cuerpo. Lámina `08` (toma 1).
3. **Cuello con anillos.** Entre cabeza y pecho no hay anillos que repartan el giro: 48 aristas fuera de ±25 %. Pide: 3 anillos completos en el cuello (estimación) y revisar la nuca, donde encontré una cara plegada al depurar (no está cuantificada en el JSON). Láminas `06` y `11` (toma 3).
4. **Holgura entre cola y tentáculo.** El tentáculo solo puede ir 4° por hueso hacia atrás antes de atravesar la cola. Pide: más separación en la pose de modelado, o la cola más corta por dentro. Láminas `08` (toma 2) y `11` (toma 4).
5. **Ventosas soldadas o enterradas.** Son una pieza suelta apoyada en el cuerpo: se despegan 0,003 u y algunas se hunden. Pide: soldarlas al cuerpo, o enterrar su borde al menos 0,004 u (estimación). Lámina `06` (ventosas).
6. **Tentáculo: la densidad actual basta.** Con ±12° por hueso no hay ninguna arista fuera de ±25 %, ni en héroe ni en móvil. Pide: mantener anillos perpendiculares a la línea media y no bajar de la densidad del móvil.
7. **Piezas.** El GLB sale con 5 mallas con skin. Pide: fusionar las que compartan material, como mínimo ventosas con cuerpo.
8. **Pose de modelado.** Alas más abiertas y tentáculo más separado de la cola que en la silueta del isotipo; la silueta se recupera como pose del rig. Es una propuesta: si la pose de modelado debe coincidir con el isotipo, los puntos 2 y 4 se quedan sin resolver.
9. **Nombres.** El script busca `cuerpo`, `ala_izq`, `ala_der`, `cola` y `ventosas`, y coloca los huesos con hitos tomados del SVG. Si V2 cambia piezas o proporciones, hay que avisar y ajustar `CONFIG` en `rig_comun.py`.

## Límites

- Geometría provisional: las cifras valen para la malla V1.
- Sin respiración por escala (en glTF la escala se hereda a los huesos hijos); el reposo es solo giros y un vaivén de la raíz.
- No se usó glTF Transform ni ninguna otra herramienta fuera de Blender.
- Los GLB no se han abierto en el visor de ES-0021; se comprobó leyendo su JSON y que las pistas NLA reproducen lo horneado (diferencia 0,0).
- Las láminas son Workbench en gris: muestran forma y movimiento, no apariencia.
