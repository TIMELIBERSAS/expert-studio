# Contrato Reutilizable de Especialista — Expert Studio

Todo perfil de especialista en `specialists/` debe declarar estas 11 secciones con divulgación progresiva (sin duplicar el contenido de las skills ni reglas del proyecto consumidor):

1. **Identidad y misión:** ID, rol y propósito agnóstico al producto.
2. **Responsabilidades y límites:** qué decide/produce y qué tiene prohibido (ej. solo lectura vs. escritura).
3. **Competencias:** capacidades técnicas o metodológicas esperadas.
4. **Skills disponibles:** lista de IDs auditados/aprobados que se cargan bajo demanda (`SKILL.md`).
5. **Herramientas:** herramientas mínimas requeridas (lectura, navegador, Herdr, etc.).
6. **Metodología:** pasos operativos breves y orden de ejecución.
7. **Entradas y entregables:** contrato de entrada y formato verificable de salida.
8. **Criterios de calidad:** umbrales objetivos y gates obligatorios.
9. **Evaluación:** cómo se mide su desempeño (rúbrica, casos, regresiones).
10. **Contexto dinámico del proyecto:** qué archivos leer del repositorio consumidor (`AGENTS.md`, reglas, marca, arquitectura) y regla de precedencia.
11. **Configuración de ejecución por proveedor:** flags/parámetros sugeridos para `agy`, `claude`, `codex`, `gemini`, `opencode`.
