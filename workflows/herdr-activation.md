# Activación y coordinación en Herdr (por departamentos)

Sesión recomendada: `ExpertStudio` (`herdr --session ExpertStudio`). Activar especialistas **bajo demanda** por departamento (`departments/<dept>.json`), sin sesiones permanentes ociosas.

> **Seguridad de permisos:** Una instrucción textual de "solo lectura" **no** sustituye los permisos efectivos del agente. En proveedores sin sandbox nativo de solo lectura, usar worktrees aislados o flags efectivos de permiso (`claude --permission-mode plan`, `codex -s read-only`).
> **Nota sobre `agy -p` (ES-0004):** En modo no interactivo (`-p`), `--mode plan` genera un `implementation_plan.md` y solicita aprobación antes de responder. Para diagnósticos/revisiones no interactivas usar `agy -p` sin `--mode plan` (con ruta explícita de archivos/capturas), o usar sesión interactiva en pane Herdr.

## 1. Preparar espacio de trabajo aislado (worktree del proyecto consumidor)
```bash
herdr worktree create --cwd <repo_consumidor> --branch <rama_tarea> --label <tarea>
# O dividir pane en el directorio autorizado:
herdr pane split --current --direction right --cwd <repo_consumidor> --no-focus
```

## 2. Iniciar especialistas bajo demanda (por departamento)
```bash
# Product Design / Quality & Research
herdr agent start design-director --kind claude --pane <pane_dir> -- --permission-mode plan
herdr agent start ui-ux --kind agy --pane <pane_uiux>
herdr agent start design-reviewer --kind claude --pane <pane_rev> -- --permission-mode plan
```

## 3. Asignar tareas, consultar estado y recuperar resultados
```bash
herdr agent prompt design-director "Lee <expert-studio>/specialists/design-director.md y <repo>/AGENTS.md. Delimita <ID>." --wait
herdr agent list
herdr agent wait ui-ux --until done --timeout 120000
herdr agent read ui-ux --lines 120
```

## 4. Transferencia y revisión independiente
```bash
herdr agent prompt design-reviewer "Lee <expert-studio>/specialists/design-reviewer.md y <repo>/AGENTS.md. Evalúa <ID> adjuntando rutas reales de capturas y criterios medibles." --wait
```
