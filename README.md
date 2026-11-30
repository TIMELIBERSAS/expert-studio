# Expert Studio

Infraestructura privada, portable e instalable por usuario de especialistas agénticos para TimeLiber S.A.S. y futuros proyectos.

**Estado actual:** operativo en fase MVP (ES-0005). Incluye CLI por usuario sin `sudo`, almacén versionado (`~/.local/share/expert-studio/skills/<id>/<version>/`), verificación completa `tree_sha256`, manifiestos por departamento, perfiles de especialistas, runbook Herdr y laboratorio visual aislado.

## Capacidades implementadas

- **CLI ([bin/expert-studio](file:///home/desarrollo/software/expert-studio/bin/expert-studio)):** `doctor`, `list`, `verify`, `status`, `install` (`--dry-run`, `--skip-conflicts`, `--home`), `uninstall` y `rollback` con pruebas unitarias en [tests/test_cli.py](file:///home/desarrollo/software/expert-studio/tests/test_cli.py).
- **Departamentos ([departments/](file:///home/desarrollo/software/expert-studio/departments/)):** `product-design`, `creative-engineering`, `web-experience` y `quality-research`.
- **Especialistas ([specialists/](file:///home/desarrollo/software/expert-studio/specialists/)):** contratos reutilizables con divulgación progresiva.
- **Conocimiento ([registry/skills.tsv](file:///home/desarrollo/software/expert-studio/registry/skills.tsv), [skills/](file:///home/desarrollo/software/expert-studio/skills/)):** `refactoring-ui` (`1.5.0`, MIT) y `ux-heuristics` (`1.4.0`, MIT) auditadas y verificadas por `tree_sha256`; catálogo candidato auditado progresivamente.
- **Coordinación Herdr ([workflows/herdr-activation.md](file:///home/desarrollo/software/expert-studio/workflows/herdr-activation.md)):** activación bajo demanda en la sesión `ExpertStudio` sobre repositorios consumidores autorizados.
- **Laboratorio ([lab/](file:///home/desarrollo/software/expert-studio/lab/)):** prototipos visuales aislados evaluables en navegador con revisión independiente.

## Límites

- Herdr es el entorno de ejecución; no se construye un segundo orquestador.
- Los repositorios consumidores conservan su contexto, reglas, marca y lógica de negocio.
- Ninguna skill externa se instala sin auditoría de origen, licencia, contenido e integridad.
