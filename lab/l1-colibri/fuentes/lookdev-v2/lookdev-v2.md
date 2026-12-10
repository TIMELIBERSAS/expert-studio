# L1 colibrí · look development V2 (ES-0020)

2026-12-09 · `lookdev-artist` (Claude Fable 5.2). **Exploración sobre recursos provisionales: no elige dirección.** Malla B V1 (`colibri_B_heroe.glb`), la misma cámara héroe de la V1, fondo `#0e1013`, Blender 5.1.2, Cycles en CPU, 32 muestras con reducción de ruido, vista AgX. Sin lima sobre el colibrí; las ventosas llevan el material del cuerpo. Láminas en `../../renders/lookdev-v2/`; todas las cifras salen de los guiones y están en los JSON de esa carpeta (`resumen-medidas.json` las reúne).

## Qué se ve en cada lámina

| Lámina | Contenido |
|---|---|
| `01-abc-16x9.png` | A laca, B cristal y C1 híbrido, color y gris |
| `02-abc-9x16-color.png`, `03-abc-9x16-gris.png` | Las mismas tres en 9:16 |
| `04-hibridos-16x9.png` | Los dos repartos de C: C1 (cuerpo de laca, alas y cola de cristal) y C2 (núcleo opaco bajo piel de cristal) |
| `05-reflejos.png` | De qué luz viene cada brillo, capa pulida o satinada, índice del cristal, y la única variante con lima (en el entorno) |
| `06-luz-antes-despues.png` | Luz V1 frente a luz V2, por material |
| `07-escalas-16x9.png`, `08-escalas-9x16.png` | El colibrí al 30, 11 y 4 % del encuadre |
| `09-giro-hibrido-alas.png` | Ocho vistas de C1; cámara y luz fijas, gira el objeto |
| `10-riesgos.png` | Seis fallos provocados a propósito |
| `heroe-16x9-hibrido-alas.png`, `heroe-9x16-hibrido-alas.png` | Plano héroe de C1 a tamaño completo |

Los planos héroe a tamaño completo de A, B y C2 quedan en la jaula (`v2/out/heroe-<formato>-<reparto>.png`); no se versionan por el límite de doce imágenes.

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

## Escalas (`07`, `08`, `escalas-16x9.json`, `escalas-9x16.json`)

Sujeto centrado, misma lente y dirección; solo cambia la distancia. Cobertura medida dentro del ±2 % del objetivo.

| 16:9 | ΔL medio 30 / 11 / 4 % | Fundido 30 / 11 / 4 % | Borde 30 / 11 / 4 % |
|---|---|---|---|
| A · Laca | 0,22 / 0,24 / 0,26 | 12 / 10 / 8 % | 96 / 94 / 95 % |
| B · Cristal | 0,25 / 0,25 / 0,24 | 6 / 8 / 11 % | 61 / 62 / 69 % |
| C1 · Híbrido | 0,27 / 0,27 / 0,27 | 11 / 10 / 10 % | 82 / 88 / 91 % |

En 9:16 las cifras difieren en centésimas. **Al 30 % el ave no cabe:** toca el borde del encuadre en los dos formatos (la malla es casi tan ancha como alta).

Las cifras no separan a los tres: ninguno se funde al encoger. Lo que cambia se ve, no se mide (juicio propio): al 4 % la laca y el híbrido siguen siendo una forma azul continua; el cristal se vuelve un grupo de trazos blancos y negros y pierde el cuerpo. Su contraste de borde es el más bajo en todos los tamaños.

## Giro de C1 (`09`, `giro-hibrido-alas.json`)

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

**Todo lo de la columna derecha está sin verificar en navegador** (lo verifica ES-0021) y lo que digo de Three.js es de memoria, sin fuente verificada.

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

- **El cuerpo está abierto:** 316 aristas abiertas en B héroe y 172 en B móvil; las ventosas, 256 y 160 (`sonda.json`). El cristal necesita volúmenes cerrados: las manchas duras de la cabeza en B pueden venir de ahí (no lo aislé).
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

Mi propia puntuación, 1–4, mirando las láminas 01 a 04.

| Propuesta | 5 · Riqueza por material | 6 · Luz selectiva y espacio negativo |
|---|---|---|
| A · Laca | **3.** El volumen lo da el reflejo y en gris se sostiene. No es 4: los reflejos están rotos y la cabeza se apaga | **3.** Vientre y tentáculo ya se leen. No es 4: el borde no cierra la cabeza |
| B · Cristal | **2.** Se ve como efecto: manchas duras, cuerpo negro. En gris pierde el cuerpo | **2.** El sujeto no domina; se lee a trozos |
| C1 · Híbrido alas | **3.** Dos materias que se distinguen también en gris | **3.** Tentáculo claro; las alas tiran demasiado |
| C2 · Híbrido núcleo | **3.** El cuerpo más completo de los cuatro (0,8 % fundido en cabeza y lomo) | **3.** Igual que C1, con la cabeza mejor cerrada |

Ninguna llega a 4. No puntúo el criterio 7: nada se midió en navegador.

## Recomendación (decide el fundador)

Mostraría **C1** como candidato y mantendría **A** como base segura. C1 conserva la legibilidad de la laca en cuerpo y tentáculo y pone la translucidez donde la malla es delgada y se mueve; se exporta con dos materiales y sin malla extra. C2 es más rico de cerca pero cuesta un 30 % más de triángulos y depende de un efecto (luz a través de la piel) que el navegador no reproduce. El cristal entero no lo recomiendo sobre esta malla: necesita cuerpo cerrado y piezas fundidas, y aun así su aspecto en tiempo real será otro.

## Qué decide el fundador

1. **Dirección de material:** laca sola (A), híbrido por piezas (C1), híbrido con núcleo (C2) o seguir con el cristal entero (B) cuando exista la malla V2.
2. **Cuánta claridad en las alas:** en C1 son lo más luminoso del encuadre. ¿Protagonistas, o subordinadas al cuerpo?
3. **Tamaño máximo del protagonista:** al 30 % del encuadre el ave no cabe entera. ¿Se acepta el recorte en planos cercanos o el máximo es menor?
4. **Lima en el entorno:** como luz baja no aporta (mide 0,000 % y empeora la lectura). ¿Se explora en un objeto secundario o se aparca?
