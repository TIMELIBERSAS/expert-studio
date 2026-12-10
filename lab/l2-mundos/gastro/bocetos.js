// ES-0028 · Tres direcciones espaciales para Gastro, en boceto rápido: solo puntos y valores,
// sin color ni acabado. Sirven para comparar la GRAMÁTICA del espacio, no la apariencia.
//   a · la celda de servicio   (la elegida; ver mundo.js)
//   b · los pliegues de la carta
//   c · la sobremesa
import { curvaNivel, aMundo } from './mundo.js';

const TAU = Math.PI * 2;

function azar(semilla) {
  let a = semilla >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const normal = (r) => Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))) * Math.cos(TAU * r());

export const BOCETOS = {
  a: { nombre: 'La celda de servicio', idea: 'El espacio es una vuelta: sube caliente por una garganta estrecha, se abre y se enfría en una bóveda larga, y vuelve a entrar.' },
  b: { nombre: 'Los pliegues de la carta', idea: 'El espacio es una oferta que se despliega: hojas finas en abanico desde un lomo, con renglones de puntos.' },
  c: { nombre: 'La sobremesa', idea: 'El espacio no tiene centro: corros dispersos y los caminos de quien va de uno a otro.' },
};

/** a · corrientes cerradas de una celda de convección excéntrica. Valor = calor. */
function celda(r, p) {
  const v = { x: 0, y: 0, z: 0 };
  for (let j = 0; j < 90; j++) {
    const u = r();
    const c = 0.004 + 0.19 * u * u;
    const phi = r() < 0.6 ? Math.PI + normal(r) * 0.8 : normal(r) * 1.0;
    const curva = curvaNivel(c, 110);
    for (let i = 0; i < 110; i++) {
      aMundo(curva.rho[i], curva.y[i], phi, v);
      const calor = Math.exp(-((curva.rho[i] / 0.3) ** 2));
      p.push(v.x, v.y, v.z, 0.25 + 0.75 * calor, 0.05);
    }
  }
}

/** b · nueve hojas curvadas que salen de un lomo, con renglones. Valor = hoja más abierta, más clara. */
function pliegues(r, p) {
  const K = 9;
  for (let k = 0; k < K; k++) {
    const f = k / (K - 1) - 0.5;
    const alfa = f * 3.6;
    for (let fila = 0; fila < 22; fila++) {
      const y = (fila / 21 - 0.5) * 9.5;
      const largo = 0.35 + 0.65 * r();
      const titulo = fila % 6 === 0;
      for (let i = 0; i < 46; i++) {
        const u = 0.08 + (i / 45) * (titulo ? 0.45 : largo) * 0.92;
        const a = alfa + 0.55 * u * u * Math.sign(f || 1);
        const rad = 8.2 * u;
        p.push(rad * Math.cos(a) - 2.5, y * (1 - 0.12 * u), rad * Math.sin(a), (titulo ? 0.9 : 0.35) + 0.1 * Math.abs(f), titulo ? 0.07 : 0.045);
      }
    }
  }
}

/** c · corros dispersos y caminos entre ellos. Valor = corro claro, camino tenue. */
function sobremesa(r, p) {
  const centros = [];
  let intentos = 0;
  while (centros.length < 34 && intentos++ < 4000) {
    const a = r() * TAU;
    const rad = 8.4 * Math.sqrt(r());
    const q = [rad * Math.cos(a), (r() - 0.5) * 5 * (1 - rad / 12), rad * Math.sin(a) * 0.8];
    if (centros.every((o) => Math.hypot(o[0] - q[0], o[1] - q[1], o[2] - q[2]) > 2.1)) centros.push(q);
  }
  for (const c of centros) {
    const n = 7 + Math.floor(r() * 7);
    const rad = 0.32 + 0.45 * r();
    const incl = (r() - 0.5) * 0.9;
    const g = r() * TAU;
    for (let i = 0; i < n; i++) {
      if (i === 0) continue;
      const a = g + (TAU * i) / n;
      p.push(c[0] + rad * Math.cos(a), c[1] + rad * Math.sin(a) * Math.sin(incl), c[2] + rad * Math.sin(a) * Math.cos(incl), 1, 0.085);
    }
  }
  for (let k = 0; k < 44; k++) {
    const a = centros[Math.floor(r() * centros.length)];
    const b = centros[Math.floor(r() * centros.length)];
    if (a === b) continue;
    const m = [(a[0] + b[0]) / 2 + normal(r) * 1.2, (a[1] + b[1]) / 2 + normal(r) * 0.8, (a[2] + b[2]) / 2 + normal(r) * 1.2];
    for (let i = 0; i <= 60; i++) {
      const t = i / 60;
      const w0 = (1 - t) * (1 - t);
      const w1 = 2 * t * (1 - t);
      const w2 = t * t;
      p.push(a[0] * w0 + m[0] * w1 + b[0] * w2, a[1] * w0 + m[1] * w1 + b[1] * w2, a[2] * w0 + m[2] * w1 + b[2] * w2, 0.22, 0.035);
    }
  }
}

const VERT = /* glsl */ `
uniform vec2 uRes;
attribute vec2 aDatos; // valor, tamaño
varying float vValor;
void main() {
  gl_Position = projectionMatrix * (modelViewMatrix * vec4(position, 1.0));
  float px = aDatos.y * projectionMatrix[1][1] * uRes.y * 0.5 / max(gl_Position.w, 1e-3);
  gl_PointSize = clamp(px, 1.5, 30.0);
  vValor = aDatos.x * clamp(px / 1.5, 0.15, 1.0);
}`;
const FRAG = /* glsl */ `
varying float vValor;
void main() {
  vec2 q = gl_PointCoord * 2.0 - 1.0;
  float d = dot(q, q);
  float a = exp(-d * 3.0) * (1.0 - smoothstep(0.8, 1.0, d));
  gl_FragColor = vec4(vec3(0.62, 0.7, 0.86) * a * vValor * 0.7, 1.0);
  #include <colorspace_fragment>
}`;

/** Misma forma que crearMundo: { grupo, actualizar(t, progreso), liberar() }. */
export function crearBoceto({ THREE, cual = 'a', semilla = 28 }) {
  const datos = [];
  ({ a: celda, b: pliegues, c: sobremesa }[cual] ?? celda)(azar(semilla * 131 + cual.charCodeAt(0)), datos);
  const n = datos.length / 5;
  const pos = new Float32Array(n * 3);
  const dat = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    pos.set(datos.slice(i * 5, i * 5 + 3), i * 3);
    dat.set(datos.slice(i * 5 + 3, i * 5 + 5), i * 2);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('aDatos', new THREE.BufferAttribute(dat, 2));
  const uRes = { value: new THREE.Vector2(1280, 720) };
  const mat = new THREE.ShaderMaterial({
    uniforms: { uRes }, vertexShader: VERT, fragmentShader: FRAG,
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
  });
  const puntos = new THREE.Points(geo, mat);
  const tam = new THREE.Vector2();
  puntos.onBeforeRender = (renderer) => { renderer.getDrawingBufferSize(tam); uRes.value.copy(tam); };
  const grupo = new THREE.Group();
  grupo.name = `boceto-${cual}`;
  const inclinado = new THREE.Group();
  inclinado.rotation.set(0.16, 0.35, 0.2);
  inclinado.add(puntos);
  grupo.add(inclinado);
  return {
    grupo,
    presupuesto: { calidad: 'boceto', triangulos: 0, puntos: n, llamadas_de_dibujo: 1 },
    actualizar() {},
    liberar() { grupo.removeFromParent(); geo.dispose(); mat.dispose(); },
  };
}
