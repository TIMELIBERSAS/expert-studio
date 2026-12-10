// ES-0028 · Mundo de Gastro: «la celda de servicio».
//
// Idea espacial: una celda de convección excéntrica. La materia son corrientes cerradas que
// suben calientes por una garganta estrecha (el fuego), cruzan un umbral fino (el pase), se
// abren y se enfrían sobre una bóveda amplia (el salón) y vuelven a entrar por abajo. Nada
// está quieto y nada se va: el servicio es una vuelta.
//
// Módulo integrable, sin importaciones: recibe THREE. No toca cámara, fondo ni renderizador.
//   crearMundo({ THREE, calidad, semilla?, movimientoReducido? })
//     → { grupo, actualizar(t, progreso), liberar(), anclajes, presupuesto, puntoCelda() }
// Todo cabe en ±10 unidades alrededor del origen de `grupo`.
// Determinista: misma semilla, calidad y versión → misma geometría. Sin Math.random().

const TAU = Math.PI * 2;
const RC = Math.SQRT1_2; // centro del anillo de la celda, en coordenadas de celda
const RS = 7.2; // radio de la celda en unidades del mundo
const EXC = 0.42; // excentricidad: el salón es largo, la cocina es corta
const EJE_X = -RS * EXC * 0.8; // la garganta queda desplazada del centro del volumen
const T_QUIETO = 37; // instante fijo para movimiento reducido

export const NIVELES = {
  alto: { lineas: 420, tramos: 128, corros: 72, vaho: 5200 },
  medio: { lineas: 260, tramos: 96, corros: 46, vaho: 2200 },
  bajo: { lineas: 110, tramos: 80, corros: 26, vaho: 700 },
};
const CHISPAS_LIMA = 5;
const SEGMENTOS_PASE = 64;

export const PALETA = {
  azul: '#2450c4', // identidad del conjunto
  azulClaro: '#a9c4ff', // pulso ya frío
  brasa: '#c9743a', // acento propio del mundo, contenido
  brasaClara: '#f0b27a', // pulso recién salido del fuego
  lima: '#b7d64c', // solo cinco chispas en el pase
};

/** Presupuesto estático de un nivel (lo que el módulo añade a la escena). */
export function presupuesto(calidad) {
  const n = NIVELES[calidad] ?? NIVELES.medio;
  return {
    calidad: NIVELES[calidad] ? calidad : 'medio',
    triangulos: n.lineas * n.tramos * 2 + SEGMENTOS_PASE * 2 + 4,
    vertices: n.lineas * (n.tramos + 1) * 2,
    puntos: n.vaho + CHISPAS_LIMA, // más los de los corros, que dependen de la semilla
    llamadas_de_dibujo: 4, // corrientes, puntos, pase, luces
    desglose: { corrientes: n.lineas, tramos_por_corriente: n.tramos, corros: n.corros, vaho: n.vaho },
  };
}

// ───────────────────────────── azar con semilla ─────────────────────────────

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
const suave = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

// ───────────────────────────── la celda ─────────────────────────────
// Función de corriente del vórtice esférico de Hill en la esfera unidad: ψ = ρ²(1 − ρ² − y²).
// Sus curvas de nivel son las corrientes: suben por el eje, se abren arriba y bajan por fuera.

const psi = (r, y) => r * r * (1 - r * r - y * y);

/**
 * Curva de nivel ψ = c con M tramos, cerrada (el último punto repite el primero).
 * Devuelve ρ, y, y τ (fracción del tiempo de una vuelta; τ = 0 en la salida de la garganta).
 */
export function curvaNivel(c, M) {
  const N = 720;
  const pr = new Float64Array(N);
  const py = new Float64Array(N);
  const t0 = Math.atan2(1, -RC); // rayo hacia el polo superior: ahí está el pase
  for (let k = 0; k < N; k++) {
    const th = t0 - (TAU * k) / N; // sentido del flujo
    const dx = Math.cos(th);
    const dy = Math.sin(th);
    const b = RC * dx;
    let tope = -b + Math.sqrt(b * b + 0.5);
    if (dx < 0) tope = Math.min(tope, RC / -dx);
    let lo = 0;
    let hi = tope;
    for (let i = 0; i < 30; i++) {
      const m = (lo + hi) / 2;
      if (psi(RC + m * dx, m * dy) > c) lo = m; else hi = m;
    }
    const r = (lo + hi) / 2;
    pr[k] = RC + r * dx;
    py[k] = r * dy;
  }
  // Peso de cada tramo (longitud + giro, para no facetar las esquinas) y tiempo que tarda el flujo.
  const ang = new Float64Array(N);
  const ds = new Float64Array(N);
  const dt = new Float64Array(N);
  for (let k = 0; k < N; k++) {
    const k1 = (k + 1) % N;
    const a = pr[k1] - pr[k];
    const b = py[k1] - py[k];
    ds[k] = Math.hypot(a, b);
    ang[k] = Math.atan2(b, a);
    const rm = (pr[k] + pr[k1]) / 2;
    const ym = (py[k] + py[k1]) / 2;
    const v = Math.hypot(2 * rm * ym, 2 * (1 - 2 * rm * rm - ym * ym));
    dt[k] = ds[k] / Math.max(0.45, v); // el suelo de velocidad evita esperas infinitas en los polos
  }
  const W = new Float64Array(N + 1);
  const T = new Float64Array(N + 1);
  for (let k = 0; k < N; k++) {
    let giro = ang[(k + 1) % N] - ang[k];
    giro = Math.atan2(Math.sin(giro), Math.cos(giro));
    W[k + 1] = W[k] + ds[k] + 0.75 * Math.abs(giro);
    T[k + 1] = T[k] + dt[k];
  }
  const rho = new Float32Array(M + 1);
  const y = new Float32Array(M + 1);
  const tau = new Float32Array(M + 1);
  let k = 0;
  for (let i = 0; i <= M; i++) {
    const objetivo = (W[N] * i) / M;
    while (k < N - 1 && W[k + 1] < objetivo) k++;
    const f = Math.min(1, Math.max(0, (objetivo - W[k]) / Math.max(1e-9, W[k + 1] - W[k])));
    const k1 = (k + 1) % N;
    rho[i] = pr[k] + (pr[k1] - pr[k]) * f;
    y[i] = py[k] + (py[k1] - py[k]) * f;
    tau[i] = (T[k] + dt[k] * f) / T[N];
  }
  rho[M] = rho[0];
  y[M] = y[0];
  tau[M] = 1;
  return { rho, y, tau };
}

/** De coordenadas de celda (ρ, y, φ) al espacio de la celda en unidades del mundo. */
export function aMundo(rho, y, phi0, out) {
  const phi = phi0 + 1.55 * Math.exp(-((rho / 0.28) ** 2)) * y; // la garganta se retuerce
  const s = suave(0.12, 0.62, rho); // la garganta es redonda; la excentricidad crece hacia fuera
  const abajo = suave(0, 1, -y);
  const R = RS * rho * (1 + EXC * Math.cos(phi) * s) * (1 - 0.24 * abajo * s);
  out.x = R * Math.cos(phi) + EJE_X;
  out.z = R * Math.sin(phi);
  out.y = RS * y * (0.6 - 0.12 * Math.cos(phi) * s) * (1 + 0.12 * abajo);
  return out;
}

// ───────────────────────────── sombreadores ─────────────────────────────

const VERT_CORRIENTES = /* glsl */ `
uniform float uT;
uniform float uProg;
uniform vec2 uRes;
uniform float uEje;
attribute vec3 aTan;
attribute vec4 aA; // lado, tau, semilla, calor
attribute vec4 aB; // periodo, ancho, atenuación, salón
varying float vLado;
varying float vTau;
varying float vSem;
varying float vCalor;
varying float vPer;
varying float vAten;
void main() {
  vec3 p = position;
  float resp = sin(uT * 0.21 + aA.z * 6.2832 + p.y * 0.3);
  p.xz += vec2(p.x - uEje, p.z) * 0.012 * resp * aB.w;
  p.y += 0.06 * sin(uT * 0.17 + aA.z * 40.0) * aB.w;
  float esc = length(modelMatrix[0].xyz);
  vec4 clip = projectionMatrix * (modelViewMatrix * vec4(p, 1.0));
  vec4 clip2 = projectionMatrix * (modelViewMatrix * vec4(p + aTan * 0.08, 1.0));
  float w = max(abs(clip.w), 1e-4);
  float w2 = max(abs(clip2.w), 1e-4);
  vec2 dir = (clip2.xy / w2 - clip.xy / w) * uRes;
  float l = length(dir);
  dir = l > 1e-5 ? dir / l : vec2(1.0, 0.0);
  vec2 nrm = vec2(-dir.y, dir.x);
  float ppu = projectionMatrix[1][1] * uRes.y * 0.5 / w; // píxeles por unidad a esta profundidad
  float anchoPx = max(aB.y * esc * ppu, 1e-3);
  float finalPx = clamp(anchoPx, 1.1, 22.0); // tope bajo: una cinta pegada a la cámara no debe llenar la pantalla
  // Conserva la energía: lo que se ensancha (por estar lejos o muy cerca) se atenúa.
  vAten = min(anchoPx / 1.1, 1.0) * pow(min(1.0, 3.0 / anchoPx), 0.9) * smoothstep(0.12, 1.1, clip.w) * aB.z;
  // Dentro, lo lejano se hunde en la oscuridad: profundidad sin niebla del anfitrión.
  vAten *= mix(1.0, mix(1.0, 0.14, smoothstep(3.0, 14.0, clip.w)), uProg);
  clip.xy += nrm * aA.x * finalPx / uRes * clip.w;
  vLado = aA.x;
  vTau = aA.y;
  vSem = aA.z;
  vCalor = aA.w;
  vPer = aB.x;
  gl_Position = clip;
}`;

const FRAG_CORRIENTES = /* glsl */ `
uniform float uT;
uniform float uProg;
uniform float uGan;
uniform vec3 uAzul;
uniform vec3 uAzulClaro;
uniform vec3 uBrasa;
uniform vec3 uBrasaClara;
varying float vLado;
varying float vTau;
varying float vSem;
varying float vCalor;
varying float vPer;
varying float vAten;
void main() {
  float borde = 1.0 - abs(vLado);
  float perfil = borde * borde * (3.0 - 2.0 * borde);
  // Pulsos: avanzan con el tiempo del flujo; la cola queda detrás de la cabeza.
  float fase = uT / vPer + vSem;
  float d1 = fract(fase - vTau);
  float d2 = fract(fase + 0.47 + vSem * 3.1 - vTau);
  float turno = 0.6 + 0.4 * sin(uT * 0.09 + vSem * 2.0); // el servicio va por oleadas
  float pulso = (exp(-d1 * 46.0) + exp(-d2 * 70.0) * step(0.5, fract(vSem * 7.3))) * turno;
  float tibio = max(vCalor, exp(-vTau * 7.0)); // sale caliente del pase y se enfría en el salón
  float brasa = smoothstep(0.12, 0.55, vCalor); // transición corta: azul o ámbar, sin violeta intermedio
  vec3 base = mix(uAzul, uBrasa, brasa) * (0.085 + 0.1 * brasa);
  vec3 luz = mix(uAzulClaro, uBrasaClara, smoothstep(0.15, 0.6, tibio)) * pulso * mix(0.3, 0.62, uProg);
  gl_FragColor = vec4((base + luz) * perfil * vAten * uGan, 1.0);
  #include <colorspace_fragment>
}`;

const VERT_PUNTOS = /* glsl */ `
uniform float uT;
uniform float uProg;
uniform vec2 uRes;
uniform float uEje;
attribute vec4 aA;
attribute vec4 aB;
varying float vBrillo;
varying float vTibio;
varying float vTipo;
void main() {
  vec3 p = position;
  float tam = aA.w;
  float brillo;
  float tibio;
  if (aB.x > 1.5) {
    // Vaho: sube por la garganta girando y se abre al cruzar el pase.
    float h = fract(aA.z + uT * aB.z);
    float abre = smoothstep(0.76, 1.0, h);
    float r = aA.x * (0.5 + 0.5 * h) + abre * abre * 2.8 * (0.35 + aB.y);
    float a = aA.y + h * 3.2 + sin(uT * 0.3 + aB.y * 30.0) * 0.15;
    p = vec3(uEje + r * cos(a), mix(-4.9, 4.3, h), r * sin(a));
    brillo = smoothstep(0.0, 0.12, h) * (1.0 - smoothstep(0.82, 1.0, h)) * 0.2 * smoothstep(0.15, 0.7, uProg);
    tibio = 1.0 - smoothstep(0.3, 0.95, h);
  } else if (aB.x > 0.5) {
    // Chispa lima del pase: un destello breve y raro.
    brillo = 0.1 + 1.2 * pow(max(0.0, sin(uT * 0.45 + aB.y * 6.2832)), 28.0);
    tibio = 0.0;
  } else {
    // Corro: se enciende cuando llega el pulso de su corriente y se apaga despacio.
    float d = fract(uT / aA.z + aA.y - aA.x);
    float llegada = exp(-d * 9.0);
    brillo = 0.2 + 0.95 * llegada;
    tibio = llegada;
    tam *= 1.0 + 0.6 * llegada;
  }
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  float esc = length(modelMatrix[0].xyz);
  float px = tam * esc * projectionMatrix[1][1] * uRes.y * 0.5 / max(gl_Position.w, 1e-3);
  gl_PointSize = clamp(px, 1.6, 26.0);
  vBrillo = brillo * clamp(px / 1.6, 0.12, 1.0) * pow(min(1.0, 12.0 / px), 0.8) * smoothstep(0.1, 0.8, gl_Position.w);
  vTibio = tibio;
  vTipo = aB.x;
}`;

const FRAG_PUNTOS = /* glsl */ `
uniform vec3 uAzulClaro;
uniform vec3 uBrasaClara;
uniform vec3 uLima;
varying float vBrillo;
varying float vTibio;
varying float vTipo;
void main() {
  vec2 q = gl_PointCoord * 2.0 - 1.0;
  float d = dot(q, q);
  float a = exp(-d * 3.5) * (1.0 - smoothstep(0.8, 1.0, d));
  vec3 c = mix(uAzulClaro, uBrasaClara, vTibio);
  if (vTipo > 0.5 && vTipo < 1.5) c = uLima;
  gl_FragColor = vec4(c * a * vBrillo, 1.0);
  #include <colorspace_fragment>
}`;

const VERT_LUCES = /* glsl */ `
attribute vec3 aCentro;
attribute vec2 aDatos; // tamaño, tipo
varying vec2 vQ;
varying float vTipo;
void main() {
  vec4 mv = modelViewMatrix * vec4(aCentro, 1.0);
  mv.xy += position.xy * aDatos.x * length(modelMatrix[0].xyz);
  vQ = position.xy;
  vTipo = aDatos.y;
  gl_Position = projectionMatrix * mv;
}`;

const FRAG_LUCES = /* glsl */ `
uniform float uT;
uniform float uProg;
uniform vec3 uAzul;
uniform vec3 uBrasa;
varying vec2 vQ;
varying float vTipo;
void main() {
  float d = dot(vQ, vQ);
  float fin = 1.0 - smoothstep(0.55, 1.0, d);
  vec3 c;
  if (vTipo < 0.5) {
    // El hogar: la brasa bajo la garganta. Late con las oleadas del servicio.
    float latido = 0.85 + 0.15 * sin(uT * 0.09) + 0.05 * sin(uT * 0.7);
    c = uBrasa * (exp(-d * 7.0) * 0.42 + exp(-d * 48.0) * 0.5) * latido * mix(1.5, 0.7, uProg);
  } else {
    // El halo: lo que se ve de lejos.
    c = uAzul * exp(-d * 6.5) * 0.2 * mix(1.0, 0.08, uProg) * (1.0 - smoothstep(0.2, 0.9, d));
  }
  gl_FragColor = vec4(c * fin, 1.0);
  #include <colorspace_fragment>
}`;

const VERT_PASE = /* glsl */ `
varying float vR;
void main() {
  vR = length(position.xy);
  gl_Position = projectionMatrix * (modelViewMatrix * vec4(position, 1.0));
}`;

const FRAG_PASE = /* glsl */ `
uniform float uT;
uniform float uProg;
uniform vec3 uAzulClaro;
uniform vec3 uBrasaClara;
varying float vR;
void main() {
  float k = clamp(vR / 2.6, 0.0, 1.0);
  float onda = fract(vR * 1.6 - uT * 0.11);
  float linea = smoothstep(0.0, 0.05, onda) * (1.0 - smoothstep(0.05, 0.16, onda));
  float a = linea * (1.0 - k) * (1.0 - k) * 0.2 + exp(-vR * vR * 1.4) * 0.06;
  vec3 c = mix(uAzulClaro, uBrasaClara, exp(-vR * 1.1) * 0.7);
  gl_FragColor = vec4(c * a * mix(0.5, 1.0, uProg), 1.0);
  #include <colorspace_fragment>
}`;

// ───────────────────────────── construcción ─────────────────────────────

export function crearMundo({ THREE, calidad = 'medio', semilla = 28, movimientoReducido } = {}) {
  if (!THREE) throw new Error('crearMundo necesita THREE');
  const nombreNivel = NIVELES[calidad] ? calidad : 'medio';
  const nivel = NIVELES[nombreNivel];
  const quieto = movimientoReducido ?? (typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches);

  const grupo = new THREE.Group();
  grupo.name = 'mundo-gastro';
  const inclinado = new THREE.Group();
  inclinado.rotation.set(0.16, 0, 0.2);
  const celda = new THREE.Group();
  const GIRO_BASE = 0.35;
  celda.rotation.y = GIRO_BASE;
  inclinado.add(celda);
  grupo.add(inclinado);

  const color = (hex) => new THREE.Color(hex);
  const comunes = {
    uT: { value: quieto ? T_QUIETO : 0 },
    uProg: { value: 0 },
    uRes: { value: new THREE.Vector2(1280, 720) },
    uEje: { value: EJE_X },
    uAzul: { value: color(PALETA.azul) },
    uAzulClaro: { value: color(PALETA.azulClaro) },
    uBrasa: { value: color(PALETA.brasa) },
    uBrasaClara: { value: color(PALETA.brasaClara) },
    uLima: { value: color(PALETA.lima) },
  };
  const material = (vertexShader, fragmentShader, extra = {}) => new THREE.ShaderMaterial({
    uniforms: { ...comunes, ...extra },
    vertexShader,
    fragmentShader,
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    side: THREE.DoubleSide,
  });

  // ── Corrientes: cintas a lo largo de las curvas de nivel, agrupadas en haces ──
  const rHaz = azar(semilla * 7919 + 1);
  const rLin = azar(semilla * 7919 + 2);
  const rCor = azar(semilla * 7919 + 3);
  const rVah = azar(semilla * 7919 + 4);

  const haces = [];
  for (let i = 0; i < 16; i++) {
    const cocina = i < 9;
    haces.push({
      centro: cocina ? Math.PI + normal(rHaz) * 0.75 : normal(rHaz) * 1.0,
      apertura: cocina ? 0.05 + 0.11 * rHaz() : 0.1 + 0.2 * rHaz(),
      cizalla: (rHaz() - 0.5) * 4,
    });
  }

  const L = nivel.lineas;
  const M = nivel.tramos;
  const porLinea = (M + 1) * 2;
  const pos = new Float32Array(L * porLinea * 3);
  const tan = new Float32Array(L * porLinea * 3);
  const aA = new Float32Array(L * porLinea * 4);
  const aB = new Float32Array(L * porLinea * 4);
  const indices = new Uint32Array(L * M * 6);
  const P = new Float32Array((M + 1) * 3);
  const v = { x: 0, y: 0, z: 0 };
  const candidatos = [];

  for (let j = 0; j < L; j++) {
    const libre = rLin() < 0.14;
    const haz = haces[rLin() < 0.6 ? Math.floor(rLin() * 9) : 9 + Math.floor(rLin() * 7)];
    const u = rLin();
    const c = 0.004 + 0.19 * u * u; // casi todas por fuera: el ojo de la celda queda vacío
    const desvio = normal(rLin);
    const phi0 = libre ? rLin() * TAU : haz.centro + desvio * haz.apertura + (c - 0.1) * haz.cizalla;
    const sem = rLin();
    const periodo = 20 + 26 * rLin();
    const lado = (Math.cos(phi0) + 1) / 2; // 1 = salón, 0 = cocina
    const ancho = (0.014 + 0.018 * rLin()) * (1 - 0.3 * lado);
    const curva = curvaNivel(c, M);

    for (let i = 0; i <= M; i++) {
      aMundo(curva.rho[i], curva.y[i], phi0, v);
      P[i * 3] = v.x;
      P[i * 3 + 1] = v.y;
      P[i * 3 + 2] = v.z;
    }
    const base = j * porLinea;
    for (let i = 0; i <= M; i++) {
      const a = i === 0 || i === M ? M - 1 : i - 1;
      const b = i === 0 || i === M ? 1 : i + 1;
      let tx = P[b * 3] - P[a * 3];
      let ty = P[b * 3 + 1] - P[a * 3 + 1];
      let tz = P[b * 3 + 2] - P[a * 3 + 2];
      const tl = Math.hypot(tx, ty, tz) || 1;
      tx /= tl; ty /= tl; tz /= tl;
      const rho = curva.rho[i];
      const y = curva.y[i];
      const enGarganta = Math.exp(-((rho / 0.38) ** 2));
      const calor = Math.min(1, enGarganta * suave(-0.98, -0.15, y) + 0.3 * suave(0.55, 0.95, y) * Math.exp(-((rho / 0.55) ** 2)));
      const aten = 1 - 0.6 * Math.exp(-((rho / 0.26) ** 2)); // en la garganta se apilan todas: cada una pesa menos
      const salon = lado * suave(0.12, 0.62, rho);
      for (let k = 0; k < 2; k++) {
        const n = base + i * 2 + k;
        pos[n * 3] = P[i * 3];
        pos[n * 3 + 1] = P[i * 3 + 1];
        pos[n * 3 + 2] = P[i * 3 + 2];
        tan[n * 3] = tx;
        tan[n * 3 + 1] = ty;
        tan[n * 3 + 2] = tz;
        aA[n * 4] = k === 0 ? -1 : 1;
        aA[n * 4 + 1] = curva.tau[i];
        aA[n * 4 + 2] = sem;
        aA[n * 4 + 3] = calor;
        aB[n * 4] = periodo;
        aB[n * 4 + 1] = ancho;
        aB[n * 4 + 2] = aten;
        aB[n * 4 + 3] = salon;
      }
      if (i < M) {
        const q = (j * M + i) * 6;
        const n = base + i * 2;
        indices[q] = n; indices[q + 1] = n + 1; indices[q + 2] = n + 2;
        indices[q + 3] = n + 1; indices[q + 4] = n + 3; indices[q + 5] = n + 2;
      }
    }

    // Candidato a corro: un punto de la bóveda alta del salón sobre una corriente exterior.
    if (Math.cos(phi0) > 0 && c < 0.08) {
      const validos = [];
      for (let i = 2; i < M - 2; i++) if (curva.y[i] > 0.1 && curva.rho[i] > 0.5 && curva.rho[i] < 0.98) validos.push(i);
      if (validos.length) {
        const i = validos[Math.floor(rCor() * validos.length)];
        const n = base + i * 2;
        candidatos.push({
          x: P[i * 3], y: P[i * 3 + 1], z: P[i * 3 + 2],
          tx: tan[n * 3], ty: tan[n * 3 + 1], tz: tan[n * 3 + 2],
          phi: phi0, tau: curva.tau[i], sem, periodo,
        });
      }
    }
  }

  const geoCorrientes = new THREE.BufferGeometry();
  geoCorrientes.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geoCorrientes.setAttribute('aTan', new THREE.BufferAttribute(tan, 3));
  geoCorrientes.setAttribute('aA', new THREE.BufferAttribute(aA, 4));
  geoCorrientes.setAttribute('aB', new THREE.BufferAttribute(aB, 4));
  geoCorrientes.setIndex(new THREE.BufferAttribute(indices, 1));
  geoCorrientes.computeBoundingSphere();
  const matCorrientes = material(VERT_CORRIENTES, FRAG_CORRIENTES, { uGan: { value: Math.min(1.5, Math.max(0.7, (300 / L) ** 0.7)) } });
  const corrientes = new THREE.Mesh(geoCorrientes, matCorrientes);
  corrientes.name = 'corrientes';
  const tamano = new THREE.Vector2();
  corrientes.onBeforeRender = (renderer) => {
    renderer.getDrawingBufferSize(tamano);
    comunes.uRes.value.copy(tamano);
  };
  corrientes.renderOrder = 1;
  celda.add(corrientes);

  // ── Puntos: corros del salón, chispas lima del pase y vaho de la garganta (una sola llamada) ──
  const corros = candidatos.slice(0, nivel.corros);
  const puntosCorro = [];
  for (const k of corros) {
    const n = 6 + Math.floor(rCor() * 5);
    const radio = 0.14 + 0.2 * rCor();
    const hueco = Math.floor(rCor() * n); // siempre falta alguien
    const giro = rCor() * TAU;
    const ax = -Math.sin(k.phi);
    const az = Math.cos(k.phi);
    for (let i = 0; i < n; i++) {
      if (i === hueco) continue;
      const a = giro + (TAU * (i + (rCor() - 0.5) * 0.35)) / n;
      const ca = Math.cos(a) * radio;
      const sa = Math.sin(a) * radio;
      puntosCorro.push([k.x + k.tx * ca + ax * sa, k.y + k.ty * ca, k.z + k.tz * ca + az * sa, k.tau, k.sem, k.periodo, 0.05 + 0.03 * rCor()]);
    }
  }
  const Y_PASE = RS * 0.86 * 0.6;
  const totalPuntos = puntosCorro.length + CHISPAS_LIMA + nivel.vaho;
  const pPos = new Float32Array(totalPuntos * 3);
  const pA = new Float32Array(totalPuntos * 4);
  const pB = new Float32Array(totalPuntos * 4);
  let n = 0;
  for (const q of puntosCorro) {
    pPos.set(q.slice(0, 3), n * 3);
    pA.set([q[3], q[4], q[5], q[6]], n * 4);
    pB.set([0, 0, 0, 0], n * 4);
    n++;
  }
  for (let i = 0; i < CHISPAS_LIMA; i++) {
    const a = rCor() * TAU;
    const r = 1.5 + 0.9 * rCor();
    pPos.set([EJE_X + r * Math.cos(a), Y_PASE, r * Math.sin(a)], n * 3);
    pA.set([0, 0, 1, 0.07], n * 4);
    pB.set([1, rCor(), 0, 0], n * 4);
    n++;
  }
  for (let i = 0; i < nivel.vaho; i++) {
    const r0 = 0.12 + 1.5 * rVah() ** 1.6;
    pPos.set([EJE_X, 0, 0], n * 3);
    pA.set([r0, rVah() * TAU, rVah(), 0.012 + 0.02 * rVah()], n * 4);
    pB.set([2, rVah(), 1 / (14 + 18 * rVah()), 0], n * 4);
    n++;
  }
  const geoPuntos = new THREE.BufferGeometry();
  geoPuntos.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  geoPuntos.setAttribute('aA', new THREE.BufferAttribute(pA, 4));
  geoPuntos.setAttribute('aB', new THREE.BufferAttribute(pB, 4));
  const puntos = new THREE.Points(geoPuntos, material(VERT_PUNTOS, FRAG_PUNTOS));
  puntos.name = 'corros-chispas-vaho';
  puntos.frustumCulled = false;
  puntos.renderOrder = 2;
  celda.add(puntos);

  // ── El pase: un umbral de ondas finas donde la garganta se abre al salón ──
  const geoPase = new THREE.RingGeometry(0.001, 2.6, SEGMENTOS_PASE, 1);
  const pase = new THREE.Mesh(geoPase, material(VERT_PASE, FRAG_PASE));
  pase.name = 'pase';
  pase.rotation.x = -Math.PI / 2;
  pase.position.set(EJE_X, Y_PASE, 0);
  pase.renderOrder = 2;
  celda.add(pase);

  // ── Luces: el hogar (brasa) y el halo lejano, dos cuadros que miran a la cámara ──
  const esquinas = [-1, -1, 1, -1, 1, 1, -1, 1];
  const luces = [
    { centro: [EJE_X, -3.5, 0], tam: 3.6, tipo: 0 },
    { centro: [0, 0, 0], tam: 10, tipo: 1 },
  ];
  const lPos = new Float32Array(luces.length * 12);
  const lCentro = new Float32Array(luces.length * 12);
  const lDatos = new Float32Array(luces.length * 8);
  const lInd = [];
  luces.forEach((luz, i) => {
    for (let k = 0; k < 4; k++) {
      lPos.set([esquinas[k * 2], esquinas[k * 2 + 1], 0], (i * 4 + k) * 3);
      lCentro.set(luz.centro, (i * 4 + k) * 3);
      lDatos.set([luz.tam, luz.tipo], (i * 4 + k) * 2);
    }
    lInd.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
  });
  const geoLuces = new THREE.BufferGeometry();
  geoLuces.setAttribute('position', new THREE.BufferAttribute(lPos, 3));
  geoLuces.setAttribute('aCentro', new THREE.BufferAttribute(lCentro, 3));
  geoLuces.setAttribute('aDatos', new THREE.BufferAttribute(lDatos, 2));
  geoLuces.setIndex(lInd);
  const mallaLuces = new THREE.Mesh(geoLuces, material(VERT_LUCES, FRAG_LUCES));
  mallaLuces.name = 'hogar-y-halo';
  mallaLuces.frustumCulled = false;
  mallaLuces.renderOrder = 0;
  celda.add(mallaLuces);

  // ── Anclajes: dónde se engancha el colibrí y, artísticamente, las relaciones con otros mundos ──
  const m4 = new THREE.Matrix4();
  const componer = () => {
    celda.updateMatrix();
    inclinado.updateMatrix();
    return m4.multiplyMatrices(inclinado.matrix, celda.matrix);
  };
  const enCelda = (rho, y, phi) => {
    const o = aMundo(rho, y, phi, { x: 0, y: 0, z: 0 });
    return new THREE.Vector3(o.x, o.y, o.z);
  };
  const definicion = [
    { nombre: 'boca', local: new THREE.Vector3(EJE_X, Y_PASE + 1.3, 0), dir: new THREE.Vector3(0, 1, 0), nota: 'Sobre el pase. Aquí se suspende el colibrí, en la corriente tibia que sale de la garganta.' },
    { nombre: 'umbral', local: enCelda(0.92, 0.5, 0.45), dir: new THREE.Vector3(0.7, 0.6, 0.39).normalize(), nota: 'Hombro alto del salón. Por aquí entra la cámara: entre corrientes, hacia el hueco.' },
    { nombre: 'salon', local: enCelda(1.0, 0, 0), dir: new THREE.Vector3(1, 0, 0), nota: 'Punta larga del salón. Salida natural de un filamento hacia otro mundo.' },
    { nombre: 'fuego', local: new THREE.Vector3(EJE_X, -RS * 0.6 * 1.12 - 0.6, 0), dir: new THREE.Vector3(0, -1, 0), nota: 'Bajo el hogar. Entrada natural de un filamento: lo que llega, llega frío y por abajo.' },
    { nombre: 'trastienda', local: enCelda(1.0, 0, Math.PI), dir: new THREE.Vector3(-1, 0, 0), nota: 'Lado corto y denso. Enganche secundario, discreto.' },
  ];
  const anclajes = definicion.map((d) => ({
    nombre: d.nombre,
    posicion: new THREE.Vector3(),
    direccion: new THREE.Vector3(),
    nota: d.nota,
    naturaleza: 'artística: no representa ninguna integración real entre productos',
  }));
  const situarAnclajes = () => {
    const m = componer();
    definicion.forEach((d, i) => {
      anclajes[i].posicion.copy(d.local).applyMatrix4(m);
      anclajes[i].direccion.copy(d.dir).transformDirection(m);
    });
  };
  situarAnclajes();

  /** Punto de la celda (ρ, y, φ en coordenadas de celda) en el espacio de `grupo`, con la celda en reposo. */
  const reposo = new THREE.Matrix4();
  {
    const giro = celda.rotation.y;
    celda.rotation.y = GIRO_BASE;
    reposo.copy(componer());
    celda.rotation.y = giro;
  }
  const puntoCelda = (rho, y, phi, destino = new THREE.Vector3()) => {
    const o = aMundo(rho, y, phi, { x: 0, y: 0, z: 0 });
    return destino.set(o.x, o.y, o.z).applyMatrix4(reposo);
  };
  /** Punto dado en unidades del espacio de la celda (antes de inclinarla) llevado al espacio de `grupo`. */
  const puntoLocal = (x, y, z, destino = new THREE.Vector3()) => destino.set(x, y, z).applyMatrix4(reposo);

  let liberado = false;
  return {
    grupo,
    anclajes,
    calidad: nombreNivel,
    semilla,
    movimientoReducido: quieto,
    eje: { x: EJE_X, yPase: Y_PASE },
    presupuesto: {
      ...presupuesto(nombreNivel),
      puntos: totalPuntos,
      triangulos: indices.length / 3 + SEGMENTOS_PASE * 2 + 4,
      corros_reales: corros.length,
    },
    puntoCelda,
    puntoLocal,
    /** t en segundos (el anfitrión decide si corre); progreso 0 = lejos, 1 = dentro. */
    actualizar(t, progreso = 0) {
      if (liberado) return;
      const tt = quieto ? T_QUIETO : t;
      comunes.uT.value = tt;
      comunes.uProg.value = Math.min(1, Math.max(0, progreso));
      celda.rotation.y = GIRO_BASE + (quieto ? 0 : 0.05 * Math.sin(tt * 0.05)); // se mece, no gira
      situarAnclajes();
    },
    liberar() {
      if (liberado) return;
      liberado = true;
      grupo.removeFromParent();
      for (const o of [corrientes, puntos, pase, mallaLuces]) {
        o.onBeforeRender = () => {};
        o.geometry.dispose();
        o.material.dispose();
      }
    },
  };
}
