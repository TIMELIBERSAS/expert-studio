# Aislamiento de Blender y auditoría de herramientas glTF (ES-0009)

Fecha: 2026-12-09. Máquina de prueba: Linux x86-64, bubblewrap del sistema, Blender 5.1.2, Node 22.22.0, npm 11.16.0. Todo lo que dice «verificado» se ejecutó; lo demás se marca.

## 1. La jaula (`tools/sandbox/jaula.py`, envoltorio `jaula.sh`)

`jaula.sh [--tiempo SEG] <carpeta> -- <comando>` ejecuta el comando con bubblewrap.

### Qué carpeta acepta

Solo una carpeta **dentro** de `~/.cache/expert-studio/jaulas/`. Se rechaza todo lo demás: el home, `~/.ssh`, `~/.config`, `/run/user/<uid>`, `/tmp` y sus temporales, el repositorio y la propia raíz.

La ruta se abre componente a componente desde `/`, sin seguir enlaces (`openat` con `O_NOFOLLOW`), y cada comprobación se hace sobre el descriptor abierto, no sobre el nombre: dueño root o el usuario; no escribible por grupo ni otros hasta cruzar un directorio del usuario en modo 700 (a partir de ahí nadie más puede entrar); y todo lo que cuelga de la raíz autorizada, del usuario. El último descriptor es el que se monta (`--bind-fd`): lo validado es lo montado. Blender se valida y monta igual (`--ro-bind-fd`), solo desde `~/.local/opt/blender*`; la variable `BLENDER_DIR` ya no existe.

### Qué queda dentro

| Qué | Cómo queda | Evidencia |
|---|---|---|
| Red | Espacio de red propio | Solo existe `lo`; TCP falla con `ENETUNREACH`; un socket abstracto que el anfitrión tiene escuchando da `ECONNREFUSED` |
| Sesión gráfica y buses | No se montan `/run`, `/tmp/.X11-unix` ni D-Bus | Rutas ausentes |
| Home del anfitrión | No existe; `/home` solo contiene `jaula` (tmpfs) | Un archivo testigo creado en el home real no es visible; un enlace de `/work` al home no resuelve (`ENOENT`) |
| Variables | `--clearenv` y cuatro variables fijas | Una variable canario del anfitrión no llega; las únicas extra son las que Blender se define apuntando a `/opt/blender/` |
| Procesos | Espacio de PID propio | PID 1 es `bwrap` |
| Canales y descriptores | `--new-session`; entrada desde `/dev/null`; salida y error por tuberías propias que `jaula.py` retransmite; los descriptores del invocador se cierran | Lanzada con un socket como entrada y salida y un descriptor extra abierto sobre el home: dentro, 0 es `/dev/null`, 1 y 2 son tuberías y no hay más descriptores ajenos; abrir `/dev/tty` da `ENXIO` |
| Sistema | `/usr`, `/etc/alternatives`, `/etc/fonts`, `/etc/ld.so.cache` y `/opt/blender` de solo lectura | Escribir da `EROFS` |
| Recursos | Tiempo máximo (`--tiempo`, 1800 s por defecto), sin volcados, ningún archivo mayor de 4 GB | Prueba de tiempo agotado |
| GPU | No expuesta: Cycles en CPU | Limitación aceptada |

### Verificación (`tools/sandbox/sonda.py`)

17 comprobaciones (14 que deben estar bloqueadas, 3 permitidas). Cada una decide por una causa concreta (un `errno` o un estado observable); una excepción imprevista cuenta como fallo, y lo que no se puede comprobar se informa como «no-aplicable», no como bloqueado.

| Ejecución | Resultado |
|---|---|
| Fuera de la jaula (control) | Falla: la sonda detecta un entorno abierto |
| Dentro, con Python del sistema | 17 de 17 |
| Dentro, con el Python de Blender 5.1.2 | 17 de 17 |
| Render Cycles 256 px y exportación GLB | Código 0 |

`tests/test_sandbox.py` repite en cada corrida: rechazos de carpetas sensibles, de `/tmp`, de enlaces finales e intermedios y de rutas sin directorio privado; canales y descriptores del invocador; la sonda con canario, testigo, enlace y socket de control; el control fuera de la jaula; y el tiempo agotado. La sonda con Blender se corre a mano (no hay Blender en todas las máquinas).

### Lo que NO está demostrado

- **No es una frontera contra código hostil.** No hay filtro seccomp y se comparte el núcleo con el anfitrión. Sirve para scripts propios; no para abrir `.blend`, complementos o modelos de terceros.
- **Sin límite de memoria, CPU ni espacio total en disco** (solo tiempo y tamaño por archivo). Requeriría cgroups.
- **`/usr` y `/etc/alternatives` enteros son legibles** y dependen de este anfitrión. No se auditó su contenido; no se afirma que carezcan de datos sensibles en otras máquinas.
- **Otro proceso del mismo usuario** puede escribir en la raíz autorizada y en la carpeta de trabajo: la jaula protege al anfitrión del script, no al script de otros procesos del usuario.
- **Salida retransmitida:** lo que el script imprime llega al terminal o registro del invocador tal cual (incluidas secuencias de escape).
- **Lo escrito en `/work` vuelve al anfitrión.** Revisarlo antes de versionarlo y no ejecutar fuera lo generado dentro. Un enlace creado dentro no se sigue en la jaula, pero sí lo seguiría un programa del anfitrión.
- **Una sola máquina.** En otra distribución pueden cambiar las bibliotecas y hasta el resultado de la sonda.

### Uso obligatorio

```bash
mkdir -p ~/.cache/expert-studio/jaulas/<tarea>
tools/sandbox/jaula.sh ~/.cache/expert-studio/jaulas/<tarea> -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/script.py
```

Ningún laboratorio ejecuta Blender fuera de la jaula. Los resultados se copian al worktree después de revisarlos. Los MCP de Blender siguen sin autorización.

## 2. glTF Transform (`@gltf-transform/cli` 4.5.1)

| Punto | Resultado |
|---|---|
| Origen | Registro npm; mantenedor `donmccurdy`; sitio https://gltf-transform.dev |
| Licencia | MIT |
| Versión fijada | 4.5.1, con `package-lock.json` (integridad sha512 en los 200 paquetes; todos del registro npm) |
| Scripts de instalación | Ninguno en todo el árbol. Además se instala con `--ignore-scripts` |
| Árbol | 200 paquetes resueltos, 174 instalados en linux-x64, 56 MB |
| Licencias del árbol | MIT 152, Apache-2.0 16, ISC 10, LGPL-3.0-or-later 10 (+4 combinadas), BlueOak 5, BSD 3. Las LGPL son `sharp`/libvips precompilado: se usa como herramienta, no se redistribuye ni se enlaza en producto |
| Binario nativo | `sharp` (`@img/sharp-linux-x64`), precompilado. Es el punto de mayor confianza delegada |
| Vulnerabilidades (`npm audit`, 2026-12-09) | 0 altas o críticas; 4 moderadas, todas por `glob`/`minimatch` vía el analizador de argumentos. Afectan a patrones de archivo no confiables; aquí los patrones son propios y la ejecución va enjaulada. Sin arreglo salvo bajar a 3.5.1. Mitigación propuesta: patrones propios y ejecución enjaulada. **La aceptación es decisión del fundador y está pendiente** |
| Prueba funcional en la jaula, sin red | `--version` 4.5.1; `optimize --compress meshopt` código 0; `resize` (usa `sharp`) código 0 |

Observación: en un cubo de 12 triángulos, `optimize` dejó el archivo más grande (1,92 KB → 2,32 KB). La compresión no garantiza ahorro en recursos diminutos: siempre se mide antes y después.

## 3. Khronos glTF Validator (`gltf-validator` 2.0.0-dev.3.10)

| Punto | Resultado |
|---|---|
| Origen | https://github.com/KhronosGroup/glTF-Validator ; mantenedores `khronos`, `emackey` |
| Licencia | Apache-2.0 |
| Dependencias | Ninguna. Sin scripts de instalación |
| Versión | Es una versión `dev`; no hay estable 2.0 en npm. Publicada en 2024-10; es la misma que fija glTF Transform |
| Prueba en la jaula | `tools/gltf/validar.mjs` (solo `.glb`; rechaza `.gltf` con recursos externos) devuelve errores, advertencias, triángulos, vértices y llamadas de dibujo en JSON, y sale con 1 si hay errores. Verificado con el GLB de prueba y con el optimizado: 0 errores |

## 4. Instalación reproducible

```bash
mkdir -p ~/.cache/expert-studio/jaulas/<tarea>/gltf && cp tools/gltf/package*.json tools/gltf/validar.mjs ~/.cache/expert-studio/jaulas/<tarea>/gltf/
(cd ~/.cache/expert-studio/jaulas/<tarea>/gltf && npm ci --ignore-scripts --no-audit --no-fund)   # único paso con red
tools/sandbox/jaula.sh ~/.cache/expert-studio/jaulas/<tarea> -- /usr/bin/node /work/gltf/node_modules/@gltf-transform/cli/bin/cli.js optimize /work/a.glb /work/b.glb --compress meshopt
tools/sandbox/jaula.sh ~/.cache/expert-studio/jaulas/<tarea> -- /usr/bin/node /work/gltf/validar.mjs /work/b.glb
```

Nada global. `node_modules/` no se versiona. `npm ci` es el único paso con red y corre fuera de la jaula: confía en el registro npm y en la integridad del `package-lock.json`.

## 5. Estado y decisiones

- Jaula: las 17 comprobaciones pasan en esta máquina. Es un aislamiento para scripts propios, con los límites de §1; no una garantía general.
- glTF Transform y validador: auditados, fijados y probados dentro de la jaula. Su uso queda **condicionado** a la jaula y a la decisión siguiente.
- **Pendiente del fundador:** aceptar o no el riesgo residual (4 vulnerabilidades moderadas, binario precompilado de `sharp`, jaula sin seccomp ni cgroups). Alternativa: exigir un contenedor con imagen fijada antes del Laboratorio 1. El Laboratorio 0 no usa estas herramientas.
