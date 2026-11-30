# Migración segura de instalaciones previas de `refactoring-ui`

Estado observado en `$HOME` real:
- `~/.agents/skills/refactoring-ui` (copia previa no administrada, `v1.5.0`, `tree_sha256=1a36ebaf33d0df93542707ca892124d50d975f3176f054c105a2662d7bc6dcd3`)
- `~/.claude/skills/refactoring-ui` (copia previa no administrada, `v1.5.0`, `tree_sha256` idéntico)

## Procedimiento (pendiente de autorización explícita)

1. **Respaldo previo (sin eliminar datos):**
   ```bash
   mkdir -p ~/.config/expert-studio/manual-backups
   mv ~/.agents/skills/refactoring-ui ~/.config/expert-studio/manual-backups/agents-refactoring-ui
   mv ~/.claude/skills/refactoring-ui ~/.config/expert-studio/manual-backups/claude-refactoring-ui
   ```
2. **Simulación e instalación administrada:**
   ```bash
   ./bin/expert-studio install -d product-design --dry-run
   ./bin/expert-studio install -d product-design
   ```
3. **Verificación:**
   ```bash
   ./bin/expert-studio status
   ./bin/expert-studio verify
   ```
4. **Reversión (si fuera necesario):**
   ```bash
   ./bin/expert-studio rollback
   mv ~/.config/expert-studio/manual-backups/agents-refactoring-ui ~/.agents/skills/refactoring-ui
   mv ~/.config/expert-studio/manual-backups/claude-refactoring-ui ~/.claude/skills/refactoring-ui
   ```
