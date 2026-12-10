// Enfoque 1: el ave entera calculada en vivo, sin una sola imagen descargada.
// Cuerpo por secciones trazadas sobre la referencia, unas 3000 plumas instanciadas, remeras y
// timoneras como láminas, ojo, pico y patas. A cambio de la fidelidad, puede girar y batir de verdad.
import * as THREE from '../local/three.module.js';
import { DIST, W0, azar } from './comun.js';

/** (px, py) de la referencia y z en la misma unidad (positivo hacia cámara). */
function W(px, py, z = 0) {
  const zz = z / 100;
  const k = (DIST - zz) / DIST;
  return new THREE.Vector3(((px - 836) / 100) * k, ((470.5 - py) / 100) * k, zz);
}

// Secciones del cuerpo: [arribaX, arribaY, abajoX, abajoY, radio en profundidad]
const CUERPO = [
  [541, 151, 527, 187, 12], [566, 135, 531, 206, 36], [602, 121, 548, 227, 60], [648, 113, 567, 264, 78],
  [700, 119, 590, 311, 88], [748, 148, 605, 353, 90], [783, 197, 614, 397, 94], [808, 252, 628, 428, 102],
  [858, 290, 647, 470, 112], [915, 326, 673, 510, 114], [972, 385, 714, 553, 104], [1014, 450, 762, 592, 90],
  [1038, 512, 835, 624, 68], [1056, 565, 906, 650, 44], [1066, 598, 968, 656, 14],
];
const PICO = [
  [548, 150, 527, 191, 14], [524, 152, 506, 184, 9], [478, 147, 470, 174, 7], [420, 138, 418, 164, 5.5],
  [360, 132, 358, 153, 4], [310, 136, 312, 149, 2.4], [288, 145, 289, 147.4, 0.4],
];

// Pintura: manchas de color leídas de la referencia [x, y, color, cuánto tornasola]
const PINTURA = [
  [585, 140, 0x9d7fd0, 0.8], [628, 124, 0x6c9be0, 0.8], [668, 126, 0x2bb0dc, 0.8], [715, 140, 0x1e8fc8, 0.7], [750, 175, 0x1b58b0, 0.5],
  [565, 160, 0x2c6a9c, 0.4],
  // antifaz oscuro
  [590, 178, 0x101a36, 0.0], [622, 190, 0x060a1c, 0.0], [660, 215, 0x080e22, 0.0], [700, 222, 0x0b1328, 0.0], [738, 228, 0x0e1830, 0.0],
  [712, 168, 0x0f2246, 0.1], [765, 250, 0x123066, 0.2], [630, 165, 0x0c1530, 0.0],
  [572, 182, 0x0a0f24, 0.0], [606, 196, 0x050818, 0.0], [636, 208, 0x050818, 0.0], [692, 204, 0x070c20, 0.0], [598, 168, 0x0c1532, 0.0],
  // gorguera violeta
  [550, 212, 0x2a1440, 0.2], [595, 235, 0x320c70, 0.35], [635, 255, 0x3a08b8, 0.35], [668, 272, 0x3c06d0, 0.35], [705, 290, 0x3208e0, 0.35], [745, 292, 0x2a14b8, 0.35],
  [585, 295, 0x8a2c90, 0.4], [622, 305, 0x5a10b4, 0.35], [655, 318, 0x4408c8, 0.35], [690, 330, 0x2a1cd0, 0.45],
  // pecho
  [635, 378, 0x3a76d8, 0.5], [700, 372, 0x10b4ea, 0.5], [750, 355, 0x16c8f0, 0.6], [795, 325, 0x1666d0, 0.4],
  [645, 440, 0x4a34a8, 0.5], [710, 435, 0x0f2cb0, 0.4], [770, 425, 0x0e48b4, 0.4], [815, 395, 0x1360c0, 0.4],
  [860, 380, 0x123a8c, 0.3], [660, 485, 0x30286a, 0.3], [720, 505, 0x161f52, 0.2], [780, 500, 0x0a2244, 0.2],
  [750, 560, 0x1c2540, 0.0], [800, 580, 0x39435c, 0.0], [880, 620, 0x929bb0, 0.0], [845, 540, 0x0a2c50, 0.2],
  [855, 470, 0x0c3c70, 0.3], [925, 500, 0x0e8a8c, 0.6], [955, 555, 0x1262d6, 0.5], [1010, 590, 0x0f32a0, 0.4],
  [920, 330, 0x0f2c68, 0.3], [1010, 430, 0x0a1e48, 0.2], [940, 610, 0x1a2440, 0.0],
].map(([x, y, c, i]) => ({ x, y, c: [(c >> 16) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255], i }));

function pintar(px, py) {
  let r = 0, g = 0, b = 0, irid = 0, total = 1e-9;
  for (const m of PINTURA) {
    const d2 = (px - m.x) ** 2 + (py - m.y) ** 2;
    const w = Math.exp(-d2 / 850) + 1e-7 / (d2 + 1);
    r += m.c[0] * w; g += m.c[1] * w; b += m.c[2] * w; irid += m.i * w; total += w;
  }
  return { c: [r / total, g / total, b / total], irid: irid / total };
}

function loft(secciones) {
  const arriba = new THREE.CatmullRomCurve3(secciones.map((s) => new THREE.Vector3(s[0], s[1], s[4])), false, 'centripetal');
  const abajo = new THREE.CatmullRomCurve3(secciones.map((s) => new THREE.Vector3(s[2], s[3], 0)), false, 'centripetal');
  const a = new THREE.Vector3(), b = new THREE.Vector3();
  function ref(u, th) {
    arriba.getPoint(u, a);
    abajo.getPoint(u, b);
    const c = Math.cos(th), s = Math.sin(th);
    return { x: (a.x + b.x) / 2 + ((a.x - b.x) / 2) * c, y: (a.y + b.y) / 2 + ((a.y - b.y) / 2) * c, z: a.z * s };
  }
  const punto = (u, th) => { const p = ref(u, th); return W(p.x, p.y, p.z); };
  function marco(u, th) {
    const e = 0.004;
    const uu = Math.min(Math.max(u, e), 1 - e);
    const du = punto(uu + e, th).sub(punto(uu - e, th)).normalize();
    const dt = punto(uu, th + 0.02).sub(punto(uu, th - 0.02)).normalize();
    const n = new THREE.Vector3().crossVectors(du, dt).normalize();
    const centro = punto(uu, 0).add(punto(uu, Math.PI)).multiplyScalar(0.5);
    if (n.dot(punto(uu, th).sub(centro)) < 0) n.negate();
    return { n, t: du };
  }
  return { ref, punto, marco };
}

function mallaLoft(l, nu, nt, color) {
  const pos = [], nor = [], col = [], idx = [];
  for (let i = 0; i <= nu; i++) {
    const u = i / nu;
    for (let j = 0; j <= nt; j++) {
      const th = (j / nt) * Math.PI * 2;
      const p = l.punto(u, th);
      const { n } = l.marco(u, th);
      const r = l.ref(u, th);
      pos.push(p.x, p.y, p.z);
      nor.push(n.x, n.y, n.z);
      col.push(...color(r.x, r.y));
    }
  }
  for (let i = 0; i < nu; i++) {
    for (let j = 0; j < nt; j++) {
      const a = i * (nt + 1) + j, b = a + nt + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('aColor', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
}

// ---------- iluminación común: relleno frío por delante y contraluz cálido por detrás ----------
const LUZ = /* glsl */ `
uniform vec3 uLuzCalida;
uniform float uAparece;
vec3 iluminar(vec3 albedo, vec3 N, vec3 Ncuerpo, vec3 V, float brillo) {
  vec3 Lk = normalize(vec3(-0.45, 0.62, 0.64));
  float k = max(dot(N, Lk), 0.0);
  float envolver = dot(Ncuerpo, Lk) * 0.5 + 0.5;
  vec3 c = albedo * (vec3(0.08, 0.11, 0.22) + vec3(0.82, 0.94, 1.15) * (k * 0.45 + envolver * envolver * envolver * 0.9));
  vec3 H = normalize(Lk + V);
  c += vec3(0.45, 0.7, 1.0) * pow(max(dot(N, H), 0.0), 28.0) * brillo;
  float canto = pow(1.0 - clamp(abs(dot(Ncuerpo, V)), 0.0, 1.0), 2.2);
  float haciaLuz = smoothstep(-0.15, 0.85, dot(Ncuerpo.xy, normalize(uLuzCalida.xy)));
  c += vec3(1.0, 0.62, 0.5) * canto * haciaLuz * 0.95;
  c += vec3(0.1, 0.32, 0.95) * canto * smoothstep(0.1, 0.9, dot(Ncuerpo.xy, vec2(-0.7, -0.7))) * 0.45;
  return c;
}
`;

const VERT_PIEL = /* glsl */ `
attribute vec3 aColor;
varying vec3 vN, vC, vW;
void main() {
  vN = normalize(mat3(modelMatrix) * normal);
  vC = aColor;
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}
`;
const FRAG_PIEL = /* glsl */ `
precision highp float;
${LUZ}
varying vec3 vN, vC, vW;
void main() {
  vec3 V = normalize(cameraPosition - vW);
  vec3 N = normalize(vN);
  float grano = 0.82 + 0.18 * sin(vW.x * 55.0 + vW.y * 38.0 + sin(vW.y * 23.0) * 3.0);
  gl_FragColor = vec4(iluminar(vC * 0.72 * grano, N, N, V, 0.06) * uAparece, 1.0);
}
`;

const VERT_PLUMA = /* glsl */ `
attribute vec3 aColor, aNCuerpo;
attribute vec3 aDato; // tornasol, azar, forma (0 escama redonda, 1 pluma larga y suelta)
varying vec3 vN, vNC, vC, vW, vDato;
varying vec2 vUv2;
uniform float uT, uW0;
void main() {
  vec3 p = position;
  // las plumas largas se mecen apenas
  p.z += sin(uW0 * uT * 6.0 + aDato.y * 40.0) * 0.05 * p.y * p.y * aDato.z;
  vec4 w = modelMatrix * instanceMatrix * vec4(p, 1.0);
  vW = w.xyz;
  vN = normalize(mat3(modelMatrix) * normalize(mat3(instanceMatrix) * normalize(vec3(position.x * 0.9, 0.0, 1.0))));
  vNC = normalize(mat3(modelMatrix) * aNCuerpo);
  vC = aColor;
  vDato = aDato;
  vUv2 = position.xy;
  gl_Position = projectionMatrix * viewMatrix * w;
}
`;
const FRAG_PLUMA = /* glsl */ `
precision highp float;
${LUZ}
uniform vec2 uIris;
varying vec3 vN, vNC, vC, vW, vDato;
varying vec2 vUv2;
void main() {
  float x = vUv2.x * 2.0;
  float y = vUv2.y;
  float redonda = sqrt(max(1.0 - pow((y - 0.5) * 2.0, 2.0), 0.0));
  float suelta = pow(max(sin(3.14159 * clamp(y * 0.86 + 0.1, 0.0, 1.0)), 0.0), 0.85);
  float ancho = mix(mix(redonda, 1.0, step(y, 0.5) * 0.6), suelta, vDato.z);
  float d = abs(x) / max(ancho, 0.001);
  // el borde se deshilacha en barbas
  float hebra = sin((y * 26.0 - abs(x) * 17.0) + vDato.y * 30.0);
  float a = 1.0 - smoothstep(0.78, 1.04, d + hebra * mix(0.04, 0.2, vDato.z));
  if (a < 0.25) discard;
  vec3 V = normalize(cameraPosition - vW);
  vec3 N = normalize(vN);
  if (!gl_FrontFacing) N = -N;
  vec3 NC = normalize(vNC);
  float angulo = dot(N, V);
  float fase = (1.0 - angulo) * 4.0 + vDato.y * 1.1 + y * 0.7 + uIris.x * 2.4 - uIris.y;
  // el tornasol gira el propio color de la zona hacia violeta o hacia cian, sin lavarlo
  vec3 haciaCian = vC.gbb * vec3(0.35, 1.25, 1.2) + vec3(0.0, 0.08, 0.1);
  vec3 haciaVioleta = vC.bgb * vec3(0.55, 0.45, 1.2) + vec3(0.07, 0.0, 0.06);
  vec3 irisado = mix(haciaVioleta, haciaCian, 0.5 + 0.5 * sin(fase));
  vec3 albedo = mix(vC, irisado, vDato.x * 0.55);
  // cada escama: raíz en sombra, punta encendida y un filo claro; así se lee una por una
  float sombra = mix(0.2, 1.3, smoothstep(0.12, 0.88, y));
  albedo *= sombra * (0.82 + 0.18 * hebra) * (0.68 + 0.64 * vDato.y);
  float filo = smoothstep(0.55, 0.86, d) * (1.0 - smoothstep(0.86, 1.0, d)) * smoothstep(0.5, 0.85, y);
  albedo += (vC * 1.2 + vec3(0.04, 0.12, 0.2)) * filo * (0.25 + vDato.x * 0.75);
  albedo += vC * exp(-x * x * 55.0) * smoothstep(0.3, 0.8, y) * 0.5;
  albedo *= 1.0 - 0.45 * smoothstep(0.86, 1.0, d) * (1.0 - vDato.z);
  vec3 c = iluminar(albedo, N, NC, V, 0.04 + vDato.x * 0.22);
  gl_FragColor = vec4(c * uAparece, a);
}
`;

const VERT_REMERA = /* glsl */ `
attribute vec3 aDato; // tipo (0 primaria, 1 borde de ataque, 2 timonera), azar, orden
varying vec2 vUv2;
varying vec3 vDato, vW, vN;
void main() {
  vUv2 = uv;
  vDato = aDato;
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz;
  vN = normalize(mat3(modelMatrix) * vec3(0.0, 0.0, 1.0));
  gl_Position = projectionMatrix * viewMatrix * w;
}
`;
const FRAG_REMERA = /* glsl */ `
precision highp float;
uniform vec3 uLuzCalida;
uniform float uAparece, uBorroso, uOscuro;
varying vec2 vUv2;
varying vec3 vDato, vW, vN;
void main() {
  float x = vUv2.x * 2.0 - 1.0; // -1 borde externo, 1 borde interno
  float t = vUv2.y;
  float ax = abs(x);
  float a = 1.0 - smoothstep(1.0 - 0.09 - uBorroso, 1.0, ax);
  float estria = sin(t * 190.0 - ax * 34.0 + vDato.y * 20.0);
  float barbas = 0.9 + 0.1 * estria * (1.0 - uBorroso * 2.0);
  float raquis = exp(-pow((x + 0.34) * (13.0 - uBorroso * 16.0), 2.0));
  vec3 c;
  if (vDato.x < 1.5) {
    vec3 raiz = vec3(0.02, 0.03, 0.085);
    vec3 medio = vec3(0.2, 0.25, 0.5);
    vec3 claro = vec3(0.68, 0.68, 0.88);
    c = mix(raiz, medio, smoothstep(0.3, 0.68, t + vDato.y * 0.08));
    c = mix(c, claro, smoothstep(0.52, 0.86, t) * smoothstep(-0.35, 0.55, x) * (0.65 + 0.5 * vDato.y));
    c = mix(c, vec3(0.05, 0.065, 0.16), smoothstep(0.1, -0.7, x) * 0.85);
    // luz cálida atravesando el borde: translucidez falseada
    float trans = smoothstep(0.45, 0.97, x) * smoothstep(0.45, 0.95, t) + smoothstep(0.9, 0.995, t) * 0.9;
    c += vec3(1.0, 0.58, 0.34) * trans * 0.55 * (0.75 + 0.25 * uLuzCalida.x);
    // sombra que cada pluma arroja sobre la de abajo
    c *= 0.5 + 0.5 * smoothstep(-0.98, -0.45, x);
    if (vDato.x > 0.5) {
      c = vec3(0.03, 0.055, 0.14) + vec3(1.0, 0.72, 0.48) * smoothstep(-0.55, -0.9, x) * smoothstep(0.25, 0.75, t);
      a *= smoothstep(0.0, 0.3, t) * (1.0 - smoothstep(0.82, 1.0, t));
    }
    a *= mix(0.98, 0.82, smoothstep(0.45, 1.0, t));
  } else {
    float v = fract(vDato.y * 3.7);
    c = mix(vec3(0.012, 0.025, 0.09), vec3(0.025, 0.12, 0.44), smoothstep(-0.2, 0.9, x) * (0.25 + v));
    c += vec3(0.06, 0.42, 0.85) * smoothstep(0.7, 0.95, x) * (1.0 - t) * 0.75;
    c += vec3(0.58, 0.42, 0.8) * smoothstep(0.72, 1.0, t) * smoothstep(0.2, 1.0, ax) * (0.35 + v);
    c += vec3(0.9, 0.6, 0.45) * smoothstep(0.9, 1.0, t) * 0.3;
    c *= 0.5 + 0.5 * smoothstep(-0.98, -0.4, x);
  }
  c *= barbas;
  c += vec3(0.5, 0.62, 0.9) * raquis * (vDato.x > 1.5 ? 0.24 : 0.16) * (1.0 - t * 0.5);
  c *= (1.0 - uOscuro);
  gl_FragColor = vec4(c * uAparece, a * smoothstep(0.0, 0.06, t));
}
`;

const VERT_LISO = /* glsl */ `
varying vec3 vN, vW;
void main() {
  vN = normalize(mat3(modelMatrix) * normal);
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}
`;
const FRAG_PICO = /* glsl */ `
precision highp float;
${LUZ}
varying vec3 vN, vW;
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW);
  vec3 R = reflect(-V, N);
  vec3 c = vec3(0.012, 0.018, 0.04);
  c += vec3(0.34, 0.45, 0.72) * pow(max(R.y, 0.0), 3.0) * 0.75;
  c += vec3(1.0, 0.68, 0.48) * pow(max(-R.y, 0.0), 4.0) * 0.55;
  c += vec3(0.85, 0.9, 1.0) * smoothstep(0.55, 0.9, N.y) * (1.0 - smoothstep(0.9, 0.99, N.y)) * 0.75;
  c += vec3(0.8, 0.88, 1.0) * pow(max(dot(R, normalize(vec3(-0.4, 0.75, 0.5))), 0.0), 30.0);
  c += vec3(1.0, 0.7, 0.55) * pow(1.0 - abs(dot(N, V)), 3.0) * 0.35;
  gl_FragColor = vec4(c * uAparece, 1.0);
}
`;
const FRAG_OJO = /* glsl */ `
precision highp float;
uniform float uAparece;
uniform vec3 uLuzCalida;
varying vec3 vN, vW;
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW);
  vec3 R = reflect(-V, N);
  vec3 c = mix(vec3(0.008, 0.008, 0.014), vec3(0.09, 0.05, 0.035), smoothstep(0.2, -0.8, N.y));
  c += vec3(0.12, 0.22, 0.45) * smoothstep(0.15, 0.75, R.y) * 0.6;
  c += vec3(0.95, 0.97, 1.0) * smoothstep(0.962, 0.985, dot(R, normalize(vec3(-0.34, 0.55, 0.76))));
  c += vec3(1.0, 0.72, 0.5) * smoothstep(0.985, 0.996, dot(R, normalize(vec3(0.45 * uLuzCalida.x, -0.1, 0.8))));
  c += vec3(0.2, 0.35, 0.7) * pow(1.0 - max(dot(N, V), 0.0), 3.0);
  gl_FragColor = vec4(c * uAparece, 1.0);
}
`;

export function crearAve3D(uniformes) {
  const rnd = azar(2026);
  const comunes = {
    uLuzCalida: { value: new THREE.Vector3(0.8, 0.55, -0.4) },
    uAparece: { value: 1 },
    uIris: { value: new THREE.Vector2() },
    uT: uniformes.uT,
    uW0: uniformes.uW0,
  };
  const mat = (vert, frag, extra = {}, op = {}) => new THREE.ShaderMaterial({
    vertexShader: vert, fragmentShader: frag, uniforms: { ...comunes, ...extra },
    // «transparente» para respetar el orden de pintado entre fondo, hilos y ave
    transparent: true, depthTest: true, depthWrite: true, side: THREE.DoubleSide, ...op,
  });

  const cuerpo = loft(CUERPO);
  const piel = new THREE.Mesh(mallaLoft(cuerpo, 90, 56, (x, y) => pintar(x, y).c), mat(VERT_PIEL, FRAG_PIEL, {}, { blending: THREE.NoBlending }));
  piel.renderOrder = 10;

  // ----- plumas de contorno -----
  const OJO = { x: 668, y: 183 };
  const plumas = [];
  const largoCuerpo = 780;
  function region(x, y) {
    // gorguera: escamas grandes y redondas
    if (y > 222 && y < 350 && x < 740 && y > 222 + Math.max(0, x - 640) * 0.35) return { L: 34, A: 28, forma: 0.0, paso: 0.68 };
    if (y < 262 && x < 760) {
      if (Math.hypot(x - OJO.x, y - OJO.y) < 62 || (y > 170 && x < 740)) return { L: 17, A: 7, forma: 0.55, paso: 0.55 };
      return { L: 19, A: 14, forma: 0.0, paso: 0.62 };
    }
    if (y < 465 && x < 810) return { L: 46, A: 32, forma: 0.08, paso: 0.62 };
    if (x > 815 && y > 565) return { L: 62, A: 11, forma: 1.0, paso: 0.52 };
    if (y > 465 && x < 850) return { L: 54, A: 14, forma: 0.85, paso: 0.52 };
    return { L: 50, A: 21, forma: 0.45, paso: 0.55 };
  }
  let u = 0.03;
  let fila = 0;
  while (u < 0.985) {
    const ref0 = cuerpo.ref(u, Math.PI / 2);
    const media = region(ref0.x, ref0.y);
    const a = cuerpo.ref(u, 0), b = cuerpo.ref(u, Math.PI);
    const radio = Math.hypot(a.x - b.x, a.y - b.y) / 2;
    const contorno = Math.PI * (radio + cuerpo.ref(u, Math.PI / 2).z);
    const n = Math.max(10, Math.round(contorno / (media.A * media.paso)));
    for (let j = 0; j < n; j++) {
      const th = ((j + (fila % 2) * 0.5 + (rnd() - 0.5) * 0.35) / n) * Math.PI * 2;
      const uu = Math.min(0.995, Math.max(0.01, u + ((rnd() - 0.5) * media.L * 0.22) / largoCuerpo));
      const r = cuerpo.ref(uu, th);
      if (r.z < -0.55 * 100 && rnd() < 0.6) continue;
      if (r.z > 0 && Math.hypot(r.x - OJO.x, r.y - OJO.y) < 31) continue;
      const reg = region(r.x, r.y);
      const { n: N, t: T } = cuerpo.marco(uu, th);
      const dir = T.clone().addScaledVector(N, 0.14 + reg.forma * 0.1).normalize();
      dir.applyAxisAngle(N, (rnd() - 0.5) * (0.12 + reg.forma * 0.28));
      const lado = new THREE.Vector3().crossVectors(dir, N).normalize();
      const nf = new THREE.Vector3().crossVectors(lado, dir).normalize();
      const L = (reg.L / 100) * (0.82 + rnd() * 0.4);
      const A = (reg.A / 100) * (0.85 + rnd() * 0.3);
      const p = cuerpo.punto(uu, th).addScaledVector(N, 0.018 + rnd() * 0.016).addScaledVector(dir, -L * 0.28);
      const m = new THREE.Matrix4().makeBasis(lado.multiplyScalar(A), dir.multiplyScalar(L), nf.multiplyScalar(A)).setPosition(p);
      const pinta = pintar(r.x, r.y);
      let color = pinta.c;
      let irid = pinta.irid;
      // ceja blanca detrás del ojo
      if (r.z > 0 && r.x > 692 && r.x < 728 && r.y > 178 && r.y < 197 + (r.x - 692) * 0.3) { color = [0.82, 0.86, 0.95]; irid = 0; }
      plumas.push({ m, color, normal: N, dato: [irid, rnd(), reg.forma], orden: uu });
    }
    u += (media.L * 0.4) / largoCuerpo;
    fila++;
  }

  // cobertoras sobre el hueso de cada ala
  function cobertoras(destino, hueso, filas, tonoA, tonoB, zBase, escala) {
    const curva = new THREE.CatmullRomCurve3(hueso.map(([x, y]) => new THREE.Vector3(x, y, 0)));
    const p = new THREE.Vector3(), tg = new THREE.Vector3();
    for (let f = filas - 1; f >= 0; f--) {
      const cuantas = 30 - f * 3;
      for (let i = 0; i < cuantas; i++) {
        const s = (i + rnd() * 0.5) / cuantas;
        curva.getPoint(s, p);
        curva.getTangent(s, tg);
        const bajoX = -tg.y, bajoY = tg.x;
        const off = f * 19 * (1 - s * 0.45) + rnd() * 7 - 1;
        const x = p.x + bajoX * off, y = p.y + bajoY * off;
        const o = W(x, y, zBase + 16 - f * 4 + rnd() * 3);
        const hacia = W(x + tg.x * 40 + bajoX * (6 + f * 6), y + tg.y * 40 + bajoY * (6 + f * 6), zBase + 14 - f * 4);
        const dir = hacia.sub(o).normalize();
        const nf = new THREE.Vector3(0, 0.1, 1).normalize();
        const lado = new THREE.Vector3().crossVectors(dir, nf).normalize();
        const L = ((28 + f * 18) * (0.85 + rnd() * 0.3) * escala * (1 - s * 0.25)) / 100;
        const A = ((19 + f * 2) * escala * (1 - s * 0.35)) / 100;
        const m = new THREE.Matrix4().makeBasis(lado.multiplyScalar(A), dir.multiplyScalar(L), nf.clone().multiplyScalar(A)).setPosition(o);
        const mz = rnd() * rnd();
        const apaga = 1 - f * 0.2;
        const color = tonoA.map((v, k) => (v + (tonoB[k] - v) * mz * (1 - s * 0.7)) * apaga);
        const normal = new THREE.Vector3(-bajoX * 0.4, bajoY * 0.7, 0.75).normalize();
        destino.push({ m, color, normal, dato: [0.4 - s * 0.3, rnd(), 0.12 + f * 0.12], orden: -f });
      }
    }
  }

  const geoPluma = new THREE.PlaneGeometry(1, 1, 4, 5);
  geoPluma.translate(0, 0.5, 0);
  {
    const p = geoPluma.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i);
      p.setZ(i, -x * x * 0.7 - (y - 0.55) * (y - 0.55) * 0.35 + 0.1);
    }
  }
  function instanciar(lista, orden) {
    const geo = geoPluma.clone();
    const m = new THREE.InstancedMesh(geo, mat(VERT_PLUMA, FRAG_PLUMA, {}, { alphaToCoverage: true }), lista.length);
    const col = new Float32Array(lista.length * 3), nc = new Float32Array(lista.length * 3), dato = new Float32Array(lista.length * 3);
    lista.forEach((q, i) => {
      m.setMatrixAt(i, q.m);
      col.set(q.color, i * 3);
      nc.set([q.normal.x, q.normal.y, q.normal.z], i * 3);
      dato.set(q.dato, i * 3);
    });
    geo.setAttribute('aColor', new THREE.InstancedBufferAttribute(col, 3));
    geo.setAttribute('aNCuerpo', new THREE.InstancedBufferAttribute(nc, 3));
    geo.setAttribute('aDato', new THREE.InstancedBufferAttribute(dato, 3));
    m.renderOrder = orden;
    m.frustumCulled = false;
    return m;
  }

  // ----- remeras y timoneras: láminas -----
  function laminas(lista, tipo, orden, extra) {
    const pos = [], uv = [], dato = [], idx = [];
    const SEG = 26, AN = 6;
    lista.forEach((f, k) => {
      const [bx, by, tx, ty, ancho, z0, z1, curva = 0, t = tipo] = f;
      const dx = tx - bx, dy = ty - by;
      const largo = Math.hypot(dx, dy);
      let nx = -dy / largo, ny = dx / largo;
      if (ny < 0) { nx = -nx; ny = -ny; } // el lado +x de la lámina mira hacia abajo
      const base = pos.length / 3;
      const az = rnd();
      for (let i = 0; i <= SEG; i++) {
        const s = i / SEG;
        const arco = -Math.sin(Math.PI * s) * curva;
        const cx = bx + dx * s + nx * arco, cy = by + dy * s + ny * arco;
        const perfil = Math.min(1, 0.45 + s * 2.4) * (s > 0.8 ? Math.sqrt(Math.max(1 - ((s - 0.8) / 0.2) ** 2, 0.004)) : 1);
        const medio = (ancho / 2) * perfil;
        for (let j = 0; j <= AN; j++) {
          const v = (j / AN) * 2 - 1;
          const asim = v < 0 ? 0.74 : 1.06;
          const p = W(cx + nx * v * medio * asim, cy + ny * v * medio * asim, z0 + (z1 - z0) * s - v * v * 5 - v * 3);
          pos.push(p.x, p.y, p.z);
          uv.push(j / AN, s);
          dato.push(t, az, k);
        }
      }
      for (let i = 0; i < SEG; i++) {
        for (let j = 0; j < AN; j++) {
          const a = base + i * (AN + 1) + j, b = a + AN + 1;
          idx.push(a, b, a + 1, b, b + 1, a + 1);
        }
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('aDato', new THREE.Float32BufferAttribute(dato, 3));
    g.setIndex(idx);
    const m = new THREE.Mesh(g, mat(VERT_REMERA, FRAG_REMERA, { uBorroso: { value: extra.borroso }, uOscuro: { value: extra.oscuro } }, { depthWrite: false }));
    m.renderOrder = orden;
    m.frustumCulled = false;
    return m;
  }

  // ala cercana: [baseX, baseY, puntaX, puntaY, ancho, zBase, zPunta, curva, tipo]  (de atrás hacia delante)
  const CERCA = [
    [878, 358, 1004, 508, 40, 92, 70, 6], [886, 352, 1030, 484, 44, 93, 68, 8], [898, 348, 1064, 466, 48, 94, 66, 10],
    [912, 342, 1101, 449, 50, 95, 64, 12], [930, 334, 1140, 424, 54, 96, 62, 12], [950, 328, 1178, 403, 56, 97, 60, 13],
    [974, 318, 1226, 374, 58, 98, 58, 14], [996, 308, 1288, 345, 62, 99, 56, 15], [1018, 298, 1346, 297, 66, 100, 52, 16],
    [1040, 284, 1404, 258, 66, 101, 48, 17], [1060, 268, 1456, 214, 66, 102, 44, 19], [1080, 248, 1508, 166, 62, 103, 40, 20],
    [1094, 228, 1557, 107, 56, 104, 34, 22], [1100, 206, 1595, 53, 46, 105, 28, 24],
    [1050, 232, 1490, 60, 20, 108, 36, 22, 1], [920, 290, 1270, 110, 22, 109, 70, 14, 1],
  ];
  const LEJOS = [
    [852, 288, 1038, 218, 36, -70, -110, 4], [854, 276, 1056, 206, 36, -71, -112, 5], [856, 264, 1054, 190, 38, -72, -114, 6],
    [860, 252, 1070, 178, 40, -73, -116, 8], [866, 238, 1078, 160, 40, -74, -118, 9], [872, 224, 1066, 138, 40, -75, -120, 10],
    [878, 208, 1078, 122, 40, -76, -122, 10], [884, 194, 1064, 95, 40, -77, -124, 12], [892, 178, 1074, 68, 40, -78, -126, 14],
    [900, 162, 1012, 49, 40, -79, -128, 12], [840, 285, 958, 66, 28, -74, -110, 14, 1],
  ];
  const COLA = [
    [930, 575, 962, 802, 38, -40, -70, -4], [942, 580, 1000, 824, 44, -36, -66, -4], [958, 578, 1032, 834, 48, -32, -62, -3],
    [972, 574, 1066, 858, 54, -28, -58, -2], [988, 566, 1098, 878, 56, -22, -52, 0], [1000, 560, 1118, 874, 52, -16, -44, 2],
    [996, 548, 1182, 872, 58, -8, -36, 4], [1002, 538, 1226, 858, 54, 0, -26, 6], [1004, 524, 1258, 853, 48, 10, -16, 8],
    [1000, 505, 1246, 794, 40, 22, -4, 10],
    [950, 520, 1085, 700, 30, 60, 22, 6], [975, 505, 1140, 690, 28, 62, 20, 8],
  ];

  const coberturaCerca = [];
  cobertoras(coberturaCerca, [[842, 336], [925, 288], [1030, 234], [1130, 180], [1220, 134]], 4, [0.025, 0.08, 0.22], [0.08, 0.7, 0.92], 108, 1.1);
  const coberturaLejos = [];
  cobertoras(coberturaLejos, [[842, 288], [866, 218], [906, 138], [942, 88]], 3, [0.03, 0.1, 0.3], [0.1, 0.55, 0.75], -68, 0.85);

  // ----- pico, ojo y patas -----
  const pico = new THREE.Mesh(mallaLoft(loft(PICO), 60, 24, () => [0, 0, 0]), mat(VERT_LISO, FRAG_PICO, {}, { blending: THREE.NoBlending }));
  pico.renderOrder = 12;
  // el punto de la piel que cae bajo el ojo
  let mejor = null;
  for (let uu = 0.1; uu < 0.4; uu += 0.004) {
    for (let th = 0.3; th < 1.8; th += 0.02) {
      const r = cuerpo.ref(uu, th);
      const d = Math.hypot(r.x - OJO.x, r.y - OJO.y) - r.z * 0.02;
      if (!mejor || d < mejor.d) mejor = { d, z: r.z };
    }
  }
  const ojo = new THREE.Mesh(new THREE.SphereGeometry(0.215, 40, 28), mat(VERT_LISO, FRAG_OJO, {}, { blending: THREE.NoBlending }));
  ojo.position.copy(W(OJO.x, OJO.y, mejor.z - 5));
  ojo.renderOrder = 13;
  const parpado = new THREE.Mesh(new THREE.TorusGeometry(0.228, 0.032, 10, 56), mat(VERT_PIEL, FRAG_PIEL, {}, { blending: THREE.NoBlending }));
  {
    const n = parpado.geometry.attributes.position.count;
    const c = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) c.set([0.14, 0.22, 0.36], i * 3);
    parpado.geometry.setAttribute('aColor', new THREE.BufferAttribute(c, 3));
  }
  parpado.position.copy(W(OJO.x, OJO.y, mejor.z + 8));
  parpado.renderOrder = 13;

  const patas = new THREE.Group();
  const dedos = [
    [[800, 594, 40], [784, 612, 70], [779, 638, 78], [788, 658, 74], [808, 668, 66], [819, 662, 60]],
    [[806, 600, 46], [796, 622, 84], [797, 646, 90], [810, 659, 84], [822, 653, 74]],
    [[810, 598, 30], [818, 618, 50], [812, 636, 58], [818, 646, 52]],
    [[860, 596, 40], [840, 614, 70], [832, 640, 78], [842, 662, 72], [860, 672, 64], [874, 665, 58]],
    [[864, 602, 46], [854, 624, 84], [856, 648, 88], [868, 660, 80], [880, 653, 70]],
    [[868, 598, 30], [872, 620, 52], [866, 638, 58], [876, 648, 50]],
  ];
  for (const d of dedos) {
    const curva = new THREE.CatmullRomCurve3(d.map(([x, y, z]) => W(x, y, z + 20)));
    const g = new THREE.TubeGeometry(curva, 28, 0.045, 8, false);
    // los dedos adelgazan hacia la uña
    const pos = g.attributes.position;
    const eje = new THREE.Vector3(), v = new THREE.Vector3();
    for (let i = 0; i <= 28; i++) {
      curva.getPointAt(i / 28, eje);
      const grosor = (1.15 - 0.85 * Math.pow(i / 28, 1.4)) * (1 + 0.14 * Math.sin(i * 2.4));
      for (let j = 0; j <= 8; j++) {
        const n = i * 9 + j;
        v.fromBufferAttribute(pos, n).sub(eje).multiplyScalar(grosor).add(eje);
        pos.setXYZ(n, v.x, v.y, v.z);
      }
    }
    const t = new THREE.Mesh(g, mat(VERT_LISO, FRAG_PICO, {}, { blending: THREE.NoBlending }));
    t.renderOrder = 12;
    patas.add(t);
  }

  // ----- montaje con pivotes para batir -----
  function pivote(x, y, z, hijos) {
    const centro = W(x, y, z);
    const g = new THREE.Group();
    const dentro = new THREE.Group();
    g.position.copy(centro);
    dentro.position.copy(centro).negate();
    dentro.add(...hijos);
    g.add(dentro);
    return g;
  }
  const alaCerca = pivote(885, 342, 90, [
    laminas(CERCA, 0, 14, { borroso: 0, oscuro: 0 }),
    instanciar(coberturaCerca, 15),
  ]);
  const alaLejos = pivote(858, 285, -70, [
    laminas(LEJOS, 0, 7, { borroso: 0.34, oscuro: 0.26 }),
    instanciar(coberturaLejos, 8),
  ]);
  const cola = pivote(970, 560, -20, [laminas(COLA, 2, 9, { borroso: 0.04, oscuro: 0 })]);
  plumas.sort((a, b) => b.orden - a.orden);
  const contorno = instanciar(plumas, 11);

  const todo = pivote(800, 390, 0, [alaLejos, cola, piel, contorno, pico, parpado, ojo, patas, alaCerca]);
  const grupo = new THREE.Group();
  grupo.add(todo);
  const reposo = todo.position.clone();
  let alza = 0;

  return {
    grupo,
    ajustar(a) { alza = a; },
    actualizar(t, { luz, mira, aparece, vida }) {
      comunes.uAparece.value = aparece;
      comunes.uLuzCalida.value.set(luz.x, luz.y, -0.4);
      comunes.uIris.value.set(mira.x, mira.y);
      const a = W0 * t;
      const golpe = (Math.sin(4 * a) + 0.2 * Math.sin(8 * a - 0.5)) * vida;
      // batido real en tres ejes: solo el 3D puede hacerlo
      alaCerca.rotation.set(golpe * 0.12, -golpe * 0.26, alza + golpe * 0.17);
      const g2 = (Math.sin(4 * a + 0.45) + 0.2 * Math.sin(8 * a + 0.4)) * vida;
      alaLejos.rotation.set(-g2 * 0.12, g2 * 0.3, alza * 0.45 + g2 * 0.18);
      cola.rotation.z = 0.04 * Math.sin(4 * a - 1.9) * vida;
      // el ave entera sigue la mirada: gira de verdad
      todo.rotation.set(-mira.y * 0.16 + 0.015 * Math.sin(a) * vida, mira.x * 0.42 + 0.05 * Math.sin(a + 1) * vida, 0.018 * Math.sin(a + 0.6) * vida);
      todo.position.set(reposo.x + 0.035 * Math.sin(a + 2) * vida, reposo.y + (-0.065 * Math.sin(4 * a + 2.2) - 0.04 * Math.sin(a)) * vida, reposo.z);
    },
  };
}
