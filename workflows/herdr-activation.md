# Activación y coordinación en Herdr (por departamentos)

Sesión recomendada: `ExpertStudio` (`herdr --session ExpertStudio`).

**Instalación nueva:** `herdr --session ExpertStudio` crea la sesión si no existe o se adjunta a ella si ya existe; para volver más tarde, `herdr session attach ExpertStudio`. Ningún paso de este flujo depende de una sesión previa: los especialistas se lanzan desde `departments/<dept>.json` como se indica abajo. Activar especialistas **bajo demanda** por departamento (`departments/<dept>.json`), sin mantener sesiones ociosas.

> **Seguridad de permisos:** Una instrucción textual de "solo lectura" **no** sustituye los permisos efectivos del agente.
> - **Revisores y diagnóstico (`write_access: false`):** usar `codex -s read-only` o `agy` sin permiso de escritura sobre el producto.
> - **Implementadores autorizados (`Design Engineer`, `Creative Developer`):** usar un worktree aislado creado para la tarea (`herdr worktree create`) y `--sandbox workspace-write` (Codex). **El límite efectivo es el worktree**: ese modo no restringe la escritura a `lab/` ni a ninguna subcarpeta. La restricción a `lab/` o a una lista de archivos es una regla del encargo que el revisor verifica en el diff; si se necesita un límite duro, se monta solo esa carpeta en un contenedor o con `bwrap`.
> - **Nota operativa de proveedores (verificada en ES-0006):**
>   - `claude --permission-mode plan` queda en estado `blocked` (`launch_pending`) esperando confirmación manual al iniciar en panes sin supervisión; evitarlo en automatización no interactiva.
>   - `agy -p`: en modo no interactivo, omitir `--mode plan` (que solicita aprobación de `implementation_plan.md`); usar sesión interactiva en Herdr o `agy -p` directo.
>   - `gemini` CLI: actualmente falla por `IneligibleTierError` en cuentas individuales.
>   - `codex`: operativo tanto en solo lectura (`-s read-only`) como en escritura acotada (`-s workspace-write`).

## 1. Organizar el espacio de trabajo en `ExpertStudio`

```bash
# Crear worktree aislado para tareas de implementación en un repositorio consumidor
herdr --session ExpertStudio worktree create --cwd <repo_consumidor> --branch <rama_tarea> --label <tarea>

# Abrir tab/pane temporal para un departamento o especialista
herdr --session ExpertStudio tab create --label <departamento> --cwd <repo_o_worktree> --no-focus
herdr --session ExpertStudio pane split --current --direction right --cwd <repo_o_worktree> --no-focus
```

## 2. Iniciar especialistas bajo demanda

```bash
# Product Design / Quality & Research (solo lectura efectiva)
herdr --session ExpertStudio agent start design-director --kind codex --pane <pane_id> -- -s read-only
herdr --session ExpertStudio agent start ui-designer --kind codex --pane <pane_id> -- -s read-only
herdr --session ExpertStudio agent start design-reviewer --kind codex --pane <pane_id> -- -s read-only

# Creative Engineering / Web Experience (diagnóstico en solo lectura)
herdr --session ExpertStudio agent start generative-art-expert --kind codex --pane <pane_id> -- -s read-only
herdr --session ExpertStudio agent start motion-designer --kind codex --pane <pane_id> -- -s read-only
herdr --session ExpertStudio agent start landing-page-expert --kind codex --pane <pane_id> -- -s read-only

# Implementadores con escritura (siempre en un worktree propio de la tarea; ver nota de permisos)
herdr --session ExpertStudio agent start design-engineer --kind codex --pane <pane_worktree> -- -s workspace-write
```

## 3. Asignar tareas, esperar, leer resultado y cerrar pane temporal

```bash
herdr --session ExpertStudio agent prompt <nombre> "Lee AGENTS.md, specialists/<nombre>.md y tu skill en ~/.agents/skills/. Ejecuta <tarea>." --wait
herdr --session ExpertStudio agent list
herdr --session ExpertStudio agent read <nombre> --lines 120
herdr --session ExpertStudio pane close <pane_id>
```
