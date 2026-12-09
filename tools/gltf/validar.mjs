import { readFileSync } from 'node:fs';
import validator from 'gltf-validator';
// Solo GLB (un único archivo binario). Un .gltf con recursos externos necesitaría un cargador
// de recursos que este script no ofrece: se rechaza en vez de validarlo a medias.
const f = process.argv[2];
if (!f || !f.toLowerCase().endsWith('.glb')) { console.error('validar.mjs: solo acepta archivos .glb'); process.exit(2); }
const r = await validator.validateBytes(new Uint8Array(readFileSync(f)), { uri: f, maxIssues: 50 });
console.log(JSON.stringify({ validador: r.validatorVersion, errores: r.issues.numErrors, advertencias: r.issues.numWarnings, info: r.issues.numInfos, triangulos: r.info.totalTriangleCount, vertices: r.info.totalVertexCount, drawCalls: r.info.drawCallCount }));
process.exit(r.issues.numErrors ? 1 : 0);
