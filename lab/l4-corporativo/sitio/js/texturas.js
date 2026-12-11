// Imágenes → texturas sin parones (arregloTexturas de ES-0047): se decodifican fuera del hilo
// principal y se suben a la GPU de una en una, con la cámara quieta.
import * as THREE from '../local/three.module.js';

const porSubir = [];

/** conAlfa: la imagen tiene transparencia y se entrega ya premultiplicada. */
export async function cargarTextura(url, { conAlfa = false } = {}) {
  const respuesta = await fetch(url);
  if (!respuesta.ok) throw new Error(`HTTP ${respuesta.status} ${url}`);
  const mapa = await createImageBitmap(await respuesta.blob(), { imageOrientation: 'flipY', premultiplyAlpha: conAlfa ? 'premultiply' : 'none' });
  const tex = new THREE.Texture(mapa);
  tex.flipY = false; // ya viene volteada
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  porSubir.push(tex);
  return tex;
}

export function soltarTextura(tex) {
  if (!tex) return;
  const i = porSubir.indexOf(tex);
  if (i >= 0) porSubir.splice(i, 1);
  tex.dispose();
  tex.image?.close?.();
}

/** Una por cuadro: subir varias a la vez se nota como un tirón. */
export function subirUna(renderer) {
  const tex = porSubir.shift();
  if (tex) renderer.initTexture(tex);
}
