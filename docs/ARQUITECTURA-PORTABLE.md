# Expert Studio — Arquitectura portable e instalación por usuario (ES-0002)

Fecha: 2026-11-30 | Estado: diseño técnico verificado contra entorno real

## 1. Matriz AS-IS verificada (entorno local)

### Orquestador de ejecución: Herdr `0.9.3`
- Binario: `/home/desarrollo/.local/bin/herdr` (canal `stable`, protocolo `22`).
- Sesiones: daemon persistente con sesiones nombradas (`ExpertStudio`, `ui-ux`, etc.) y socket Unix.
- Integraciones (`herdr integration status`): `claude` (v10), `codex` (v8), `cursor` (v1), `qwen` (v1), `antigravity-cli` (v3) vigentes; `opencode` desactualizada (`v12 < v13`).
- Capacidades nativas reutilizables: `workspace`, `worktree` (`list|create|open|remove`), `tab`, `pane` (`split|run|wait-output`), `agent` (`start|list|prompt|wait|read|explain` con estados `idle|working|blocked|done|unknown`), `--machine` y `--remote`.

### Proveedores y rutas de descubrimiento de Agent Skills
Contrastado con `agentskills.io/specification`, `vercel-labs/skills`, docs oficiales y CLI instalados:

| Proveedor | Versión local | Ruta global nativa | Ruta global compartida | Ruta por proyecto |
|---|---|---|---|---|
| **Antigravity CLI (`agy`)** | `1.5.20` | `~/.gemini/antigravity-cli/builtin/skills/` | `~/.agents/skills/` | `.agents/skills/` |
| **Gemini CLI (`gemini`)** | `0.64.0` | `~/.gemini/skills/` (ausente hoy) | `~/.agents/skills/` (verificado con `gemini skills list`) | `.gemini/skills/`, `.agents/skills/` |
| **Claude Code (`claude`)** | `2.1.332` | `~/.claude/skills/` (19 items, copia separada) | — (requiere symlink o copia) | `.claude/skills/` |
| **Codex CLI (`codex`)** | `0.162.0-alpha.2` | `~/.codex/skills/` (solo `.system`) | `~/.agents/skills/` (estándar soportado) | `.codex/skills/`, `.agents/skills/` |
| **OpenCode (`opencode`)** | `1.19.5` | `~/.config/opencode/skills/` (ausente hoy) | `~/.agents/skills/`, `~/.claude/skills/` | `.opencode/skills/`, `.agents/skills/`, `.claude/skills/` |
| **Cursor (`cursor`)** | `3.4.20` | `~/.cursor/skills/` (ausente hoy) | `~/.agents/skills/` (vía `skills` CLI) | `.cursor/skills/` |

**Hallazgo crítico de deriva:** `~/.agents/skills/` (20 items) y `~/.claude/skills/` (19 items) son directorios independientes sin enlace simbólico; `~/.codex/skills/` no enlaza a `~/.agents/skills/`.

## 2. Decisiones arquitectónicas

1. **Fuente canónica única + proyección por usuario:**
   - El checkout de `expert-studio` es la fuente versionada (`registry/skills.tsv`, `departments/*.json`, `specialists/`, `workflows/`).
   - La instalación por usuario proyecta únicamente las skills aprobadas del departamento seleccionado hacia `~/.agents/skills/<skill-id>` (con enlaces simbólicos o copias administradas hacia `~/.claude/skills/` y `~/.codex/skills/` cuando el proveedor no lea `~/.agents/skills/`).
   - **Sin `sudo`:** todo vive bajo `$HOME` (`~/.local/share/expert-studio`, `~/.config/expert-studio/installed.json`, `~/.agents/skills/`).
   - **Idempotencia y no destrucción:** solo se administran rutas registradas en `installed.json`; nunca se sobrescriben skills ajenas ni configs de proveedores (`~/.claude/settings.json`, `~/.codex/config.toml`, `~/.config/opencode/config.json`).

2. **Empaquetado declarativo por departamentos:**
   - Cada departamento se define en `departments/<nombre>.json` (JSON estándar, cero dependencias externas) con: `id`, `status`, `specialists` (iniciales y futuros), `skills` requeridas/opcionales, `providers` compatibles y `evaluation_criteria`.
   - Permite instalar solo `product-design` en una máquina de diseño o múltiples departamentos en un servidor dedicado, sin asumir los mismos modelos o credenciales en cada host.

3. **Ciclo de vida mínimo sin sobreingeniería:**
   - CLI ligera en Python 3 estándar (`bin/expert-studio`), empezando en ES-0002 con comandos estrictamente de solo lectura: `doctor`, `list` y `verify`.
   - Comandos mutantes (`install`, `update`, `uninstall`, `launch`) se habilitan tras aprobar pruebas `--dry-run` y política de rollback.

4. **Integración con Herdr (sin segundo orquestador):**
   - Para lanzar un especialista en un proyecto autorizado `<repo>`:
     1. Crear/abrir worktree o workspace: `herdr worktree create --cwd <repo> --branch <rama> --label <tarea>` (o `herdr workspace create --cwd <repo> --label <tarea>`).
     2. Dividir panel si aplica: `herdr pane split --current --direction right --cwd <repo> --no-focus`.
     3. Iniciar agente soportado: `herdr agent start <rol> --kind <claude|codex|agy|opencode|gemini> --pane <pane_id>`.
     4. Inyectar encargo: `herdr agent prompt <rol> "<contrato de tarea + ruta perfil + leer AGENTS.md local>" --wait`.
   - Ejecución remota multi-máquina: mismo flujo anteponiendo `herdr --machine <label>` sobre servidores SSH con usuarios de sistema dedicados y permisos mínimos.

5. **Separación conocimiento vs. contexto:**
   - Expert Studio aporta metodología agnóstica (`refactoring-ui`, `ux-heuristics`, perfiles).
   - El repositorio consumidor conserva `AGENTS.md`, marca, tokens, arquitectura y datos. Ante conflicto, prevalece el repositorio consumidor y las reglas de seguridad.

## 3. Alternativas evaluadas y riesgos

| Decisión | Alternativa descartada | Motivo |
|---|---|---|
| Symlinks administrados + `installed.json` propio | Usar `npx skills add -g` sin control | No distingue estado `available/installed/audited/approved` ni hace rollback por departamento. |
| Manifiestos JSON + Python stdlib | CLI en Node/Rust/Go con dependencias | Añade toolchain y mantenimiento; Python 3 está disponible en Linux/macOS estándar. |
| Herdr CLI (`workspace/worktree/agent`) | Orquestador propio en Python/tmux | Duplicaría gestión de panes, estados y SSH que Herdr `0.9.3` ya resuelve. |

**Riesgos principales:**
- *Deriva entre copias globales existentes:* mitigar detectando colisiones en `expert-studio doctor` antes de enlazar.
- *Exposición de secretos:* detectado key literal en `~/.config/opencode/config.json`; nunca versionar ni copiar configs de proveedor.
- *Integración `opencode` v12 < v13:* actualizar integración en Herdr cuando se autorice usar `opencode` como runner.

## 4. Plan de implementación incremental

1. **ES-0002 (este cambio, seguro en repo):** Actualizar informe fundacional, documentar arquitectura portable, enriquecer `registry/skills.tsv`, crear `departments/product-design.json` y `bin/expert-studio` (solo lectura: `doctor`, `list`, `verify`).
2. **ES-0003 (auditoría y evaluación):** Completar auditoría y comparativa controlada (sin/con `refactoring-ui` y `ux-heuristics`) usando `agy -p --output-format json` y rúbrica 0–4; promover a `approved`.
3. **ES-0004 (instalación selectiva y Herdr):** Implementar `install --dry-run` / `install` / `uninstall` / `launch` en `bin/expert-studio`, probar en usuario aislado o `$HOME` temporal y validar descubrimiento real en `agy`, `claude`, `codex`, `gemini` y `opencode`.
4. **ES-0005 (piloto real):** Ejecutar piloto de Product Design (`Design Director`, `UI/UX Specialist`, `Design Reviewer`) sobre un worktree autorizado de TimeLiber sin tocar `main`.
