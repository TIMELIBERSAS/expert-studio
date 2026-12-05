# Activación y coordinación en Herdr (sin segundo orquestador)

Sesión recomendada: `ExpertStudio` (`herdr --session ExpertStudio`).

## 1. Preparar espacio de trabajo aislado (worktree del proyecto consumidor)
```bash
herdr worktree create --cwd <repo_consumidor> --branch <rama_tarea> --label <tarea>
# O en el directorio actual:
herdr pane split --current --direction right --cwd <repo_consumidor> --no-focus
```

## 2. Iniciar los 3 especialistas MVP
```bash
herdr agent start design-director --kind agy --pane <pane_director> -- --mode plan
herdr agent start ui-ux --kind agy --pane <pane_uiux> -- --mode plan
herdr agent start design-reviewer --kind claude --pane <pane_rev> -- --permission-mode plan
```

## 3. Asignar tareas, consultar estado y recuperar resultados
```bash
# Asignar encargo con contexto consumidor + perfil
herdr agent prompt design-director "Lee <expert-studio>/specialists/design-director.md y <repo>/AGENTS.md. Delimita la tarea <ID>." --wait

# Consultar estado (working | blocked | done | idle)
herdr agent list

# Esperar finalización y leer salida
herdr agent wait ui-ux --until done --timeout 120000
herdr agent read ui-ux --lines 120
```

## 4. Transferencia y revisión independiente
```bash
# Transferir propuesta del UI/UX Specialist al Design Reviewer
herdr agent prompt design-reviewer "Lee <expert-studio>/specialists/design-reviewer.md y <repo>/AGENTS.md. Evalúa las alternativas propuestas para <ID> contra WCAG 2.2 AA y emite veredicto." --wait
```
