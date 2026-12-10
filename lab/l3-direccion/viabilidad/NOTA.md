# ES-0044 · La misma apertura de tres maneras

**Recomendación: híbrido (3).** Es el único que conserva la calidad de tu fotograma **y** responde al dedo. El video se ve igual pero está muerto al toque; el 3D en vivo reacciona a todo, pero el ave no llega a la referencia.

Ver: servir `lab/` y abrir `l3-direccion/viabilidad/index.html` (`?modo=3d|video|hibrido`). «Comparar» superpone la referencia; `?medir=1` muestra los cuadros por segundo reales del aparato.

| | 1 · Tiempo real 3D | 2 · Video | 3 · Híbrido |
|---|---|---|---|
| Fidelidad (mi juicio, a ojo) | Media-baja: silueta y color sí; plumaje y luz no | Alta | Alta: el ave es tu imagen |
| Descarga (con gzip / sin comprimir) | 0,45 MB / 2,2 MB (casi todo Three.js) | 1,4 MB horizontal, 1,25 MB vertical (a 720p; no usa Three.js) | 0,65 MB / 2,4 MB |
| Qué reacciona | Todo: el ave gira y bate, luz, hilos, toque | Nada | Mirada (paralaje), hilos, pulso al tocar, contraluz y tornasol. El ave no gira |
| Móvil 9:16 | Se recompone | Segunda grabación; en otras proporciones recorta | Se recompone (sube el ala, hilos propios) |
| Seis escenas (estimación, no medida) | Meses: tres mundos con gente en 3D para móvil | ~1 día por escena si el movimiento llega hecho; cada cambio, regrabar | ~2–3 días por escena con fotogramas por capas |

**Dónde se queda corto cada uno**
- 3D: plumas como recortes repetidos, sin barbas ni plumón; alas sin translucidez real; parece un buen modelo de videojuego.
- Video: no reacciona. El de aquí es el híbrido grabado; un video hecho con herramientas externas podría tener un vuelo mejor.
- Híbrido: el ave no cambia de pose ni de ángulo, el aleteo es una deformación pequeña (±5°); los hilos de la derecha son menos densos y nítidos que en la referencia.

**Ojo con la comparación.** La fidelidad de 2 y 3 sale de recortar tu propia referencia (1672 px, material provisional): en una tableta de alta densidad se ve algo ampliada. Para producir, cada fotograma maestro debería llegar a 3000 px o más y, si se puede, por capas (cuerpo, cada ala, fondo sin ave) y con 3–4 poses de ala.

**Para las seis escenas:** híbrido como base (ave y mundos por capas con paralaje; hilos en vivo en todas, son el elemento que las une). Video corto solo para los viajes de cámara entre escenas, que el híbrido no puede hacer, y como respaldo en aparatos lentos. 3D en vivo solo para lo que de verdad deba girar.

**Comprobado y no comprobado.** Visto en Chromium 156 sin pantalla con WebGL por software y tamaños **emulados** (1672×941, 1280×800, 390×844): sin errores de consola ni peticiones externas. **No** probado en tableta ni móvil físicos: no hay cifra de cuadros por segundo, ni prueba de toque real.

**Material.** Three.js r187 (MIT), copiado a `local/`. Capas, fondo y videos derivados de la referencia, en `local/` (fuera de git). Se regeneran con `herramientas/capas.py` y `herramientas/foto.py` (en la jaula); pesos con `herramientas/pesos.py`.
