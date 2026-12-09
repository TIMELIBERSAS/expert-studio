# Aislamiento de Blender y auditoría de herramientas glTF (ES-0009)

Fecha: 2026-12-09. Máquina de prueba: Linux x86-64, bubblewrap del sistema, Blender 5.1.2, Node 22.22.0, npm 11.16.0. Todo lo que dice «verificado» se ejecutó; lo demás se marca.

## 1. La jaula (`tools/sandbox/jaula.sh`)

`jaula.sh <carpeta> -- <comando>` ejecuta el comando con bubblewrap:

| Qué | Cómo queda |
|---|---|
| Red | Sin red (`--unshare-all`): ni TCP ni DNS ni interfaces |
| Archivos del anfitrión | Solo `<carpeta>` montada en `/work` con escritura. `/usr`, `/etc/fonts`, `/etc/alternatives`, `/etc/ld.so.cache` y Blender (`/opt/blender`) de solo lectura. El home real no existe dentro |
| Credenciales | Sin variables del anfitrión (`--clearenv`); `HOME` es un tmpfs vacío; no hay `~/.ssh`, `~/.claude`, `~/.codex`, `~/.config` |
| Procesos | Espacio de PID propio; muere con el padre; sesión nueva (sin acceso al terminal) |
| GPU | No expuesta: Cycles corre en CPU. Suficiente para previs y horneados pequeños; es una limitación aceptada |

La jaula rechaza como carpeta de trabajo `/`, `/home`, `/usr`, `/etc` y el home completo.

### Verificación (`tools/sandbox/sonda.py`)

La sonda intenta 11 cosas que deben fallar y 3 que deben funcionar, y sale con 0 solo si todo coincide.

| Ejecución | Resultado |
|---|---|
| Fuera de la jaula (control) | 10 fallos: la sonda sí detecta un entorno abierto |
| Dentro, con Python del sistema | 14 de 14 |
| Dentro, con el Python de Blender (`blender -b --factory-startup --offline-mode --python-exit-code 1 -P sonda.py`) | 14 de 14 |
| Render Cycles 256 px y exportación GLB dentro de la jaula | Código 0 en 2 s; PNG y GLB válidos |

`tests/test_sandbox.py` repite la sonda con Python del sistema en cada corrida de pruebas (se omite si no hay `bwrap`).

### Lo que la jaula no cubre

- No limita CPU, memoria ni disco: un script puede llenar `/work` o colgarse. Usar `timeout` y una carpeta de trabajo desechable.
- Comparte el núcleo con el anfitrión: no es una máquina virtual. Suficiente para scripts propios; **no** para abrir `.blend` o complementos de terceros.
- Lo que el script escriba en `/work` vuelve al anfitrión: revisar antes de versionar, y no ejecutar fuera de la jaula nada generado dentro.
- `/usr` entero es legible (binarios del sistema). No contiene secretos en esta máquina; no se verificó en otras.
- Probado en una sola máquina. En otra distribución pueden cambiar los enlaces de bibliotecas.

### Uso obligatorio

```bash
tools/sandbox/jaula.sh <carpeta-del-lab> -- blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/script.py
```

Ningún laboratorio ejecuta Blender fuera de la jaula. Los MCP de Blender siguen sin autorización.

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
| Vulnerabilidades (`npm audit`, 2026-12-09) | 0 altas o críticas; 4 moderadas, todas por `glob`/`minimatch` vía el analizador de argumentos. Afectan a patrones de archivo no confiables; aquí los patrones son propios y la ejecución va enjaulada. Sin arreglo salvo bajar a 3.5.1. Aceptado con esa mitigación; revisar al subir de versión |
| Prueba funcional en la jaula, sin red | `--version` 4.5.1; `optimize --compress meshopt` código 0; `resize` (usa `sharp`) código 0 |

Observación: en un cubo de 12 triángulos, `optimize` dejó el archivo más grande (1,92 KB → 2,32 KB). La compresión no garantiza ahorro en recursos diminutos: siempre se mide antes y después.

## 3. Khronos glTF Validator (`gltf-validator` 2.0.0-dev.3.10)

| Punto | Resultado |
|---|---|
| Origen | https://github.com/KhronosGroup/glTF-Validator ; mantenedores `khronos`, `emackey` |
| Licencia | Apache-2.0 |
| Dependencias | Ninguna. Sin scripts de instalación |
| Versión | Es una versión `dev`; no hay estable 2.0 en npm. Publicada en 2024-10; es la misma que fija glTF Transform |
| Prueba en la jaula | `tools/gltf/validar.mjs` devuelve errores, advertencias, triángulos, vértices y llamadas de dibujo en JSON, y sale con 1 si hay errores. Verificado con el GLB de prueba y con el optimizado: 0 errores |

## 4. Instalación reproducible

```bash
mkdir -p <carpeta-del-lab>/gltf && cp tools/gltf/package*.json tools/gltf/validar.mjs <carpeta-del-lab>/gltf/
(cd <carpeta-del-lab>/gltf && npm ci --ignore-scripts --no-audit --no-fund)   # único paso con red
tools/sandbox/jaula.sh <carpeta-del-lab> -- /usr/bin/node /work/gltf/node_modules/@gltf-transform/cli/bin/cli.js optimize /work/a.glb /work/b.glb --compress meshopt
tools/sandbox/jaula.sh <carpeta-del-lab> -- /usr/bin/node /work/gltf/validar.mjs /work/b.glb
```

Nada global. `node_modules/` no se versiona. `npm ci` es el único paso con red y corre fuera de la jaula: confía en el registro npm y en la integridad del `package-lock.json`.

## 5. Estado y decisiones

- Aislamiento de Blender: **verificado** en esta máquina, con los límites de §1.
- glTF Transform y validador: **auditados y probados**; quedan `audited` en `registry/tools.tsv`. Su uso sigue restringido a la jaula.
- Pendiente para el fundador: ¿se acepta el riesgo residual de las 4 moderadas y del binario precompilado de `sharp`, o se exige contenedor con imagen fijada antes del Laboratorio 1? (Para el Laboratorio 0 no hacen falta: no exporta recursos finales.)
