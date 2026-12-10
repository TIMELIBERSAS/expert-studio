# L1 colibrí · lookdev (ES-0016)

2026-12-09 · `lookdev-artist` (Claude Fable 5.2). Exploración sobre un **objeto sustituto** (ovoide, lámina tipo pluma, tentáculo con ventosas): la malla del colibrí aún no existe. **Nada aquí es dirección aprobada, y nada de esto dice cómo se verá el colibrí ni cuánto se parecerá al isotipo.** Blender 5.1.2, Cycles en CPU, 32 muestras con reducción de ruido, vista AgX. Imágenes en `../../renders/referencia/`.

## 1. Familias (hojas `01-materiales-marca.png` y `02-materiales-neutro.png`)

Misma escena, cámara y luz de estudio. En marca: base azul `#1245c8` (laca: `#0e1b58`), ventosas lima `#c7f44d`. En neutro todo es gris 0,45: el color que queda es del material (solo el iridiscente lo conserva).

## 2. Portabilidad a tiempo real

«Escrito» = leído en el JSON del GLB que produjo el exportador integrado (`Khronos glTF Blender I/O v5.1.20`); evidencia en `export-extensiones.json`. Lo ensayado llega hasta ahí: **el GLB no se abrió en ningún visor ni motor**, así que no se sabe cómo se ve cada extensión al leerla. Los costos en móvil son estimaciones de memoria, **sin fuente verificada**: no se midió nada en navegador.

| Familia | Principled BSDF que la define | Qué escribió el exportador | Qué no viaja en el GLB | Costo en móvil (estimado, sin fuente verificada) |
|---|---|---|---|---|
| Iridiscente (película delgada) | Metallic 1 · Roughness 0,22 · Thin Film Thickness 390 nm · Thin Film IOR 1,45 | **Nada**: solo color y rugosidad. Tampoco con la película sobre dieléctrico. El código del exportador nombra `KHR_materials_iridescence`, pero no la escribió con estos parámetros | La película entera. Habría que fijarla a mano en el motor o capturarla en MatCap | Medio: más cálculo por píxel, sin pase extra |
| Vidrio tintado | Transmission Weight 1 · IOR 1,50 · Roughness 0,03 · nodo Volume Absorption | `KHR_materials_transmission`. `KHR_materials_volume` (color y distancia de atenuación, grosor) **solo** al añadir el grupo «glTF Material Output» con *Thickness*. `KHR_materials_ior` solo si el IOR no es 1,5 (escrito con 1,33) | Dispersión: el Principled de 5.1.2 no tiene esa entrada y el exportador no nombra `KHR_materials_dispersion`. No se ensayó | Alto: la transmisión exige dibujar antes lo que hay detrás (pase extra) |
| Metal anodizado cepillado | Metallic 1 · Roughness 0,38 · Anisotropic 0,75 | `KHR_materials_anisotropy` (`anisotropyStrength` 0,75), exportando tangentes | La rotación (era 0, no se escribió). Dirección del cepillado con textura: no ensayada | Medio: tangentes por vértice y mapa de entorno |
| Laca con capa transparente | Roughness 0,55 · Coat Weight 1 · Coat Roughness 0,03 | `KHR_materials_clearcoat` (`clearcoatFactor` 1) | La rugosidad de capa 0,03 no se escribió | Medio-bajo: un segundo lóbulo especular |
| Translúcido (subsuperficie) | Subsurface Weight 1 · Radius (1 · 0,6 · 0,4) · Scale 0,12 · Anisotropy 0,3 | **Nada**: solo color y rugosidad | Toda la subsuperficie. Solo se podría falsear u hornear | Alto si es real; bajo si es falso |
| Mate aterciopelado | Roughness 0,95 · Sheen Weight 1 · Sheen Roughness 0,35 · Sheen Tint · Specular IOR Level 0,15 | `KHR_materials_sheen` (color y rugosidad) y `KHR_materials_specular` (`specularFactor` 0,3) | Nada detectado en el JSON | Bajo-medio |

También escritos en materiales de prueba: `KHR_materials_specular` con tinte y `KHR_materials_emissive_strength`.

## 3. Luz (hojas `03-luces.png` y `04-luces-gris.png`)

Laca azul tinta, fondo `#0e1013`, 87,5 % del encuadre vacío (medido).

**Qué mide el indicador.** «Contraste de borde» = porcentaje de una banda de 3 px junto al borde del objeto cuya luma difiere de la del fondo en más de 0,06. Es un indicador de contraste, **no una validación de silueta**: cuenta igual un borde más oscuro que el fondo, no mide continuidad ni si la forma se reconoce. La cenital lo demuestra: puntúa 70 % con el tentáculo desaparecido.

| Esquema | Contraste de borde (medido) | Lo que se ve en la hoja (juicio mío, sin medir) |
|---|---|---|
| A · Contraluz de borde | 67,4 % | Una línea de luz recorre ala, cuerpo y parte del tentáculo; el interior queda negro y del material solo se ve el brillo |
| B · Principal lateral suave, relleno mínimo | 58,2 % | Degradado amplio y reflejo con forma: es donde más se lee la laca. El lado de sombra se funde con el fondo |
| C · Cenital dramática | 70,5 % | Ala y lomo muy claros; el tentáculo entero se pierde |
| D · Entorno procedural | 83,6 % | Las tres partes quedan visibles y la laca se lee casi como en B |

**A ojo**, D es la que mejor separa el objeto del fondo y B la que mejor enseña el material; el indicador acompaña a D pero no lo prueba. Con el iridiscente el indicador cambia de orden (C 67,3 %, A 61,5 %, D 43,9 %, B 32,4 %; `luces-medidas-iridiscente.json`).

## 4. Qué se hornea (hoja `05-horneado.png`, cifras en `horneado-medidas.json`)

La versión barata es una MatCap de 256 px capturada desde la vista A, multiplicada por oclusión. **Límites de la prueba:** la oclusión sale del nodo AO de Cycles, no de una textura horneada; todo se renderizó en Cycles, no en un navegador ni en un móvil. La hoja enseña qué aspecto se conserva, **no demuestra equivalencia ni costo en tiempo real**.

| Par | Diferencia media de luma | Luma media completo → barato | Lo que se ve |
|---|---|---|---|
| Iridiscente, vista de captura | 0,086 | 0,228 → 0,179 | El cuerpo y el tentáculo se parecen; el ala queda claramente más oscura y pierde el relieve |
| Iridiscente, cámara al otro lado | 0,166 | 0,185 → 0,184 | Misma luz media, imagen distinta: el brillo sigue arriba a la izquierda porque la luz va pegada a la cámara |
| Vidrio, vista de captura | 0,133 | 0,210 → 0,119 | Pierde refracción, volumen y contraste; se ven las caras traseras y el ala a través del cuerpo |

- **Podría ir a textura:** la oclusión de las partes rígidas y el aspecto general del material opaco, incluida la película que el exportador no escribe.
- **Se pierde:** la respuesta a la posición de la luz y de la cámara, el cambio de color de la película al moverse, la refracción, y el detalle fino en láminas delgadas. La oclusión fija deja de valer si alas o tentáculo se animan (razonamiento, no ensayado).

## 5. Propuesta, no decisión (hojas `06-propuestas.png` y `07-propuestas-gris.png`)

1. **Laca azul tinta + contraluz de borde con principal baja.** Contraste de borde 76,4 %, lima 0,28 % del encuadre. En el GLB viaja con una extensión.
2. **Iridiscente contenido + entorno procedural con borde trasero.** Contraste de borde 57,6 %, lima 0,28 %. No se exporta: exigiría MatCap o ajuste manual en el motor.

**Defectos visibles en ambas:** la unión del ala y del tentáculo con el cuerpo queda muy oscura y confusa; las ventosas se leen como una cadena clara sobre negro y la parte baja del tentáculo se funde con el fondo. En gris, la segunda pierde buena parte del borde y casi toda el ala. Son defectos de esta luz sobre este sustituto y habrá que volver a mirarlos sobre la malla real.

Mi recomendación, con esas reservas: la 1 como punto de partida, y el iridiscente reservado para una zona pequeña en lugar de todo el cuerpo.
