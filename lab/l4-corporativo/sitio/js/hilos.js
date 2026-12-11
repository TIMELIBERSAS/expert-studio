// Relaciones: haces de hilos en el espacio, con nodos, bokeh y motas.
// Cada hilo es una cinta orientada a cámara; el desenfoque por distancia se calcula en su ancho
// (círculo de confusión falseado) en vez de con un pase de posprocesado.
import * as THREE from '../local/three.module.js';
import { P, DIST, azar, GLSL_FLUJO, PERIODO } from './comun.js';

// Lo que queda pegado a la cámara o muy al fondo se desvanece: así se atraviesa un momento
// y el siguiente asoma desde la bruma sin ensuciar el que se está mirando.
const GLSL_FUNDIDO = 'smoothstep(2.0, 9.0, dist) * (1.0 - smoothstep(uFoco + 9.0, uFoco + 21.0, dist))';
// Los nodos se apagan antes: un punto de luz pegado a la cámara se vuelve un manchón.
const GLSL_FUNDIDO_PUNTO = 'smoothstep(7.0, 11.5, dist) * (1.0 - smoothstep(uFoco + 9.0, uFoco + 21.0, dist))';

const C = {
  zafiro: [0.09, 0.36, 0.98],
  azul: [0.2, 0.52, 1.0],
  cian: [0.1, 0.74, 0.88],
  lima: [0.68, 0.98, 0.36],
  ambar: [0.98, 0.72, 0.36],
  violeta: [0.58, 0.46, 1.0],
  blanco: [0.78, 0.9, 1.0],
};

// Haces trazados sobre la referencia: [px, py, z]. z < 0 queda detrás del ave; z > 0, delante.
export const HACES = [
  { // cresta izquierda: baja por detrás del pecho
    pts: [[-260, 640, -1.6], [10, 522, -1.3], [190, 392, -1.0], [366, 314, -1.2], [492, 352, -1.7], [610, 462, -2.2], [820, 566, -2.8], [1100, 556, -3.2], [1390, 430, -2.8], [1680, 268, -2.2], [1950, 190, -2]],
    hilos: 11, abre: 44, brillo: 0.9, nodos: [[366, 314, 'lima', 1.0], [14, 516, 'violeta', 0.9], [1390, 430, 'azul', 0.5]],
  },
  { // haz principal: de la izquierda hacia abajo, acercándose a cámara
    pts: [[-280, 388, -0.5], [0, 432, -0.2], [190, 477, 0.0], [372, 576, 0.15], [586, 682, 0.35], [816, 850, 0.7], [1010, 975, 1.1], [1220, 1080, 1.5]],
    hilos: 13, abre: 50, brillo: 1.0, nodos: [[190, 477, 'lima', 1.15], [372, 576, 'violeta', 0.75], [482, 622, 'azul', 0.55], [586, 682, 'lima', 1.1], [816, 850, 'lima', 0.9]],
  },
  { // hilo fino que cruza por delante de la cola
    pts: [[-250, 800, 0.6], [150, 705, 0.8], [520, 742, 0.9], [830, 776, 1.0], [1040, 712, 1.1], [1190, 640, 1.2], [1400, 560, 0.9], [1560, 480, 0.2], [1800, 420, -0.8]],
    hilos: 4, abre: 26, brillo: 0.55, nodos: [[1400, 560, 'ambar', 0.35]],
  },
  { // derecha alta: sube desde detrás de la cola
    pts: [[780, 760, -2.6], [1040, 770, -1.9], [1280, 672, -1.1], [1514, 486, -0.6], [1622, 420, -0.5], [1800, 296, -0.8]],
    hilos: 10, abre: 42, brillo: 1.0, nodos: [[1514, 486, 'lima', 1.05], [1622, 421, 'violeta', 0.85]],
  },
  { // hebras que cruzan el nodo derecho: es donde las relaciones se anudan
    pts: [[1100, 900, -0.9], [1330, 700, -0.7], [1514, 486, -0.6], [1590, 320, -0.9], [1700, 190, -1.4]],
    hilos: 4, abre: 30, brillo: 0.62, nodos: [[1514, 486, 'lima', 0.01]],
  },
  { // base derecha
    pts: [[420, 700, -2.0], [720, 770, -1.4], [940, 862, -0.7], [1150, 894, -0.3], [1304, 828, 0.0], [1431, 801, 0.15], [1610, 712, 0.35], [1860, 628, 0.5]],
    hilos: 10, abre: 38, brillo: 0.9, nodos: [[1431, 801, 'lima', 1.05], [1388, 795, 'blanco', 0.55], [940, 862, 'azul', 0.4]],
  },
  { // lejos, arriba a la izquierda
    pts: [[-200, 360, -7], [180, 280, -8], [420, 330, -7.5], [640, 600, -6.5], [900, 760, -6]],
    hilos: 5, abre: 70, brillo: 0.75, nodos: [],
  },
  { // lejos, derecha
    pts: [[1150, 780, -6.5], [1400, 560, -6], [1574, 236, -5], [1800, 90, -5]],
    hilos: 5, abre: 55, brillo: 0.9, nodos: [[1574, 236, 'azul', 1.2]],
  },
  { // banda muy cercana, totalmente desenfocada, esquina inferior derecha
    pts: [[880, 1120, 5.2], [1250, 960, 5.4], [1520, 830, 5.0], [1880, 590, 4.4]],
    hilos: 3, abre: 40, brillo: 0.75, nodos: [],
  },
  { // banda cercana, esquina inferior izquierda
    pts: [[-260, 640, 4.8], [40, 800, 5.0], [300, 960, 5.2], [520, 1100, 5.4]],
    hilos: 2, abre: 40, brillo: 0.55, nodos: [],
  },
];

// Solo en vertical: las relaciones suben por debajo del ave y llenan el alto sin recortar.
export const HACES_VERTICAL = [
  {
    pts: [[180, 1750, 1.4], [420, 1420, 0.8], [900, 1260, 0.0], [980, 1050, -0.8], [650, 930, -1.4], [330, 860, -2.0], [150, 620, -2.6]],
    hilos: 10, abre: 52, brillo: 0.9, nodos: [[900, 1260, 'lima', 1.0], [650, 930, 'violeta', 0.7], [420, 1420, 'lima', 0.9]],
  },
  {
    pts: [[1500, 1560, -1.6], [1080, 1330, -0.8], [620, 1180, 0.2], [420, 1060, 0.6], [200, 1080, 0.8], [-100, 1180, 1.0]],
    hilos: 8, abre: 40, brillo: 0.75, nodos: [[1080, 1330, 'ambar', 0.5], [420, 1060, 'lima', 0.8]],
  },
  {
    pts: [[-100, -190, -1.8], [380, 20, -2.2], [780, -150, -1.9], [1150, -40, -1.5], [1600, -290, -1.3]],
    hilos: 9, abre: 52, brillo: 0.9, nodos: [[380, 20, 'azul', 0.8], [1150, -40, 'lima', 0.7]],
  },
  {
    pts: [[1600, 40, -5], [1050, -260, -5.5], [650, -400, -5], [100, -480, -4.5]],
    hilos: 5, abre: 60, brillo: 0.65, nodos: [[650, -400, 'azul', 0.7]],
  },
  {
    pts: [[-80, 1800, -3], [500, 1650, -3.4], [850, 1480, -3], [1500, 1220, -3.6]],
    hilos: 6, abre: 60, brillo: 0.7, nodos: [[850, 1480, 'azul', 0.8]],
  },
];

// Bokeh: [px, py, z, radio en px de referencia, color, intensidad]
export const BOKEH = [
  [112, 142, -9, 34, 'azul', 0.10], [300, 826, -7, 38, 'azul', 0.17], [40, 825, -6, 26, 'violeta', 0.10],
  [520, 410, -8, 13, 'azul', 0.12], [328, 452, -9, 18, 'lima', 0.07], [1150, 44, -10, 28, 'azul', 0.09],
  [1478, 306, -7, 27, 'lima', 0.12], [1516, 332, -9, 20, 'lima', 0.09], [1330, 712, -8, 22, 'cian', 0.10],
  [1604, 150, -10, 38, 'azul', 0.10], [740, 120, -11, 16, 'azul', 0.08], [120, 640, -5, 12, 'azul', 0.16],
  [545, 905, -6, 15, 'cian', 0.14], [1010, 905, -5, 11, 'azul', 0.20], [1560, 620, -6, 17, 'azul', 0.13],
  [200, 60, -12, 22, 'azul', 0.07], [1260, 610, -10, 30, 'zafiro', 0.10], [455, 258, -11, 11, 'cian', 0.08],
  [30, 515, 4.5, 24, 'violeta', 0.18], [1700, 560, 5.5, 40, 'azul', 0.10], [250, 990, 6.0, 52, 'azul', 0.11],
  [1530, 960, 4.0, 22, 'ambar', 0.12], [780, 1030, 5.0, 30, 'cian', 0.08],
  // solo se ven en vertical
  [600, -180, -7, 30, 'azul', 0.14], [1150, 1240, -6, 22, 'lima', 0.10], [380, 1330, -8, 40, 'azul', 0.12],
  [920, 1600, 5.0, 46, 'violeta', 0.09],
];

const VERT_HILO = /* glsl */ `
${GLSL_FLUJO}
attribute vec3 aPrev, aNext, aColor;
attribute float aLado, aS;
attribute vec3 aInfo;
uniform vec2 uResol;
uniform float uFoco, uApertura, uPxRef;
varying float vX, vAncho, vTotal, vBrillo, vS, vZ, vCerca, vOnda, vSemilla, vDist, vFundido;
varying vec3 vColor;
void main() {
  vec3 p = flujo(position);
  mat4 m = projectionMatrix * modelViewMatrix;
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  vec4 c = projectionMatrix * mv;
  vec4 ca = m * vec4(flujo(aPrev), 1.0);
  vec4 cb = m * vec4(flujo(aNext), 1.0);
  float x1, x2, cerca;
  ca = apartar(ca, x1);
  cb = apartar(cb, x2);
  c = apartar(c, cerca);
  vec2 dir = (cb.xy / cb.w - ca.xy / ca.w) * uResol;
  dir = dir / max(length(dir), 1e-5);
  vec2 n = vec2(-dir.y, dir.x);
  float dist = -mv.z;
  float ppu = projectionMatrix[1][1] * uResol.y * 0.5 / dist;
  float ancho = aInfo.x * ppu;
  float coc = min(abs(dist - uFoco) * uApertura * ppu * (dist < uFoco ? 1.05 : 0.62), 90.0 * uPxRef);
  coc = max(coc - 1.5 * uPxRef, 0.0);
  float total = max(ancho, 1.0) + coc;
  float medio = total * 0.5 + 4.0 * max(uPxRef, 0.6);
  c.xy += n * aLado * medio * 2.0 / uResol * c.w;
  gl_Position = c;
  vX = aLado * medio;
  vAncho = ancho;
  vTotal = total;
  vBrillo = aInfo.y;
  vSemilla = aInfo.z;
  vS = aS;
  vZ = p.z;
  vDist = dist - uFoco;
  vFundido = ${GLSL_FUNDIDO};
  vColor = aColor;
  vCerca = cerca;
  vOnda = onda(c);
}
`;

const FRAG_HILO = /* glsl */ `
precision highp float;
uniform float uT, uW0, uCapa, uCrece, uPxRef, uPeriodo, uAlfa;
uniform vec4 uTinte; // color al que se enciende un hilo y cuánto
varying float vX, vAncho, vTotal, vBrillo, vS, vZ, vCerca, vOnda, vSemilla, vDist, vFundido;
varying vec3 vColor;
void main() {
  float delante = smoothstep(-0.1, 0.1, vZ);
  float peso = mix(1.0 - delante, delante, uCapa);
  if (peso < 0.004) discard;
  float x = abs(vX);
  float nucleo = max(vAncho, 1.0);
  float nitidez = nucleo / vTotal;
  float fino = (1.0 - smoothstep(nucleo * 0.5 - 0.55, nucleo * 0.5 + 0.75, x))
             + 0.16 * exp(-x * x / (nucleo * nucleo * 2.2 + 7.0 * uPxRef * uPxRef));
  float borroso = 1.0 - smoothstep(vTotal * 0.12, vTotal * 0.5 + 1.0, x);
  float a = mix(borroso * pow(nitidez, 0.62) * 0.95, fino, smoothstep(0.3, 0.8, nitidez));
  a *= clamp(vAncho, 0.42, 1.0);
  // Los velos son aire iluminado, no cintas: perfil de campana, sin canto.
  float velo = smoothstep(5.0, 9.0, vAncho / uPxRef);
  float h = x / (vTotal * 0.27);
  a = mix(a, exp(-h * h) * pow(nitidez, 0.4), velo);
  // La luz no es uniforme: tramos que se encienden y se apagan a lo largo del hilo.
  float tramo = 0.62 + 0.38 * sin(vS * (9.0 + vSemilla * 7.0) + vSemilla * 40.0 + uW0 * uT);
  float fase = fract(vS - uT / uPeriodo * (vSemilla < 0.5 ? 1.0 : 2.0) + vSemilla * 7.31);
  float pulso = exp(-pow((fase - 0.5) / 0.028, 2.0)) * step(0.55, fract(vSemilla * 13.7)) * (1.0 - velo);
  float niebla = exp(-max(vDist, 0.0) * 0.075);
  vec3 col = mix(vec3(0.05, 0.17, 0.46), vColor, 0.35 + 0.65 * niebla);
  float toque = vOnda * (1.0 - velo * 0.92);
  col = mix(col, vec3(0.74, 0.93, 1.0), clamp(pulso * 0.75 + toque * 0.65, 0.0, 1.0));
  float luz = vBrillo * tramo + pulso * 0.9 + toque * 0.85 + vCerca * 0.22 * (1.0 - velo);
  a *= luz * (0.45 + 0.55 * niebla);
  a *= smoothstep(0.0, 0.07, vS) * (1.0 - smoothstep(0.93, 1.0, vS));
  a *= smoothstep(0.0, 0.08, uCrece * 1.1 - vS);
  gl_FragColor = vec4(mix(col, uTinte.rgb, uTinte.a), a * peso * vFundido * uAlfa);
}
`;

const VERT_PUNTO = /* glsl */ `
${GLSL_FLUJO}
attribute vec3 aCentro, aColor;
attribute vec4 aInfo; // radio (mundo), intensidad, tipo (0 nodo, 1 bokeh, 2 mota), semilla
uniform vec2 uResol;
uniform float uFoco, uApertura, uPxRef;
varying vec2 vP;
varying float vR, vCoc, vInt, vTipo, vZ, vOnda, vCerca, vMedio, vSemilla, vFundido;
varying vec3 vColor;
void main() {
  vec3 base = aCentro;
  if (aInfo.z > 0.5) {
    float a = uW0 * uT + aInfo.w * 6.2831;
    base += vec3(sin(a) * 0.16, cos(a) * 0.12 + sin(a * 2.0) * 0.04, 0.0);
  }
  vec3 p = flujo(base);
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  vec4 c = projectionMatrix * mv;
  float cerca;
  c = apartar(c, cerca);
  float dist = -mv.z;
  float ppu = projectionMatrix[1][1] * uResol.y * 0.5 / dist;
  float r = aInfo.x * ppu;
  float coc = min(abs(dist - uFoco) * uApertura * ppu * 0.55, 60.0 * uPxRef);
  if (aInfo.z > 0.5 && aInfo.z < 1.5) coc = 0.0;
  if (aInfo.z > 1.5) coc *= 0.18;
  float medio = aInfo.z < 0.5 ? max((r + coc) * 1.15, r * 9.0) : (r + coc) * 1.15 + 1.5;
  vOnda = onda(c);
  c.xy += position.xy * medio * 2.0 / uResol * c.w;
  gl_Position = c;
  vP = position.xy;
  vR = r;
  vCoc = coc;
  vMedio = medio;
  vInt = aInfo.y;
  vTipo = aInfo.z;
  vSemilla = aInfo.w;
  vZ = p.z;
  vCerca = cerca;
  vFundido = ${GLSL_FUNDIDO_PUNTO};
  vColor = aColor;
}
`;

const FRAG_PUNTO = /* glsl */ `
precision highp float;
uniform float uT, uW0, uCapa, uCrece, uPxRef, uAlfa;
uniform vec4 uTinte;
varying vec2 vP;
varying float vR, vCoc, vInt, vTipo, vZ, vOnda, vCerca, vMedio, vSemilla, vFundido;
varying vec3 vColor;
void main() {
  float delante = smoothstep(-0.1, 0.1, vZ);
  float peso = mix(1.0 - delante, delante, uCapa);
  if (peso < 0.004) discard;
  float d = length(vP) * vMedio;
  float a;
  vec3 col = vColor;
  if (vTipo < 0.5) {
    float R = vR + vCoc;
    float nitidez = vR / R;
    float nucleo = 1.0 - smoothstep(R * 0.55, R + 1.0, d);
    float halo = exp(-d * d / (vR * vR * 7.0)) * 0.55 + exp(-d / (vR * 2.4)) * 0.2;
    float late = 1.0 + 0.16 * sin(uW0 * uT * 2.0 + vSemilla * 6.2831) + vOnda * 1.4 + vCerca * 0.5;
    a = (nucleo * mix(0.5, 1.0, nitidez) + halo * 0.9) * vInt * late;
    a *= 1.0 - smoothstep(0.75, 1.0, length(vP));
    col = mix(col, vec3(1.0), nucleo * nitidez * 0.62);
  } else {
    float R = vR + vCoc;
    float disco = 1.0 - smoothstep(R * (vTipo < 1.5 ? 0.45 : 0.3), R + 1.0, d);
    float borde = 0.8 + 0.2 * smoothstep(R * 0.35, R * 0.8, d);
    a = disco * borde * vInt;
    if (vTipo > 1.5) a *= 0.55 + 0.45 * sin(uW0 * uT * 3.0 + vSemilla * 40.0);
    a *= 1.0 + vOnda;
  }
  a *= smoothstep(0.15, 0.9, uCrece);
  gl_FragColor = vec4(mix(col, uTinte.rgb, uTinte.a), clamp(a, 0.0, 1.0) * peso * vFundido * uAlfa);
}
`;

function construirHaz(def, rnd, geos, nodos, calidad, punto) {
  // def.pts va en píxeles del marco; def.v3 va ya en coordenadas del mundo (hilos entre momentos).
  const guias = def.v3 || def.pts.map(([x, y, z]) => punto(x, y, z));
  const curva = new THREE.CatmullRomCurve3(guias, false, 'centripetal');
  const SEG = calidad.segmentos;
  const base = curva.getSpacedPoints(SEG);
  const marcas = def.nodos.map(([x, y, color, fuerza]) => {
    // posición del nodo: el punto del haz que cae más cerca de ese píxel
    let mejor = 0, dm = Infinity;
    for (let i = 0; i <= SEG; i++) {
      const q = punto(x, y, base[i].z);
      const d = (base[i].x - q.x) ** 2 + (base[i].y - q.y) ** 2;
      if (d < dm) { dm = d; mejor = i; }
    }
    nodos.push({ centro: base[mejor], color: C[color], radio: 0.07 * fuerza, int: Math.min(1, 0.55 + fuerza * 0.4), tipo: 0, semilla: rnd() });
    return { s: mejor / SEG, color: C[color], fuerza };
  });

  const total = Math.max(2, Math.round(def.hilos * calidad.hilos));
  const normal = new THREE.Vector3();
  const tangente = new THREE.Vector3();
  for (let h = 0; h < total; h++) {
    const guia = h === 0;
    const velo = h === 1 || (h === 2 && def.hilos > 7);
    const f1 = 0.7 + rnd() * 1.5, f2 = 2.0 + rnd() * 2.2;
    const fa1 = rnd() * 6.283, fa2 = rnd() * 6.283, fz = rnd() * 6.283;
    const amplitud = (guia ? 0.12 : 0.35 + rnd() * 0.85) * def.abre / 100;
    const sesgo = guia ? 0 : (rnd() - 0.5) * 1.1 * def.abre / 100;
    const ancho = guia ? 0.019 : velo ? 0.22 + rnd() * 0.2 : 0.006 + rnd() * rnd() * 0.01;
    const brillo = def.brillo * (guia ? 0.92 : velo ? 0.11 + rnd() * 0.06 : 0.24 + rnd() * rnd() * 0.66);
    const semilla = rnd();
    const mezcla = rnd();
    const pts = [];
    const cols = [];
    for (let i = 0; i <= SEG; i++) {
      const s = i / SEG;
      // Los hilos se juntan al pasar por un nodo: ahí es donde se relacionan.
      let junta = 1;
      let tinte = null, wt = 0;
      for (const m of marcas) {
        const d = Math.abs(s - m.s);
        junta *= THREE.MathUtils.smoothstep(d, 0.0, 0.13) * 0.93 + 0.07;
        const w = Math.exp(-((d / 0.04) ** 2)) * Math.min(1, m.fuerza);
        if (w > wt) { wt = w; tinte = m.color; }
      }
      curva.getTangentAt(Math.min(Math.max(s, 0.001), 0.999), tangente);
      normal.set(-tangente.y, tangente.x, 0).normalize();
      const o = (Math.sin(s * f1 * 6.283 + fa1) * amplitud + Math.sin(s * f2 * 6.283 + fa2) * amplitud * 0.32 + sesgo) * junta;
      const p = base[i].clone().addScaledVector(normal, o);
      p.z += Math.sin(s * f1 * 4.1 + fz) * amplitud * 0.8 * junta;
      pts.push(p);
      const m2 = 0.5 + 0.5 * Math.sin(s * 5.0 + mezcla * 6.283);
      const a = mezcla < 0.55 ? C.zafiro : C.azul;
      const b = mezcla < 0.8 ? C.azul : C.cian;
      const col = [0, 1, 2].map((k) => a[k] + (b[k] - a[k]) * m2);
      if (tinte) for (let k = 0; k < 3; k++) col[k] += (tinte[k] - col[k]) * wt * 0.8;
      cols.push(col);
    }
    const base0 = geos.position.length / 3;
    for (let i = 0; i <= SEG; i++) {
      const prev = pts[Math.max(i - 1, 0)], next = pts[Math.min(i + 1, SEG)];
      for (const lado of [-1, 1]) {
        geos.position.push(pts[i].x, pts[i].y, pts[i].z);
        geos.aPrev.push(prev.x, prev.y, prev.z);
        geos.aNext.push(next.x, next.y, next.z);
        geos.aLado.push(lado);
        geos.aS.push(i / SEG);
        geos.aInfo.push(ancho, brillo, semilla);
        geos.aColor.push(...cols[i]);
      }
    }
    for (let i = 0; i < SEG; i++) {
      const a = base0 + i * 2;
      geos.index.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
    }
  }
}

function geometriaCintas(defs, rnd, nodos, calidad, punto) {
  const g = { position: [], aPrev: [], aNext: [], aLado: [], aS: [], aInfo: [], aColor: [], index: [] };
  for (const d of defs) construirHaz(d, rnd, g, nodos, calidad, punto);
  const geo = new THREE.BufferGeometry();
  const tam = { position: 3, aPrev: 3, aNext: 3, aLado: 1, aS: 1, aInfo: 3, aColor: 3 };
  for (const [k, n] of Object.entries(tam)) geo.setAttribute(k, new THREE.Float32BufferAttribute(g[k], n));
  geo.setIndex(g.index);
  return geo;
}

function geometriaPuntos(lista) {
  const geo = new THREE.InstancedBufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  geo.setIndex([0, 1, 2, 0, 2, 3]);
  const centro = [], color = [], info = [];
  for (const n of lista) {
    centro.push(n.centro.x, n.centro.y, n.centro.z);
    color.push(...n.color);
    info.push(n.radio, n.int, n.tipo, n.semilla);
  }
  geo.setAttribute('aCentro', new THREE.InstancedBufferAttribute(new Float32Array(centro), 3));
  geo.setAttribute('aColor', new THREE.InstancedBufferAttribute(new Float32Array(color), 3));
  geo.setAttribute('aInfo', new THREE.InstancedBufferAttribute(new Float32Array(info), 4));
  geo.instanceCount = lista.length;
  return geo;
}

function material(vert, frag, uniformes, capa) {
  return new THREE.ShaderMaterial({
    vertexShader: vert,
    fragmentShader: frag,
    uniforms: { ...uniformes, uCapa: { value: capa }, uPeriodo: { value: PERIODO }, uAlfa: { value: 1 }, uTinte: { value: new THREE.Vector4(0, 0, 0, 0) } },
    transparent: true,
    depthTest: false,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
  });
}

/** Un par de materiales (detrás y delante del sujeto). Cada par tiene su opacidad (uAlfa) y su tinte (uTinte). */
export function crearMateriales(uniformes) {
  return [0, 1].map((capa) => ({
    cinta: material(VERT_HILO, FRAG_HILO, uniformes, capa),
    punto: material(VERT_PUNTO, FRAG_PUNTO, uniformes, capa),
  }));
}

/**
 * Un tejido: dos grupos que se pintan antes y después del sujeto de un momento.
 * partes: [{ haces, punto, cuando: 'siempre' | 'horizontal' | 'vertical', bokeh, motas: { n, caja } }]
 * calidad: { hilos: factor de densidad, segmentos, motas: factor }
 */
export function crearRelaciones(materiales, partes, calidad, semilla = 44) {
  const rnd = azar(semilla);
  const atras = new THREE.Group();
  const delante = new THREE.Group();
  const objetos = [];
  for (const parte of partes) {
    const punto = parte.punto || P;
    const nodos = [];
    const cintas = geometriaCintas(parte.haces, rnd, nodos, calidad, punto);
    const bokeh = (parte.bokeh || []).map(([x, y, z, r, color, int]) => ({
      centro: punto(x, y, z), color: C[color], radio: (r / 100) * ((DIST - z) / DIST), int, tipo: 1, semilla: rnd(),
    }));
    const motas = [];
    if (parte.motas) {
      const [x0, y0, w, h] = parte.motas.caja;
      for (let i = 0; i < Math.round(parte.motas.n * calidad.motas); i++) {
        const z = -2.4 + rnd() * 3;
        const calido = rnd() < 0.72;
        motas.push({
          centro: punto(x0 + rnd() * w, y0 + rnd() * h, z), color: calido ? C.ambar : C.blanco,
          radio: 0.007 + rnd() * rnd() * 0.017, int: 0.2 + rnd() * 0.5, tipo: 2, semilla: rnd(),
        });
      }
    }
    const sueltos = [...bokeh, ...motas, ...nodos];
    const puntos = sueltos.length ? geometriaPuntos(sueltos) : null;
    [atras, delante].forEach((grupo, capa) => {
      const mallas = [new THREE.Mesh(cintas, materiales[capa].cinta)];
      if (puntos) mallas.push(new THREE.Mesh(puntos, materiales[capa].punto));
      for (const m of mallas) {
        m.frustumCulled = false;
        m.renderOrder = capa ? 20 : 4;
        grupo.add(m);
        objetos.push([m, parte.cuando || 'siempre']);
      }
    });
  }
  return {
    atras,
    delante,
    ajustar(vertical) {
      for (const [m, cuando] of objetos) m.visible = cuando === 'siempre' || (cuando === 'vertical') === vertical;
    },
    liberar() {
      for (const [m] of objetos) m.geometry.dispose();
    },
  };
}
