// Optimiza un GLB con la biblioteca glTF Transform, sin la CLI ni sharp (solo geometría).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, reorder, quantize, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
const [, , entrada, salida] = process.argv;
if (!entrada?.endsWith('.glb') || !salida?.endsWith('.glb')) { console.error('uso: optimizar.mjs entrada.glb salida.glb'); process.exit(2); }
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(entrada);
await doc.transform(dedup(), prune(), weld(), reorder({ encoder: MeshoptEncoder }), quantize(), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write(salida, doc);
const r = await io.read(salida);
console.log(JSON.stringify({ mallas: r.getRoot().listMeshes().length, extensiones: r.getRoot().listExtensionsUsed().map(e => e.extensionName) }));
