# ES-0019 · Colibrí V2 — tabla medida

2026-12-09 · Blender 5.1.2 en la jaula `l1-modelado`, sin red ni GPU. **Toda cifra sale de `medidas.json`, `medidas_silueta.json` o `medidas_heroe.json`** (los escriben `v2_construir.py` y `v2_render.py`). Lo marcado *derivado* lo calculé a mano de esas cifras; lo marcado *juicio propio* es lectura mía de las láminas. Unidades «u» = unidades del viewBox del isotipo (400 u = 1 unidad de escena).

## 1. Niveles

Una sola jaula de control (820 caras de 4 lados y 72 triángulos de punta, *derivado* de la fila «lejano») subdividida 2, 1 y 0 veces.

| Nivel | Subdivisión | Triángulos | Presupuesto | Vértices | Vértices GPU | GLB (bytes) | Mallas | Primitivas | Materiales | Caras de 4 lados |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| héroe | 2 | 29 696 | ≤ 30 000 | 14 854 | 17 151 | 731 036 | 3 | 4 | 2 | 14 848 de 14 848 |
| móvil | 1 | 6 864 | ≤ 8 000 | 3 438 | 4 387 | 185 572 | 3 | 4 | 2 | 3 432 de 3 432 |
| lejano | 0 | 1 680 | ≤ 2 000 | 846 | 1 084 | 48 744 | 3 | 4 | 2 | 804 de 876 |
| héroe «cristal» (un solo volumen) | 2 + booleana | 26 626 | — | 13 315 | 15 599 | 661 108 | 1 | 2 | 2 | 12 879 (y 27 triángulos; el resto, polígonos de la costura) |

- Sin Draco, con `NORMAL` y `TEXCOORD_0` en todas las primitivas (leído de la cabecera de cada GLB).
- Las 4 primitivas son: cuerpo (material `mat_colibri`), tentáculo (`mat_tentaculo`, misma malla `cuerpo`), ala izquierda y ala derecha. **Llamadas de dibujo: no medidas**; 4 es el mínimo por pase si el motor no agrupa (*estimación*).
- El héroe lleva 16 ventosas (2 240 triángulos) dentro de la malla `cuerpo`; móvil y lejano no llevan ventosas.
- El validador de Khronos no lo ejecuté (no tengo la herramienta en esta ronda).

## 2. Piezas cerradas (lo que pidió lookdev)

| Pieza (héroe) | Aristas abiertas | Aristas no variedad | Caras de área cero | Volumen con signo |
|---|---:|---:|---:|---|
| cuerpo (con tentáculo, cola y 16 ventosas) | 0 | 0 | 0 | positivo |
| las 16 ventosas, medidas antes de unirlas | 0 | 0 | — | — |
| ala_izq | 0 | 0 | **1** | positivo |
| ala_der | 0 | 0 | 0 | positivo |
| cristal (cuerpo ∪ alas, sin aros de ventosa) | 0 | 0 | 0 | positivo |

En móvil y lejano: 0 en todas las columnas. Autocruces del cuerpo en reposo (sin ventosas): 0 en los tres niveles.

**Solape ala–cuerpo.** La raíz del ala entraba hasta 28,3 u en el cuerpo; los 300 vértices enterrados (de 1 874 por ala) se pliegan a 0,5 u bajo la piel (0,8 u en móvil, 2,0 u en lejano). Sigue habiendo una lámina doble bajo la piel: con un material transparente se vería. Para vidrio está `colibri_v2_heroe_cristal.glb`: una sola malla cerrada, sin caras internas, sin aros de ventosa (conserva los cuencos); no sirve para animar las alas.

## 3. Tamaño y proporciones (héroe, reposo)

| | Escena | Proporción ancho/alto |
|---|---:|---:|
| Largo (X, pico → cola) | 0,891 | perfil: 0,975 |
| Envergadura (Y de Blender, Z en glTF) | 1,024 | frente: 1,120 |
| Alto (Z de Blender, Y en glTF) | 0,914 | |

Centro de la caja: (−0,002, 0,000, −0,007). La V2 es casi cuadrada de perfil y algo más ancha que alta de frente.

## 4. Silueta de perfil contra el isotipo (320 px, ortográfica)

| Malla | Contra el contorno exterior | Falta | Sobra | Contra el isotipo completo |
|---|---:|---:|---:|---:|
| V1 (B héroe) | 0,9731 | 1,77 % | 0,95 % | 0,9388 |
| **V2 héroe** | **0,9476** | 3,37 % | 1,97 % | 0,9157 |
| V2 héroe a 64 px | 0,9426 | | | |

**Cedí 2,6 puntos** (*derivado*). Dónde (*juicio propio*, mirando la diferencia en la lámina 00, que no se versiona): falta en los bordes y puntas de las plumas y de la cola, porque la subdivisión encoge una lente de borde afilado y solo lo compensé en parte (residuo máximo 7,2 u en alas y 1,3 u en cuerpo tras 2 vueltas; con 4 vueltas el residuo bajaba pero aparecían 10 autocruces); y en el festón del tentáculo, que quité para hundir las ventosas. Sobra en el hombro: la banda blanca del isotipo queda tapada por el lomo y la raíz del ala, que es justo la hendidura que se pidió cerrar.

## 5. UV

| Objeto (héroe) | Esquinas con UV | Rango u | Rango v | Área en el atlas |
|---|---:|---|---|---:|
| cuerpo | 44 416 | 0,006–0,984 | 0,341–0,880 | 0,187 |
| ala_izq | 7 488 | 0,006–0,668 | 0,006–0,329 | 0,054 |
| ala_der | 7 488 | 0,006–0,668 | 0,341–0,664 | 0,054 |

Un solo atlas para todo. Ocupación 29,5 % (a 512 px); píxeles compartidos entre objetos: 0. Islas: tronco, tentáculo, cola, dos plumas de cola (rectángulos de cilindro), dos caras por ala (proyección plana) y un rectángulo por ventosa. **Límites:** el solape entre islas de un mismo objeto no está medido (por construcción no debería haberlo); la densidad de texel no es uniforme (se ve en el damero de la lámina 11: cuadros más grandes en las alas, estirados en cabeza y puntas); la ocupación es baja.

## 6. Movimiento con los pesos de prueba (nivel móvil)

La malla de reposo ya terminada se deforma solo con los grupos de vértices `prueba_aleteo`, `prueba_cuello` y `prueba_tentaculo` (giros por código, no huesos). «Ala rígida» = las 334 caras del ala (de 468) con peso ≥ 0,999; la raíz queda fuera porque está enterrada a propósito (control en reposo: ala entera contra cuerpo, 56 pares; ala rígida, 0).

| Aleteo (°; + baja el ala) | −90 | −80 | −70 | −60 | −50 | −40 | −30…+80 | +90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ala rígida contra cuerpo (pares de caras) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ala contra ala | 160 | 113 | 119 | 88 | 14 | 0 | 0 | 8 |

- **El ala no atraviesa el cuerpo en ±90°.** Las dos alas **sí se tocan entre sí por arriba desde −50°**: el recorrido libre medido es −40° a +80°. Con ±70° simétricos habría que abrir más el reposo o repartir el batido (p. ej. −40°/+100° no está probado).
- Estiramiento de aristas del ala a ±70°: percentil 1–99 de 0,85 a 1,70; extremos 0,50 y 2,15. No localicé por script dónde caen; por cómo están hechos los pesos solo puede ser en el manguito de la raíz (*juicio propio*). Es mucho: el reparto de pesos del hombro es de prueba y el rig tendrá que afinarlo.

| Flexión | Autocruces del cuerpo | Cuerpo contra ala rígida | Arista mín–máx |
|---|---:|---:|---|
| tentáculo, curva −40° a +30° (7 pasos) | 0 | 0 | 0,90–1,08 |
| tentáculo, curva +40° | **6** | 0 | 0,94–1,10 |
| tentáculo, lado ±15° y ±30° | 0 | 0 | 0,94–1,06 |
| curva +30° con lado +20° | **18** | 0 | 0,95–1,09 |
| curva −30° con lado −20° | 0 | 0 | 0,91–1,06 |
| cabeceo −25° | 0 | 0 | 0,78–1,55 |
| cabeceo +25° | 0 | 0 | 0,48–1,22 |
| giro de cabeza ±30° | 0 | 0 | 0,71–1,41 |

- El tentáculo se enrosca libre hasta +30°; a +40° (y a +30° con 20° de lado) se corta 6 y 18 pares. No miré si es contra sí mismo o contra la cola.
- **El cuello se estira demasiado** al cabecear (arista hasta 0,48 y 1,55) aunque no hay cruces: los 5 anillos están, pero el reparto de pesos de prueba es corto. Pendiente del rig.
- No probado: huesos reales, torsión del ala, respiración del pecho, ningún otro rango.

## 7. Plano héroe pequeño

| Lámina | Cuadro | Caja de la silueta / cuadro | Píxeles del ave / cuadro |
|---|---|---:|---:|
| 07-heroe-16x9 | 640 × 360 | 10,2 % | 2,4 % |
| 08-heroe-9x16 | 360 × 640 | 9,6 % | 2,3 % |

Que el gancho del tentáculo se distinga a ese tamaño es *juicio propio* mirando las dos láminas; no hay prueba con terceros.

## 8. Tiempos

`v2_construir.py`: 47,0 s (lo anota el script). `v2_render.py` con las 13 láminas: ≈ 2 min 5 s (*estimación* leída del registro). Ambos caben en `--tiempo 600`.
