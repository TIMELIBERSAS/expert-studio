// «La cúpula se abre hasta llenar la pantalla» (ES-0049): una ventana con la forma de la cúpula crece
// hasta ser toda la pantalla y dentro está el lugar, con fondo, sujeto y frente a distinta velocidad.
// p va de 0 (es la cúpula) a 1 (toda la pantalla); lo marca la cámara.
import * as THREE from '../local/three.module.js';
import { cargarTextura, soltarTextura } from './texturas.js';
import { imagenLocal } from './imagen-local.js';
import { elegirAncho } from './capas.js';
import { PREMULTIPLICADA } from './paisaje.js';

const VERT = /* glsl */ `
void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }
`;

const FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uFondo, uSujeto, uFrente;
uniform vec2 uResol, uPantalla, uMira, uCentro, uMedio, uImgCentro, uImgTam;
uniform float uAbre, uAlfa, uHayFrente, uFundido;
// distancia al borde de la ventana (px): arco de cúpula al empezar, rectángulo al terminar
float ventana(vec2 p) {
  vec2 q = p - uCentro;
  float k = 1.0 - uAbre;
  float rx = uMedio.x * k;
  float ry = uMedio.y * 1.32 * k;
  if (ry > 1.0 && q.y < -uMedio.y + ry) {
    vec2 e = vec2(max(abs(q.x) - (uMedio.x - rx), 0.0) / max(rx, 1.0), (-uMedio.y + ry - q.y) / ry);
    return max((length(e) - 1.0) * min(rx, ry), abs(q.x) - uMedio.x);
  }
  float r = uMedio.y * 0.17 * k;
  vec2 d = abs(q) - uMedio + r;
  return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r;
}
void main() {
  vec2 px = vec2(gl_FragCoord.x / uResol.x, 1.0 - gl_FragCoord.y / uResol.y) * uPantalla;
  float d = ventana(px);
  float dentro = 1.0 - smoothstep(-1.0, 1.0, d);
  if (dentro < 0.002) discard;
  vec2 i = (px - uImgCentro) / uImgTam + 0.5;
  vec2 uv = vec2(i.x, 1.0 - i.y);
  vec3 c = texture2D(uFondo, uv + uMira * vec2(0.007, 0.004)).rgb;
  vec4 s = texture2D(uSujeto, uv - uMira * vec2(0.003, 0.002));
  c = s.rgb + c * (1.0 - s.a);
  if (uHayFrente > 0.5) {
    vec4 f = texture2D(uFrente, (uv - 0.5) / 1.035 + 0.5 - uMira * vec2(0.014, 0.008));
    c = f.rgb + c * (1.0 - f.a);
  }
  // en vertical la imagen sube: por abajo se funde a oscuro detrás de la ficha
  c = mix(c, vec3(0.010, 0.030, 0.080), uFundido * smoothstep(0.84, 0.995, i.y));
  // canto de luz mientras todavía es una cúpula
  c += vec3(0.55, 0.72, 1.0) * exp(-pow((d + 2.0) / 2.0, 2.0)) * (1.0 - uAbre) * 0.6;
  float a = dentro * uAlfa;
  gl_FragColor = vec4(c * a, a);
}
`;

const mezclar = (a, b, k) => a + (b - a) * k;
const suave = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };

/** previas: las texturas que ya tiene la cúpula; sirven mientras llegan las grandes. */
export function crearVistaMundo({ escena, uniformes, mundo, anchos, tope, previas }) {
  const u = {
    uFondo: { value: null }, uSujeto: { value: null }, uFrente: { value: null },
    uResol: uniformes.uResol, uPantalla: { value: new THREE.Vector2(1, 1) }, uMira: { value: new THREE.Vector2() },
    uCentro: { value: new THREE.Vector2() }, uMedio: { value: new THREE.Vector2(1, 1) },
    uImgCentro: { value: new THREE.Vector2() }, uImgTam: { value: new THREE.Vector2(1, 1) },
    uAbre: { value: 0 }, uAlfa: { value: 0 }, uHayFrente: { value: 0 }, uFundido: { value: 0 },
  };
  const malla = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, uniforms: u, transparent: true, depthTest: false, depthWrite: false, ...PREMULTIPLICADA,
  }));
  malla.frustumCulled = false;
  malla.visible = false;
  escena.add(malla);

  const grandes = {};
  let formato = '';
  let aspecto = 16 / 9;

  function cargar(vertical, anchoPx) {
    const nuevo = vertical ? '9x16' : '16x9';
    if (nuevo === formato) return;
    formato = nuevo;
    for (const capa of Object.keys(grandes)) { soltarTextura(grandes[capa]); delete grandes[capa]; }
    const base = elegirAncho(anchos[nuevo], anchoPx, vertical ? Math.round(tope * 9 / 16) : tope);
    for (const capa of ['fondo', 'sujeto', 'frente']) {
      // 4K donde se nota: el sujeto; el fondo y el frente van desenfocados
      const detalle = capa === 'sujeto' ? 1 : 0.6;
      const w = elegirAncho(anchos[nuevo], base * detalle, base);
      const url = imagenLocal(`${mundo.carpeta}/${capa}-${nuevo}-${w}.webp`);
      cargarTextura(url, { conAlfa: capa !== 'fondo' }).then((tex) => {
        if (formato !== nuevo) { soltarTextura(tex); return; }
        grandes[capa] = tex;
      }).catch(() => console.warn(`Falta la imagen ${url}`));
    }
  }

  /** cupula: {x, y, w, h} en px de pantalla. entera: se llega desde otro mundo, sin crecer.
   *  libre: en vertical, hasta dónde llega lo que la ficha no tapa. */
  function actualizar({ p, entera, cupula, ancho, alto, libre, presencia, mira, orden }) {
    const listas = grandes.fondo && grandes.sujeto;
    const hayPrevias = previas().fondo && previas().sujeto;
    malla.visible = p > 0.002 && presencia > 0.002 && Boolean(listas || hayPrevias);
    if (!malla.visible) return;
    u.uFondo.value = listas ? grandes.fondo : previas().fondo;
    u.uSujeto.value = listas ? grandes.sujeto : previas().sujeto;
    u.uFrente.value = grandes.frente || u.uSujeto.value;
    u.uHayFrente.value = listas && grandes.frente ? 1 : 0;
    aspecto = listas && formato === '9x16' ? 9 / 16 : 16 / 9;

    const abre = entera ? 1 : Math.min(Math.max(p, 0), 1);
    const cx = mezclar(cupula.x, ancho / 2, abre);
    const cy = mezclar(cupula.y, alto / 2, abre);
    const medioX = mezclar(cupula.w / 2, ancho / 2 + 2, abre);
    const medioY = mezclar(cupula.h / 2, alto / 2 + 2, abre);
    u.uCentro.value.set(cx, cy);
    u.uMedio.value.set(medioX, medioY);
    // la imagen cubre la ventana mientras crece; entra acercándose y se asienta
    const lleno = Math.max(ancho, alto * aspecto) * (1 + 0.07 * (1 - abre));
    const inicio = Math.max(cupula.w, cupula.h * aspecto) * 1.3;
    let w = Math.exp(mezclar(Math.log(inicio), Math.log(lleno), abre));
    let subir = 0;
    if (alto > ancho) {
      // en vertical la ficha tapa abajo: la gente (hacia el 58 % de alto en estas imágenes)
      // se pone en el centro de lo que queda libre
      subir = Math.max(alto / 2 - libre * 0.62 + 0.08 * (lleno / aspecto), 0) * abre;
    }
    // nunca más pequeña que la ventana: si no, los bordes de la imagen se estiran en rayas
    w = Math.max(w, 2 * medioX, 2 * (medioY - subir) * aspecto);
    u.uFundido.value = alto > ancho ? 1 : 0;
    u.uImgTam.value.set(w, w / aspecto);
    u.uImgCentro.value.set(cx, cy - subir);
    u.uPantalla.value.set(ancho, alto);
    u.uMira.value.set(mira.x, mira.y);
    u.uAbre.value = abre;
    u.uAlfa.value = presencia * (entera ? suave(0, 0.8, p) : suave(0.02, 0.35, p));
    malla.renderOrder = orden;
  }

  return { cargar, actualizar };
}
