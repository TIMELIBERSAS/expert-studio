// Optimiza un GLB con la biblioteca glTF Transform, sin la CLI (solo geometría).
// Defensas: (1) bloquea process.dlopen antes de importar nada: ningún .node puede cargarse; además avisa
// pronto si ve binarios nativos en su node_modules (debe ser la variante WebAssembly);
// (2) solo acepta un GLB binario real y lo lee con readBinary(), que no resuelve recursos externos.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = dirname(fileURLToPath(import.meta.url));
function nativos(dir, hallados = []) {
  if (!existsSync(dir)) return hallados;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) nativos(p, hallados);
    else if (e.name.endsWith('.node')) hallados.push(p);
  }
  return hallados;
}
const binarios = nativos(join(aqui, 'node_modules'));
if (binarios.length) {
  console.error(`optimizar.mjs: hay binarios nativos instalados (${binarios[0]}). Reinstala con: npm ci --ignore-scripts --cpu=wasm32`);
  process.exit(3);
}
// Control real, independiente de cómo se instaló o de dónde resuelva Node los paquetes (enlaces,
// node_modules de carpetas superiores, variables npm_config_*): a partir de aquí cargar cualquier
// complemento nativo falla. El rastreo anterior solo sirve para dar un mensaje claro y temprano.
process.dlopen = () => { throw new Error('optimizar.mjs: carga de complemento nativo bloqueada'); };
const [, , entrada, salida] = process.argv;
if (!entrada?.endsWith('.glb') || !salida?.endsWith('.glb')) { console.error('uso: optimizar.mjs entrada.glb salida.glb'); process.exit(2); }
const bytes = new Uint8Array(readFileSync(entrada));
if (bytes.length < 12 || String.fromCharCode(...bytes.subarray(0, 4)) !== 'glTF') { console.error('optimizar.mjs: la entrada no es un GLB binario'); process.exit(2); }

const { NodeIO } = await import('@gltf-transform/core');
const { ALL_EXTENSIONS } = await import('@gltf-transform/extensions');
const { dedup, prune, weld, reorder, quantize, meshopt } = await import('@gltf-transform/functions');
const { MeshoptEncoder, MeshoptDecoder } = await import('meshoptimizer');
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
let doc;
try { doc = await io.readBinary(bytes); } catch (e) { console.error(`optimizar.mjs: GLB rechazado (${e.message})`); process.exit(2); }
await doc.transform(dedup(), prune(), weld(), reorder({ encoder: MeshoptEncoder }), quantize(), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
const fuera = await io.writeBinary(doc);
writeFileSync(salida, fuera);
const r = await io.readBinary(fuera);
console.log(JSON.stringify({ bytes: fuera.length, mallas: r.getRoot().listMeshes().length, extensiones: r.getRoot().listExtensionsUsed().map(e => e.extensionName) }));
