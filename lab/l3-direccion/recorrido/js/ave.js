// El ave del híbrido: tres capas prerenderizadas (ala lejana, cuerpo, ala cercana) con vida
// calculada en vivo: respira, mueve la cabeza y la cola, aletea contenida por deformación de malla,
// y su contraluz y su iridiscencia responden al puntero. Al seguir el recorrido, despega y se va.
import * as THREE from '../local/three.module.js';
import { DIST } from './comun.js';
import { imagenLocal } from './imagen-local.js';

// Posición de cada recorte dentro de la referencia (la escribe herramientas/capas.py).
const CAPAS = [
  { archivo: 'ala_lejos.webp', rect: [742, 14, 406, 354], parte: 2, z: -0.45, malla: [44, 40], relieve: 0.0, orden: 10 },
  { archivo: 'cuerpo.webp', rect: [256, 82, 1033, 831], parte: 0, z: 0.0, malla: [104, 84], relieve: 0.55, orden: 11 },
  { archivo: 'ala_cerca.webp', rect: [787, 9, 838, 542], parte: 1, z: 0.16, malla: [100, 66], relieve: 0.12, orden: 12 },
];

const VERT = /* glsl */ `
uniform sampler2D uMapa;
uniform vec4 uRect;
uniform float uParte, uT, uW0, uAlza, uVida, uZ, uRelieve, uDist, uEscala;
uniform vec2 uMueve;
varying vec2 vUv;
varying vec2 vPx;

vec2 girar(vec2 p, vec2 c, float a) {
  vec2 d = p - c;
  float s = sin(a), k = cos(a);
  return c + vec2(k * d.x - s * d.y, s * d.x + k * d.y);
}
// Golpe de ala: bajada más rápida que subida.
float golpe(float f) { return sin(f) + 0.2 * sin(2.0 * f - 0.5); }

void main() {
  vUv = uv;
  vec2 p = uRect.xy + vec2(uv.x, 1.0 - uv.y) * uRect.zw;
  vPx = p;
  float a = uW0 * uT;
  float z = uZ + textureLod(uMapa, uv, 5.0).a * uRelieve;

  if (uParte > 0.5 && uParte < 1.5) {
    vec2 S = vec2(895.0, 372.0);
    vec2 u = vec2(0.9097, -0.4152);
    float s = dot(p - S, u);
    float w = smoothstep(20.0, 470.0, s);
    float f = 4.0 * a - max(s, 0.0) * 0.0019;
    float g = golpe(f) * uVida;
    // acortamiento de perspectiva cuando el ala gira hacia cámara
    float corto = 0.055 * w * (0.5 - 0.5 * cos(f)) * uVida;
    p -= u * s * corto;
    // las puntas de las remeras tiemblan apenas, como plumas sueltas en el aire
    vec2 n = vec2(0.4152, 0.9097);
    float t = dot(p - S, n);
    p += n * sin(20.0 * a - s * 0.035 + t * 0.05) * 1.3 * w * smoothstep(30.0, 150.0, t) * uVida;
    p = girar(p, S, -(uAlza * smoothstep(0.0, 260.0, s) + 0.088 * g * w));
    z += w * (g * 0.38 + 0.15);
  } else if (uParte > 1.5) {
    vec2 S = vec2(868.0, 300.0);
    vec2 u = vec2(0.589, -0.808);
    float s = dot(p - S, u);
    float w = smoothstep(0.0, 250.0, s);
    float f = 4.0 * a - max(s, 0.0) * 0.003 + 0.45;
    float g = golpe(f) * uVida;
    p -= u * s * 0.07 * w * (0.5 - 0.5 * cos(f)) * uVida;
    p = girar(p, S, -(uAlza * 0.45 * w + 0.12 * g * w));
    z -= w * (0.25 + g * 0.3);
  } else {
    // cabeza: micro giro alrededor del cuello
    float wc = (1.0 - smoothstep(245.0, 365.0, p.y)) * (1.0 - smoothstep(770.0, 870.0, p.x));
    p = girar(p, vec2(752.0, 325.0), (0.019 * sin(a + 0.6) + 0.006 * sin(3.0 * a + 2.0)) * wc * uVida);
    // cola: acompaña el golpe de ala con retraso
    float wt = smoothstep(570.0, 800.0, p.y) * smoothstep(870.0, 960.0, p.x);
    p = girar(p, vec2(955.0, 550.0), 0.028 * sin(4.0 * a - 1.9) * wt * uVida);
  }

  // respiración, común a las tres capas para que no se separen
  vec2 q = p - vec2(735.0, 450.0);
  p += q * 0.017 * sin(3.0 * a) * exp(-dot(q, q) / 26000.0) * uVida;
  // suspensión: el cuerpo compensa cada batida
  p.y += (6.5 * sin(4.0 * a + 2.2) + 4.0 * sin(a)) * uVida;
  p.x += 3.5 * sin(a + 2.0) * uVida;

  float k = (uDist - z) / uDist;
  vec3 mundo = vec3((vec2(p.x - 836.0, 470.5 - p.y) / 100.0 * uEscala + uMueve) * k, z);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(mundo, 1.0);
}
`;

const FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform vec2 uTexel, uLuz, uIris;
uniform float uT, uW0, uAparece, uOndaLuz, uParte;
varying vec2 vUv;
varying vec2 vPx;

vec3 tono(vec3 c, float a) {
  const vec3 k = vec3(0.57735);
  float co = cos(a);
  return c * co + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - co);
}
float mancha(vec2 c, vec2 r) { vec2 d = (vPx - c) / r; return exp(-dot(d, d)); }

void main() {
  vec4 t = texture2D(uMapa, vUv);
  if (t.a < 0.004) discard;
  vec3 c = t.rgb / t.a;

  // Iridiscencia de gorguera y coronilla: el color cambia con el ángulo desde el que se mira.
  if (uParte < 0.5) {
    float m = clamp(mancha(vec2(660.0, 285.0), vec2(95.0, 115.0)) + mancha(vec2(655.0, 148.0), vec2(105.0, 42.0))
            + 0.75 * mancha(vec2(745.0, 385.0), vec2(100.0, 100.0)), 0.0, 1.0);
    float sat = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
    m *= smoothstep(0.16, 0.5, sat);
    float banda = sin(vPx.x * 0.021 + vPx.y * 0.013 - uIris.x * 3.2 + uIris.y * 1.7 - uW0 * uT);
    c = tono(c, m * (uIris.x * 0.28 + banda * 0.17));
    c *= 1.0 + m * 0.2 * smoothstep(0.35, 1.0, banda);
  }

  // Contraluz y envolvente de luz: el canto toma el color del ambiente, así deja de verse pegado.
  float difuso = textureLod(uMapa, vUv, 3.6).a;
  float canto = t.a * (1.0 - smoothstep(0.42, 0.96, difuso));
  vec2 e = uTexel * 9.0;
  vec2 g = vec2(textureLod(uMapa, vUv + vec2(e.x, 0.0), 3.0).a - textureLod(uMapa, vUv - vec2(e.x, 0.0), 3.0).a,
                textureLod(uMapa, vUv + vec2(0.0, e.y), 3.0).a - textureLod(uMapa, vUv - vec2(0.0, e.y), 3.0).a);
  vec2 normal = -g / max(length(g), 1e-4);
  float calido = pow(max(dot(normal, uLuz), 0.0), 1.5);
  float frio = max(dot(normal, vec2(-0.72, -0.69)), 0.0);
  c += canto * (vec3(1.0, 0.64, 0.46) * calido * (0.3 + uOndaLuz * 0.3) + vec3(0.16, 0.42, 1.0) * frio * 0.24);
  // un paso mínimo del azul del aire por encima de los bordes
  c = mix(c, vec3(0.06, 0.2, 0.46), canto * 0.12);

  gl_FragColor = vec4(c * t.a, t.a) * uAparece;
}
`;

export function crearAve(uniformes, base) {
  const grupo = new THREE.Group();
  const comunes = {
    uAlza: { value: 0 },
    uVida: { value: 1 },
    uLuz: { value: new THREE.Vector2(0.82, 0.57) },
    uIris: { value: new THREE.Vector2(0, 0) },
    uAparece: { value: 1 },
    uOndaLuz: { value: 0 },
    uEscala: { value: 1 },
    uMueve: { value: new THREE.Vector2(0, 0) },
  };
  let promesa = null;

  function cargar() {
    if (promesa) return promesa;
    const cargador = new THREE.TextureLoader();
    promesa = Promise.all(CAPAS.map((capa) => cargador.loadAsync(imagenLocal(`${base}/${capa.archivo}`)).then((tex) => {
      tex.premultiplyAlpha = true;
      tex.anisotropy = 4;
      tex.needsUpdate = true;
      const geo = new THREE.PlaneGeometry(1, 1, capa.malla[0], capa.malla[1]);
      const mat = new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG,
        uniforms: {
          ...comunes,
          uT: uniformes.uT,
          uW0: uniformes.uW0,
          uMapa: { value: tex },
          uRect: { value: new THREE.Vector4(...capa.rect) },
          uTexel: { value: new THREE.Vector2(1 / capa.rect[2], 1 / capa.rect[3]) },
          uParte: { value: capa.parte },
          uZ: { value: capa.z },
          uRelieve: { value: capa.relieve },
          uDist: { value: DIST },
        },
        transparent: true,
        depthTest: false,
        depthWrite: false,
        blending: THREE.CustomBlending,
        blendSrc: THREE.OneFactor,
        blendDst: THREE.OneMinusSrcAlphaFactor,
      });
      const malla = new THREE.Mesh(geo, mat);
      malla.renderOrder = capa.orden;
      malla.frustumCulled = false;
      grupo.add(malla);
    })));
    return promesa;
  }

  return { grupo, cargar, u: comunes };
}
