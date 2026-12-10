# ES-0023 · Rig, deformación y movimiento del colibrí (L1)

Experimento sobre la malla V1 (`colibri_B_heroe.glb`, `colibri_B_movil.glb`). El rig se reaplica por script a un GLB que cumpla el contrato de entrada descrito abajo («Contrato de entrada»); no a cualquier malla: la V2 necesitó código propio. Las cifras salen de `medidas_rig.json` (lo escribe `04_tabla.py` a partir de las medidas de `01_rig.py`); lo que no sale de ahí va marcado como «juicio propio», «estimación», «valor intermedio no versionado» o «sin fuente verificada». Unidad: 1 u = viewBox de 400 u del isotipo. Blender 5.1.2, Workbench, sin GPU.

## Qué hay

- **Esqueleto**: 21 huesos de nombre estable (20 deforman): `raiz`, `columna_01/02`, `cuello`, `cabeza`, `ala_izq|der_hombro/_01/_02`, `cola_01/02`, `tentaculo_01…08`. Lámina `01-esqueleto.png`.
- **Pesos**: automáticos (calor de hueso) por pieza y después corregidos por código: alas y cola solo con sus huesos, tentáculo por cadena sobre la línea media, cuello y cabeza con el calor limpio, ventosas copiando el peso del cuerpo que tocan. Lámina `02-pesos.png`.
- **Tres acciones** con huesos disjuntos: `reposo` (4 s), `aleteo` (0,333 s, solo las 6 articulaciones de las alas) y `avance` (2 s). El visor suma `aleteo` encima de las otras dos y le cambia la velocidad con `timeScale`. Lámina `04-aleteo-8-poses.png`; las de reposo y avance (`03`, `05`) y la de héroe frente a móvil (`10`) no se versionan por el límite de 12 PNG y quedan en la jaula (ver `TRASPASO.md`).

## Contrato de entrada

Lo que el script da por hecho. Si la malla no lo cumple, falla o coloca mal los huesos.

**Canal V1 (`01_rig.py`, `rig_comun.py`)**

- **Piezas por nombre.** Mallas cuyo nombre contenga `cuerpo`, `ala_izq`, `ala_der`, `cola` y `ventosas` (como `_cuerpo_` o al final). `cuerpo` es obligatoria; sin ella el script se detiene. Si falta un ala o la cola, no se crean sus huesos y el GLB sale con menos de 21: el contrato con el visor deja de cumplirse.
- **Ejes y escala.** +X hacia el pico, +Z arriba, +Y izquierda; 1 u de escena = 400 u del viewBox del isotipo.
- **Hitos de `CONFIG`**, en coordenadas de escena y tomados del isotipo: `hombro`, `punta_ala`, `base_tentaculo`, `punta_tentaculo`, `cola_base`, `cola_punta`. Con otras proporciones hay que volver a medirlos.
- **Fracciones de `CONFIG`**: `f_medio`, `f_cuello`, `f_cabeza` (dónde caen cintura, cuello y cabeza sobre la línea media), `u_ala` y `q_cola`. Son de esta silueta.
- **Simetría.** El cuerpo es simétrico respecto al plano y = 0: la línea media se aplana a ese plano. Las alas son reflejo una de otra.
- **Conectividad.** El cuerpo es una sola pieza conexa (se comprueba; si no, se detiene) y no se bifurca: del tentáculo al pico hay un solo camino. La cola y las ventosas son piezas aparte.
- No depende de índices de vértice ni del número de vértices: héroe y móvil pasan por el mismo código.

**Canal V2 (`05_rig_v2.py`, `rig_v2.py`)**

- **Piezas**: `cuerpo`, `ala_izq`, `ala_der`, con ese nombre exacto. La cola forma parte de la piel del cuerpo y los aros de ventosa son conchas sueltas dentro de la misma malla.
- **Pivotes**: dos objetos vacíos, `pivote_ala_izq` y `pivote_ala_der`. El hueso del hombro nace ahí y el aleteo gira sobre el eje +X mundial (`eje_aleteo`).
- **Conectividad**: la concha mayor del cuerpo es la piel, es conexa y se bifurca una sola vez en tentáculo y cola.
- **Hitos que siguen haciendo falta**: `punta_tentaculo` (solo x y z) y `base_tentaculo`. El pico es el vértice de mayor x; la punta de la cola, el más alejado de pico y tentáculo.
- **Lo que hubo que especializar para la V2**: la separación de la cola por corte de la piel, la base del tentáculo en la horquilla, la línea media sin aplanar, el padre de la cola (`columna_01`), cuello y cabeza por planos, el manguito del ala y los aros rígidos. Las fracciones `f_medio`, `f_cuello` y `f_cabeza` se volvieron a leer de la línea media de la V2.
- Una V3 con otra topología (por ejemplo, cola separada otra vez, o alas soldadas a la piel) pediría otra especialización; no está probado.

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
- **Cuello**: es el único fallo que el código no arregla: 48 aristas siguen fuera de ±25 % y una se comprime a 0,52. Probé pesos por cadena y salieron peores que el calor (arista máxima 1,80; valor intermedio no versionado: es de una ejecución anterior y no está en ningún JSON), así que quedó un híbrido (1,30 con los pesos finales).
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

- **Raíces de las alas**: se cortan entre sí (122 pares) y con la cola (hasta 152 en avance) en todos los fotogramas. No se nota en las láminas de los ciclos (juicio propio); no medí si el cuerpo lo tapa.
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

1. **Hombro cosido al cuerpo.** Hoy el ala es una pieza aparte, sin piel que la una al cuerpo. Su raíz (137 vértices en el héroe, 60 en el móvil) no entra en el cuerpo: el JSON da 0 vértices dentro en todas las poses medidas, y hasta 0,10 u de separación en reposo. Las dos raíces se cruzan entre sí (122 pares) y con la cola (hasta 152 en avance). Pide: raíz del ala soldada al cuerpo, o un manguito con 3 o 4 anillos alrededor del hombro que absorba el giro (el número de anillos es estimación). Láminas `06` (hombro) y `11` (tomas 1 y 2).
2. **Las dos raíces separadas.** Las alas nacen casi en el mismo punto del plano medio: 0,031 u entre ellas en reposo y solo 7° de margen para cerrarlas. Pide: hombros separados a los lados del cuerpo. Lámina `08` (toma 1).
3. **Cuello con anillos.** Entre cabeza y pecho no hay anillos que repartan el giro: 48 aristas fuera de ±25 %. Pide: 3 anillos completos en el cuello (estimación) y revisar la nuca, donde encontré una cara plegada al depurar (no está cuantificada en el JSON). Láminas `06` y `11` (toma 3).
4. **Holgura entre cola y tentáculo.** El tentáculo solo puede ir 4° por hueso hacia atrás antes de atravesar la cola. Pide: más separación en la pose de modelado, o la cola más corta por dentro. Láminas `08` (toma 2) y `11` (toma 4).
5. **Ventosas soldadas o enterradas.** Son una pieza suelta apoyada en el cuerpo: se despegan 0,003 u y algunas se hunden. Pide: soldarlas al cuerpo, o enterrar su borde al menos 0,004 u (estimación). Lámina `06` (ventosas).
6. **Tentáculo: sin fallo en lo probado.** Con ±12° por hueso (de perfil y lateral) no hay ninguna arista fuera de ±25 %, ni en héroe ni en móvil. Eso vale para esas tres poses y para los ciclos; no probé giros mayores ni torsión, así que no demuestra que la densidad baste en general. Sugerencia (juicio propio): mantener anillos perpendiculares a la línea media y no bajar de la densidad del móvil.
7. **Piezas.** El GLB sale con 5 mallas con skin. El rig no necesita que se fusionen: funciona igual con 5. Fusionar las que compartan material reduciría llamadas de dibujo en el visor (estimación; no medido aquí), y es decisión de modelado y del visor.
8. **Pose de modelado.** Alas más abiertas y tentáculo más separado de la cola que en la silueta del isotipo; la silueta se recupera como pose del rig. Es una propuesta: si la pose de modelado debe coincidir con el isotipo, los puntos 2 y 4 se quedan sin resolver.
9. **Nombres.** El script busca `cuerpo`, `ala_izq`, `ala_der`, `cola` y `ventosas`, y coloca los huesos con hitos tomados del SVG. Si V2 cambia piezas o proporciones, hay que avisar y ajustar `CONFIG` en `rig_comun.py`.

## Límites

- Geometría provisional: las cifras valen para la malla V1.
- Sin respiración por escala (en glTF la escala se hereda a los huesos hijos); el reposo es solo giros y un vaivén de la raíz.
- No se usó glTF Transform ni ninguna otra herramienta fuera de Blender.
- Los GLB no se han abierto en el visor de ES-0021; se comprobó leyendo su JSON y que las pistas NLA reproducen lo horneado (diferencia 0,0).
- Las láminas son Workbench en gris: muestran forma y movimiento, no apariencia.

## V2

Segunda parte: el mismo rig reaplicado por script a la malla V2 de ES-0019 (`colibri_v2_heroe.glb`, `colibri_v2_movil.glb`). Todas las cifras salen de `medidas_rig_v2.json` (resumen que escribe `07_tabla_v2.py`); las de la V1, de `medidas_rig.json`. V1 y V2 son mallas, poses de reposo y ejes de ala distintos: se compara la misma prueba, no el mismo vértice.

### Qué cambia en el rig

Mismos 21 huesos y mismos nombres. Lo nuevo está en `rig_v2.py`:

- **Piel que se bifurca.** El cuerpo es una sola piel con tentáculo y cola. La cola se separa cortando la piel por distancia al pico, con el corte más cercano al pico que deja tentáculo y cola en piezas distintas. La cadena del tentáculo empieza justo bajo esa horquilla.
- **Cola.** Cuelga de `columna_01` (en la V1, de `columna_02`): en la V2 sale del lomo, por encima de la cintura.
- **Cuello y cabeza por planos**, sin pesos de calor. El ave va encorvada y los hombros quedan a la altura de la nuca; la distancia a lo largo del cuerpo no los separa.
- **Alas.** El hueso del hombro nace en el pivote que trae la malla y el aleteo gira sobre el eje +X de ese pivote. La parte del ala que entra bajo la piel (manguito) toma los pesos del cuerpo: 448 de 1 870 vértices en el ala izquierda del héroe, 337 del todo.
- **Ventosas.** Los 16 aros del héroe son conchas dentro de la malla del cuerpo; cada aro va rígido con el punto de piel más cercano. El móvil no trae aros.
- Se conservan las normales personalizadas del GLB de entrada. Están calculadas para la pose de reposo; no comprobé cómo se ven al deformar.

### GLB con rig

| Nivel | Triángulos | Vértices GPU | Huesos | Influencias máx. | Primitivas | Materiales | Entrada (bytes) | Con rig (bytes) |
|---|---|---|---|---|---|---|---|---|
| héroe | 29 690 | 17 151 | 21 | 4 | 4 | 2 | 731 036 | 1 127 160 |
| móvil | 6 862 | 4 387 | 21 | 4 | 4 | 2 | 185 572 | 326 384 |

Un skin, 3 mallas (`colibri_cuerpo` con dos primitivas, `colibri_ala_izq`, `colibri_ala_der`), materiales `mat_colibri` y `mat_tentaculo`, sin extensiones. Todas las primitivas llevan `JOINTS_0`, `WEIGHTS_0`, `NORMAL` y `TEXCOORD_0`; ningún vértice sin peso. Animaciones `reposo` (15 canales, 1 455 claves), `aleteo` (6, 54) y `avance` (16, 784), iguales en los dos niveles. Leído del JSON del GLB por `glb_leer.py`.

El héroe sale con 6 triángulos menos que la entrada (29 696) y el móvil con 2 menos (6 864). No investigué cuáles; modelado ya avisaba de una cara de área cero en el ala izquierda del héroe.

### (a) Ciclos adaptados

Recorridos libres medidos con huesos y pesos finales (ángulos respecto al reposo):

| Nivel | Alas, hombro | Tentáculo de perfil, por hueso | Tentáculo lateral, por hueso |
|---|---|---|---|
| héroe | −45° a +80° | −14° a +5° | −14° a +14° |
| móvil | −45° a +100° | −2° a +5° | −6° a 0° |

Modelado midió −40° a +80° en alas y −40° a +30° de curva total en el tentáculo, con pesos de prueba y sin huesos. En alas coincide. En el tentáculo no son la misma medida: aquí el giro es el mismo en cada uno de los 8 huesos.

- **Aleteo: batido asimétrico.** Hombro de −35° a +65° respecto al reposo (recorrido 100°), el mismo en los dos niveles. Queda a 10° del choque por arriba y a 15° por abajo en el héroe (35° en el móvil). En la V1 iba de +4° a +104° sobre otro eje. Torsión 10° (en la V1, 20°): con 20° el borde de salida rozaba el lomo. Sigue a 3 Hz, 8 fotogramas.
- **Reposo.** Mismo ciclo, con la onda del tentáculo al 60 % y el vaivén lateral al 20 %.
- **Avance.** El tentáculo va 1° por hueso hacia atrás (en la V1, 4°), con la onda al 50 % y el lateral al 20 %. La flexión de columna y cola baja al 15 %: con la de la V1 el ala baja rozaba la cola.

| Nivel | Ciclo | Fotogramas | Ala–cuerpo | Ala–ala | Cuerpo consigo (en reposo) | Cuerpo: aristas ±25 % | Manguito izq.: aristas ±25 % |
|---|---|---|---|---|---|---|---|
| héroe | reposo + aleteo | 96 | 0 | 0 | 4 (4) | 0 | 99 de 1 287 |
| héroe | aleteo | 8 | 0 | 0 | — | 0 | 97 |
| héroe | avance + aleteo | 48 | 0 | 0 | 4 (4) | 4 | 98 |
| móvil | reposo + aleteo | 96 | 0 | 0 | 2 (1) | 0 | 17 de 304 |
| móvil | aleteo | 8 | 0 | 0 | — | 0 | 17 |
| móvil | avance + aleteo | 48 | 0 | 0 | 2 (1) | 1 | 17 |

Las colisiones son pares de caras que se cruzan. «Cuerpo consigo» cuenta solo la piel, sin los aros de ventosa, y ya vale 4 (héroe) y 1 (móvil) con la malla en reposo. Control: con las alas subidas 70° y el tentáculo 14° por hueso hacia atrás, el héroe da 412 pares ala–ala y 234 del cuerpo consigo.

Lámina `13-v2-ciclos.png`: cuatro fotogramas de cada ciclo.

### (b) V1 frente a V2

Pesos finales de cada una, héroe. Cada celda: arista más corta – más larga (1 = reposo) · aristas que cambian más de un 25 %.

| Zona | Prueba | V1 | V2 |
|---|---|---|---|
| Hombro | ala bajada 100°, pieza del ala | 1,00 – 1,00 · 0 de 4 914 | 0,44 – 2,95 · 189 de 5 607 |
| Hombro | ala bajada 80° (límite libre de la V2) | — | 0,40 – 2,63 · 159 de 5 607 |
| Hombro | ala bajada 100°, arrastre del cuerpo | 0 de 7 140 | 0 de 33 312 |
| Cuello | cuello 18° + cabeza 14° | 0,52 – 1,30 · 48 de 7 140 | 0,69 – 1,46 · 445 de 33 312 |
| Tentáculo | −12° por hueso, base | 0,81 – 1,16 · 0 de 1 230 | 0,80 – 1,21 · 0 de 3 707 |
| Tentáculo | −12° por hueso, todo el cuerpo | 0,76 – 1,22 · 0 | 0,78 – 1,28 · 5 |
| Tentáculo | 12° laterales por hueso | 0,79 – 1,16 · 0 | 0,71 – 1,26 · 15 |

- **Hombro.** En la V1 el ala era una pieza rígida que atravesaba el cuerpo: no se estiraba nada y se cruzaba con todo. En la V2 la unión queda cubierta y el cuerpo no se arrastra, pero el giro lo paga el manguito: 117 de sus 1 287 aristas fuera de ±25 % a 80°, hasta 2,46 veces su largo. El problema cambia de sitio; no desaparece.
- **Cuello.** Menos aplastamiento (mínimo 0,69 frente a 0,52) y más estiramiento (máximo 1,46 frente a 1,30). En proporción, 1,3 % de las aristas del cuerpo frente a 0,7 %; todas caen en la zona de cuello y cabeza (445 de 12 783). No mejora.
- **Tentáculo.** La base se deforma igual de bien que en la V1. Aparecen 5 y 15 aristas fuera de ±25 % repartidas por el cuerpo, que en la V1 eran 0.
- El móvil sigue el mismo patrón (tabla completa en `medidas_rig_v2.json`, clave `comparacion`).

Lámina `14-v1-frente-a-v2.png`: V1 arriba, V2 abajo; rojo = la arista cambia un 25 % o más.

### (d) Qué sigue fallando en la V2

Lámina `15-v2-fallos.png`, una toma por punto del 1 al 3.

1. **Manguito del ala.** A 80° hacia abajo, 117 aristas fuera de ±25 % (0,40 – 2,46); a 40° hacia arriba, 89 (0,51 – 1,88). En los tres ciclos, 97 a 99. En la lámina 13 (avance f12 y f36) se ve un pliegue que asoma sobre el hombro (juicio propio a partir de la imagen). Suavizar el peso del manguito lo empeoró. Pide a la malla: anillos concéntricos alrededor del pivote en la zona que queda al aire, o que el manguito no se pliegue bajo la piel.
2. **Cuello.** 445 aristas fuera de ±25 % con 32° de giro total. En el ciclo de avance son solo 4, porque el giro es menor. Los 5 anillos del cuello no bastan para ese giro con estos pesos.
3. **Holgura entre tentáculo y cola.** El tentáculo solo admite 5° por hueso hacia atrás antes de cruzarse con la cola (60 pares a 6°); en la V1 eran 4°. Hacia delante sí hay recorrido en el héroe (−14°).
4. **Móvil más justo que el héroe.** Su tentáculo solo tiene −2° a +5° de perfil y −6° a 0° de lateral. En los ciclos aparece 1 par de caras del cuerpo cruzadas por encima del reposo: 14 de 96 fotogramas en reposo y 2 de 48 en avance. No lo eliminé.
5. **Alas.** Se tocan entre sí a partir de −50° (arriba) y, en el héroe, a partir de +85° (abajo, 5 pares). El batido cabe, con 10° y 15° de margen.
6. **Pesos automáticos.** Siguen sin servir: con el ala a 80°, 1 129 aristas del cuerpo fuera de ±25 % y 4,6 % menos de volumen; 365 vértices del cuerpo con más de 4 influencias.
7. **Ventosas.** Los aros van rígidos: su distancia a la piel cambia hasta 0,0038 u con ±12° por hueso (0,012 u con pesos automáticos).

### Límites de la V2

- Los GLB V2 no se han abierto en el visor ni han pasado por el validador de Khronos.
- La V1 no cambió al tocar `rig_comun.py` y `rig_anim.py`: volví a ejecutar `01_rig.py` (héroe y móvil) y `04_tabla.py`, y el `medidas_rig.json` regenerado solo difiere del versionado en los segundos de ejecución (comprobado con `git diff --no-index`). No regeneré láminas ni vídeos de la V1.
- Los ciclos se ajustaron hasta dar 0 choques de ala en los dos niveles; los factores (60 %, 50 %, 20 %, 15 %) son criterio propio, no una medida.
- La pose de modelado más abierta sigue sin decidir (lo dice el traspaso de ES-0019); si cambia, hay que repetir recorridos y ciclos.
