// Aire de la escena: fondo (placa prerenderizada o calculado), bruma, resplandores y
// una luz volumétrica barata (rayos por ruido angular en un solo plano aditivo).
import * as THREE from '../local/three.module.js';
import { DIST } from './comun.js';

const VERT = /* glsl */ `
varying vec2 vRef;
uniform float uZ, uDist;
void main() {
  // la malla se define en píxeles de la referencia y se lleva a su profundidad
  vRef = position.xy;
  float k = (uDist - uZ) / uDist;
  vec3 w = vec3((position.x - 836.0) / 100.0 * k, (470.5 - position.y) / 100.0 * k, uZ);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(w, 1.0);
}
`;

const RUIDO = /* glsl */ `
float h21(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float ruido(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
float brumaR(vec2 p) { return ruido(p) * 0.62 + ruido(p * 2.13 + 7.1) * 0.38; }
`;

const FRAG_PLACA = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform float uT, uW0, uAparece;
varying vec2 vRef;
${RUIDO}
void main() {
  vec2 uv = vec2(vRef.x / 1672.0, 1.0 - vRef.y / 941.0);
  // fuera del marco original se refleja y se oscurece
  vec2 m = abs(mod(uv + 1.0, 2.0) - 1.0);
  vec3 c = texture2D(uMapa, m).rgb;
  vec2 fuera = max(abs(uv - 0.5) - 0.5, 0.0);
  c *= 1.0 - smoothstep(0.0, 0.9, length(fuera)) * 0.55;
  // la referencia es más profunda que la placa rellenada: arriba cae hacia la tinta
  c *= vec3(0.88, 0.88, 0.9) - 0.16 * smoothstep(0.55, 1.0, uv.y);
  float a = uW0 * uT;
  vec2 deriva = vec2(cos(a), sin(a)) * 0.35;
  float n = brumaR(vRef / 260.0 + deriva) - 0.5;
  c *= 1.0 + n * 0.22;
  c += vec3(0.004, 0.016, 0.044) * max(n, 0.0);
  c += (h21(gl_FragCoord.xy + fract(uT) * 61.0) - 0.5) / 170.0;
  gl_FragColor = vec4(c * uAparece, 1.0);
}
`;

const FRAG_CALCULADO = /* glsl */ `
precision highp float;
uniform float uT, uW0, uAparece;
varying vec2 vRef;
${RUIDO}
float mancha(vec2 c, vec2 r) { vec2 d = (vRef - c) / r; return exp(-dot(d, d)); }
void main() {
  float a = uW0 * uT;
  vec2 deriva = vec2(cos(a), sin(a)) * 0.35;
  vec3 c = vec3(0.012, 0.052, 0.125);
  c += vec3(0.010, 0.085, 0.190) * mancha(vec2(520.0, 600.0), vec2(620.0, 360.0));
  c += vec3(0.008, 0.070, 0.170) * mancha(vec2(1280.0, 620.0), vec2(520.0, 330.0));
  c += vec3(0.020, 0.060, 0.120) * mancha(vec2(330.0, 250.0), vec2(300.0, 220.0));
  c *= 1.0 - 0.55 * mancha(vec2(80.0, 40.0), vec2(420.0, 260.0));
  c *= 1.0 - 0.45 * mancha(vec2(1672.0, 40.0), vec2(380.0, 260.0));
  c *= 1.0 - 0.35 * mancha(vec2(850.0, 1000.0), vec2(700.0, 180.0));
  float n = brumaR(vRef / 230.0 + deriva) - 0.5;
  float n2 = brumaR(vRef / vec2(620.0, 260.0) - deriva * 0.6 + 3.7) - 0.5;
  c *= 1.0 + n * 0.28 + n2 * 0.42;
  c *= 0.82;
  c += (h21(gl_FragCoord.xy + fract(uT) * 61.0) - 0.5) / 150.0;
  gl_FragColor = vec4(max(c, 0.0) * uAparece, 1.0);
}
`;

const FRAG_LUZ = /* glsl */ `
precision highp float;
uniform float uT, uW0, uAparece;
uniform vec2 uIris;
varying vec2 vRef;
${RUIDO}
float mancha(vec2 c, vec2 r) { vec2 d = (vRef - c) / r; return exp(-dot(d, d)); }
void main() {
  float a = uW0 * uT;
  vec2 fuente = vec2(1640.0 + uIris.x * 90.0, -190.0 - uIris.y * 40.0);
  vec2 d = vRef - fuente;
  float ang = atan(d.y, d.x);
  float dist = length(d);
  float r1 = ruido(vec2(ang * 17.0 + cos(a) * 0.7, 1.3 + sin(a) * 0.5));
  float r2 = ruido(vec2(ang * 41.0 - sin(a) * 0.9, 8.1));
  float rayos = pow(r1, 3.0) * 0.8 + pow(r2, 4.0) * 0.5;
  rayos *= smoothstep(120.0, 520.0, dist) * exp(-dist / 780.0);
  vec3 c = vec3(0.42, 0.52, 0.95) * rayos * 0.12;
  // resplandor cálido detrás de las remeras y frío detrás del pecho
  c += vec3(0.30, 0.17, 0.20) * mancha(vec2(1330.0, 215.0), vec2(250.0, 150.0)) * 0.28;
  c += vec3(0.05, 0.20, 0.55) * mancha(vec2(690.0, 400.0), vec2(300.0, 250.0)) * 0.15;
  c += vec3(0.20, 0.13, 0.36) * mancha(vec2(520.0, 250.0), vec2(120.0, 160.0)) * 0.18;
  c *= uAparece;
  gl_FragColor = vec4(c, 1.0);
}
`;

function plano(z, frag, uniformes, extra, mezcla) {
  // cubre de sobra el encuadre horizontal y el vertical
  const x0 = -1500, x1 = 3200, y0 = -1500, y1 = 2500;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([x0, y0, 0, x1, y0, 0, x1, y1, 0, x0, y1, 0], 3));
  geo.setIndex([0, 1, 2, 0, 2, 3]);
  const mat = new THREE.ShaderMaterial({
    vertexShader: VERT,
    fragmentShader: frag,
    uniforms: { uT: uniformes.uT, uW0: uniformes.uW0, uZ: { value: z }, uDist: { value: DIST }, uAparece: { value: 1 }, ...extra },
    depthTest: false,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: mezcla,
    transparent: mezcla !== THREE.NoBlending,
  });
  const m = new THREE.Mesh(geo, mat);
  m.frustumCulled = false;
  return m;
}

export function crearAmbiente(uniformes, base = 'local/') {
  const grupo = new THREE.Group();
  const mapa = { value: null };
  const placa = plano(-12, FRAG_PLACA, uniformes, { uMapa: mapa }, THREE.NoBlending);
  const calculado = plano(-12, FRAG_CALCULADO, uniformes, {}, THREE.NoBlending);
  const iris = { value: new THREE.Vector2() };
  const luz = plano(-3.5, FRAG_LUZ, uniformes, { uIris: iris }, THREE.AdditiveBlending);
  placa.renderOrder = 0;
  calculado.renderOrder = 0;
  luz.renderOrder = 2;
  grupo.add(placa, calculado, luz);
  let promesa = null;
  return {
    grupo,
    iris: iris.value,
    cargarPlaca() {
      promesa ||= new THREE.TextureLoader().loadAsync(base + 'fondo.webp').then((t) => { mapa.value = t; });
      return promesa;
    },
    usarPlaca(si) {
      placa.visible = si;
      calculado.visible = !si;
    },
  };
}
