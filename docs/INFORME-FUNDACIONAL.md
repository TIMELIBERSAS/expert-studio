# Expert Studio — Informe fundacional ES-0001 (revisión ES-0002)
Fecha: 2026-11-30 | Estado: arquitectura portable y por usuario

## 1. Propósito y alcance
Crear una infraestructura privada, instalable, actualizable, portable y verificable de especialistas agénticos para TimeLiber y futuros proyectos, reutilizable en múltiples computadores y servidores. El conocimiento se separa del contexto de cada producto y, en la medida viable, del proveedor de IA. El primer departamento es **Product Design** (con **Creative Engineering**, **Web Experience** y **Design Quality** como expansión inmediata del mismo dominio); después se evaluarán arquitectura, ingeniería, ciberseguridad, marketing, ventas, estrategia, investigación y ciencia cognitiva. No es una plataforma SaaS ni un segundo orquestador.

## 2. AS-IS y decisiones
Expert Studio nace como repositorio independiente (`TIMELIBERSAS/expert-studio`), separado de los repositorios consumidores. La inspección local (ES-0002) verificó:
- **Herdr 0.9.3** instalado y activo, con integraciones vigentes para `claude`, `codex`, `cursor`, `qwen` y `antigravity-cli`, e integración desactualizada (`v12 < v13`) para `opencode`.
- **Proveedores CLI locales:** `agy` (`1.5.20`), `claude` (`2.1.332`), `codex` (`0.162.0-alpha.2`), `gemini` (`0.64.0`), `opencode` (`1.19.5`) y `cursor` (`3.4.20`).
- **Skills existentes:** `refactoring-ui` (`v1.5.0`, MIT) ya instalada en `~/.agents/skills/` y duplicada en `~/.claude/skills/`; `ux-heuristics` (`v1.4.0`, MIT) presente en `timeliber-workspace/.agents/skills/`.
- **TimeLiber Workspace** ya dispone de reglas (`.agents/rules/diseno.md`), marca canónica (`packages/timeliber-marca`), tokens, componentes (`packages/panel-diseno`), worktrees y revisión independiente. No duplicar esos mecanismos.
- **Decisión clave (ES-0002):** Expert Studio no se limita a copiarse dentro de cada repositorio consumidor; se instala **a nivel de usuario (`~/.agents/skills/` y adaptadores por proveedor)**, con selección por departamentos y ejecución vía Herdr sobre cualquier proyecto autorizado.

## 3. Arquitectura
Capas desacopladas:
- **Conocimiento especializado:** skills auditadas (`SKILL.md`, `references/`, `scripts/`), carga progresiva y registro de integridad.
- **Perfiles y departamentos:** especialistas con rol, permisos, herramientas y criterios; agrupados en manifiestos instalables por departamento (`departments/*.json`).
- **Colaboración y evaluación:** flujos de trabajo, contratos de transferencia y evaluaciones comparativas reproducibles.
- **Instalación, distribución y ciclo de vida:** diagnóstico (`doctor`), listado (`list`), instalación selectiva por usuario, verificación de hashes, actualización y desinstalación limpia de archivos administrados.
- **Adaptadores de proveedor y ejecución (Herdr):** proyección hacia rutas de descubrimiento de cada CLI y coordinación en sesiones/workspaces/worktrees/panes sin crear un orquestador paralelo.
- **Repositorio consumidor:** contexto, `AGENTS.md`, marca, arquitectura, reglas de negocio, datos y código.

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

## 7. Cadena de suministro, instalación y portabilidad
Inventariar antes de añadir. Revisar SKILL.md, referencias, scripts, licencia, derechos de contenido, dependencias, permisos, instrucciones hostiles, duplicación y compatibilidad. Registrar procedencia, versión/commit, hash de integridad SHA-256, licencia, estado (`available`, `installed`, `audited`, `approved`), proveedores compatibles y evaluación. Cuarentena si falta evidencia. No ejecutar scripts no revisados, no usar `sudo` sin autorización explícita, no copiar libros completos ni secretos. Cargar por necesidad; mantener SKILL.md breve y referencias separadas. La instalación estándar es **por usuario** (`~/.agents/skills/` y adaptadores verificados por proveedor), selectiva por departamento, idempotente, con diagnóstico (`doctor`), simulación (`--dry-run`) y desinstalación limpia sin sobrescribir configuraciones ajenas. Probar descubrimiento en cada proveedor real antes de aprobar.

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
