# Expert Studio — Informe fundacional ES-0001
Fecha: 2026-11-30 | Estado: propuesta para revisión

## 1. Propósito y alcance
Crear una infraestructura privada, portable y verificable de especialistas agénticos para TimeLiber y futuros proyectos. El conocimiento se separa del contexto de cada producto. El primer dominio es Design & Creative Engineering; después se evaluarán ingeniería, seguridad, estrategia, investigación y marketing. No es una plataforma SaaS ni un nuevo orquestador.

## 2. AS-IS y decisiones
El repositorio Expert Studio nació vacío. TimeLiber Workspace ya dispone de reglas, skills en .agents/skills, marca canónica, tokens, componentes compartidos, worktrees y revisión independiente. No duplicar esos mecanismos. Herdr es candidato a entorno de ejecución; su versión local y capacidades deben comprobarse antes de automatizar. El catálogo externo es una fuente candidata, no conocimiento validado ni autorización de instalación.

## 3. Arquitectura
- Expert Studio: perfiles, skills auditadas, flujos, evaluaciones y configuración reproducible.
- Repositorio consumidor: contexto, AGENTS.md, marca, arquitectura, datos y código.
- Herdr: sesiones y coordinación; cada especialista trabaja con contexto del proyecto asignado.
- Fundador: prioridades, dirección visual, permisos y cambios de alcance.
- Revisión independiente: evidencia y veredicto antes de integrar.
La precedencia es seguridad y autorización > reglas del proyecto > contrato de tarea > perfil > skill externa. Un conflicto se declara; no se resuelve silenciosamente.

## 4. Especialistas y activación
| Perfil | Responsabilidad | Skills candidatas |
|---|---|---|
| Director | Alcance, síntesis, priorización | lean-ux |
| UX Researcher | Tareas, modelos mentales, carga cognitiva | ux-heuristics, design-everyday-things |
| UI Designer | Jerarquía, densidad, composición, tipografía | refactoring-ui, web-typography, Impeccable |
| Interaction Designer | Feedback, estados, comportamiento | microinteractions |
| Design Engineer | Componentes, tokens, pruebas | Vercel guidelines, Atomic Design |
| Art Director | Narrativa y lenguaje visual | top-design, StoryBrand |
| Creative Developer | Arte generativo, 3D, shaders | algorithmic-art, Three.js |
| Motion Designer | Animación con propósito | GSAP, microinteractions |
| Web Experience Designer | Landing, SEO, conversión | StoryBrand, CRO |
| Reviewer | Crítica independiente, accesibilidad y regresiones | ux-heuristics, steve-jobs-design-review |
Arranque: director, especialista combinado UI/UX y revisor; creativo bajo demanda. No diez sesiones permanentes. Un responsable de escritura por tarea.

## 5. Dos líneas de diseño
**Producto empresarial:** claridad, densidad, rapidez, reconocimiento, accesibilidad y consistencia sin uniformidad. Evitar 3D decorativo en tareas operativas. El diseño premium no implica fotos gigantes ni menos información útil.
**Web creativa:** narrativa, originalidad, tipografía, arte generativo, motion y 3D cuando explican el producto. Fallback estático, movimiento reducido, SEO, rendimiento móvil y presupuesto de recursos. Mantener marca, no copiar estética de terceros.

## 6. Conocimiento y fuentes
Candidatas a inspección, no instaladas:
- https://skills.wondel.ai/skills/design/ y https://github.com/wondelai/skills — ocho skills iniciales de diseño; iOS HIG solo si aplica.
- https://github.com/anthropics/skills/tree/main/skills/algorithmic-art — p5.js y arte generativo.
- https://github.com/greensock/gsap-skills — animación.
- https://github.com/cesartevisual/threejs-skills — 3D comunitario.
- https://github.com/pbakaus/impeccable — crítica y refinamiento.
- https://github.com/vercel-labs/agent-skills — ingeniería frontend.
- https://agentskills.io/specification — formato portable.
- https://github.com/vercel-labs/skills — instalador candidato, no ejecutar sin inspección.
- https://herdr.dev/tui/docs/agent-automation/ — automatización candidata.
Fundamentos: https://www.nngroup.com/articles/ten-usability-heuristics/ ; https://atomicdesign.bradfrost.com/chapter-2/ ; https://refactoringui.com/ ; https://www.w3.org/TR/WCAG22/ ; https://www.w3.org/WAI/ARIA/apg/ .
Libros: Norman, The Design of Everyday Things; Johnson, Designing with the Mind in Mind; Yablonski, Laws of UX; Saffer, Microinteractions; Gothelf y Seiden, Lean UX; Wathan y Schoger, Refactoring UI. Evidencia científica: Tractinsky et al. (2000), DOI 10.1016/S0953-5438(00)00031-X; Tuch et al. (2012), DOI 10.1016/j.chb.2012.03.024. No confundir estética percibida con usabilidad medida. Las heurísticas son ayudas contextuales, no leyes universales.

## 7. Cadena de suministro y portabilidad
Inventariar antes de añadir. Revisar SKILL.md, referencias, scripts, licencia, derechos de contenido, dependencias, permisos, instrucciones hostiles, duplicación y compatibilidad. Registrar URL, commit inmutable, hash del contenido incorporado, licencia y revisión. Cuarentena si falta evidencia. No ejecutar scripts no revisados, no instalar globalmente, no copiar libros completos. Cargar por necesidad; mantener SKILL.md breve y referencias separadas. Evaluar enlace/sincronización por proyecto frente a instalación local versionada; no asumir que todos los runners descubren rutas externas. No almacenar secretos ni datos de clientes. Probar descubrimiento en cada proveedor real antes de adoptar.

## 8. Flujo de trabajo
1. Director recibe objetivo y delimita proyecto, tarea, permisos, entregables y presupuesto.
2. Investigadores observan código, navegador y fuentes; solo lectura del producto.
3. Diseñador propone alternativas aisladas, con evidencia y trade-offs.
4. Revisor independiente evalúa contra criterios acordados.
5. Fundador aprueba dirección y cambios protegidos.
6. Ingeniero implementa en rama/worktree del repositorio consumidor respetando sus reglas.
7. Validación real, CI, revisión, PR; despliegue solo autorizado.
8. Generalizar aprendizajes reutilizables sin trasladar lógica de negocio.
Contrato mínimo de transferencia: ID, objetivo, repositorio/ref, alcance, evidencias, decisiones, riesgos, archivos autorizados, siguiente responsable y estado. Sin secretos.

## 9. Pilotos
A: Carta de Gastro. Capturar AS-IS con datos sintéticos, medir densidad y tareas (buscar, editar, cambiar disponibilidad); comparar alternativas compacta/equilibrada; investigar onboarding y agrupación. Preservar funcionalidades y marca. Las correcciones transversales se proponen en panel-diseno; las particulares quedan en Gastro. No imponer nuevos tokens sin aprobación.
B: landing corporativa TimeLiber. Prototipo aislado que explique relaciones entre verticales y tiempo liberado; comparar versión estática con arte generativo/motion/3D solo si aporta comprensión. No publicar sin aprobación.

## 10. Evaluación
Mismos modelos, instrucciones base, datos y presupuesto en comparación sin/con skill; repetir casos y registrar variabilidad, tokens, tiempo, errores y coste. Revisión ciega cuando sea viable. Rubrica 0–4 por claridad, jerarquía, densidad, consistencia, accesibilidad, interacción y adecuación a tarea; no confundir valoración experta con pruebas humanas. Gate obligatorio: ninguna regresión funcional, sin incumplimientos críticos de accesibilidad, sin fuga de datos ni cambios no autorizados. Medir Core Web Vitals cuando aplique, capturas en escritorio/tablet/móvil, claro/oscuro y teclado. No afirmar mejora hasta tener evidencia.

## 11. Roadmap
| ID | Entregable | Criterio de salida |
|---|---|---|
| ES-0001 | Fundación | Informe, reglas, registro y primer flujo revisados |
| ES-0002 | Inventario local | Versiones Herdr/runners, rutas, permisos y mecanismos existentes verificados |
| ES-0003 | Skills iniciales | Auditoría, pinning, licencia, descubrimiento y comparación controlada de refactoring-ui y ux-heuristics |
| ES-0004 | Especialistas MVP | Director, UI/UX y revisor con contratos y sesión reproducible |
| ES-0005 | Piloto Gastro | Evidencia antes/después y decisión de adopción |
| ES-0006 | Creative Lab | Skill creativa auditada, prototipo aislado y fallback |
| ES-0007 | Landing piloto | Calidad visual, comprensión, accesibilidad y rendimiento evaluados |
No ejecutar fases futuras en paralelo sin dependencias satisfechas. El fundador prioriza.

## 12. Pendientes y riesgos
No se ha comprobado la instalación local de Herdr ni las rutas de descubrimiento. No se han auditado íntegramente las skills ni validado licencias de los contenidos derivados. No hay mediciones de mejora ni agentes ejecutándose por este trabajo. Evitar sobreingeniería, duplicación, costes descontrolados, cambios simultáneos y una estética única aplicada a contextos diferentes. Las fuentes externas son candidatas; comprobar disponibilidad y contenido antes de adoptar.
