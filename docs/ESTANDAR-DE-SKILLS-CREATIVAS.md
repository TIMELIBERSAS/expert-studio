# Estándar de skills creativas

Una skill no se mide por su número de líneas. Se acepta cuando demuestra que mejora el resultado.

## Qué debe traer

1. **Fundamentos verificables:** el principio profesional y su fuente (documentación oficial, caso de estudio, perfil de oficio).
2. **Procedimiento reproducible:** pasos en orden, con entradas y salidas.
3. **Herramientas y scripts que corren:** probados en el entorno aislado, con versión fijada y código de salida.
4. **Ejemplos de calidad:** al menos uno bueno, con su resultado.
5. **Antipatrones:** lo que suele salir mal y cómo reconocerlo.
6. **Pruebas y criterios de aceptación:** un caso que cualquiera puede ejecutar y un umbral.
7. **Evaluación comparativa:** el mismo encargo con y sin la skill, mismo modelo y presupuesto; se registra resultado, vueltas, tiempo y costo. Estado en `registry/skills.tsv` (`eval_status`).

## Ciclo

`candidate` → `audited` (origen, licencia, contenido, integridad) → `evaluated` (comparación hecha) → `approved` (mejora demostrada) o `retired`.

## Skills existentes del frente

Se auditan con este estándar y se conservan las que demuestren valor. Estado al 2026-12-09: todas con evaluación pendiente; ninguna se retira sin comparación.

| Skill | Observación previa | Acción |
|---|---|---|
| `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-performance` | Oficiales de GreenSock | Evaluar en el Laboratorio 2 |
| `threejs-scene`, `-shaders`, `-interaction`, `-performance`, `-accessibility` | Breves; no cubren animación horneada, instancias ni MatCap | Evaluar en los Laboratorios 2 y 3; reforzar o reemplazar según resultado |
| `algorithmic-art` | Orientada a p5.js en 2D | Evaluar en el Laboratorio 5 |
| `top-design` | Dirección visual 2D | Evaluar en el Laboratorio 0 |

## Skills propias planificadas (ninguna escrita todavía)

`blender-headless`, `blender-modeling-scripts`, `blender-lookdev-bake`, `gltf-export-optimize`, `cinematic-previs`, `concept-sheets`, `threejs-baked-animation`. Cada una nace dentro de un laboratorio, a partir de scripts que ya funcionaron, no antes.

Las skills de terceros encontradas (`freshtechbro/claudedesignskills`, `openaec-foundation/three.js-claude-skill-package` y varias «blender» de procedencia débil) son solo material de lectura: no se instalan sin la auditoría de `AGENTS.md`.
