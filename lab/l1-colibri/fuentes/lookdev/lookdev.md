# L1 colibrí · lookdev (ES-0016)

2026-12-09 · `lookdev-artist` (Claude Fable 5.2). Exploración sobre un **objeto sustituto** (ovoide, lámina tipo pluma, tentáculo con ventosas): la malla del colibrí aún no existe. Nada aquí es dirección aprobada. Blender 5.1.2, Cycles en CPU, 32 muestras con reducción de ruido, vista AgX. Imágenes en `../../renders/referencia/`.

## 1. Familias (hojas `01-materiales-marca.png` y `02-materiales-neutro.png`)

Misma escena, cámara y luz de estudio. En marca: base azul `#1245c8` (laca: `#0e1b58`), ventosas lima `#c7f44d`. En neutro todo es gris 0,45: el color que queda es del material (solo el iridiscente lo conserva).

## 2. Portabilidad a tiempo real

«Escrito» = leído en el JSON del GLB que produjo el exportador integrado (`Khronos glTF Blender I/O v5.1.20`); evidencia en `export-extensiones.json`. Los costos en móvil son estimaciones de memoria: **sin fuente verificada**, no se midió nada en navegador.

| Familia | Principled BSDF que la define | Qué escribió el exportador | Qué se pierde | Costo en móvil |
|---|---|---|---|---|
| Iridiscente (película delgada) | Metallic 1 · Roughness 0,22 · Thin Film Thickness 390 nm · Thin Film IOR 1,45 | **Nada**: solo color y rugosidad. Tampoco con la película sobre dieléctrico. El código del exportador nombra `KHR_materials_iridescence`, pero no la escribió | Todo el efecto. Hay que fijarlo a mano en el motor o capturarlo en MatCap | Medio: más cálculo por píxel, sin pase extra |
| Vidrio tintado | Transmission Weight 1 · IOR 1,50 · Roughness 0,03 · nodo Volume Absorption | `KHR_materials_transmission`. `KHR_materials_volume` (color y distancia de atenuación, grosor) **solo** al añadir el grupo «glTF Material Output» con *Thickness*. `KHR_materials_ior` solo si el IOR no es 1,5 (escrito con 1,33) | Dispersión: el Principled de 5.1.2 no tiene esa entrada y el exportador no nombra `KHR_materials_dispersion` | Alto: la transmisión exige dibujar antes lo que hay detrás (pase extra) y no se ve a sí misma |
| Metal anodizado cepillado | Metallic 1 · Roughness 0,38 · Anisotropic 0,75 | `KHR_materials_anisotropy` (`anisotropyStrength` 0,75), exportando tangentes | La dirección del cepillado si no viaja textura o tangentes coherentes | Medio: tangentes por vértice y mapa de entorno obligatorio |
| Laca con capa transparente | Roughness 0,55 · Coat Weight 1 · Coat Roughness 0,03 | `KHR_materials_clearcoat` (`clearcoatFactor` 1). La rugosidad de capa 0,03 **no se escribió** (queda en 0) | Nada visible a esta escala | Medio-bajo: un segundo lóbulo especular |
| Translúcido (subsuperficie) | Subsurface Weight 1 · Radius (1 · 0,6 · 0,4) · Scale 0,12 · Anisotropy 0,3 | **Nada**: solo color y rugosidad | Toda la luz que atraviesa la lámina. Solo se puede falsear u hornear | Alto si es real; bajo si es falso (emisión o color horneado) |
| Mate aterciopelado | Roughness 0,95 · Sheen Weight 1 · Sheen Roughness 0,35 · Sheen Tint · Specular IOR Level 0,15 | `KHR_materials_sheen` (color y rugosidad) y `KHR_materials_specular` (`specularFactor` 0,3) | Nada visible | Bajo-medio |

También comprobado: `KHR_materials_specular` con tinte y `KHR_materials_emissive_strength` se escriben. No comprobado: cómo los lee Three.js (no hubo página de comparación en esta ronda).

## 3. Luz (hojas `03-luces.png` y `04-luces-gris.png`)

Laca azul tinta, fondo `#0e1013`, 87 % del encuadre vacío. «Contorno legible» = parte del borde del objeto cuya luminancia se separa del fondo más de 0,06.

| Esquema | Contorno legible | Lectura |
|---|---|---|
| A · Contraluz de borde | 67 % | Dibuja la silueta con una línea de luz; del material solo enseña el brillo |
| B · Principal lateral suave, relleno mínimo | 58 % | La que mejor enseña el material (degradado amplio y reflejo con forma); el lado de sombra se funde con el fondo |
| C · Cenital dramática | 70 % | La cifra engaña: el tentáculo entero desaparece. Pierde un gesto |
| D · Entorno procedural | **84 %** | **La que mejor separa la silueta**, y enseña el material casi tan bien como B |

Con el iridiscente el orden cambia (C 67 %, A 62 %, D 44 %, B 32 %): un metal oscuro solo existe donde tiene un panel que reflejar.

## 4. Qué se hornea (hoja `05-horneado.png`)

- **Sí:** la oclusión (una textura por objeto) y el aspecto completo en una MatCap de 256 px (~60 KB): desde la vista de captura, el iridiscente barato casi no se distingue del completo, y lleva dentro el efecto que el exportador no escribe.
- **Se pierde:** la luz queda pegada a la cámara (fila 2: con la cámara al otro lado el brillo sigue arriba a la izquierda, y en la referencia cambió); el color de la película ya no varía al moverse; el vidrio pasa a ser una mezcla por alfa sin refracción, con las caras traseras a la vista (fila 3). La oclusión horneada deja de valer si alas o tentáculo se animan.
- **Límite:** la oclusión de la versión barata sale del nodo AO de Cycles (mismo aspecto); no se horneó a textura.

## 5. Propuesta, no decisión (hojas `06-propuestas.png` y `07-propuestas-gris.png`)

1. **Laca azul tinta + contraluz de borde con principal baja.** Contorno legible 76 %, lima 0,3 % del encuadre. Viaja con una sola extensión y costo medio-bajo. Es el territorio «objeto tallado».
2. **Iridiscente contenido + entorno procedural con borde trasero.** Contorno legible 58 %. Más cercano al colibrí real y sigue teniendo interés en gris, pero no se exporta: exige MatCap o ajuste manual en el motor, y separa peor la silueta.

Recomiendo la 1 como base y guardar el iridiscente para un detalle (garganta o borde del ala), no para todo el cuerpo.
