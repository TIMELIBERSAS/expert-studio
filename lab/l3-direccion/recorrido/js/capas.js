// Las imágenes de un momento: fondo (opaco), sujeto y frente (con alfa), más el aire calculado
// cuando todavía no hay fondo. La cámara avanza: lo cercano crece y se va antes que lo lejano,
// y el momento siguiente aparece a través de la bruma.
import * as THREE from '../local/three.module.js';
import { DIST, MARCO } from './comun.js';
import { imagenLocal } from './imagen-local.js';

const PROFUNDIDAD = { fondo: -12, sujeto: 0, frente: 2.6 };

const VERT = /* glsl */ `
uniform vec2 uMarco, uDesplaza;
uniform float uZ, uDist, uEscala, uMargen;
varying vec2 vUv;
void main() {
  vec2 uvq = position.xy * (1.0 + 2.0 * uMargen) + 0.5;
  vUv = uvq;
  vec2 w = (uvq - 0.5) * uMarco / 100.0 * uEscala + uDesplaza;
  float k = (uDist - uZ) / uDist;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(w * k, uZ, 1.0);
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

const FRAG_FONDO = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform vec2 uResol;
uniform float uAspecto, uRevela, uTiene, uCielo, uT, uW0, uAparece;
varying vec2 vUv;
${RUIDO}
float mancha(vec2 c, vec2 r) { vec2 d = (vUv - c) / r; return exp(-dot(d, d)); }
// El momento nuevo entra por jirones de niebla, del centro hacia fuera.
float revelado() {
  if (uRevela > 0.999) return 1.0;
  vec2 p = gl_FragCoord.xy / uResol;
  vec2 d = p - vec2(0.5, 0.55);
  d.x *= uAspecto;
  float umbral = clamp(brumaR(p * vec2(uAspecto, 1.0) * 3.1) * 0.62 + length(d) * 0.34, 0.0, 1.0);
  return smoothstep(umbral, umbral + 0.38, uRevela * 1.38);
}
void main() {
  float a = uW0 * uT;
  vec2 deriva = vec2(cos(a), sin(a)) * 0.35;
  float n = brumaR(vUv * vec2(6.4, 3.6) + deriva) - 0.5;
  vec3 c;
  if (uTiene > 0.5) {
    // fuera del marco se refleja y se oscurece, para cualquier proporción de pantalla
    c = texture2D(uMapa, abs(mod(vUv + 1.0, 2.0) - 1.0)).rgb;
    vec2 fuera = max(abs(vUv - 0.5) - 0.5, 0.0);
    c *= 1.0 - smoothstep(0.0, 0.9, length(fuera)) * 0.55;
    c *= mix(vec3(1.0), vec3(0.88, 0.88, 0.9) - 0.16 * smoothstep(0.55, 1.0, vUv.y), uCielo);
    c *= 1.0 + n * 0.16;
  } else {
    c = vec3(0.011, 0.047, 0.115);
    c += vec3(0.010, 0.085, 0.200) * mancha(vec2(0.32, 0.42), vec2(0.40, 0.30));
    c += vec3(0.006, 0.070, 0.165) * mancha(vec2(0.78, 0.40), vec2(0.30, 0.28));
    c += vec3(0.020, 0.060, 0.120) * mancha(vec2(0.62, 0.70), vec2(0.22, 0.20));
    float n2 = brumaR(vUv * vec2(2.7, 3.4) - deriva * 0.6 + 3.7) - 0.5;
    c *= 1.0 + n * 0.28 + n2 * 0.45;
    c *= 0.86;
  }
  c += (h21(gl_FragCoord.xy + fract(uT) * 61.0) - 0.5) / 160.0;
  float r = revelado();
  c = mix(c, vec3(0.035, 0.125, 0.30), r * (1.0 - r) * 2.0);
  gl_FragColor = vec4(max(c, 0.0) * uAparece, r);
}
`;

const FRAG_RECORTE = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform float uAlfa;
varying vec2 vUv;
void main() {
  vec4 t = texture2D(uMapa, vUv);
  vec2 e = smoothstep(vec2(0.0), vec2(0.035), vUv) * smoothstep(vec2(0.0), vec2(0.035), 1.0 - vUv);
  gl_FragColor = t * (uAlfa * e.x * e.y);
}
`;

// Luz volumétrica barata de la apertura: rayos por ruido angular y dos resplandores.
const FRAG_LUZ = /* glsl */ `
precision highp float;
uniform float uT, uW0, uAlfa;
uniform vec2 uIris;
varying vec2 vUv;
${RUIDO}
vec2 px;
float mancha(vec2 c, vec2 r) { vec2 d = (px - c) / r; return exp(-dot(d, d)); }
void main() {
  px = vec2(vUv.x * 1672.0, (1.0 - vUv.y) * 941.0);
  float a = uW0 * uT;
  vec2 d = px - vec2(1640.0 + uIris.x * 90.0, -190.0 - uIris.y * 40.0);
  float ang = atan(d.y, d.x);
  float dist = length(d);
  float rayos = pow(ruido(vec2(ang * 17.0 + cos(a) * 0.7, 1.3 + sin(a) * 0.5)), 3.0) * 0.8
              + pow(ruido(vec2(ang * 41.0 - sin(a) * 0.9, 8.1)), 4.0) * 0.5;
  rayos *= smoothstep(120.0, 520.0, dist) * exp(-dist / 780.0);
  vec3 c = vec3(0.42, 0.52, 0.95) * rayos * 0.12;
  c += vec3(0.30, 0.17, 0.20) * mancha(vec2(1330.0, 215.0), vec2(250.0, 150.0)) * 0.28;
  c += vec3(0.05, 0.20, 0.55) * mancha(vec2(690.0, 400.0), vec2(300.0, 250.0)) * 0.15;
  c += vec3(0.20, 0.13, 0.36) * mancha(vec2(520.0, 250.0), vec2(120.0, 160.0)) * 0.18;
  gl_FragColor = vec4(c * uAlfa, 1.0);
}
`;

const suave = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };

/** De los tamaños que existen, el menor que alcanza para lo que se va a ver, sin pasar del tope. */
export function elegirAncho(anchos, necesario, tope) {
  const orden = [...anchos].sort((a, b) => a - b);
  const posibles = orden.filter((a) => a <= tope);
  const lista = posibles.length ? posibles : orden.slice(0, 1);
  return lista.find((a) => a >= necesario * 0.88) ?? lista[lista.length - 1];
}

function malla(frag, uniformes, propios, z, margen, orden, mezcla) {
  const mat = new THREE.ShaderMaterial({
    vertexShader: VERT,
    fragmentShader: frag,
    uniforms: {
      uT: uniformes.uT, uW0: uniformes.uW0, uResol: uniformes.uResol, uAspecto: uniformes.uAspecto,
      uMarco: { value: new THREE.Vector2(1672, 941) }, uDesplaza: { value: new THREE.Vector2() },
      uZ: { value: z }, uDist: { value: DIST }, uEscala: { value: 1 }, uMargen: { value: margen },
      ...propios,
    },
    transparent: true,
    depthTest: false,
    depthWrite: false,
    ...mezcla,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
  m.renderOrder = orden;
  m.frustumCulled = false;
  return m;
}

const PREMULTIPLICADA = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };

export function crearMomento(def, indice, uniformes) {
  const grupo = new THREE.Group();
  const fondo = malla(FRAG_FONDO, uniformes, {
    uMapa: { value: null }, uTiene: { value: 0 }, uRevela: { value: 1 }, uAparece: { value: 1 },
    uCielo: { value: def.ave ? 1 : 0 },
  }, PROFUNDIDAD.fondo, 1.4, indice * 0.01, { blending: THREE.NormalBlending });
  const sujeto = malla(FRAG_RECORTE, uniformes, { uMapa: { value: null }, uAlfa: { value: 1 } }, PROFUNDIDAD.sujeto, 0, 13 + indice * 0.01, PREMULTIPLICADA);
  const frente = malla(FRAG_RECORTE, uniformes, { uMapa: { value: null }, uAlfa: { value: 1 } }, PROFUNDIDAD.frente, 0, 30 + indice * 0.01, PREMULTIPLICADA);
  const mallas = { fondo, sujeto, frente };
  sujeto.visible = frente.visible = false;
  grupo.add(fondo, sujeto, frente);

  let luz = null;
  if (def.ave) {
    luz = malla(FRAG_LUZ, uniformes, { uAlfa: { value: 1 }, uIris: { value: new THREE.Vector2() } }, -3.5, 0.5, 2, { blending: THREE.AdditiveBlending });
    grupo.add(luz);
  }

  const cargador = new THREE.TextureLoader();
  const puestas = { fondo: '', sujeto: '', frente: '' };
  let formatoActual = '16x9';

  /** Qué formato de imagen toca: el vertical si existe; si no, el horizontal recompuesto por la cámara. */
  function formatoDe(vertical) {
    return vertical && def.capas['9x16'] ? '9x16' : '16x9';
  }

  function cargar(vertical, escalaPx, tope) {
    formatoActual = formatoDe(vertical);
    const capas = def.capas[formatoActual] || {};
    const marco = MARCO[formatoActual];
    for (const m of [fondo, sujeto, frente]) m.material.uniforms.uMarco.value.set(marco.w, marco.h);
    const tareas = [];
    for (const [nombre, m] of Object.entries(mallas)) {
      const c = capas[nombre];
      if (!c) { quitar(nombre); continue; }
      // 4K solo donde se nota: el fondo va desenfocado y el frente casi siempre también
      const detalle = nombre === 'sujeto' ? 1 : nombre === 'frente' ? 0.65 : 0.5;
      const topeVertical = formatoActual === '9x16' ? Math.round(tope * 9 / 16) : tope;
      const ancho = elegirAncho(c.anchos, marco.w * escalaPx * detalle, topeVertical);
      const url = imagenLocal(`${c.ruta}-${ancho}.webp`);
      if (puestas[nombre] === url) continue;
      puestas[nombre] = url;
      tareas.push(cargador.loadAsync(url).then((tex) => {
        if (puestas[nombre] !== url) { tex.dispose(); return; }
        if (nombre !== 'fondo') tex.premultiplyAlpha = true;
        tex.anisotropy = 4;
        tex.needsUpdate = true;
        m.material.uniforms.uMapa.value?.dispose();
        m.material.uniforms.uMapa.value = tex;
        if (nombre === 'fondo') m.material.uniforms.uTiene.value = 1;
        else m.visible = true;
      }).catch(() => {
        // sin la imagen se ve el aire calculado; el aviso queda en la consola
        console.warn(`Falta la capa ${url}`);
      }));
    }
    return Promise.all(tareas);
  }

  function quitar(nombre) {
    const m = mallas[nombre];
    m.material.uniforms.uMapa.value?.dispose();
    m.material.uniforms.uMapa.value = null;
    if (nombre === 'fondo') m.material.uniforms.uTiene.value = 0;
    else m.visible = false;
    puestas[nombre] = '';
  }

  /** d = cuánto ha pasado la cámara de este momento: -1 todavía no llega, 0 está en él, 1 ya se fue. */
  function actualizar(d, aparece, iris, fase) {
    const entra = Math.min(Math.max(d + 1, 0), 1);
    const sale = Math.max(d, 0);
    fondo.material.uniforms.uRevela.value = indice === 0 ? 1 : suave(0.28, 0.82, entra);
    fondo.material.uniforms.uAparece.value = indice === 0 ? aparece : 1;
    fondo.material.uniforms.uEscala.value = 1.1 + 0.09 * d;

    // Primero se va un lugar y después llega el otro: dos sujetos a la vez parecen una doble foto.
    // En medio quedan la bruma y los hilos, que es el viaje.
    sujeto.material.uniforms.uEscala.value = d < 0 ? 1 + 0.16 * d : 1 + 0.2 * d + 1.1 * d * d;
    sujeto.material.uniforms.uAlfa.value = d < 0 ? suave(0.58, 0.97, entra) : 1 - suave(0.06, 0.46, sale);
    // Un ave entregada como una sola imagen no aletea, pero al menos se sostiene en el aire.
    if (def.respira) sujeto.material.uniforms.uDesplaza.value.set(0.03 * Math.sin(fase + 2), 0.065 * Math.sin(fase * 4 + 2.2) + 0.04 * Math.sin(fase));

    frente.material.uniforms.uEscala.value = d < 0 ? 1 + 0.18 * d : Math.exp(1.9 * d);
    frente.material.uniforms.uAlfa.value = d < 0 ? suave(0.7, 1, entra) : 1 - suave(0.06, 0.4, sale);

    if (luz) {
      luz.material.uniforms.uAlfa.value = aparece * (1 - suave(0.08, 0.6, sale));
      luz.material.uniforms.uIris.value.copy(iris);
    }
  }

  return { grupo, cargar, liberar: () => Object.keys(mallas).forEach(quitar), actualizar, formatoDe };
}
