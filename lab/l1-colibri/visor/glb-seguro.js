// El visor solo acepta GLB autocontenidos: ningún búfer ni imagen puede apuntar fuera del archivo.
// Se comprueba leyendo el JSON del GLB antes de entregarlo a GLTFLoader, que de otro modo
// pediría por red cualquier `uri` que encontrara.

const MAGIA_GLTF = 0x46546c67; // «glTF»
const BLOQUE_JSON = 0x4e4f534a; // «JSON»

/** Devuelve el JSON del GLB o lanza si el archivo no es un GLB binario bien formado. */
export function leerJsonDeGlb(datos) {
  if (!(datos instanceof ArrayBuffer) || datos.byteLength < 20) throw new Error('GLB rechazado: archivo demasiado corto');
  const vista = new DataView(datos);
  if (vista.getUint32(0, true) !== MAGIA_GLTF) throw new Error('GLB rechazado: no es un GLB binario (solo se aceptan .glb)');
  const largo = vista.getUint32(12, true);
  if (vista.getUint32(16, true) !== BLOQUE_JSON || 20 + largo > datos.byteLength) throw new Error('GLB rechazado: bloque JSON mal formado');
  return JSON.parse(new TextDecoder().decode(new Uint8Array(datos, 20, largo)));
}

/**
 * Lanza si algún búfer o imagen lleva una `uri` que no sea `data:`.
 * Sin `uri` el recurso va dentro del propio GLB (bloque binario o bufferView): eso es lo normal.
 */
export function exigirAutocontenido(datos) {
  const json = leerJsonDeGlb(datos);
  for (const [clase, lista] of [['búfer', json.buffers], ['imagen', json.images]]) {
    for (const [i, recurso] of (lista ?? []).entries()) {
      const uri = recurso?.uri;
      if (uri === undefined || uri === null) continue;
      if (typeof uri === 'string' && /^data:/i.test(uri)) continue;
      throw new Error(`GLB rechazado: ${clase} ${i} apunta a un recurso externo (${String(uri).slice(0, 80)})`);
    }
  }
  return json;
}

/**
 * Segunda barrera, para un LoadingManager: cualquier URL que no sea data:, blob: o del mismo
 * origen se sustituye por un recurso vacío, de modo que no sale ninguna petición.
 */
export function soloMismoOrigen(url, bloqueadas) {
  if (/^(data|blob):/i.test(url)) return url;
  try {
    if (new URL(url, location.href).origin === location.origin) return url;
  } catch { /* URL ilegible: se bloquea */ }
  bloqueadas?.push(String(url).slice(0, 200));
  return 'data:application/octet-stream;base64,';
}
