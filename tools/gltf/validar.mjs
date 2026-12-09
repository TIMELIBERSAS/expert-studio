import { readFileSync } from 'node:fs';
import validator from 'gltf-validator';
const f = process.argv[2];
const r = await validator.validateBytes(new Uint8Array(readFileSync(f)), { uri: f, maxIssues: 50 });
console.log(JSON.stringify({ validador: r.validatorVersion, errores: r.issues.numErrors, advertencias: r.issues.numWarnings, info: r.issues.numInfos, triangulos: r.info.totalTriangleCount, vertices: r.info.totalVertexCount, drawCalls: r.info.drawCallCount }));
process.exit(r.issues.numErrors ? 1 : 0);
