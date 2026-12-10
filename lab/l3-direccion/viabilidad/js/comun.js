// Medidas y funciones compartidas por los enfoques 1 y 3.
// El mundo se mide sobre la referencia: 1 unidad = 100 px de la imagen de 1672x941, origen en su centro.
// La cámara en reposo ve el plano z = 0 exactamente como la referencia.
import * as THREE from '../local/three.module.js';

export const REF = { ancho: 1672, alto: 941 };
export const FOV_BASE = 30;
export const DIST = (REF.alto / 100 / 2) / Math.tan(THREE.MathUtils.degToRad(FOV_BASE / 2));
// Todo lo que se mueve solo es periódico con esta duración: así el video cierra el bucle sin salto.
export const PERIODO = 8;
export const W0 = (Math.PI * 2) / PERIODO;

/** Punto del mundo que, desde la cámara en reposo, cae sobre el píxel (px, py) de la referencia. */
export function P(px, py, z = 0) {
  const k = (DIST - z) / DIST;
  return new THREE.Vector3(((px - REF.ancho / 2) / 100) * k, ((REF.alto / 2 - py) / 100) * k, z);
}

export function azar(semilla) {
  let a = semilla >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Composición según la forma de la pantalla. En vertical no se recorta: el ave sube el ala,
 * crece y los hilos se reparten por debajo.
 */
export function encuadre(ancho, alto) {
  const aspecto = ancho / alto;
  if (aspecto >= 1.05) {
    const cubrir = Math.max(ancho / REF.ancho, alto / REF.alto);
    const escala = Math.min(cubrir, (ancho * 0.97) / 1330, (alto * 0.98) / 880);
    const t = THREE.MathUtils.clamp((16 / 9 - aspecto) / 0.5, 0, 1);
    return { vertical: false, escala, cx: 836 + 100 * t, cy: 470.5 - 8 * t, alza: 0 };
  }
  const t = THREE.MathUtils.clamp((aspecto - 0.46) / 0.5, 0, 1);
  const escala = Math.min(ancho / (1025 + 300 * t), (alto * 0.62) / 960);
  // En vertical el ave queda algo arriba del centro y deja sitio abajo para los hilos y los mandos.
  return { vertical: true, escala, cx: 766 + 124 * t, cy: 490 - 40 * t, alza: 0.36 * (1 - t * 0.7) };
}

export function aplicarCamara(camara, ancho, alto, enc, desvio) {
  const visibleAltoRef = alto / enc.escala;
  camara.fov = THREE.MathUtils.radToDeg(2 * Math.atan(visibleAltoRef / 100 / 2 / DIST));
  camara.aspect = ancho / alto;
  camara.position.set(desvio.x, desvio.y, DIST + desvio.z);
  camara.lookAt(desvio.x * 0.08, desvio.y * 0.08, 0);
  camara.setViewOffset(ancho, alto, (enc.cx - REF.ancho / 2) * enc.escala, (enc.cy - REF.alto / 2) * enc.escala, ancho, alto);
  camara.updateProjectionMatrix();
}

// Campo de flujo: la misma función mueve hilos, nodos y motas, así que nunca se separan.
export const GLSL_FLUJO = /* glsl */ `
uniform float uT;
uniform float uW0;
uniform vec2 uToque;
uniform float uToqueF;
uniform vec4 uOnda;
uniform float uAspecto;
vec3 flujo(vec3 p) {
  float a = uW0 * uT;
  vec3 d;
  d.x = sin(p.y * 0.62 + p.z * 0.41 + a) * 0.12 + sin(p.y * 1.37 - a * 2.0 + 1.7) * 0.035;
  d.y = sin(p.x * 0.47 - a + p.z * 0.33) * 0.19 + sin(p.x * 1.13 + a * 2.0 + p.z) * 0.055;
  d.z = sin((p.x + p.y) * 0.36 + a + 2.1) * 0.22;
  return p + d;
}
// El dedo aparta los hilos en pantalla, con caída suave.
vec4 apartar(vec4 clip, out float cerca) {
  vec2 ndc = clip.xy / clip.w;
  vec2 d = ndc - uToque;
  d.x *= uAspecto;
  float r2 = dot(d, d);
  cerca = exp(-r2 / 0.045) * uToqueF;
  vec2 empuje = (r2 > 1e-6 ? d / sqrt(r2) : vec2(0.0)) * cerca * 0.075;
  empuje.x /= uAspecto;
  clip.xy += empuje * clip.w;
  return clip;
}
// Un toque lanza una onda de luz que recorre las relaciones.
float onda(vec4 clip) {
  float edad = uOnda.z;
  if (edad < 0.0 || edad > 2.6) return 0.0;
  vec2 d = clip.xy / clip.w - uOnda.xy;
  d.x *= uAspecto;
  float x = (length(d) - edad * 1.25) / 0.11;
  return exp(-x * x) * (1.0 - edad / 2.6) * uOnda.w;
}
`;

export function uniformesDeEscena() {
  return {
    uT: { value: 0 },
    uW0: { value: W0 },
    uToque: { value: new THREE.Vector2(9, 9) },
    uToqueF: { value: 0 },
    uOnda: { value: new THREE.Vector4(0, 0, -1, 1) },
    uAspecto: { value: 16 / 9 },
    uResol: { value: new THREE.Vector2(1, 1) },
    uFoco: { value: DIST },
    uApertura: { value: 0.085 },
    uCrece: { value: 1 },
    // Zoom óptico efectivo: mantiene grosores y desenfoques proporcionales a la composición.
    uPxRef: { value: 1 },
  };
}
