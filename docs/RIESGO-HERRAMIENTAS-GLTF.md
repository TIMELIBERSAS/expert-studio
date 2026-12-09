# Riesgo de las herramientas glTF: investigación y cambio (ES-0012)

Fecha: 2026-12-09. Fuentes: base de advisories de GitHub (`gh api /advisories/<id>`), registro npm (`npm view`, `npm audit`) y lectura del código instalado. Lo marcado «probado» se ejecutó dentro de la jaula.

## 1. Las cuatro vulnerabilidades moderadas

`npm audit` cuenta cuatro paquetes afectados; por debajo son **cuatro advisories en dos paquetes** (`glob` 10.5.0 y `minimatch` 9.0.9). Los otros dos (`@donmccurdy/caporal`, `@gltf-transform/cli`) solo los heredan.

| Advisory | Paquete | Afecta | Corregido en | Qué es | Condición de explotación |
|---|---|---|---|---|---|
| GHSA-3g3m-2fjr-6pw4 (CVE-2026-118773) | glob | ≥ 9.0.0 < 13.0.7; y 14.0.0–14.0.1 | 13.0.7; 14.0.2 | Un recorrido cancelado con `AbortSignal` sigue leyendo directorios | Quien llama usa `signal` para acotar el recorrido |
| GHSA-c6wh-w8c3-cv3g (CVE-2026-144291) | glob | ≤ 14.0.5 | 14.0.6 | La opción `ignore` con ruta absoluta se anula si `root`/`cwd` contiene llaves | Quien llama usa `ignore` y la carpeta tiene `{}` en el nombre |
| GHSA-g3hv-75wg-m249 (CVE-2026-118764) | minimatch | ≥ 7.0.0 < 11.0.1 | 11.0.1 | Un patrón hostil dispara un cálculo cuadrático (denegación de servicio) | El atacante controla el **patrón** |
| GHSA-c859-jr93-m5j4 (CVE-2026-140006, CVSS 5,4) | minimatch | ≥ 7.4.0 ≤ 11.0.7 | 11.0.8 | `escape()` no escapa `!` ni `#` iniciales ni ciertas barras | Quien llama usa `escape()` con texto no confiable |

**Por dónde entran:** un solo camino, `@gltf-transform/cli` → `@donmccurdy/caporal` 0.0.10 → `glob` ^10.3.3 → `minimatch` ^9.0.4. No hay versión 10.x de `glob` corregida.

**Uso real en el código instalado:** `caporal` llama a `glob` una vez (`caporal.modern.js:2033`), con un patrón fijo (`**/*.{js,ts}`), sin `signal`, sin `ignore` y sin `escape()`, y solo en la función de descubrimiento de comandos por carpeta; no encontré que la CLI de glTF Transform use esa función. `micromatch` (que la CLI usa para filtrar nombres) es otro paquete y no está afectado. **Conclusión, limitada a esta inspección del camino descrito (no es una prueba exhaustiva):** no encontré que se cumpla ninguna de las cuatro condiciones en nuestro uso. La exposición práctica era baja; aun así, no hace falta aceptarla (ver §3).

## 2. El binario de `sharp`

| Punto | Hallazgo |
|---|---|
| Qué es | `sharp` 0.35.6 carga `@img/sharp-linux-x64` (un `.node` nativo) y `@img/sharp-libvips-linux-x64` 1.3.5: libvips 8.18.8 precompilado con unas 28 bibliotecas C (libpng, libtiff, libwebp, librsvg, libheif, libxml2, expat, freetype…) |
| Procedencia | Los tres paquetes traen atestación de procedencia SLSA v1 y firma del registro (`npm view … dist.attestations`); los repositorios son `lovell/sharp` y `lovell/sharp-libvips`. No verifiqué la atestación criptográficamente |
| Advisories conocidos | Ninguno publicado contra `sharp` 0.35.6 en la base de GitHub hoy. No audité una por una las 28 bibliotecas |
| Riesgo real | (a) código nativo que no podemos leer; (b) decodificadores de imagen en C: un archivo de imagen hostil puede explotarlos. Nuestras texturas son propias, pero un modelo o textura de terceros cambiaría eso |
| Para qué lo necesitamos | Solo para operaciones de **textura** (redimensionar, convertir a WebP/AVIF). La geometría no lo usa, pero la biblioteca lo importa al cargar |

## 3. Alternativas probadas

| Opción | Vulnerabilidades | Binario nativo | Paquetes | Resultado |
|---|---|---|---|---|
| A. Como estaba: CLI 4.5.1 | 4 moderadas | Sí | 200 (174 instalados) | — |
| B. CLI + `overrides` a glob 14.0.6 y minimatch 11.0.8 | 0 moderadas, 1 baja | Sí | ≈ 200 | Fuerza a `caporal` a un salto de cuatro versiones mayores que su autor no probó. Descartada |
| C. Biblioteca sin CLI, sin opcionales | 0 | No | 19 | **Falla:** la biblioteca importa `sharp` al cargar y no arranca sin él |
| **D. Biblioteca sin CLI + `sharp` en WebAssembly** (`npm ci --cpu=wasm32`) | **0** | **No** (un `.wasm`, sin `.node`) | 48 en el lockfile, 24 instalados, 19 MB | **Probado en la jaula:** optimiza (meshopt + cuantización) y el validador de Khronos da 0 errores |

**Se adopta D.** Cambios: `tools/gltf/package.json` fija `@gltf-transform/core`, `extensions`, `functions` 4.5.1, `meshoptimizer` 1.2.0 y `gltf-validator` 2.0.0-dev.3.10; `tools/gltf/optimizar.mjs` sustituye a la CLI (deduplicar, podar, soldar, reordenar, cuantizar, comprimir con meshopt). Desaparecen `caporal`, `glob`, `minimatch`, `listr2`, `prompts` y otros ≈ 150 paquetes.

Por qué WebAssembly reduce la superficie (no es una garantía): el mismo libvips corre dentro de la máquina virtual de Node, sin llamadas directas al sistema. Eso depende del runtime y de las funciones que se le importan; no evita la corrupción dentro de su propia memoria, el agotamiento de recursos ni un fallo del runtime. Las defensas reales siguen siendo la jaula y no procesar imágenes de terceros. Sigue siendo código precompilado que no leemos.

**La variante WebAssembly se exige al ejecutar, no se supone por la instalación:**

- *Control real:* `optimizar.mjs` sustituye `process.dlopen` por una función que falla antes de importar ninguna dependencia. En el hilo principal ningún complemento nativo puede cargarse, venga de donde venga (enlace simbólico, `node_modules` de una carpeta superior o instalación con otras banderas). **Límite señalado por el revisor:** un `Worker` de Node tiene su propio `process.dlopen` y no queda cubierto; ninguna dependencia actual usa esa vía. Por eso el comando documentado añade `node --no-addons`, que desactiva los complementos nativos en todo el proceso (probado: la variante WebAssembly funciona con esa bandera). Probado instalando a propósito la variante nativa y saltándose el rastreo: la ejecución falla.
- *Ayudas, no garantías:* `tools/gltf/.npmrc` fija `cpu=wasm32` e `ignore-scripts=true` (con él, `npm ci` instala 0 archivos `.node`), pero las variables de entorno `npm_config_cpu` y `npm_config_ignore_scripts` prevalecen sobre el archivo; y el rastreo de `.node` al arrancar solo mira el `node_modules` local sin seguir enlaces: da un mensaje claro en el caso habitual, nada más.
- La instalación (`npm ci`) corre fuera de la jaula y con red: si alguien la hace con `ignore-scripts` desactivado, los scripts de instalación se ejecutarían. Hoy ningún paquete del lockfile declara scripts, y una prueba lo vigila.

**GLB hostil:** `optimizar.mjs` comprueba la cabecera binaria y lee con `readBinary()`, que no resuelve recursos externos. Probado en la jaula con tres archivos hostiles (imagen con URI relativa a un archivo local, buffer con ruta absoluta, y JSON renombrado a `.glb`): los tres se rechazan y el archivo señuelo no aparece en ninguna salida.

## 4. Riesgo residual tras el cambio

- **0 vulnerabilidades conocidas** hoy (`npm audit`, 2026-12-09). Es una foto: `tests/test_sandbox.py` comprueba metadatos del lockfile (que no vuelvan `glob`, `minimatch`, `caporal` ni la CLI; integridad declarada; sin scripts de instalación), que el `.npmrc` fija WebAssembly y que el optimizador usa `readBinary()`. No verifica criptográficamente los paquetes, no instala nada y no consulta advisories nuevos (necesitaría red): la instalación real y los GLB hostiles se probaron a mano, como se indica arriba.
- **`sharp` en WebAssembly sigue siendo precompilado.** Mitigación: jaula, texturas propias, y no procesar imágenes de terceros sin revisarlas.
- **No probado:** operaciones de textura con la variante WebAssembly (ningún recurso las necesita aún); rendimiento frente al nativo; compresión Draco y KTX2 (no incluidas; KTX2 exigiría otra herramienta externa).
- **`npm ci` sigue necesitando red** y confía en el registro y en la integridad del lockfile.
- El validador de Khronos sigue en una versión `dev` (no hay estable).

## 5. Decisión que queda para el fundador

Con la opción D ya no hay vulnerabilidades moderadas que aceptar. Lo único que queda por decidir es si este riesgo residual (código precompilado en WebAssembly, dentro de la jaula) basta para el Laboratorio 1, o si además se exige un contenedor con imagen fijada.
