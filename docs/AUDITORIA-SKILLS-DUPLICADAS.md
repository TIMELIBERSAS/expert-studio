# Auditoría de skills duplicadas (ES-0013)

Fecha: 2026-12-09. **Auditor: Codex (GPT-6), en solo lectura**, por encargo del orquestador. No se borró, movió ni sobrescribió nada. Comprobación cruzada de Claude al final. Rutas del repositorio relativas a su raíz.

## 1. Resumen

- El aviso cuenta **39 nombres de directorios**, de los cuales **38 son skills** y `synced` es un contenedor.
- **21 skills** tienen enlaces en las tres rutas de descubrimiento hacia un mismo árbol gestionado por Expert Studio.
- **1 skill**, `refactoring-ui`, combina un enlace de Claude hacia `.agents` con otra copia gestionada por Expert Studio.
- **14 skills** son copias independientes con contenido idéntico entre `.agents` y `.claude`.
- **2 skills** tienen versiones divergentes: `experto-git` y `experto-hardcodes`.
- **1 entrada**, `synced`, pertenece a una estructura de sincronización con manifiestos; no debe tratarse como una skill única.

## 2. Tabla de las 39 entradas

**Convenciones de rutas:** `A` = `~/.agents/skills/<skill>`; `C` = `~/.claude/skills/<skill>`; `D` = `~/.codex/skills/<skill>`; `S` = `~/.local/share/expert-studio/skills/<skill>/<versión>`; `R` = `skills/<skill>` de este repositorio.

En las filas **enlace ES**, `A`, `C` y `D` apuntan a `S`; `R` y `S` coinciden con el hash completo publicado en `registry/skills.tsv`. Propongo `R` como fuente versionada para distribución y `S` como copia instalada. El hash de la tabla se abrevia a 12 caracteres; el completo está en el registro.

En las filas **copia idéntica**, `A` y `C` son directorios independientes con el hash indicado y no están en el registro. Propongo `A` provisionalmente como punto de referencia, sujeto a identificar al responsable y confirmar procedencia; no hay evidencia suficiente para atribuir su gestión a Expert Studio.

| Skill o entrada | Clase | Ubicaciones | Canónica propuesta | Nota: hash del árbol, tamaño y fecha |
|---|---|---|---|---|
| algorithmic-art | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `cc89b6381fc6`; 59.784 B; S 30-nov |
| analista-contexto-proyecto | Copia idéntica | A, C | A provisional | `6638c642503b`; 2.102 B; A 15-sep, C 6-abr |
| arquitecto-software | Copia idéntica | A, C | A provisional | `d4088f3b47d7`; 10.508 B; A 15-sep, C 3-may |
| code-reviewer-master | Copia idéntica | A, C | A provisional | `e155e24ae7bd`; 5.371 B; A 15-sep, C 23-abr |
| cro-methodology | Enlace ES | A, C, D → S; R | R → S v1.5.0 | `026e5512d1e2`; 55.876 B; S 30-nov |
| design-everyday-things | Enlace ES | A, C, D → S; R | R → S v1.4.0 | `1f15b62838d7`; 162.403 B; S 30-nov |
| experto-api-design | Copia idéntica | A, C | A provisional | `64e221ab94b7`; 7.129 B; A 15-sep, C 23-abr |
| experto-clean-code | Copia idéntica | A, C | A provisional | `55c30ef7ee08`; 18.450 B; A 15-sep, C 3-may |
| experto-complejidad | Copia idéntica | A, C | A provisional | `325f7455c8f4`; 21.008 B; A 15-sep, C 5-jul |
| experto-database | Copia idéntica | A, C | A provisional | `75816ea8616a`; 7.368 B; A 15-sep, C 23-abr |
| experto-documentacion-acs | Copia idéntica | A, C | A provisional | `ccc17b97f644`; 7.565 B; A 15-sep, C 23-abr |
| experto-git | Divergente | A, C | Sin decidir | A `010b12280382`, 5.986 B; C `61cbeb067bfd`, 5.987 B |
| experto-hardcodes | Divergente | A, C | Sin decidir | A `53c02fc25e7d`, 9.124 B; C `19bcceb5e756`, 9.126 B |
| experto-multitenant | Copia idéntica | A, C | A provisional | `28f16231d794`; 7.005 B; A 15-sep, C 25-abr |
| experto-observabilidad | Copia idéntica | A, C | A provisional | `6623e2a98ed4`; 6.992 B; A 15-sep, C 23-abr |
| experto-profiling | Copia idéntica | A, C | A provisional | `b371ef6ffa2a`; 7.653 B; A 15-sep, C 5-jul |
| experto-seguridad | Copia idéntica | A, C | A provisional | `95dcb82e8fef`; 6.365 B; A 15-sep, C 23-abr |
| experto-testing | Copia idéntica | A, C | A provisional | `82e4d5199c83`; 6.178 B; A 15-sep, C 23-abr |
| gsap-core | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `2354b8333b71`; 14.792 B; S 30-nov |
| gsap-performance | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `174dc3e5e458`; 4.139 B; S 30-nov |
| gsap-scrolltrigger | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `55b87cc17af5`; 18.390 B; S 30-nov |
| gsap-timeline | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `d5349b029d80`; 4.394 B; S 30-nov |
| lean-ux | Enlace ES | A, C, D → S; R | R → S v1.4.0 | `37d674a3bf5d`; 97.125 B; S 30-nov |
| made-to-stick | Enlace ES | A, C, D → S; R | R → S v1.4.0 | `f7a93fc946c6`; 147.859 B; S 30-nov |
| microinteractions | Enlace ES | A, C, D → S; R | R → S v1.4.1 | `c0ff63a14dc0`; 107.233 B; S 30-nov |
| performance-optimizer | Copia idéntica | A, C | A provisional | `7aae78742682`; 3.178 B; A 15-sep, C 23-abr |
| refactoring-ui | Enlace y copia idéntica | C → A; D → S; R | R → S v1.5.0 para ES; conservar A mientras se decide | Todos `1a36ebaf33d0`; 69.789 B; A 5-jul, S 30-nov |
| steve-jobs-design-review | Enlace ES | A, C, D → S; R | R → S v1.2.0 | `bad3f1709fdb`; 78.858 B; S 30-nov |
| storybrand-messaging | Enlace ES | A, C, D → S; R | R → S v1.5.0 | `a01e47250ed9`; 79.951 B; S 30-nov |
| synced | Contenedor sincronizado | A, C; también `~/.claude/plugins/synced` para plugins | Cada sistema conserva su propio origen | A `07c9573217d3`, 3.737.895 B; C `830a90ecfe3d`, 8.510.946 B |
| threejs-accessibility | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `bd0a07bdbd33`; 1.989 B; S 30-nov |
| threejs-interaction | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `6a77356ab159`; 1.998 B; S 30-nov |
| threejs-performance | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `75d505c12f57`; 4.129 B; S 30-nov |
| threejs-scene | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `1680b33cabd7`; 2.318 B; S 30-nov |
| threejs-shaders | Enlace ES | A, C, D → S; R | R → S v1.0.0 | `17d14db4d13c`; 2.113 B; S 30-nov |
| top-design | Enlace ES | A, C, D → S; R | R → S v1.6.0 | `b3479f5fea4a`; 78.980 B; S 30-nov |
| ux-heuristics | Enlace ES | A, C, D → S; R | R → S v1.4.0 | `67cc7dfa6b60`; 82.888 B; S 30-nov |
| web-design-guidelines | Enlace ES | A, C, D → S; R | R → S v1.1.0 | `e5f7d837433a`; 10.132 B; S 30-nov |
| web-typography | Enlace ES | A, C, D → S; R | R → S v1.5.0 | `5e0ec2e3b780`; 62.982 B; S 30-nov |

Las fechas de la tabla son el `mtime` más reciente entre los archivos del árbol, en UTC, todas de 2026. Una fecha de copia posterior **no demuestra** autoría ni una versión funcionalmente más reciente. Los tamaños son la suma de bytes de archivos, no el espacio físico ocupado.

## 3. Hallazgos y evidencia

### Qué calcula `doctor`

En [bin/expert-studio](bin/expert-studio:20), `canonical` significa literalmente `~/.agents/skills` y `claude`, `~/.claude/skills`. En [cmd_doctor](bin/expert-studio:110), el programa toma los nombres de todos los directorios inmediatos no ocultos y calcula la intersección.

La comprobación sigue enlaces al evaluar si son directorios, pero **no exige `SKILL.md`, no compara hashes ni resuelve si dos rutas apuntan al mismo destino**. Por eso contabiliza `synced` y presenta enlaces esperados como duplicación. El archivo de salida aportado muestra solo los ocho primeros nombres; la intersección actual reconstruida contiene 39.

### Integridad y propiedad

El hash usado arriba replica [_tree_sha256](bin/expert-studio:40): ordena los archivos, calcula SHA-256 de cada contenido, forma líneas `hash  ruta-relativa` y calcula SHA-256 del texto resultante. No incluye permisos, directorios vacíos ni metadatos. Los hashes completos de las 22 skills registradas están en [skills.tsv](registry/skills.tsv); los árboles de repositorio y almacén comprobados coinciden con ellos.

`~/.config/expert-studio/installed.json` registra expresamente los enlaces y hashes gestionados. Para las 21 filas «enlace ES», las tres rutas resuelven al mismo `S`; no son tres árboles físicos distintos. El instalador comprueba el hash del origen y considera conflictiva una ruta preexistente no registrada como gestionada.

La excepción es **`refactoring-ui`**: `C → ../../.agents/skills/refactoring-ui`, mientras `D → S`. `A` y `S` son copias separadas, actualmente idénticas al registro. El estado de Expert Studio registra el enlace `D`, pero no los de `A` y `C`. Sustituirlos sin identificar a su responsable sería asumir propiedad que el manifiesto no demuestra.

Las otras 16 skills no registradas —14 idénticas y dos divergentes— no tienen, por ello, un hash de registro con el que contrastar. Su origen y gestor no quedaron acreditados por los metadatos revisados.

### Divergencias

En ambas difiere únicamente `SKILL.md`; cada árbol contiene un archivo, así que ninguno es más completo por número de archivos:

- **`experto-git`**: `A`, con `mtime` 15-sep, sustituye en un ejemplo `Claude Sonnet 4.6` por `Codex Sonnet 4.6`, conservando el correo de Anthropic. `C`, con `mtime` 23-abr, conserva `Claude Sonnet 4.6`. El ejemplo de `A` tiene una atribución inconsistente; no conviene elegirlo por su fecha.
- **`experto-hardcodes`**: `A`, con `mtime` 15-sep, cambia un identificador de modelo de Anthropic a `Codex-3-5-sonnet-20241022` y cambia el patrón de búsqueda `claude-` por `Codex-`. `C`, con `mtime` 25-abr, conserva los valores originales. La variante `C` preserva mejor esos dos ejemplos, aunque la decisión de fuente requiere revisar procedencia y contenido.

Los hashes completos observados fueron:

| Skill | A | C |
|---|---|---|
| experto-git | `010b122803820715bd34c431983bb734b21294f920e7b7783c75a72fe1b6ac18` | `61cbeb067bfd856606a25ed5e330ad2ef71a1fba90f63c4114573f23e382e03d` |
| experto-hardcodes | `53c02fc25e7d6fb634df653f8462f9f7c69025b887670aabd988bf43f9d056ae` | `19bcceb5e756aa536d1d8dfb6cf2595d3cb1d0b58577af17a2f12ea4b391622e` |

### `synced` y plugins

`A/synced` contiene un bucket con `manifest.json`; `C/synced` contiene dos buckets con manifiestos y marcadores `.bucket-*`. Sus árboles completos son diferentes: 207 archivos en `A`, 468 en `C`; el `mtime` máximo es 17-sep y 9-dic, respectivamente. `C` contiene más archivos, pero eso no implica que sustituya funcionalmente a `A`: son espacios de sincronización y pueden corresponder a distintos catálogos.

La estructura y los manifiestos son evidencia de gestión sincronizada, **no identifican por sí solos el programa responsable**. También existe `~/.claude/plugins/synced`, una estructura distinta. El manifiesto `~/.claude/plugins/installed_plugins.json` identifica el plugin `frontend-design@claude-plugins-official` v1.1.1; no demuestra que las 38 skills del aviso pertenezcan a ese plugin.

### Seguridad

`algorithmic-art` incluye `templates/generator_template.js`, modo `664`; el registro la clasifica `audited_static_tpl`. Es código JavaScript de plantilla, aunque no tenga bit ejecutable: no lo ejecuté ni hice una auditoría de seguridad completa. Las 16 skills fuera del registro tienen procedencia no acreditada en esta revisión; sus instrucciones pueden influir en agentes aunque sus archivos sean idénticos entre sí.

## 4. Estrategia de reconciliación

1. **Corregir el diagnóstico primero.** Contar una skill solo si tiene `SKILL.md`; informar contenedores por separado. Resolver enlaces y clasificar: mismo destino, árboles separados idénticos, divergentes, enlace roto y gestión externa o desconocida. Un enlace gestionado y correcto debería aparecer como estado informativo, no como duplicación problemática.

2. **Mantener los enlaces ES correctos.** Las 21 instalaciones ya comparten un árbol versionado y coinciden con registro. No hay una duplicación física entre sus tres rutas de descubrimiento. Para `refactoring-ui`, preservar el estado actual hasta decidir con el responsable de `A/C` si conviene transferir su gestión; antes, comprobar descubrimiento real en ambos proveedores.

3. **Copias idénticas sin propietario acreditado.** Identificar origen, licencia y responsable; registrar hashes y respaldo. Solo después decidir si se mantienen ambas o se proyecta una desde una fuente acordada. No asumir que `A` más reciente es la original.

4. **Versiones divergentes.** Conservar ambas, revisar los diffs y acordar una versión corregida con procedencia. Validar ejemplos y registrar su hash antes de proyectarla a proveedores. En especial, corregir las atribuciones y patrones señalados; no resolver el conflicto mediante selección automática por fecha o tamaño.

5. **Gestionadas por otros sistemas.** No modificar `synced`, cachés o plugins desde el instalador de Expert Studio. Si existe un problema real, usar el mecanismo del propietario una vez identificado y auditado.

6. **Ventana segura para sesiones.** Claude documenta que recibe descripciones al inicio y carga el contenido completo cuando se usa la skill; Codex describe igualmente metadatos iniciales y lectura posterior de `SKILL.md`, referencias y scripts según necesidad. Por tanto, una sesión puede conservar instrucciones ya incorporadas y leer más tarde un archivo distinto: existe riesgo de mezclar versiones. Véanse [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) y [OpenAI Developers](https://developers.openai.com/blog/skills-agents-sdk). La opción conservadora es esperar a que terminen las tareas afectadas, conservar los árboles antiguos y abrir sesiones nuevas para verificar el cambio. Evitar editar archivos en uso; preparar árboles versionados completos y cambiar proyecciones durante una ventana coordinada.

7. **Reversión.** Antes de cualquier cambio futuro, guardar inventario de rutas, destinos literales de enlaces, contenidos, permisos, hashes y estado del gestor. Conservar la versión antigua y su ubicación durante la ventana de transición; revertir restaurando las proyecciones y el estado documentado, y verificar hashes y descubrimiento en sesiones nuevas.

8. **Prevención automática.** Añadir una comprobación de solo lectura en CI y `doctor` que contraste registro, árbol de repositorio, almacén y manifiesto de enlaces; detecte divergencias y rutas rotas; y no adopte ni sobrescriba rutas ajenas. Incluir casos de prueba para `synced`, dos enlaces al mismo destino, copias idénticas, divergencias y el caso mixto de `refactoring-ui`.

## 5. Lo que no pude comprobar

- No pude establecer el **origen ni propietario** de las 16 skills no registradas, ni el ejecutable concreto que mantiene los buckets `synced`. La estructura apunta a sincronización, pero no prueba qué proceso la realiza.
- No comprobé todas las rutas posibles del equipo, proyectos consumidores o worktrees ajenos. Las ubicaciones de la tabla reflejan las rutas globales y el repositorio revisados; no garantizan ausencia de copias en cualquier otro lugar.
- No verifiqué en las sesiones abiertas concretas si una skill ya fue cargada, si se volverá a leer, ni cómo gestionan una modificación simultánea esas versiones exactas de los clientes. La documentación describe carga progresiva, no garantiza instantáneas coherentes durante toda una sesión.
- No realicé una auditoría exhaustiva de código, licencias o contenido de las skills. Los hashes prueban coincidencia de bytes según el algoritmo indicado, no seguridad ni procedencia.
- No modifiqué archivos, instalaciones ni enlaces.
## 6. Comprobación cruzada (Claude, 2026-12-09)

Contrasté por mi cuenta cuatro afirmaciones, con comandos de solo lectura:

- La intersección de nombres entre `~/.agents/skills` y `~/.claude/skills` es 39. Coincide.
- `algorithmic-art`: las tres rutas son enlaces al mismo árbol de Expert Studio (`…/algorithmic-art/1.0.0`). Coincide.
- `refactoring-ui`: `.agents` es un directorio real, `.claude` enlaza a él y `.codex` enlaza al almacén de Expert Studio. Coincide.
- `experto-git`: la única diferencia es la línea de atribución («Codex Sonnet 4.6» en `.agents`, «Claude Sonnet 4.6» en `.claude`). Coincide; la variante de `.agents` parece un reemplazo automático de «Claude» por «Codex».
- `synced`: un contenedor en `.agents` y dos en `.claude`. Coincide.

No repetí los 38 hashes ni verifiqué las páginas de documentación citadas.

## 7. Qué sigue (propuesta, sin ejecutar)

1. Corregir `doctor` para que deje de contar enlaces correctos y `synced` como duplicación (cambio de código, con pruebas). Con eso el aviso bajaría de 39 a 17 casos reales: 14 copias idénticas, 2 divergentes y `refactoring-ui`.
2. Decisión del fundador: de dónde vienen las 16 skills no registradas (`experto-*`, `arquitecto-software`, etc.) y si Expert Studio debe pasar a gestionarlas.
3. Hasta entonces no se toca ninguna copia.
