# ES-0033 — Plumaje (entregable 3) y movimiento (entregable 5)

Colibrí de anatomía natural, sin tentáculo ni apéndices. Marco: `objetivo-artistico-2026-12-10.md`. Cifras: `medidas.json` (salida de script). Lo que no lleva cifra es juicio propio.

## Láminas (en la jaula, `criaturas/b/entrega/`; destino `lab/l1-colibri/criaturas/b/plumaje/`)
| Archivo | Qué se ve |
|---|---|
| `plumaje-ave.png` | El ave completa con el patrón de la lámina: tres cuartos, cabeza, ala desde arriba, tres cuartos trasero |
| `plumaje-tractos.png` | Arriba, mapa de zonas en falso color; abajo, mapa de tallas (azul = menuda, rojo = larga). Lateral y dorsal |
| `plumaje-general.png` | Cuatro técnicas sobre el mismo cuerpo. Fila 1: en Blender. Fila 2: el GLB reimportado. Columnas: 1a, 1b, 2, 3 |
| `plumaje-detalle.png` | Lo mismo, cabeza y pecho de cerca |
| `movimiento-poses.png` | Reposo vivo, despegue, vuelo, giro |
| `movimiento-batido.png` | 8 cuadros del batido en ocho |

## Cómo se distribuye el plumaje (nada colocado a mano)
- **Cuerpo.** La piel lleva cinco campos por vértice: densidad por tracto, flujo, talla, tipo y color de zona. Un árbol de Geometry Nodes reparte puntos según la densidad, alinea cada pluma a la normal y al flujo, la alza un poco con ruido y le pone el molde de su tipo.
- **Alas y cola.** Una fórmula genera la nube de puntos guía con los mismos campos: 10 primarias sobre la mano, 6 secundarias, coberteras en filas, 10 rectrices. El mismo árbol la convierte en plumas. 200 piezas por ala y 30 en la cola.
- **Seis moldes**: escama (cabeza, garganta, pecho), contorno (dorso, vientre, rabadilla), cobertera, remera, secundaria, rectriz. Las tres últimas llevan raquis en relieve.
- **Tallas.** De 6 milésimas de unidad en la frente a 46 en la rabadilla, creciendo de forma gradual; el pecho algo más menudo que el dorso a la misma altura; primarias de 0,26 a 0,49 y rectrices de 0,26 a 0,30.
- **Zonas de color.** Corona ultramar, mejilla y garganta cian, dorso cobalto, pecho, vientre, coberteras, vuelo y cola; las puntas de alas y cola viran a violeta.
- **Sin fuente verificada:** el trazado de tractos. Los dos apterios (línea media ventral y flanco bajo el ala) son orientativos; la investigación no consiguió un mapa de pterilos del colibrí.

## Comparación de técnicas (mismo cuerpo de 5.328 triángulos, 1.716 plumas, misma luz)
| Técnica | Triángulos | GLB | ¿Sobrevive a glTF? |
|---|---|---|---|
| 1a Nodos, pluma detallada (240 tri) | 417.168 | 14,30 MB | Sí, realizando las instancias |
| 1b Nodos, pluma ligera (32 tri) | 60.240 | 1,84 MB | Sí, realizando las instancias |
| 1c Nodos sin realizar | 5.328 | 0,15 MB | **No: el plumaje no llega al archivo** |
| 2 Tarjetas con alfa y normal horneados | 12.192 | 0,77 MB | Sí; alfa recortado (`MASK`), dos texturas de 256 px |
| 3 Solo textura y normal (1024 px) | 5.328 | 3,12 MB | Sí; casi todo el peso son los dos PNG |

- Con la opción experimental de instancias del exportador, 1c sale con 1.722 nodos y 0,63 MB. No se reimportó: sin verificar cómo se ve ni si conserva el color por pluma.
- El color de zona, roto pluma a pluma, viaja como color de vértice en 1a, 1b y 2: se ve igual en la fila reimportada.
- Al reimportar, 1a y 1b pierden 3.432 triángulos: dos por pluma, los degenerados de la base y la punta.
- Hornear la técnica 3 costó 69 s (normal 7, oclusión 48, color 13). Hornear la tarjeta, menos de 1 s.
- A tamaño de lámina, 1a, 1b y 2 no se distinguen. La 3 pierde la silueta escamada y deja huecos negros donde el horneado no encontró pluma.
- No viajan: el relieve de barbas y el viraje a violeta de las puntas son nodos de material; para tiempo real hay que hornearlos.

## El ave completa
| Variante | Triángulos | GLB |
|---|---|---|
| Moldes detallados, densidad 1,5 | 1.040.656 (cuerpo 941.856; cada ala 42.432; cola 8.640) | 38,09 MB |
| Moldes ligeros, densidad 1,0 | 98.656 (cuerpo 81.456; cada ala 5.392; cola 1.120) | 3,32 MB |

El ala derecha reutiliza la malla de la izquierda, así que el archivo guarda menos triángulos de los que se dibujan. Construir el ave tarda entre 1 y 2 s.

## Recomendación
- **Héroe (primer plano, fotogramas, rama prerenderizada):** nodos con moldes detallados, renderizado en Cycles sin exportar. Es el único que sostiene la cabeza de cerca. No cabe en un navegador: 38 MB y un millón de triángulos.
- **Tiempo real en escritorio:** mezcla. Cuerpo liso con color y normal horneados (técnica 3) como fondo continuo, una capa de tarjetas (técnica 2) solo donde la silueta lo pide —corona, borde de la garganta, rabadilla— y alas y cola con moldes ligeros, que es donde está la silueta: 11.904 triángulos entre las dos alas y la cola. Suma estimada por debajo de 30.000 triángulos; es un cálculo, no una medida.
- **Equipo modesto:** técnica 3 en el cuerpo (5.328 triángulos) con alas y cola ligeras. El peso manda en las texturas, no en la malla: bajar a 512 px o comprimir antes de tocar la geometría.
- **Regla fija:** todo lo que salga a glTF pasa por «realizar instancias». Las instancias sin realizar desaparecen.

## Movimiento
- El ala es una pala rígida. Cada pose es una única rotación en el hombro (barrido, elevación y giro sobre el eje largo); no hay codo ni muñeca en vuelo.
- **Batido en ocho:** el barrido va y vuelve una vez por ciclo (±54°), la elevación oscila dos (9° ± 11°) y el ala se invierte girando sobre su eje largo en cada cambio de sentido (de 28° a 152°). Amplitudes elegidas a ojo: la investigación no pudo verificar los grados.
- **Reposo vivo:** cuerpo a 45°, cabeza nivelada, alas barridas en horizontal con desenfoque, cola entreabierta.
- **Despegue:** cuerpo a 56°, alas alzadas sobre el cuerpo, cola abierta en abanico hacia abajo. Es la pose del fotograma principal de la lámina.
- **Vuelo:** cuerpo a 16°, batido vertical desenfocado, cola cerrada y en línea.
- **Giro:** alabeo de 34° y guiñada de 28°, alas asimétricas, cola abierta y girada como timón.
- El desenfoque es desenfoque de movimiento real de Cycles sobre la rotación del ala.

## Límites
- Ninguna cifra de navegador: ni fotogramas por segundo ni sobredibujado de tarjetas. Es lo primero que debe medir el prototipo.
- El reparto por puntos al azar deja las escamas menos ordenadas que una imbricación por filas, y con densidad 1,0 asoman huecos en el vientre.
- El arranque del ala desde abajo es una losa lisa: faltan axilares y coberteras inferiores menores.
- Faltan las patas recogidas y el punto de luz del ojo no está dirigido.
- En el giro la cabeza gira con el cuerpo; debería quedar nivelada y mirar al giro.
- La reimportación del GLB del ave completa no se hizo.
