# Creative Engineering & Immersive Experiences

Estado: ES-0008, primera ola. Investigación, arquitectura y preparación. Sin herramientas nuevas instaladas, sin laboratorios ejecutados, sin cambios en repositorios consumidores.

Objetivo: demostrar que Expert Studio adquiere capacidades creativas reales y reproducibles, reutilizables por cualquier vertical. No es aumentar el número de especialistas.

Documentos hermanos: [dirección artística del encargo TimeLiber](DIRECCION-ARTISTICA-CINEMATOGRAFICA.md) · [contrato del paquete artístico](CONTRATO-PAQUETE-ARTISTICO.md) · [estándar de skills](ESTANDAR-DE-SKILLS-CREATIVAS.md) · [criterios de excelencia visual](CRITERIOS-EXCELENCIA-VISUAL.md).

## 1. Qué enseñan los referentes

Solo hechos leídos en la fuente. Lo que una fuente no dice se anota como tal.

### Aether 1 (OFF+BRAND., referente artístico principal)

- Siete personas con papeles separados: dirección de arte, diseño, 3D, WebGL, integración de IA, motion y front-end.
- La artista 3D hizo concepto, storyboard, una versión completa en movimiento para acordar el flujo, modelado, UV, orden y nombres de la escena, horneado y cámara. El desarrollador hizo scroll, partículas, transiciones, audio y material.
- **El contrato es el archivo.** Casi toda la animación se horneó y se exportó a `.glb`; en el navegador `AnimationMixer` la reproduce según el avance del scroll, cámara incluida.
- Una cámara, dos trayectorias circulares y un objetivo; siete anclas de scroll con 200 fotogramas clave entre cada una.
- Solo se horneó la oclusión ambiental, una textura por objeto.
- Tiempo real: partículas por GPGPU con campo de flujo; cristal con MatCap y Fresnel dentro del material estándar; composición final en un plano a pantalla completa.
- Sustitutos baratos: fluido del cursor al 7,5 % de la resolución, profundidad de campo falsa, bloom reemplazado por un plano con textura, raycasting sobre proxies de bajo polígono.
- Panel de parámetros (lil-gui) para que diseño ajuste sin tocar código; eventos marcados con objetos vacíos animados en la línea de tiempo.
- No menciona: compresión, presupuestos en cifras, accesibilidad ni respaldo.

### Crosswire (Unseen Studio)

- Concepto: un paisaje 3D que representa el entorno digital del cliente; una rejilla derivada de las formas de la marca; pequeños triángulos que representan a los usuarios. Cada elemento visible significa algo del producto.
- Se trabajó contra *style frames*: el artículo compara el fotograma de estilo con el sitio en vivo.
- **Blender como fuente de colocación:** un complemento interno exporta la escena como nube de puntos (posición, rotación, qué se anima) y el navegador crea una malla instanciada por modelo.
- **Iluminación:** un HDR propio se veía bien quieto pero cambiaba drásticamente al girar con el scroll. Lo sustituyeron por MatCaps afinadas en Blender, fundiendo varias según la cámara.
- El escaneo radial vive en el shader del material del suelo para seguir la forma 3D; las estelas usan geometría propia.
- Rendimiento: objetivo de 60 cuadros; reflejos y sombras en tiempo real descartados por costo; un detector de frustum propio, por secciones, porque las mallas instanciadas no se recortaban.
- No menciona: roles, móviles, accesibilidad ni respaldo.

### Lo que TimeLiber debe poner por su cuenta

Ningún referente trata accesibilidad, respaldo sin WebGL ni compresión. Aquí son obligatorios (ADR-203 del consumidor: WCAG 2.2 AA y Core Web Vitals).

## 2. Oficios (ScreenSkills)

Las páginas de ScreenSkills no se pudieron abrir directamente (403); esto viene de los resúmenes que devolvió la búsqueda dentro de su dominio. Verificar al citar.

| Oficio | Qué hace | Perfil que lo cubre |
|---|---|---|
| Previsualización | Animática 3D tosca desde storyboard o concepto: planos, escala, tiempos | `cinematic-designer` |
| Layout | Encuadre, composición, ángulo, trayectoria de cámara e iluminación tosca; «director de fotografía en un espacio virtual» | `cinematic-designer` |
| Modelado | Construye en 3D a partir del encargo del concept artist; después se anima, texturiza e ilumina | `modeling-artist` |
| Entornos | Crea los lugares generados por computador | `modeling-artist` (encargo) |
| Look development | Define el aspecto para que todo sea coherente y cómo responde en distintas condiciones | `lookdev-artist` |
| Iluminación | Qué luces y dónde, para ánimo, tono y profundidad | `lookdev-artist` |

## 3. Especialistas

Un solo departamento, `creative-engineering` ([manifiesto](../departments/creative-engineering.json)).

| Perfil | Estado | Entrega |
|---|---|---|
| `art-director` | Reforzado (sigue en Web Experience; colabora) | Dirección artística y veredictos |
| `concept-artist` | Nuevo | Siluetas, valores, color, hoja de modelo |
| `cinematic-designer` | Nuevo | Storyboard, tabla de planos, blockout, animática |
| `modeling-artist` | Nuevo | Script, `.blend`, capturas de malla |
| `lookdev-artist` | Nuevo | Materiales, luz, referencia, horneados |
| `technical-artist` | Nuevo | GLB optimizado, validación, respaldo, manifiesto |
| `shader-artist` | Reforzado (antes `3d-shader-expert`) | Shaders, partículas, composición |
| `creative-developer` | Reforzado | Integración web medida |

Se reutilizan sin cambios: `motion-designer`, `generative-art-expert`, `interaction-designer`, `accessibility-expert`, `performance-expert`, `design-reviewer`. Segunda ola condicionada a un laboratorio: animación de personaje, efectos procedurales, UX espacial.

Límite conocido: los 14 perfiles que esta tarea no toca conservan competencias de plantilla.

## 4. Tubería

```
encargo → concepto → previs → modelado → apariencia → arte técnico → integración → revisión
```

Ciclo de refinamiento (modelado, apariencia, previs):

1. El agente escribe o corrige un script Python.
2. Blender en segundo plano: `blender -b --factory-startup --offline-mode --python-exit-code 1 -P script.py` (opciones del `--help` de Blender 5.1.2; la ejecución automática de scripts de un `.blend` está desactivada por defecto).
3. El script produce un juego fijo de vistas: frontal, lateral, tres cuartos, alambre y la cámara del plano. Mismas cámaras, luz y semilla en cada vuelta.
4. Un revisor compara contra el concepto y una lista de defectos.
5. Se corrige, con tope de vueltas y registro (script, imágenes, defectos, decisión, costo).
6. Exportación, optimización y validación; el resultado entra al [paquete artístico](CONTRATO-PAQUETE-ARTISTICO.md).

Lo objetivo se mide con herramientas. La calidad artística es juicio: la revisa otro proveedor con rúbrica y la dirección la aprueba el fundador.

**No demostrado todavía:** el ciclo funcionó para un objeto (el modelo Orión, fuera de este repositorio). Una película con entornos y personaje es otro orden de dificultad. Los laboratorios existen para comprobarlo paso a paso.

Orquestación: Herdr. En TimeLiber Workspace ya existen `scripts/orquestador-equipo/` y su guía; se usan, no se duplican.

## 5. Herramientas

Estado y condiciones en [`registry/tools.tsv`](../registry/tools.tsv). glTF Transform y Khronos glTF Validator tienen autorización **condicionada**: auditoría de `AGENTS.md`, entorno aislado, versión fijada y dependencias documentadas. Ningún MCP de Blender está autorizado.

## 6. Seguridad

Un script de Blender es código con acceso a archivos y red; correrlo sin MCP no lo hace seguro por sí solo.

- Blender y las herramientas de Node corren dentro de `tools/sandbox/jaula.sh` (bubblewrap; ver `docs/AISLAMIENTO-Y-HERRAMIENTAS.md`): sin red, con solo la carpeta del laboratorio montada, usuario sin privilegios.
- `--offline-mode` y `--factory-startup` siempre; no se abren `.blend` de terceros.
- Recursos externos: solo con licencia registrada; nada se descarga durante una ejecución.
- Un agente `blocked` no se contesta por él: decide el fundador.
- Sin secretos ni rutas personales en scripts, manifiestos o registros.

Pendiente: definir y probar la receta exacta de aislamiento antes de ejecutar el Laboratorio 0.

## 7. Laboratorios

Tabla y estado en [`lab/README.md`](../lab/README.md). Se ejecutan de uno en uno, cada uno con presupuesto de vueltas, tiempo y tokens. L0 (preproducción) y L1 (el colibrí como objeto héroe; Orión solo como control técnico) van primero. Si L1 no alcanza la aceptación dentro del tope, se replantea antes de seguir.

## 8. Aceptación

**Técnica (bloquea):** el script regenera con código 0; validador sin errores; dentro de presupuesto; una sola compresión de geometría; cero errores de consola; funciona sin WebGL; respeta `prefers-reduced-motion`; operable por teclado; el 3D no bloquea la primera pintura; licencias registradas.

**Presupuesto inicial, a calibrar en L1** (viene de una sola fuente poco fiable, no es un estándar): objeto héroe ≈ 1 MB, ≈ 30 mil triángulos, texturas de 1024 px.

**Artística (rúbrica 0–4, otro proveedor):** fidelidad al concepto · silueta · material y luz · composición y cámara · continuidad y ritmo · coherencia con la marca · originalidad · propósito. Aprueba con ninguna dimensión bajo 2, promedio de 3 o más, gates técnicos en verde y visto bueno del fundador en dirección.

## Fuentes

- https://tympanus.net/codrops/2025/08/06/building-aether-1-sound-without-boundaries/
- https://tympanus.net/codrops/2026/08/17/creativity-at-enterprise-scale-without-compromise-the-offbrand-story/
- https://tympanus.net/codrops/2023/04/04/case-study-crosswire/
- https://tympanus.net/codrops/2023/02/13/recreating-crosswires-reflective-grid-with-three-js/ (es la descripción de un video; sin pasos escritos)
- https://www.screenskills.com/job-profiles/browse/visual-effects-vfx/pre-production/previsualisation-previs-artist/
- https://www.screenskills.com/job-profiles/browse/animation/production/layout-artist-animation/
- https://www.screenskills.com/starting-your-career/job-profiles/games/art/3d-modelling-artist/
- https://gltf-transform.dev/
- https://www.blender.org/lab/mcp-server/ (solo por resumen de búsqueda)
