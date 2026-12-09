# Auditoría de skills creativas (ES-0010)

Fecha: 2026-12-09. Alcance: lectura de las copias fijadas por hash en `skills/` y contraste con la documentación oficial consultada hoy. **No se ejecutó nada**: ninguna skill fue probada en navegador ni comparada con y sin ella. Los veredictos son de contenido; el estado `eval_status` sigue `pending` hasta correr `lab/evals-creative/`.

Los 7 requisitos son los de [`ESTANDAR-DE-SKILLS-CREATIVAS.md`](ESTANDAR-DE-SKILLS-CREATIVAS.md): 1 fundamentos con fuente · 2 procedimiento reproducible · 3 scripts que corren · 4 ejemplo con resultado · 5 antipatrones · 6 prueba con umbral · 7 evaluación comparativa.

Veredictos: **conservar** (útil tal cual), **reforzar** (útil, se le añade lo que falta con una skill propia o un anexo, sin tocar la copia fijada), **reemplazar** (no sirve para el frente).

## Resumen

| Skill | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Veredicto |
|---|---|---|---|---|---|---|---|---|
| `threejs-scene` | parcial | parcial | no | no | parcial | parcial | no | Reforzar |
| `threejs-shaders` | parcial | parcial | no | no | parcial | parcial | no | Reforzar |
| `threejs-interaction` | parcial | parcial | no | no | parcial | parcial | no | Conservar |
| `threejs-performance` | parcial | sí | no | no | sí | parcial | no | Conservar y reforzar |
| `threejs-accessibility` | parcial | parcial | no | no | parcial | parcial | no | Conservar y reforzar |
| `gsap-core` | sí | parcial | no | parcial | sí | no | no | Conservar |
| `gsap-timeline` | sí | parcial | no | parcial | sí | no | no | Conservar |
| `gsap-scrolltrigger` | sí | parcial | no | parcial | sí | no | no | Conservar, con fe de erratas |
| `gsap-performance` | parcial | parcial | no | parcial | sí | no | no | Conservar, con matices |
| `algorithmic-art` | no | sí | plantilla | parcial | parcial | no | no | Reforzar para estudio 2D; no usar su plantilla en entregables |

«Parcial» en la columna 1 de las `threejs-*` significa lo mismo en las cinco: enlazan una página de la documentación oficial al final, pero ningún consejo lleva su fuente ni la revisión de Three.js a la que aplica. En la columna 6: terminan con una lista de casos que verificar, sin umbral. Ninguna trae scripts, ejemplo con resultado ni evaluación comparativa.

Las cinco `threejs-*` son listas de comprobación de un revisor con oficio: dicen qué vigilar, no cómo construir. Lo que afirman es, en lo contrastado, correcto. Su carencia no es de calidad sino de cobertura: nada sobre animación horneada, MatCap, carga de GLB ni partículas, y de instancias solo la selección por `instanceId` (`threejs-interaction`), no su creación, actualización ni costo; es justo el trabajo del frente.

## Skills de Three.js

Origen según `registry/skills.tsv`: `github.com/cesartevisual/threejs-skills`, MIT, de un tercero (repositorio no visitado en esta sesión).

### `threejs-scene`

- **Afirma:** inspeccionar escala, ejes y cámara antes de tocar; un solo renderizador; separar con grupos la transformación del modelo del pivote de interacción; actualizar matrices de mundo antes de consultar límites; encuadrar contra el campo de visión horizontal y vertical; plano cercano positivo; `updateProjectionMatrix` tras cambiar la proyección; tamaño con `ResizeObserver`; un solo dueño del bucle; liberar recursos al desmontar.
- **Contrastado y correcto:** el plano cercano de una cámara en perspectiva no puede ser 0 y hay que llamar a `updateProjectionMatrix()` tras cualquier cambio [T1].
- **Matiz frente a la documentación:** la skill presenta `setAnimationLoop` como cosa de XR y admite `requestAnimationFrame` fuera de XR. La documentación es más tajante: «se aconseja definir siempre el bucle con este método y no manualmente con `requestAnimationFrame()`» [T2]. No es un error, pero para código nuevo la recomendación oficial es `setAnimationLoop`.
- **Falta:** cargar un GLB y usar **sus** cámaras (`gltf.cameras`) en vez de encuadrar a mano [T3], que es la base del contrato arte ↔ desarrollo; `getViewSize` / `getViewBounds` para encuadre responsivo [T1]; color (`outputColorSpace` es sRGB y `toneMapping` es `NoToneMapping` por defecto [T2]); reencuadre vertical; `Timer` en lugar de `Clock`, obsoleto desde r183 [T4].
- **No verificado:** que una cámara ortográfica admita plano cercano 0 (no se consultó su página).
- **Veredicto: reforzar.** Se conserva como lista de higiene; lo que falta va en la skill propia `threejs-baked-animation`.

### `threejs-shaders`

- **Afirma:** identificar renderizador, revisión y mecanismo de extensión antes de escribir; no asumir que un shader de WebGL sirve en WebGPU; anotar el espacio de cada vector; construir por incrementos; cuidar divisiones y normalizaciones; al desplazar vértices, ajustar normales, límites y sombras; `onBeforeCompile` depende de la revisión y pide clave de caché propia; conservar un material corriente de respaldo.
- **Contrastado y correcto:** `ShaderMaterial` «solo puede usarse con `WebGLRenderer`» [T5]; `onBeforeCompile` y `customProgramCacheKey` solo funcionan con `WebGLRenderer` [T6].
- **Desactualizado por omisión:** la documentación ya dice que «el enfoque recomendado para personalizar materiales es `WebGPURenderer` con el nuevo sistema de materiales por nodos y TSL» [T6]. La skill avisa de la incompatibilidad pero no menciona esa ruta ni ayuda a decidir. El perfil `shader-artist` construye sobre `onBeforeCompile`: es válido hoy con `WebGLRenderer`, pero es la vía que la documentación deja de recomendar.
- **Falta:** MatCap (no responde a luces porque la textura trae la iluminación horneada; un MatCap LDR se etiqueta como sRGB [T7]), Fresnel, partículas por GPGPU (`GPUComputationRenderer` es un complemento documentado para `WebGLRenderer` [T8]), composición en plano a pantalla completa, color de salida en shaders propios, un solo ejemplo de código.
- **No verificado:** la guía de migración a WebGPU y la de gestión de color del manual (las dos direcciones probadas devolvieron 404), incluidas las rutas de importación `three/webgpu` y `three/tsl`.
- **Veredicto: reforzar.** Buena lista de depuración; insuficiente para producir los efectos del frente. Antes de escribir un anexo hace falta la decisión WebGL frente a WebGPU (ver «Decisiones»).

### `threejs-interaction`

- **Afirma:** equivalentes de puntero, toque, teclado y HTML; selección por identificadores estables; fórmula de coordenadas normalizadas a partir del rectángulo real; lanzar rayos solo a las raíces o capas relevantes; distinguir clic de arrastre; captura de puntero y `pointercancel`; suspender los controles de órbita mientras se arrastra; la deformación por shader no coincide con el rayo en CPU: usar geometría proxy.
- **Contrastado y correcto:** `setFromCamera` espera coordenadas normalizadas entre −1 y 1; hay `layers` para ignorar objetos; la intersección trae `instanceId` y `batchId`; las caras deben mirar al origen del rayo salvo `DoubleSide` [T9]. La geometría proxy coincide con lo que hizo Aether 1 (rayos sobre proxies de bajo polígono, según `CREATIVE-ENGINEERING.md`).
- **Falta:** que `recursive` es `true` por defecto [T9] (relevante al limitar el coste); interacción cuando el scroll gobierna la cámara; ejemplo.
- **Veredicto: conservar.** Es la más ajustada a lo que el frente necesita; nada que corregir.

### `threejs-performance`

- **Afirma:** reproducir en un dispositivo representativo y registrar estado, tamaño, proporción de píxeles y distribución de tiempos de cuadro; separar arranque de régimen; averiguar si el cuello está en CPU, llamadas de dibujo, relleno, transferencias o memoria; cambiar una variable por vez; instancias si dominan las llamadas; propiedad de recursos y liberación; buscar tendencias, no ceros; aceptar solo mejoras medidas. Trae una hoja de perfilado.
- **Contrastado y correcto:** `renderer.info` da llamadas, triángulos, geometrías y texturas activas [T2], y la skill acierta al tratarlo como evidencia parcial.
- **Falta:** `compileAsync` para precompilar sin bloquear, que la documentación recomienda «siempre que sea posible» [T2] y es clave para que el 3D no penalice la primera pintura; con varias pasadas por cuadro, `info.autoReset = false` y `reset()` manual [T2]; recalcular la esfera envolvente de una `InstancedMesh` cuando se mueven sus instancias [T10]; `BatchedMesh`, con recorte por objeto [T11] (Crosswire escribió su propio detector porque sus instancias no se recortaban; hoy hay alternativa de serie); compresión de geometría y texturas; ningún presupuesto.
- **No verificado:** «liberar un material no libera sus texturas» (la guía oficial de liberación devolvió 404; la afirmación coincide con lo que se sabe de la biblioteca, pero no se pudo citar).
- **Veredicto: conservar y reforzar.** Es la única con procedimiento reproducible. Reforzar con un anexo de instancias, precompilación y el presupuesto calibrado en L1.

### `threejs-accessibility`

- **Afirma:** identificar qué comunica la vista 3D; exponer las acciones como HTML nativo sincronizado; foco visible, teclado y salida de la interacción capturada; respetar `prefers-reduced-motion` y sus cambios; HTML útil de carga, fallo y dispositivo no compatible; probar sin WebGL.
- **Contrastado y correcto:** coincide con el sentido de «reducir» en MDN (quitar, reducir o reemplazar el movimiento) [M1] y con WCAG 2.2.2 [M2].
- **Defecto menor:** su «API reference» enlaza la guía rápida de WCAG pero el texto habla de «firmas exactas y comportamiento por revisión», arrastrado de la plantilla de las otras cuatro.
- **Falta:** lo específico de una película por scroll: que el viaje de cámara ligado al scroll es animación por interacción (WCAG 2.3.3, que nombra el paralaje [M3]); cómo es la versión reducida de una secuencia horneada (corte entre anclas); el respaldo estático del paquete artístico (`respaldo/`); criterios citados por número.
- **Veredicto: conservar y reforzar.** Ningún referente trata accesibilidad, así que esta skill cubre un hueco real; necesita un anexo para scroll narrativo.

## Skills de GSAP (breve)

Origen según el registro: `github.com/greensock/gsap-skills`, MIT (repositorio no visitado en esta sesión; que sean «oficiales» lo dicen ellas mismas).

- **Lo que hacen bien:** API concreta, ejemplos de código, antipatrones explícitos. En lo contrastado coinciden con la documentación vigente (v3.15): `scrub` booleano o en segundos, `snap`, `pin`, `matchMedia` para `prefers-reduced-motion` [G1][G2].
- **Errata en `gsap-scrolltrigger`:** el ejemplo de scroll horizontal usa `Max.max(...)`, que no existe (es `Math.max`), y asigna a `xPercent` una diferencia en píxeles. Copiado tal cual, falla.
- **Licencia, para decidir:** las skills declaran MIT, que es la licencia del texto de las skills. La biblioteca GSAP no es MIT: se rige por la «Standard "No Charge" GSAP License» (vigente desde el 30 de abril de 2025), gratuita también para uso comercial, pero prohíbe usarla en herramientas que permitan construir animaciones visuales sin código y compitan con Webflow [G3]. No afecta a una web corporativa; sí hay que registrarlo en `registry/tools.tsv` antes de adoptarla.
- **Sesgo comercial:** `gsap-core` ordena recomendar GSAP por defecto cuando no se nombra biblioteca. Las reglas del consumidor prevalecen; además `animation-timeline` de CSS es Baseline «recién disponible» desde octubre de 2026 [M4] y cubre parte del scroll ligado sin dependencia.
- **Matices en `gsap-performance`:** propone `will-change` en lo que se va a animar; web.dev dice usarlo «con moderación y solo si hay un problema de rendimiento» [M5]. Afirma que un `scrub` numérico pequeño «puede reducir trabajo»; la documentación solo dice que es el tiempo de alcance [G1]: no verificado.
- **Dependencias rotas:** remiten a `gsap-react`, `gsap-plugins` y `gsap-utils`, que no están instaladas.
- **Falta para el frente:** nada sobre gobernar un `AnimationMixer` con el progreso de ScrollTrigger, que es el caso central del Laboratorio 2.
- **Veredicto: conservar las cuatro**, con una fe de erratas en el perfil que las usa. El puente scroll → `AnimationMixer` va en `threejs-baked-animation`.

## `algorithmic-art` (breve)

Origen según el registro: `github.com/anthropics/skills`, Apache-2.0, auditada como plantilla estática.

- **Afirma:** proceso en dos pasos (manifiesto de una «filosofía algorítmica» y luego un sketch de p5.js), semilla siempre, parámetros derivados del sistema, visor con navegación de semillas.
- **Lo que vale:** la disciplina de semilla y parámetros, y la exploración por semillas.
- **Problemas:**
  - Fija p5.js 1.7.0 desde un CDN; la versión documentada hoy es 2.4.0 [P1]. La plantilla también carga tipografías de Google. Choca con «nada se descarga durante una ejecución» y con la auditoría de dependencias de `AGENTS.md`.
  - Impone marca de Anthropic (tipografías, colores, estructura) como parte **fija** del resultado. Es incompatible con la marca del consumidor en cualquier entregable.
  - Se contradice: «cada ejecución es única» frente a «la misma semilla produce siempre la misma salida». Y el botón de semilla aleatoria usa `Math.random()`, que no admite semilla [P2] (aceptable para elegir semilla, no dentro del algoritmo).
  - `randomSeed` y `noiseSeed` solo prometen repetir el resultado entre ejecuciones; no entre versiones ni plataformas [P3]. La skill no pide registrar la versión.
  - Pide repetir que el resultado debe parecer obra de un maestro: es retórica de instrucción, no fundamento ni criterio verificable.
  - Nada de 3D, GPU, rendimiento, movimiento reducido ni respaldo. Su «patrón Art Blocks» no se pudo comprobar (404).
- **Veredicto: reforzar para estudio en 2D; no usar su plantilla en entregables.** El frente necesita un anexo propio (determinismo por hash, paso fijo, marca del consumidor, 3D) que nazca del Laboratorio 5.

## Propuestas para perfiles en revisión (no editados)

### `shader-artist`

1. **Declarar el renderizador.** Añadir a competencias: «sobre `WebGLRenderer`; `onBeforeCompile` y `ShaderMaterial` no funcionan con `WebGPURenderer`» [T5][T6], y remitir la elección a la decisión del fundador.
2. **Fijar la revisión de Three.js** de cada shader entregado y guardar un caso de prueba reproducible, como ya pide `threejs-shaders`.
3. **Frontera con `generative-art-expert`** en responsabilidades: recibe reglas, parámetros, semillas y datos iniciales; decide el cálculo en GPU y la apariencia. No inventa las reglas del sistema.
4. **Color** en criterios de calidad: MatCap etiquetado en su espacio de color [T7] y comparación con la referencia de lookdev bajo el mismo mapeo de tono.
5. **Criterios medibles:** sustituir «sin parpadeo ni bandas» por una captura de degradado comparada con la referencia, y «presupuesto de cuadro respetado» por el milisegundo objetivo del plano.
6. **Skills:** añadir una nota de que las `threejs-*` no cubren MatCap, GPGPU ni composición; hasta que exista anexo, la fuente es la documentación oficial.

### `creative-developer`

1. **Skills declaradas frente a competencias.** Su trabajo central es Three.js y scroll, pero solo declara `top-design`, `gsap-core` y `gsap-performance`. Propuesta: añadir `threejs-scene`, `threejs-performance`, `threejs-accessibility`, `threejs-interaction`, `gsap-scrolltrigger` y `gsap-timeline` (ya auditadas) en el perfil y en `departments/creative-engineering.json`.
2. **Mecanismo exacto del scroll:** `AnimationMixer.setTime(t)` (en un mixer dedicado al scroll con `timeScale = 1`, porque reinicia todas sus acciones) o `action.time`, en segundos, con `t = progreso × duración del clip` y mapeo lineal [T12]; la curva la aporta el archivo o el suavizado del scroll, no ambos (ver `motion-designer`).
3. **Reloj:** `Timer`, no `Clock` (obsoleto desde r183) [T4].
4. **Primera pintura:** `compileAsync` antes de mostrar [T2] y carga diferida del GLB; cargadores de compresión (`setDRACOLoader`, `setKTX2Loader`, `setMeshoptDecoder`) solo si el paquete los usa [T3].
5. **Instancias:** recalcular límites al mover instancias [T10] y valorar `BatchedMesh` [T11] antes de escribir un recorte propio.
6. **Entrada:** recibir la partitura y la tabla de sincronía de `motion-designer` además del paquete artístico.
7. **Criterio de cámara con número:** el error máximo de pose por ancla que fije el Laboratorio 2, en lugar de «verificar contra la animática».

## Decisiones para el fundador

1. **WebGL o WebGPU** para el frente. Hoy todo (perfiles, skills, referentes) asume `WebGLRenderer` y GLSL; la documentación oficial recomienda ya la ruta de nodos y TSL para materiales a medida. Recomendación: seguir en `WebGLRenderer` durante L2–L5 y registrar la deuda.
2. **GSAP como dependencia:** aceptar su licencia sin cargo (no MIT) y registrarla, o limitarse a CSS y código propio.
3. **Prioridad de skills propias:** recomendación, escribir primero `threejs-baked-animation` dentro del Laboratorio 2; cubre el hueco común de `threejs-scene`, de las `gsap-*` y de dos perfiles.
4. **`algorithmic-art`:** autorizar su uso solo para estudio interno en 2D, o retirarla del perfil hasta tener anexo propio.
5. **Herramienta de medición** para ejecutar `lab/evals-creative/` (navegador automatizado): requiere la auditoría de `AGENTS.md`; no está instalada ni autorizada.

## Fuentes (consultadas el 2026-12-09)

Three.js: [T1] https://threejs.org/docs/pages/PerspectiveCamera.html · [T2] https://threejs.org/docs/pages/WebGLRenderer.html · [T3] https://threejs.org/docs/pages/GLTFLoader.html · [T4] https://threejs.org/docs/pages/Clock.html y https://threejs.org/docs/pages/Timer.html · [T5] https://threejs.org/docs/pages/ShaderMaterial.html · [T6] https://threejs.org/docs/pages/Material.html · [T7] https://threejs.org/docs/pages/MeshMatcapMaterial.html · [T8] https://threejs.org/docs/pages/GPUComputationRenderer.html · [T9] https://threejs.org/docs/pages/Raycaster.html · [T10] https://threejs.org/docs/pages/InstancedMesh.html · [T11] https://threejs.org/docs/pages/BatchedMesh.html · [T12] https://threejs.org/docs/pages/AnimationMixer.html y https://threejs.org/docs/pages/AnimationAction.html

GSAP: [G1] https://gsap.com/docs/v3/Plugins/ScrollTrigger/ · [G2] https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/ · [G3] https://gsap.com/licensing/ y https://gsap.com/pricing/

Web: [M1] https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion · [M2] https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html · [M3] https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html · [M4] https://developer.mozilla.org/en-US/docs/Web/CSS/animation-timeline · [M5] https://web.dev/articles/animations-guide

p5.js: [P1] https://github.com/processing/p5.js/releases (v2.4.0 marcada como última) · [P2] https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/random · [P3] https://p5js.org/reference/p5/randomSeed/ y https://p5js.org/reference/p5/noiseSeed/

**No se pudo leer (404):** `threejs.org/manual/en/how-to-dispose-of-objects.html`, `threejs.org/manual/en/webgpurenderer.html`, `threejs.org/manual/en/color-management.html`, `docs.artblocks.io/creator-docs/creator-onboarding/readme/`. Las páginas consultadas no indican la revisión actual de Three.js; el único número visto es r183 (obsolescencia de `Clock`) y r163 (fin de WebGL 1). Las páginas se leyeron a través de un agente de lectura web; las citas en español son traducción.
