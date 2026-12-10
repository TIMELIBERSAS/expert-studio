# ES-0019 · Colibrí V2 — tabla medida (ronda 2)

2026-12-09 · Blender 5.1.2 en la jaula `l1-modelado`, sin red ni GPU. **Toda cifra sale de `medidas.json`, `medidas_r1_misma_prueba.json`, `medidas_silueta.json` o `medidas_heroe.json`** (los escriben `v2_construir.py`, `v2_medir_r1.py` y `v2_render.py`). Lo marcado *derivado* lo calculé a mano de esas cifras; lo marcado *juicio propio* es lectura mía de las láminas. «u» = unidades del viewBox del isotipo (400 u = 1 unidad de escena). «Ronda 1» = la malla del commit c6c0e75, la que revisó Codex.

## 1. Niveles

Una sola jaula de control subdividida 2, 1 y 0 veces. La jaula tiene **804 caras de 4 lados y 72 triángulos de punta: 876 caras** (la ronda 1 decía 820 por error mío). En cada ala se parten además 4 caras de esquina en 8 triángulos (ver §2), sin cambiar el número de triángulos.

| Nivel | Subdivisión | Triángulos | Presupuesto | Vértices | Vértices GPU | GLB (bytes) | Mallas | Primitivas | Materiales | Caras de 4 lados + triángulos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| héroe | 2 | 29 696 | ≤ 30 000 | 14 854 | 17 188 | 732 328 | 3 | 4 | 2 | 14 840 + 16 |
| móvil | 1 | 6 864 | ≤ 8 000 | 3 438 | 4 436 | 187 248 | 3 | 4 | 2 | 3 424 + 16 |
| lejano | 0 | 1 680 | ≤ 2 000 | 846 | 1 068 | 48 340 | 3 | 4 | 2 | 796 + 88 |
| héroe «cristal» (un solo volumen) | 2 + booleana | 26 474 | — | 13 239 | 15 681 | 662 820 | 1 | 2 | 2 | 0 + 26 474 |

- Sin Draco, con `NORMAL` y `TEXCOORD_0` en todas las primitivas (leído de la cabecera de cada GLB).
- Primitivas: cuerpo (`mat_colibri`), tentáculo (`mat_tentaculo`, misma malla `cuerpo`), ala izquierda, ala derecha. Llamadas de dibujo: no medidas por mí.
- El héroe lleva 16 ventosas (2 240 triángulos) dentro de `cuerpo`; móvil y lejano no llevan.
- **Validador de Khronos:** `validacion-khronos.txt` (0 errores) lo pasó el orquestador a los GLB de la ronda 1. **Los de esta ronda no están validados.**

## 2. Piezas cerradas

Medido de dos maneras. (a) En la malla de Blender, antes de exportar: aristas abiertas, de no variedad, caras de área cero y vértices distintos que coinciden (a menos de 0,00001): **0 en todas las piezas de los tres niveles y en el cristal.** (b) Como lo midió lookdev: se importa el GLB y se sueldan vértices por distancia.

| GLB importado y soldado a… | sin soldar | 0,000001 | 0,00001 | 0,0001 | 0,001 |
|---|---|---|---|---|---|
| héroe (abiertas / no variedad) | 5 120 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 53 / 74 |
| móvil | 2 240 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 5 / 10 |
| lejano | 438 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| cristal | 5 306 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 36 / 54 |
| **cristal de la ronda 1** | 5 034 / 0 | **15 / 7** | 13 / 6 | 13 / 6 | 62 / 84 |

- **La medida de lookdev se reproduce:** 15 abiertas y 7 de no variedad en el cristal de la ronda 1 al soldar a 0,000001. Mi «0» de entonces era la malla de Blender sin soldar ni triangular: la booleana dejaba vértices casi coincidentes y caras nulas en la costura, que al soldar rompían la malla. No era un volumen cerrado para quien lo importa.
- **En qué condición está cerrado ahora:** importado y soldado a las tres distancias ensayadas: 0,000001, 0,00001 y 0,0001 unidades (0,04 u la mayor); no se midieron valores intermedios. **Sin soldar ningún GLB es cerrado**: el formato duplica los vértices en las costuras de UV y de normales. **Soldando a 0,001 (0,4 u) se rompe**: se funden rasgos más finos que esa distancia (bordes de pluma, aros). El cristal se suelda a 0,0002 y se triangula antes de exportar; su arista más corta mide 0,000206.
- **El triángulo que se perdía al importar** (el rig contó 6 menos en la ronda 1): en cada esquina de la raíz del ala hay un vértice con solo dos caras; según la diagonal que eligiera el exportador salían dos triángulos idénticos. Ahora esas 8 caras por nivel se parten por una diagonal fija.

**Solape ala–cuerpo.** La raíz del ala entra en el cuerpo (308 y 305 vértices de 1 874 por ala quedan dentro) y **ya no se pliega bajo la piel**. Caras del ala a menos de 1 u de la piel del cuerpo y a menos de 12° de ella (lo que producía la mancha):

| Héroe | Caras a < 1 u de la piel | Casi paralelas a la piel | Con la normal opuesta | Área nula |
|---|---:|---:|---:|---:|
| ronda 1, ala izquierda / derecha | 286 / 290 | 239 / 237 | 78 / 79 | 2 / 1 |
| ronda 2, ala izquierda / derecha | 50 / 50 | 1 / 1 | 0 / 0 | 0 / 0 |

Las 50 que quedan son la franja donde el ala cruza la piel. Dentro del cuerpo sigue habiendo geometría del ala: con un material transparente se ve; para vidrio está el GLB «cristal» (sin caras internas, sin aros de ventosa, no animable).

## 3. Tamaño y proporciones (héroe, reposo)

Largo 0,892 · envergadura 1,025 · alto 0,917. Ancho/alto: 0,973 de perfil, 1,118 de frente. Centro de la caja: (−0,003, 0,000, −0,005).

## 4. Silueta de perfil contra el isotipo (320 px, ortográfica)

| Malla | Contra el contorno exterior | Falta | Sobra | Contra el isotipo completo |
|---|---:|---:|---:|---:|
| V1 (B héroe) | 0,9731 | 1,77 % | 0,95 % | 0,9388 |
| V2 ronda 1 | 0,9476 | 3,37 % | 1,97 % | 0,9157 |
| **V2 ronda 2** | **0,9453** | 3,60 % | 1,98 % | 0,9134 |

A 64 px: 0,9437. **Cedo 2,8 puntos frente a la V1** (*derivado*); 0,2 más que en la ronda 1, por las plumas con una fila menos de control. Dónde (*juicio propio*, lámina 00 que no se versiona): faltan bordes y puntas de plumas y cola (la subdivisión encoge; residuo de la compensación 5,7 u en alas y 1,3 u en cuerpo) y el festón del tentáculo; sobra el hombro, que tapa la banda blanca del isotipo.

## 5. UV

Un solo atlas. Ocupación 29,4 % (a 512 px); píxeles compartidos entre objetos: 0. Islas: tronco, tentáculo, cola, dos plumas de cola, dos caras por ala y un rectángulo por ventosa. **Límites, sin cambios en esta ronda:** el solape entre islas de un mismo objeto no está medido; la densidad de texel no es uniforme (lámina 11); la ocupación es baja.

## 6. Movimiento con pesos de prueba

Son giros por código sobre la malla terminada, con los grupos `prueba_aleteo`, `prueba_cuello`, `prueba_cabeza` y `prueba_tentaculo`. No es un esqueleto. **El rig (ES-0023) no se ha vuelto a pasar sobre esta malla.**

### 6.1 Lo que midió el rig en la ronda 1

Con sus huesos y pesos, la V2 se deformaba **peor que la V1**: en el hombro, 159 de 5 607 aristas del ala cambiaban más de un 25 % con el ala bajada 80° (en la V1, 0: el ala era rígida y atravesaba el cuerpo); en el cuello, 445 de 33 312 con 32° de giro (en la V1, 48 de 7 140). Fuente: `rig.md` de ES-0023, sección «V1 frente a V2».

### 6.2 La misma prueba antes y después (héroe, aristas que cambian más de un 25 %)

«Un hueso» = el giro completo mezclado linealmente por el peso, como hace una piel glTF. «Repartido» = cada punto gira su fracción del ángulo, como una cadena de varios huesos. Ángulo positivo = ala hacia abajo.

| Ala izquierda | +80° | +60° | +40° | −40° |
|---|---|---|---|---|
| ronda 1, un hueso | 113 de 3 741 (0,41–2,25) | 80 (0,28–1,95) | 45 (0,36–1,62) | 70 (0,56–1,74) |
| **ronda 2, un hueso** | **47 de 3 748 (0,71–1,32)** | **2 (0,82–1,25)** | **0 (0,89–1,18)** | **0 (0,76–1,14)** |
| ronda 1, repartido | 109 (0,48–2,49) | 72 (0,37–2,09) | 45 (0,42–1,68) | 74 (0,55–1,81) |
| ronda 2, repartido | 68 (0,83–1,42) | 19 (0,85–1,31) | 0 (0,89–1,21) | 0 (0,81–1,14) |

Entre paréntesis, arista más corta y más larga (1 = reposo). **El hombro aguanta ±40° sin ninguna arista fuera; a 80° quedan 47 (1,3 %).** No llega a cero: con un solo hueso la mezcla lineal encoge la zona un 23 % a 80° por sí sola (coseno de 40°, *derivado*), así que para más de 60° hace falta repartir el giro en dos huesos o aceptar ese resto.

| Cuello (cuerpo, 22 208 aristas) | hacia abajo | hacia arriba |
|---|---|---|
| ronda 1: una articulación en el centro, 32°, un hueso | 340 (0,30–1,36) | 535 (0,68–1,70) |
| ronda 2: una articulación, 32°, un hueso | 488 (0,42–1,73) | 575 (0,33–1,51) |
| **ronda 2: cuello 18° + cabeza 14°, un hueso cada una** | **178 (0,66–1,42)** | **191 (0,58–1,33)** |

**El cuello no está resuelto.** La malla del cuello no cambió: con una sola articulación sale igual o peor que antes, y lo que mejora (de 340–535 a 178–191 aristas, 0,8 %) es repartir el giro en dos articulaciones más cerca de la garganta. Causa medida: los anillos se abren en abanico porque el ave va encorvada; en la jaula distan 15–19 u por el lomo y 6–7 u por la garganta (sonda propia, no versionada), y al cabecear la garganta se aplasta. Más anillos no lo cambian (el recuento es sobre la malla ya subdividida); haría falta un cuello más largo o menos curvado, que toca la silueta.

### 6.3 Colisiones (nivel móvil, giro repartido, de −90° a +90° cada 10°)

| Aleteo (°) | −90 | −80 | −70 | −60 | −50 | −40 | −30 a +90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ala entera contra cuerpo (pares de caras) | 66 | 66 | 66 | 66 | 68 | 68 | 66–68 |
| Ala contra ala | 89 | 98 | 97 | 90 | 102 | 28 | 0 |

- **El ala cruza el cuerpo siempre, por la raíz:** 68 pares en reposo, a propósito. Lo medido es que **el recuento total de pares no sube al batir** (66 a 68 en todo el barrido); no se comprobó que sean los mismos pares de caras, así que no descarta que unos cruces desaparezcan y otros nuevos los sustituyan. La parte del ala con peso 1 (188 de 472 caras) da 0 en todo el barrido. La frase de la ronda 1 «el ala no atraviesa el cuerpo en ±90°» solo valía para esa parte rígida.
- **Las alas se cruzan entre sí al subir:** libres de −30° a +90°; 28 pares a −40° y unos 90–100 de −50° a −90° (lámina 09, primera columna). En la ronda 1 eran 119 pares a −70° y el tramo libre iba de −40° a +80°: el recorrido útil se ha desplazado 10° hacia abajo porque la bisagra es ahora la cuerda de la raíz. **Un ±70° simétrico sigue sin caber** con esta pose de reposo.
- Aristas del ala fuera de ±25 % en ese barrido: 0 de −50° a +50°; 4, 9, 14 y 28 a +60°, +70°, +80° y +90°; 3, 5, 7 y 11 a −60°, −70°, −80° y −90°.

| Flexión (móvil) | Autocruces del cuerpo | Aristas fuera de ±25 % |
|---|---:|---:|
| tentáculo, curva −40° a +30° (7 pasos) y lado ±15°, ±30° | 0 | 0 |
| tentáculo, curva +40° | **6** | 0 |
| tentáculo, curva +30° con lado +20° | **18** | 0 |
| cabeceo −25° / +25° (una articulación) | 0 | 73 / 87 |
| giro de cabeza ±30° | 0 | 25 |

**Los cruces del tentáculo no cambian respecto a la ronda 1** (6 y 18 pares): no toqué tentáculo ni cola. No miré si son contra sí mismo o contra la cola; el rig midió que solo admite 5° por hueso hacia atrás antes de tocar la cola.

No probado: huesos reales, torsión del ala, respiración del pecho.

## 7. Plano héroe pequeño

Caja de la silueta sobre el cuadro: 10,3 % (16:9) y 9,7 % (9:16); píxeles del ave: 2,4 % y 2,3 %. Que el gancho del tentáculo se distinga es *juicio propio*.

## 8. Tiempos

`v2_construir.py`: 17,4 s. `v2_render.py` (13 láminas): ≈ 41 s (*leído del registro*). `v2_medir_r1.py`: unos segundos.
