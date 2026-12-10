# L1 colibrí · look development V2 (ES-0020)

2026-12-09 · `lookdev-artist` (Claude Fable 5.2). **Exploración sobre recursos provisionales: no elige dirección.** Malla B V1 (`colibri_B_heroe.glb`), la misma cámara héroe de la V1, fondo `#0e1013`, Blender 5.1.2, Cycles en CPU, 32 muestras con reducción de ruido, vista AgX. Sin lima sobre el colibrí; las ventosas llevan el material del cuerpo. Láminas en `../../renders/lookdev-v2/`; todas las cifras salen de los guiones y están en los JSON de esa carpeta (`resumen-medidas.json` las reúne).

## Qué se ve en cada lámina

| Lámina | Contenido |
|---|---|
| `01-abc-16x9.png` | A laca, B cristal y C1 híbrido, color y gris |
| `02-abc-9x16-color.png`, `03-abc-9x16-gris.png` (en la jaula) | Las mismas tres en 9:16 |
| `04-hibridos-16x9.png` | Los dos repartos de C: C1 (cuerpo de laca, alas y cola de cristal) y C2 (núcleo opaco bajo piel de cristal) |
| `05-reflejos.png` | De qué luz viene cada brillo, capa pulida o satinada, índice del cristal, y la única variante con lima (en el entorno) |
| `06-luz-antes-despues.png` | Luz V1 frente a luz V2, por material |
| `07-escalas-16x9.png`; `08-escalas-9x16.png` (en la jaula) | El colibrí al 30, 11 y 4 % del encuadre |
| `09-giro-hibrido-alas.png` (en la jaula) | Ocho vistas de C1; cámara y luz fijas, gira el objeto |
| `10-riesgos.png` | Seis fallos provocados a propósito |
| `heroe-16x9-hibrido-alas.png`, `heroe-9x16-hibrido-alas.png` (en la jaula) | Plano héroe de C1 a tamaño completo |

**Doce imágenes versionadas entre las dos partes**, que es el límite del encargo: `01`, `04`, `05`, `06`, `07` y `10` de esta parte y `11` a `16` de la segunda. Las marcadas «en la jaula» no están en el repositorio: quedan en `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out/`, junto a los demás planos héroe a tamaño completo (`heroe-<formato>-<reparto>.png`). Sus medidas sí están versionadas en los JSON. Retiré las de 9:16 y el giro de la malla V1 porque la segunda parte los repite sobre la malla V2 (`12` y `13`).

## Los materiales (todos Principled BSDF puro)

- **A · Laca refinada.** Fondo azul entre tinta y vivo, 40 % metálico y rugoso (0,46), bajo una capa transparente con tinte azulado y rugosidad 0,06. El azul ya no sale de la difusa sino del reflejo del fondo bajo la capa. Probé también una versión sin metal y otra con *sheen* de borde: se quedaban más negras o más polvorientas (juicio propio, sobre hojas de prueba que no se entregan).
- **B · Cristal óptico.** Transmisión total, índice 1,52, color solo por absorción: el cuerpo se oscurece con el espesor y las alas, que son delgadas, usan una distancia de absorción trece veces menor para no quedar incoloras.
- **C1.** Cuerpo y tentáculo en la laca A; alas y cola en el cristal fino.
- **C2.** Alas y cola de cristal; el cuerpo es una piel de cristal sobre un núcleo opaco azul, que es una copia del cuerpo retraída hasta 0,022 unidades (nunca más del 35 % del espesor local).

No pude hacer «tentáculo translúcido, cuerpo opaco»: en la malla V1 el tentáculo es parte de la pieza del cuerpo. Haría falta una textura de transmisión o una pieza aparte.

## Medidas de los planos héroe (`heroes-16x9.json`, `heroes-9x16.json`)

«Fundido» = parte de la zona cuya luma dista menos de 0,03 de la del fondo. Las zonas salen de un render de identificadores; el tentáculo se separa del cuerpo por altura (aproximación). Son indicadores de contraste: **no validan la silueta**.

| 16:9 | Fundido total | Vientre | Tentáculo | Alas | Cabeza y lomo | Borde | Croma p95 |
|---|---|---|---|---|---|---|---|
| Laca V1 con luz V1 | 30,1 % | 14,0 % | 20,5 % | 47,1 % | 15,0 % | 79,1 % | 0,18 |
| A · Laca | 8,8 % | 0,0 % | 0,7 % | 9,6 % | 26,5 % | 93,9 % | 0,41 |
| B · Cristal | 7,1 % | 3,4 % | 6,4 % | 8,0 % | 6,9 % | 59,1 % | 0,58 |
| C1 · Híbrido alas | 8,4 % | 0,0 % | 0,7 % | 7,0 % | 29,4 % | 86,1 % | 0,50 |
| C2 · Híbrido núcleo | 5,6 % | 0,2 % | 9,0 % | 7,2 % | 0,8 % | 85,7 % | 0,52 |

En 9:16 el orden es el mismo (fundido total: A 9,9 %, B 7,9 %, C1 9,4 %, C2 5,5 %). El ave ocupa el 11,2 % del encuadre en 16:9 y el 8,1 % en 9:16.

## Luz (`06-luz-antes-despues.png`, `luz-medidas.json`)

La V2 añade a la V1 una franja baja delantera, que deja un reflejo a lo largo del vientre y del tentáculo, y un panel bajo trasero. El cristal no admite el contraluz de la laca (lo deja pasar y se quema), así que lleva sus paneles traseros a una potencia unas catorce veces menor y una caja delantera para el reflejo. Los híbridos llevan los bordes a un tercio.

| Material | Tentáculo fundido, luz V1 → V2 | Vientre fundido, luz V1 → V2 |
|---|---|---|
| Laca (V1 con su material → A) | 20,5 % → 0,7 % | 14,0 % → 0,0 % |
| Cristal | 7,7 % → 6,4 % | 3,9 % → 3,4 % |
| Híbrido C1 | 21,5 % → 0,7 % | 17,0 % → 0,0 % |

- En la laca el cambio mezcla material y luz: el «antes» es la laca V1. En cristal e híbrido el material es el mismo y solo cambia la luz.
- **Empeora la cabeza y el lomo de la laca:** del 15,0 % al 26,5 % fundido. La luz nueva trabaja abajo; arriba el fondo metálico refleja menos que la difusa de la V1.
- En el cristal la luz V2 casi no cambia el fundido; lo que cambia es que desaparecen los píxeles quemados (0,44 % → 0,00 %).
- El tentáculo se distingue en el plano héroe en A, C1 y C2. En B se ve, pero roto en manchas claras y negras.

## Reflejos (`05-reflejos.png`, `reflejos-medidas.json`)

- **Qué refleja:** solo paneles propios y un degradado procedural casi negro. Sin HDRI.
- **Dónde caen:** las luces traseras dibujan el contorno (cantos de alas, lomo, pico); las delanteras dan el color del cuerpo y la línea del vientre. Están en teselas separadas.
- **Reflejos rotos.** «Manchas» cuenta los brillos separados (luma > 0,6). La laca A tiene más manchas que la V1 (215 frente a 140 en el plano héroe): más luces, más reflejos, y **más rotos**. Mi hipótesis era que una capa pulida con paneles pequeños los rompería más; la medida dice lo contrario (148 manchas frente a 193 con la capa a 0,06 y 207 a 0,15). No la confirmo. A la vista, las roturas están en las muescas de las alas y en los tubos de la cola, que son defectos de malla.
- **Cristal:** subir el índice da más reflejo interno y más manchas (111 a 1,33; 150 a 1,52; 174 a 1,75) y el cuerpo se cierra en negro. A 1,33 es el más limpio pero se lee como agua, no como cristal (juicio propio).
- **Lima en el entorno:** la franja baja en color lima. La máscara de lima mide 0,000 % del encuadre; a la vista es un reflejo verdoso apagado en vientre y cola. Sube el fundido total al 19,5 %. No la recomiendo así; si se quiere lima en el entorno, mejor en un objeto secundario que en la luz que hace legible el vientre.

## Escalas (`07`; `08` en la jaula; `escalas-16x9.json`, `escalas-9x16.json`)

Sujeto centrado, misma lente y dirección; solo cambia la distancia. Cobertura medida dentro del ±2 % del objetivo.

| 16:9 | ΔL medio 30 / 11 / 4 % | Fundido 30 / 11 / 4 % | Borde 30 / 11 / 4 % |
|---|---|---|---|
| A · Laca | 0,22 / 0,24 / 0,26 | 12 / 10 / 8 % | 96 / 94 / 95 % |
| B · Cristal | 0,25 / 0,25 / 0,24 | 6 / 8 / 11 % | 61 / 62 / 69 % |
| C1 · Híbrido | 0,27 / 0,27 / 0,27 | 11 / 10 / 10 % | 82 / 88 / 91 % |

En 9:16 las cifras difieren en centésimas. **Al 30 % el ave no cabe:** toca el borde del encuadre en los dos formatos (la malla es casi tan ancha como alta).

Las cifras no separan a los tres: ninguno se funde al encoger. Lo que cambia se ve, no se mide (juicio propio): al 4 % la laca y el híbrido siguen siendo una forma azul continua; el cristal se vuelve un grupo de trazos blancos y negros y pierde el cuerpo. Su contraste de borde es el más bajo en todos los tamaños.

## Giro de C1 (`09` en la jaula, `giro-hibrido-alas.json`)

De frente ocupa el 4,4 % del encuadre y de espalda el 6,1 %, frente al 13,6 % de perfil: sigue siendo una lámina, como en la V1. Es la malla, no el material. La peor vista es el tres cuartos trasero derecho (17,6 % fundido). La luz está pensada para el perfil derecho.

## Portabilidad (`portabilidad.json`)

Ocho GLB en `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out/glb/`, exportador integrado `Khronos glTF Blender I/O v5.1.20`, geometría sin tocar.

| Archivo | Bytes | Triángulos | Extensiones escritas |
|---|---|---|---|
| `colibri_B_heroe_laca.glb` | 351 824 | 15 800 | clearcoat |
| `colibri_B_movil_laca.glb` | 135 184 | 5 896 | clearcoat |
| `colibri_B_heroe_cristal.glb` | 352 376 | 15 800 | transmission, volume, ior |
| `colibri_B_movil_cristal.glb` | 135 732 | 5 896 | transmission, volume, ior |
| `colibri_B_heroe_hibrido-alas.glb` | 352 308 | 15 800 | clearcoat, transmission, volume, ior |
| `colibri_B_movil_hibrido-alas.glb` | 135 668 | 5 896 | clearcoat, transmission, volume, ior |
| `colibri_B_heroe_hibrido-nucleo.glb` | 434 528 | 20 560 | transmission, volume, ior |
| `colibri_B_movil_hibrido-nucleo.glb` | 163 608 | 7 408 | transmission, volume, ior |

C2 cuesta una malla más: 4 760 triángulos en héroe y 1 512 en móvil.

**Estado en navegador.** Yo no abrí ningún GLB en navegador. Lo que digo de Three.js es de memoria, sin fuente verificada. Hay dos observaciones ajenas:

- **Visor de ES-0021, GLB de la malla V1** (su `informe.md`, §Materiales): los valores de capa, rugosidad de capa, transmisión, índice, espesor y atenuación llegan a Three.js iguales a los del JSON. El cristal entero y las alas de cristal se ven negros sobre fondo oscuro; el núcleo de C2 se ve a través de la piel.
- **Una vista del orquestador, GLB de la malla V2** (perfil, escritorio, GPU física, calidad alta): `navegador`, `laca`, `hibrido-nucleo` y `cristal`. Detalle en «N y la laca en el visor web».

**Sigue sin verificar en navegador:** el parecido con los renders de Cycles (no hay comparación medida de la laca V2 ni de ningún material con transmisión), el tinte y el índice de la capa, la conversión del color de absorción, cualquier vista que no sea el perfil, el nivel móvil, la calidad baja y el rendimiento sobre la malla V2. En la tabla, el veredicto dice qué hay en el archivo; no qué se ve.

| Propiedad | Valor en Blender | Qué hay en el GLB | Veredicto |
|---|---|---|---|
| Color, metal y rugosidad del fondo | laca: metal 0,40, rugosidad 0,46 | `baseColorFactor`, `metallicFactor`, `roughnessFactor` iguales | Viaja en el GLB |
| Capa transparente | peso 1 | `clearcoatFactor` 1 | Viaja en el GLB |
| Rugosidad de capa | 0,06 | `clearcoatRoughnessFactor` 0,06 | Viaja en el GLB. En la V1 se perdía porque 0,03 es el valor por defecto de Blender y el exportador lo omite; glTF entonces lee 0 |
| Tinte de la capa | (0,60 · 0,72 · 1) | Nada | Hay que reconstruirlo: no existe en `KHR_materials_clearcoat`. Oscurecer el color base o un *shader* propio |
| Índice de la capa | 1,55 | Nada | Se pierde; la extensión no lo tiene. Diferencia esperable pequeña (estimación) |
| Transmisión | 1 | `transmissionFactor` 1 | Viaja en el GLB. En Three.js exige un pase extra de render |
| Índice de refracción | 1,52 | `ior` 1,52 | Viaja en el GLB (solo se escribe junto a transmisión, volumen o especular) |
| Absorción por espesor: color | (0,02 · 0,10 · 0,70) | `attenuationColor` (0,375 · 0,407 · 0,741) | Viaja con conversión: Blender y glTF usan leyes distintas y el guion escribe el color convertido para igualar la transmitancia (fórmula de memoria) |
| Absorción: distancia | 0,065 cuerpo, 0,005 alas | `attenuationDistance` igual | Viaja en el GLB, en unidades de la malla. El exportador solo escribe el volumen si el material lleva el grupo «glTF Material Output» con *Thickness* |
| Espesor | geometría real | `thicknessFactor` constante por material (0,09 cuerpo, 0,015 alas) | Viaja con pérdida: en tiempo real el espesor no sale de la geometría. Un valor por pieza; para variarlo, textura de espesor horneada |
| Refracción y reflejos internos | trazado de rayos, 12 rebotes | — | Hay que reconstruirla: `MeshPhysicalMaterial` refracta lo que hay detrás en pantalla, sin rebotes internos ni la otra cara del objeto. El aspecto de B en `01` no se parecerá al del navegador |
| Luz que cruza la piel y llega al núcleo (C2) | cáusticas de refracción | — | En tiempo real el núcleo se ilumina directo, sin pasar por la piel: saldrá más claro y sin absorción en la sombra |
| `doubleSided` | — | verdadero en laca y núcleo, falso en los cristales | Viaja; conviene revisarlo en el visor porque el cuerpo está abierto |
| Entorno y luces | paneles de área | Nada | Hay que reconstruirlos: mapa de entorno propio con los mismos paneles (posiciones y potencias en `luz-medidas.json`) |
| Iridiscencia (película delgada) | no se usa en A, B ni C | Nada | No viaja. Ver abajo |
| Subsuperficie | no se usa | Nada | No viaja. Ver abajo |

**Sobre la conclusión de la V1.** No era por usar nodos fuera del Principled. Lo comprobé con materiales hechos solo con el Principled (`prueba-extensiones.glb`): película delgada sobre metal, sobre dieléctrico y sobre cristal, y subsuperficie. Ninguno escribe extensión propia. El exportador de Blender 5.1.2 trae módulos para anisotropy, clearcoat, emission, ior, sheen, specular, transmission, volume y variants; no tiene ninguno para iridiscencia ni para transmisión difusa, y su única mención a `KHR_materials_iridescence` es una línea comentada. No hay nada que corregir en el material: si se quisiera iridiscencia habría que fijarla a mano en `MeshPhysicalMaterial` o añadir la extensión al JSON con una herramienta aparte.

## Defectos visibles

De la malla V1, que el material delata:

- **Corrección (segunda parte):** dije que el cuerpo estaba abierto por 316 aristas (`sonda.json`). Al repetir la cuenta soldando vértices coincidentes salen 0: eran costuras sin soldar, no agujeros (`sonda-v2.json`). Las ventosas sí están abiertas (256 aristas, también soldando). Las manchas duras del cristal B no venían de ahí.
- **Alas y cola atraviesan el cuerpo.** En cristal se ven las piezas unas dentro de otras.
- Hendidura ala–cuerpo, muescas del ala y tubos de la cola rompen el reflejo, igual que en la V1.
- Frente y espalda siguen delgadas.
- El encargo daba la malla «sin UV»: cuerpo, alas y cola sí tienen capa `UVMap`; las ventosas no. No comprobé su calidad.

Del material y la luz:

- **B · Cristal:** el cuerpo se cierra en negro con manchas claras de borde duro; con 32 muestras el reductor de ruido lo deja con aspecto de cartel. Es la propuesta con más croma (p95 0,58) y la que más cerca queda de la saturación.
- **A · Laca:** cabeza y lomo se funden más que en la V1 (26,5 %).
- **C1:** las alas son la zona más clara de la imagen (luma media 0,46 frente a 0,23 de la cabeza): compiten con el cuerpo.
- **C2:** la diferencia con C1 es pequeña a tamaño héroe; la profundidad de la piel solo se aprecia en los cantos.
- Los reflejos están más fragmentados que en la V1 en todas las propuestas.

## Riesgos (`10-riesgos.png`, `riesgos-medidas.json`)

| Material | Se vuelve… | Cuándo |
|---|---|---|
| Laca | Plástico | Color vivo en la difusa y luz frontal plana (croma media 0,46 frente a 0,27 de A) |
| Laca | Cromo | Fondo todo metal y pulido: desaparece el azul (croma media 0,08) |
| Cristal | Ilegible | Sin absorción y sin contraluz: borde 24,8 %, croma 0,01 |
| Cristal | Quemado | Con el contraluz de la laca. Mi tesela «neón» no llegó a neón: mide menos croma (0,53) que la propia propuesta B (0,58) |
| Híbrido | Dos objetos | Contraluz fuerte tras las alas: se vuelven blancas y se separan del cuerpo |
| Cualquiera | Iridiscencia de catálogo | Película sobre metal: viraje rosado en la cola, y además no se exporta |

## Autoevaluación (criterios 5 y 6 de `CRITERIOS.md`)

Mi propia puntuación, 1–4, mirando las láminas 01 a 04 (la 02 y la 03 quedan en la jaula).

| Propuesta | 5 · Riqueza por material | 6 · Luz selectiva y espacio negativo |
|---|---|---|
| A · Laca | **3.** El volumen lo da el reflejo y en gris se sostiene. No es 4: los reflejos están rotos y la cabeza se apaga | **3.** Vientre y tentáculo ya se leen. No es 4: el borde no cierra la cabeza |
| B · Cristal | **2.** Se ve como efecto: manchas duras, cuerpo negro. En gris pierde el cuerpo | **2.** El sujeto no domina; se lee a trozos |
| C1 · Híbrido alas | **3.** Dos materias que se distinguen también en gris | **3.** Tentáculo claro; las alas tiran demasiado |
| C2 · Híbrido núcleo | **3.** El cuerpo más completo de los cuatro (0,8 % fundido en cabeza y lomo) | **3.** Igual que C1, con la cabeza mejor cerrada |

Ninguna llega a 4. No puntúo el criterio 7: nada se midió en navegador.

## Recomendación (decide el fundador)

Mostraría **C1** como candidato y mantendría **A** como base segura. C1 conserva la legibilidad de la laca en cuerpo y tentáculo y pone la translucidez donde la malla es delgada y se mueve; se exporta con dos materiales y sin malla extra. C2 es más rico de cerca pero cuesta un 30 % más de triángulos y depende de un efecto (luz a través de la piel) que el navegador no reproduce. El cristal entero no lo recomiendo sobre esta malla: necesita cuerpo cerrado y piezas fundidas, y aun así su aspecto en tiempo real será otro.

## Sobre la malla V2 (segunda parte)

Mismos materiales, cámara y luces, ahora sobre `colibri_v2_heroe.glb` (cuerpo con el tentáculo como segunda ranura de material, alas aparte) y `colibri_v2_heroe_cristal.glb` (volumen único). Láminas 11 a 16; medidas en `heroes-v2-16x9.json`, `heroes-v2-9x16.json`, `giro-v2-navegador.json`, `portabilidad-v2.json`, `sonda-v2.json` y `cristal-absorcion-v2.json`. Guiones `w*.py`.

**Lo que vio el visor (ES-0021) cambia la lectura de la primera parte:** sobre fondo oscuro el cristal entero y las alas de cristal salen negros en tiempo real, y solo el híbrido de núcleo se lee. Mis renders de Cycles no lo anticipaban porque ponen paneles de luz detrás del colibrí, y el cristal los refracta.

| Lámina | Contenido |
|---|---|
| `11-v2-heroes-16x9.png`, `16-v2-heroes-16x9-gris.png` | Seis repartos en color y en gris |
| `12-v2-heroes-9x16.png` | Los mismos en 9:16 |
| `13-v2-giro-navegador.png` | Ocho vistas de N |
| `14-v2-sin-fondo.png` | Los seis solo con las luces delanteras |
| `15-v2-malla-antes-despues.png` | B y C1 sobre la malla V1 y sobre la V2 |

### La malla (`sonda-v2.json`)

- Cuerpo y alas cerrados al soldar vértices coincidentes, en héroe y móvil. El importador los trae separados en las costuras de UV; a Cycles no le afecta.
- **El volumen único no está del todo cerrado:** 15 aristas abiertas y 7 compartidas por más de dos caras después de soldar. No vi el defecto en el render, pero no lo aislé.
- Las alas ya no atraviesan el cuerpo a la vista (lámina 15) y las ventosas y la cola forman parte del cuerpo.
- Héroe 29 696 triángulos (V1: 15 800) y móvil 6 864 (V1: 5 896). El volumen único solo existe en héroe: **no hay cristal B móvil**.
- Los reflejos están más rotos que sobre la V1: la laca pasa de 215 a 355 manchas de brillo en el plano héroe.

### Los seis repartos, 16:9 (`heroes-v2-16x9.json`)

C3 es el que faltaba: cuerpo y alas de laca, tentáculo de cristal. N es la propuesta nueva (abajo). «Sin luz detrás» apaga todos los paneles traseros.

| | Fundido | Cuerpo | Tentáculo | Alas | Borde | Croma p95 | Sin luz detrás: fundido · luma · borde |
|---|---|---|---|---|---|---|---|
| A · Laca | 7,8 % | 13,4 % | 1,3 % | 4,6 % | 87,9 % | 0,41 | 25,9 % · 0,17 · 27,5 % |
| B · Cristal, volumen único | 5,9 % | 5,9 % | 5,8 % | (con el cuerpo) | 80,0 % | 0,54 | 5,9 % · 0,06 · 36,7 % |
| C1 · Alas de cristal | 10,7 % | 15,1 % | 1,8 % | 9,7 % | 83,2 % | 0,39 | 19,3 % · 0,12 · 26,3 % |
| C2 · Núcleo bajo piel | 5,4 % | 3,0 % | 3,2 % | 8,9 % | 86,2 % | 0,45 | 20,7 % · 0,12 · 27,1 % |
| C3 · Tentáculo translúcido | 8,4 % | 13,4 % | 5,0 % | 4,5 % | 87,9 % | 0,42 | 23,5 % · 0,15 · 32,3 % |
| N · Pensada para navegador | 1,0 % | 1,3 % | 2,9 % | 0,0 % | 97,6 % | 0,58 | 7,1 % · 0,22 · 69,2 % |

En 9:16 el fundido total es A 7,9 %, B 7,2 %, C1 11,1 %, C2 6,3 %, C3 8,9 %, N 0,9 %.

- **B sobre el volumen único.** Ya no se ven piezas dentro de piezas, pero el cuerpo sigue cerrándose en negro y las alas quedan casi incoloras. Un solo material no sirve a la vez a un ala delgada y a un cuerpo grueso: con la distancia de absorción de la primera parte (0,065) todo sale casi blanco (croma media 0,081) y con 0,025, que es la que queda, el cuerpo es negro (croma media 0,138). Las dos medidas están en `cristal-absorcion-v2.json`, que escribe `w4_cristal_absorcion.py`. Haría falta una textura de espesor o dos materiales.
- **Cuidado con el «fundido» de B sin luz detrás (5,9 %):** el indicador no cuenta lo que es más oscuro que el fondo. La luma media del objeto (0,06) es la del fondo (0,06) y el borde cae al 36,7 %: en la lámina 14 es una silueta negra con filos, como en la captura del visor.
- **C3 · Tentáculo translúcido.** Con luz detrás el tentáculo sale a rayas blancas y negras y se lee peor que en laca (5,0 % frente a 1,3 %). Sin luz detrás se queda negro (luma 0,07). Es el caso que el visor ya mostró en las alas. No lo recomiendo.
- **C1 y C2 sin luz detrás:** las alas de cristal se quedan negras (luma 0,05).
- **La prueba «sin luz detrás» es más dura que el navegador:** quita también los reflejos de borde, que un mapa de entorno sí daría. Por eso C2 sale aquí peor (20,7 %) de lo que se ve en el visor. Sirve para ordenar las propuestas, no para predecir el aspecto.

### N · propuesta pensada para el navegador

Nada en ella depende de refractar lo que hay detrás del colibrí:

- **Cuerpo:** la laca A con una emisión azul muy baja (fuerza 0,12). Es un suelo de color que ningún entorno puede apagar: profundidad falsa, no luz.
- **Alas:** opacas, azul algo más vivo bajo capa transparente, con la misma emisión baja. Renuncian a la translucidez real.
- **Tentáculo:** la piel de cristal de C2 sobre un núcleo azul emisivo (fuerza 0,35) que solo existe bajo el tentáculo. Lo que la piel refracta está dentro, no detrás.

Por qué debería aguantar: la emisión es `emissiveFactor`, del núcleo de glTF, sin extensión ni pase extra; el cuerpo y las alas son opacos; y el único cristal usa el mecanismo que el visor ya vio funcionar en C2. En Cycles es la que menos pierde al apagar las luces traseras (fundido del 1,0 % al 7,1 %; las demás acaban entre el 19 % y el 26 %, salvo B). En navegador solo hay una vista de perfil hecha por el orquestador (más abajo); lo demás está sin verificar.

Lo que le veo en contra:

- **Es la de más croma** (p95 0,58, igual que el cristal B de la primera parte): está en el límite de lo saturado. La emisión no responde a la luz y, con un efecto de resplandor encima, se iría a neón.
- La emisión aplana: en gris (lámina 16) el cuerpo tiene menos modelado que en C2.
- El tentáculo sigue pidiendo el pase de transmisión. Si el visor lo apaga en calidad baja, no sé cómo queda.
- El núcleo añade 7 904 triángulos en héroe y 1 416 en móvil.

### Giro de N (`13`, `giro-v2-navegador.json`)

La elegí para el giro por ser la de mejores medidas; es juicio propio. Con la malla V2 el frente ocupa el 5,9 % del encuadre y la espalda el 8,7 % (sobre la V1, con la misma cámara, 4,4 % y 6,1 %); el perfil, el 14,9 %. El fundido no pasa del 4,1 % en ninguna vista (espalda).

**Defecto pendiente: el giro no demuestra el volumen que pide el fundador.**

- **Frente y espalda siguen estrechos.** De frente el colibrí ocupa menos de la mitad que de perfil y lo que se ve es un huso con dos alas en V: cuesta reconocer el organismo. De espalda pasa lo mismo.
- **El frente tiene brillos duros:** manchas blancas en la cabeza y el pecho que rompen la forma en vez de modelarla.
- **La mejora es solo numérica.** Pasar del 4,4 % al 5,9 % de encuadre dice que hay algo más de superficie, no que haya cuerpo. Ninguna medida de esta entrega valora el volumen ni el reconocimiento.
- La luz está pensada para el perfil derecho y el material no lo arregla: es un problema de forma y de luz, y sigue abierto.

### N y la laca en el visor web (nota del orquestador, 2026-12-09)

El orquestador abrió `colibri_v2_heroe_navegador.glb` y `colibri_v2_heroe_laca.glb` en el visor de ES-0021 (Chromium sin pantalla, GPU física). Capturas en el worktree de ES-0021, `lab/l1-colibri/visor/borrador/capturas/escritorio-v2-orquestador-*.png`. No las hice yo; las miré.

Lo que coincide con lo que esperaba:

- **N se lee azul sobre el fondo oscuro** y más clara que la laca, que queda casi negra con filos.
- **El tentáculo se distingue:** el núcleo se ve a través de la piel.
- Las alas de cristal de C2 y el cristal entero salen negros, como en la primera ronda del visor.

Lo que no esperaba:

- **Un corte recto donde empieza el material del tentáculo.** En Cycles la luz se mezcla dentro del volumen y la frontera se suaviza; en tiempo real el cambio de material es una línea. Haría falta una transición (textura de transmisión, o llevar la frontera a un pliegue de la forma).
- **Una mancha clara y ruidosa en la raíz del ala.** Está también en la captura de la laca, del híbrido de núcleo y del cristal: no es de N. Apunta a la malla (ala y cuerpo solapados en esa zona) o a sus normales; no lo aislé.
- El tentáculo sale moteado, más claro y más plano que en Cycles. La emisión del núcleo (0,35) pesa más de lo que calculé.

Sigue siendo una única vista de perfil en un equipo: no hay giro, ni móvil, ni medida.

### GLB sobre la malla V2 (`portabilidad-v2.json`)

Once archivos en `~/.cache/expert-studio/jaulas/l1-lookdev/v2/out-mallav2/glb/`, con la jerarquía recibida (pivotes de las alas incluidos) y la geometría sin tocar.

| `colibri_v2_…` | Bytes héroe / móvil | Triángulos héroe / móvil | Extensiones escritas |
|---|---|---|---|
| `laca` | 732 864 / 187 268 | 29 696 / 6 864 | clearcoat |
| `cristal` (solo héroe) | 663 324 | 26 626 | transmission, volume, ior |
| `hibrido-alas` | 733 348 / 187 752 | 29 696 / 6 864 | clearcoat, transmission, volume, ior |
| `hibrido-nucleo` | 1 274 576 / 318 792 | 51 904 / 11 856 | transmission, volume, ior |
| `hibrido-tentaculo` | 733 352 / 187 756 | 29 696 / 6 864 | clearcoat, transmission, volume, ior |
| `navegador` | 928 776 / 225 460 | 37 600 / 8 280 | clearcoat, transmission, volume, ior |

- Los valores de laca, cristal fino, piel y núcleo son los de la primera parte; la tabla de portabilidad de arriba vale igual.
- **Emisión (nueva):** viaja en el GLB como `emissiveFactor` = color × fuerza. Cuerpo (0,0006 · 0,0042 · 0,0405), alas (0,0007 · 0,0071 · 0,0693), núcleo (0,0021 · 0,0208 · 0,2022), en lineal. Con fuerza menor que 1 no se escribe ninguna extensión.
- Volumen único: `attenuationDistance` 0,025 y `thicknessFactor` 0,06. Tentáculo de C3: 0,02 y 0,04.
- **C2 sobre la V2 dobla el cuerpo:** 22 208 triángulos más en héroe, 1,27 MB.
- No pasé el validador de Khronos.
- **Navegador.** Yo no abrí ninguno. El orquestador abrió cuatro de los héroe (`navegador`, `laca`, `hibrido-nucleo`, `cristal`) en una sola vista de perfil, en escritorio y calidad alta. Observado en esa vista: los cuatro cargan; el panel del visor muestra los valores del GLB (laca: color base, rugosidad 0,46, metal 0,4, capa 1 y rugosidad de capa 0,06; piel: transmisión 1, índice 1,52, espesor 0,02, atenuación 0,06; volumen único: espesor 0,06 y atenuación 0,025); N se lee azul y su tentáculo se distingue; cristal entero y alas de cristal salen negros; hay un corte recto en el tentáculo de N y una mancha clara en la raíz del ala en los cuatro.
- **Sin verificar en navegador:** `hibrido-alas` y `hibrido-tentaculo`, los cinco GLB móviles, la lectura de `emissiveFactor` en el panel (en las capturas no llego a ver esa fila), el giro, la calidad baja, el rendimiento y cualquier comparación medida con Cycles.

### Autoevaluación y recomendación (decide el fundador)

Mi puntuación, 1–4, sobre las láminas 11, 14 y 16: A 3 y 3; B 2 y 2; C1 3 y 3; C2 3 y 3; C3 2 y 2; N 3 y 3. Ninguna llega a 4.

**El 3 de N vale solo para el perfil.** En el giro (lámina 13) frente y espalda no pasan de 2 en ninguno de los dos criterios: estrechos, difíciles de reconocer y con brillos duros. Y en el visor aparecen un corte recto en el tentáculo y una mancha en la raíz del ala. N es la que mejor mide, no una propuesta resuelta.

Con lo que vio el visor cambio la recomendación de la primera parte: **C1 deja de ser mi candidato**, porque sus alas se apagan sobre fondo oscuro. Mostraría **N** y **C2** en el visor, con **A** como base segura. Dejaría fuera B y C3 mientras el fondo sea oscuro y liso.

## Qué decide el fundador

Tras la segunda parte, la primera pregunta pasa a ser: **¿se acepta que el colibrí lleve algo de luz propia (N) para sobrevivir al fondo oscuro, o el azul debe salir solo de la luz de la escena (A, C2)?** Y la segunda: **¿el fondo será siempre oscuro y liso?** Si hubiera algo detrás del colibrí, el cristal volvería a ser opción.

1. **Dirección de material:** laca sola (A), híbrido por piezas (C1), híbrido con núcleo (C2) híbrido con luz propia (N) o seguir con el cristal entero (B).
2. **Cuánta claridad en las alas:** en C1 son lo más luminoso del encuadre. ¿Protagonistas, o subordinadas al cuerpo?
3. **Tamaño máximo del protagonista:** al 30 % del encuadre el ave no cabe entera. ¿Se acepta el recorte en planos cercanos o el máximo es menor?
4. **Lima en el entorno:** como luz baja no aporta (mide 0,000 % y empeora la lectura). ¿Se explora en un objeto secundario o se aparca?
