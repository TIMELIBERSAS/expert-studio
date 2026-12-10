# L1 colibrí · apariencia sobre la malla real (ES-0018)

2026-12-09 · `lookdev-artist` (Claude Fable 5.2). **Exploración: no elige dirección.** Tres alternativas con el mismo encuadre sobre `colibri_B_heroe.glb`. Blender 5.1.2, Cycles en CPU, 32 muestras con reducción de ruido, vista AgX, fondo `#0e1013`. Láminas en `../../renders/malla-apariencia/`; todas las cifras salen de los guiones y están en los JSON de esa carpeta.

## Malla recibida (`malla-inspeccion.json`)

| Archivo | Triángulos | Piezas | UV |
|---|---|---|---|
| `colibri_B_heroe.glb` | 15 800 | cuerpo, ala izq., ala der., cola, ventosas | Sí en cuatro piezas (`UVMap`); **las ventosas no tienen** |
| `colibri_A_heroe.glb` | 26 520 | las mismas cinco | Igual: ventosas sin UV |
| `colibri_B_movil.glb` | 5 896 | las mismas cinco | Igual: ventosas sin UV |
| `colibri_B_heroe_sin_ventosas.glb` | 13 496 | cuatro | Sí en las cuatro |

Solo comprobé que la capa UV existe; no su calidad ni si hay solapes. Las piezas son objetos separados con un único material. Para renderizar, la malla se cuelga de un vacío a escala 3,2; la geometría no se toca.

## Qué se ve en cada lámina

| Lámina | Contenido |
|---|---|
| `01-heroes-16x9.png` | Las tres propuestas en 16:9, color a la izquierda y gris a la derecha, sin lima |
| `heroe-16x9-laca.png`, `-iridiscente.png`, `-tallado.png` | Los mismos planos a tamaño completo (640×360) |
| `02-heroes-9x16-color.png`, `03-heroes-9x16-gris.png` | Las tres en 9:16, a media resolución |
| `heroe-9x16-laca.png`, `-iridiscente.png`, `-tallado.png` | Los mismos a tamaño completo (360×640) |
| `04-lima-frente-a-sin-lima.png` | 16:9: cada propuesta con ventosas lima y sin lima, lado a lado, con el porcentaje de lima medido |
| `07-lima-frente-a-sin-lima-9x16.png` | 9:16: lo mismo. Para que el par quepa lado a lado en 640 px es un **recorte** de las filas 40–400 del plano (la zona del ave); el encuadre vertical completo está en la 02 |
| `05-giro-laca.png` | Ocho vistas con la laca; cámara y luz fijas, gira el objeto |
| `06-primer-plano-rasante.png` | Unión ala–cuerpo y tentáculo con ventosas, laca en gris neutro, luz rasante |

Las tres propuestas: **laca azul tinta** (contraluz de borde y principal baja), **iridiscente contenido** (entorno procedural y borde trasero) y **tallado**, una sola materia casi negra y pulida, sin capa ni metal (misma luz que la laca).

## Mediciones de los planos héroe (`heroes-medidas-16x9.json`, `heroes-medidas-9x16.json`)

Versión sin lima. «Borde» es contraste de borde: **no valida la silueta**. «Fundido» es la parte del objeto cuya luma dista menos de 0,03 de la del fondo.

| Propuesta | 16:9 vacío | 16:9 borde | 16:9 fundido | 9:16 vacío | 9:16 borde | 9:16 fundido |
|---|---|---|---|---|---|---|
| Laca azul tinta | 88,8 % | 79,0 % | 30,2 % | 91,9 % | 76,2 % | 31,8 % |
| Iridiscente contenido | 88,8 % | 70,9 % | 34,1 % | 91,9 % | 72,0 % | 32,3 % |
| Tallado | 88,8 % | 60,9 % | 13,2 % | 91,9 % | 60,2 % | 12,8 % |

El «fundido» bajo del tallado no significa que se lea mejor: a la vista es un hueco negro con filos de luz. Mi explicación, sin medir: su interior es más oscuro que el fondo y el indicador cuenta esa diferencia como separación.

## Lima (`04-lima-frente-a-sin-lima.png`, `07-lima-frente-a-sin-lima-9x16.png`)

La lima sobre el colibrí **no está autorizada**; se muestra solo para comparar. «Sin lima» = ventosas en azul vivo `#1245c8` (laca, iridiscente) o de la misma materia (tallado).

| Propuesta | Lima, 16:9 | Lima, 9:16 | Sin lima |
|---|---|---|---|
| Laca | 0,013 % | 0,007 % | 0,000 % |
| Iridiscente | 0,044 % | 0,033 % | 0,000 % |
| Tallado | 0,010 % | 0,005 % | 0,000 % |

La máscara de lima queda muy por debajo del 3 % en las tres. Esa cifra cuenta píxeles de color lima, no la superficie de las ventosas.

Para no depender del color, el guion mide también qué parte del encuadre **cambia** al pasar de ventosas lima a «sin lima» (diferencia mayor de 0,04 en algún canal, mismo encuadre y luz; clave `<propuesta>:cambio-de-acento` de los JSON):

| Propuesta | Cambia, 16:9 | Cambia, 9:16 | Comparado con |
|---|---|---|---|
| Laca | 0,070 % | 0,055 % | azul vivo |
| Iridiscente | 0,106 % | 0,081 % | azul vivo |
| Tallado | 0,063 % | 0,052 % | misma materia |

Es decir: cambiar el acento altera alrededor de una milésima del encuadre. No mide cuánto se ve el azul vivo por sí solo. A la vista, en las láminas 04 y 07: la lima se distingue como puntos muy pequeños; el azul vivo sobre el iridiscente no lo distingo del cuerpo. Las ventosas son pequeñas y están hundidas.

## Defectos visibles

De la malla, delatados por el material:

- **Hendidura entre ala y cuerpo.** En el primer plano es una ranura negra continua: el ala es una pieza aparte que no se funde con el cuerpo.
- **Pliegues en las muescas del ala.** Donde se separan las plumas el reflejo se pellizca y se rompe.
- **Ventosas hundidas.** Se leen como agujeros en media luna, no como anillos en relieve. Además no tienen UV.
- **Cola en tubos paralelos** con una arista longitudinal que corta el reflejo.
- **Frente y espalda delgadas.** En el giro el objeto ocupa el 4,8 % (frente) y el 5,8 % (espalda) del encuadre, frente al 14,2 % de perfil (`giro-medidas.json`): dos láminas en V y una barra; no se lee un ave.

Del material y la luz:

- **Vientre y parte baja del tentáculo se funden con el fondo** en la laca y el iridiscente (30–34 % del objeto en los planos héroe).
- **El perfil izquierdo es la peor vista de la laca:** 37,4 % fundido, frente al 29,9 % del derecho. La luz está pensada para un lado.
- **Iridiscente:** el ala cercana vira a lavanda claro y el cuerpo a azul saturado; es la propuesta donde el material más se nota como efecto.
- **Tallado:** color y gris son casi la misma imagen; la forma depende solo de filos de luz finos y las alas se leen como líneas.
- **El sujeto queda pequeño en 9:16** (91,9 % vacío).
- 32 muestras con reducción de ruido: los reflejos finos están suavizados.

## GLB con material (`glb-laca-informe.json`)

Laca azul tinta, un solo material en las cinco piezas (el acento está sin decidir). Exportador integrado, `Khronos glTF Blender I/O v5.1.20`. Leído del JSON de cada GLB:

| Archivo en `/work/out/` | Tamaño | Triángulos | Vértices | Extensiones escritas |
|---|---|---|---|---|
| `colibri_B_heroe_laca.glb` | 351 772 bytes | 15 800 | 8 209 | `KHR_materials_clearcoat` |
| `colibri_B_movil_laca.glb` | 135 128 bytes | 5 896 | 3 137 | `KHR_materials_clearcoat` |

- Material escrito: `clearcoatFactor` 1, rugosidad 0,55, metal 0, `doubleSided` verdadero. **La rugosidad de capa (0,03) no se escribió.**
- Cinco nodos, cinco mallas, cinco primitivas; sin texturas. `TEXCOORD_0` en cuatro mallas; las ventosas solo llevan posición y normal.
- **Validación: la ejecutó el orquestador, no yo,** después de mi cierre, con `tools/gltf/validar.mjs` en la jaula `l0`. Comando, por archivo: `tools/sandbox/jaula.sh --tiempo 120 ~/.cache/expert-studio/jaulas/l0 -- /usr/bin/node /work/gltf/validar.mjs /work/l1-glb/<archivo>.glb`. Resultado, en `../../renders/malla-apariencia/validacion-khronos.txt`: validador 2.0.0-dev.3.10, 0 errores, 0 advertencias y 4 notas informativas en cada uno. Yo no repetí la ejecución; cito ese archivo.
- **No se abrieron en ningún visor ni navegador.** No se sabe cómo se ven fuera de Blender.

## Autoevaluación (criterios 5 y 6 del art-director)

Es mi propia puntuación, no la de un revisor. Escala 1–4, notas enteras, puestas mirando las láminas 01 a 03; no se apoyan en el porcentaje de borde.

| Propuesta | 5 · Riqueza por material | 6 · Luz selectiva y espacio negativo |
|---|---|---|
| Laca azul tinta | **3.** El reflejo da el volumen de alas, lomo y cola, y en gris sigue ahí. No llega a 4: vientre y parte baja del tentáculo son una mancha sin información | **3.** Sujeto dominante sobre fondo limpio y casi todo el encuadre vacío. No llega a 4: el borde de luz dibuja alas, lomo y pico, pero no cierra vientre ni tentáculo |
| Iridiscente contenido | **2.** El viraje a lavanda y azul saturado se ve como efecto. En gris conserva volumen, pero en color manda el efecto | **3.** Mismo encuadre y fondo limpio; el cuerpo se separa del fondo por color. No llega a 4: vientre y tentáculo se pierden igual que en la laca |
| Tallado | **2.** En gris es un hueco negro con filos finos: poca información, no riqueza. No alcanza «el reflejo da la riqueza» | **2.** El fondo está limpio, pero el sujeto no domina: se lee como líneas de luz sobre negro y el cuerpo no se separa del fondo |

Ninguna alcanza el 4 en ninguno de los dos criterios.
