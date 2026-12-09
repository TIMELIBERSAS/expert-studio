# Expert Studio

Infraestructura privada, portable e instalable por usuario de especialistas agénticos para TimeLiber S.A.S. y futuros proyectos.

**Estado actual:** operativo en fase ES-0006. Incluye CLI por usuario sin `sudo`, almacén versionado (`~/.local/share/expert-studio/skills/<id>/<version>/`), verificación completa `tree_sha256`, manifiestos por departamento, perfiles de especialistas, runbook Herdr y laboratorio visual aislado.

## Capacidades implementadas

- **CLI ([bin/expert-studio](bin/expert-studio)):** `doctor`, `list`, `verify`, `status`, `install` (`--dry-run`, `--skip-conflicts`, `--home`), `uninstall` y `rollback` con pruebas unitarias en [tests/test_cli.py](tests/test_cli.py) y [tests/test_departments.py](tests/test_departments.py).
- **Departamentos ([departments/](departments/)):** `product-design`, `creative-engineering`, `web-experience` y `quality-research`.
- **Creative Engineering & Immersive Experiences ([docs/CREATIVE-ENGINEERING.md](docs/CREATIVE-ENGINEERING.md)):** primera ola de especialistas de arte 3D, contrato del paquete artístico y plan de laboratorios (preparación; sin ejecutar).
- **Especialistas ([specialists/](specialists/)):** contratos reutilizables con divulgación progresiva.
- **Conocimiento ([registry/skills.tsv](registry/skills.tsv), [skills/](skills/)):** skills auditadas y verificadas por `tree_sha256`.
- **Coordinación Herdr ([workflows/herdr-activation.md](workflows/herdr-activation.md)):** activación bajo demanda en la sesión `ExpertStudio` sobre repositorios consumidores autorizados.
- **Laboratorio ([lab/](lab/)):** prototipos visuales aislados evaluables en navegador según [docs/CRITERIOS-EXCELENCIA-VISUAL.md](docs/CRITERIOS-EXCELENCIA-VISUAL.md) con revisión independiente.

## Límites

- Herdr es el entorno de ejecución; no se construye un segundo orquestador.
- Los repositorios consumidores conservan su contexto, reglas, marca y lógica de negocio.
- Ninguna skill externa se instala sin auditoría de origen, licencia, contenido e integridad.
