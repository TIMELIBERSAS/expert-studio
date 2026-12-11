// El valle del ecosistema, armado con las capas 4K de los mundos: cordilleras con bruma al fondo,
// una arboleda con luces a media distancia, el lago delante y hojas desenfocadas en los bordes.
// Cada plano está a su profundidad, así que cuando la cámara se mece se separan solos.
import * as THREE from '../local/three.module.js';
import { cargarTextura, soltarTextura } from './texturas.js';
import { imagenLocal } from './imagen-local.js';
import { elegirAncho } from './capas.js';

export const VERT_PLANO = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const RUIDO = /* glsl */ `
float h21(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float ruido(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
`;

const FRAG_TIERRA = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform vec4 uImg;          // x, y, ancho y alto de la parte de la imagen que se usa, desde arriba
uniform vec3 uTinte, uSuma;
uniform float uAlfa, uCresta, uDesenfoque, uAgua, uBruma, uFoco, uT;
varying vec2 vUv;
${RUIDO}
void main() {
  vec2 q = vec2(vUv.x, 1.0 - vUv.y);
  vec2 i = uImg.xy + q * uImg.zw;
  float agua = uAgua * smoothstep(0.62, 0.78, i.y);
  i.x += sin(i.y * 380.0 - uT * 1.7) * 0.0022 * agua;
  vec2 m = abs(mod(i + 1.0, 2.0) - 1.0); // fuera de la imagen se refleja
  vec3 c = texture2D(uMapa, vec2(m.x, 1.0 - m.y), uDesenfoque + uFoco * 2.6).rgb;
  c = c * uTinte + uSuma;
  // lo alto de cada plano se pierde en el aire: así se leen las distancias
  c = mix(c, vec3(0.075, 0.175, 0.39), uBruma * (1.0 - smoothstep(0.08, 0.7, q.y)));
  c *= 1.0 - 0.4 * uFoco;
  c += (h21(gl_FragCoord.xy + fract(uT) * 53.0) - 0.5) / 170.0;
  float a = uAlfa;
  if (uCresta > 0.0) {
    // el borde de arriba sigue una cresta irregular, no una línea
    float n = ruido(vec2(q.x * 5.0 + 1.3, 2.0)) * 0.65 + ruido(vec2(q.x * 15.0, 5.0)) * 0.35;
    a *= smoothstep(0.0, uCresta, q.y - n * uCresta * 0.9);
  }
  gl_FragColor = vec4(max(c, 0.0) * a, a);
}
`;

const FRAG_BRUMA = /* glsl */ `
precision highp float;
uniform float uAlfa, uT, uSemilla;
varying vec2 vUv;
${RUIDO}
void main() {
  float banda = exp(-pow((vUv.y - 0.5) / 0.21, 2.0));
  float n = ruido(vec2(vUv.x * 4.0 - uT * 0.04 + uSemilla, vUv.y * 3.0)) * 0.62
          + ruido(vec2(vUv.x * 11.0 + uT * 0.06, vUv.y * 7.0 + uSemilla)) * 0.38;
  float a = uAlfa * banda * smoothstep(0.1, 0.95, n) * smoothstep(0.0, 0.08, vUv.x) * smoothstep(0.0, 0.08, 1.0 - vUv.x);
  gl_FragColor = vec4(vec3(0.17, 0.31, 0.58) * a, a);
}
`;

const FRAG_HOJAS = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform float uAlfa, uFoco;
varying vec2 vUv;
void main() {
  vec4 t = texture2D(uMapa, vUv, 2.4 + uFoco);
  // solo en los bordes: el centro queda limpio para explorar
  vec2 e = abs(vUv - 0.5) * 2.0;
  float a = uAlfa * smoothstep(0.6, 0.94, max(e.x, e.y * 0.97));
  gl_FragColor = vec4(t.rgb * 0.5 * a, t.a * a);
}
`;

export const PREMULTIPLICADA = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
export const CUADRO = new THREE.PlaneGeometry(1, 1);

export function plano(frag, uniforms, orden) {
  const m = new THREE.Mesh(CUADRO, new THREE.ShaderMaterial({
    vertexShader: VERT_PLANO, fragmentShader: frag, uniforms, transparent: true, depthTest: false, depthWrite: false, ...PREMULTIPLICADA,
  }));
  m.renderOrder = orden;
  m.frustumCulled = false;
  return m;
}

// Cada plano del valle. `caja`: de dónde a dónde ocupa la pantalla [izq, arriba, der, abajo], en
// pantallas; `imagen`: qué franja de la imagen usa [desde, hasta]. Dos composiciones: apaisada y vertical.
const TIERRAS = [
  {
    plano: 'lejos', z: -17, orden: 1, ancho: { '16x9': 1920, '9x16': 1080 },
    apaisado: { caja: [-0.1, -0.14, 1.1, 1.08], imagen: [0, 1] },
    vertical: { caja: [-0.12, -0.05, 1.12, 1.08], imagen: [0, 1] },
    tinte: [1.22, 1.24, 1.55], suma: [0.004, 0.018, 0.052], bruma: 0, cresta: 0, desenfoque: 0.5, agua: 0,
  },
  {
    plano: 'medio', z: -10, orden: 2, ancho: { '16x9': 1280, '9x16': 720 },
    apaisado: { caja: [-0.1, 0.38, 1.1, 1.12], imagen: [0.26, 1] },
    vertical: { caja: [-0.12, 0.43, 1.12, 1.1], imagen: [0.22, 0.86] },
    tinte: [1.2, 1.2, 1.45], suma: [0.002, 0.014, 0.045], bruma: 0.5, cresta: 0.3, desenfoque: 0.5, agua: 0,
  },
  {
    plano: 'cerca', z: -6.5, orden: 3, ancho: { '16x9': 1280, '9x16': 720 },
    apaisado: { caja: [-0.1, 0.7, 1.1, 1.12], imagen: [0.5, 1] },
    vertical: { caja: [-0.12, 0.72, 1.12, 1.12], imagen: [0.5, 1] },
    tinte: [1.15, 1.18, 1.42], suma: [0, 0.01, 0.036], bruma: 0.16, cresta: 0.32, desenfoque: 0, agua: 1,
  },
];
const BRUMAS = [
  { z: -13, orden: 1.5, apaisado: [0.2, 0.52], vertical: [0.24, 0.5], alfa: 0.42 },
  { z: -8, orden: 2.5, apaisado: [0.55, 0.82], vertical: [0.6, 0.82], alfa: 0.3 },
];

export function crearPaisaje({ grupo, mundos, anchos, paisaje, uniformes, tope }) {
  const tierras = TIERRAS.filter((d) => mundos[paisaje?.[d.plano]]).map((d) => ({
    def: d,
    url: '',
    malla: plano(FRAG_TIERRA, {
      uMapa: { value: null }, uImg: { value: new THREE.Vector4(0, 0, 1, 1) },
      uTinte: { value: new THREE.Vector3(...d.tinte) }, uSuma: { value: new THREE.Vector3(...d.suma) },
      uAlfa: { value: 0 }, uCresta: { value: d.cresta }, uDesenfoque: { value: d.desenfoque },
      uAgua: { value: d.agua }, uBruma: { value: d.bruma }, uFoco: { value: 0 }, uT: uniformes.uT,
    }, d.orden),
  }));
  const brumas = BRUMAS.map((d, i) => ({ def: d, malla: plano(FRAG_BRUMA, { uAlfa: { value: 0 }, uSemilla: { value: i * 7.3 }, uT: uniformes.uT }, d.orden) }));
  const hojas = mundos[paisaje?.hojas] ? { url: '', malla: plano(FRAG_HOJAS, { uMapa: { value: null }, uAlfa: { value: 0 }, uFoco: { value: 0 } }, 28) } : null;
  for (const o of [...tierras, ...brumas, ...(hojas ? [hojas] : [])]) {
    o.malla.visible = false;
    grupo.add(o.malla);
  }
  let vertical = false;

  /** Coloca cada plano para que, con la cámara en reposo, ocupe exactamente su caja de la pantalla. */
  function ajustar({ ancho, alto, aMundo, escalaEn }) {
    vertical = ancho / alto < 1.05;
    const poner = (malla, [x0, y0, x1, y1], z) => {
      const w = (x1 - x0) * ancho;
      const h = (y1 - y0) * alto;
      malla.position.copy(aMundo((x0 + x1) / 2 * ancho, (y0 + y1) / 2 * alto, z));
      malla.scale.set(w * escalaEn(z), h * escalaEn(z), 1);
      return w / h;
    };
    const asp = vertical ? 9 / 16 : 16 / 9;
    for (const t of tierras) {
      const c = vertical ? t.def.vertical : t.def.apaisado;
      const proporcion = poner(t.malla, c.caja, t.def.z);
      // la imagen cubre su caja sin deformarse: sobra por los lados o por abajo
      let du = 1;
      let dv = c.imagen[1] - c.imagen[0];
      const suya = asp / dv;
      if (proporcion < suya) du = proporcion / suya;
      else dv *= suya / proporcion;
      t.malla.material.uniforms.uImg.value.set((1 - du) / 2, c.imagen[0], du, dv);
    }
    for (const b of brumas) {
      const [a, z] = vertical ? b.def.vertical : b.def.apaisado;
      poner(b.malla, [-0.12, a, 1.12, z], b.def.z);
      b.malla.visible = true;
    }
    if (hojas) poner(hojas.malla, [-0.05, -0.05, 1.05, 1.05], 2.2);
  }

  function traer(objeto, mundo, capa, necesario) {
    const formato = vertical ? '9x16' : '16x9';
    const ancho = elegirAncho(anchos[formato], necesario[formato], tope);
    const url = imagenLocal(`${mundos[mundo].carpeta}/${capa}-${formato}-${ancho}.webp`);
    if (objeto.url === url) return;
    objeto.url = url;
    cargarTextura(url, { conAlfa: capa === 'frente' }).then((tex) => {
      if (objeto.url !== url) { soltarTextura(tex); return; }
      soltarTextura(objeto.malla.material.uniforms.uMapa.value);
      objeto.malla.material.uniforms.uMapa.value = tex;
      objeto.malla.visible = true;
    }).catch(() => console.warn(`Falta la imagen ${url}`));
  }

  function cargar() {
    for (const t of tierras) traer(t, paisaje[t.def.plano], 'fondo', t.def.ancho);
    if (hojas) traer(hojas, paisaje.hojas, 'frente', { '16x9': 1280, '9x16': 720 });
  }

  /** foco: cuánto está abierto un mundo; entonces el valle se oscurece y se desenfoca. */
  function actualizar({ presencia, foco }) {
    for (const t of tierras) {
      t.malla.material.uniforms.uAlfa.value = presencia;
      t.malla.material.uniforms.uFoco.value = foco;
    }
    for (const b of brumas) b.malla.material.uniforms.uAlfa.value = presencia * b.def.alfa * (1 - 0.6 * foco);
    if (hojas) {
      hojas.malla.material.uniforms.uAlfa.value = presencia ** 3; // las hojas, solo al llegar
      hojas.malla.material.uniforms.uFoco.value = foco;
    }
  }

  return { ajustar, cargar, actualizar };
}
