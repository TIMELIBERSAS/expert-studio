// ES-0030 · Mundo de Operis — «El devanado».
// Un nudo de filamentos que, paso a paso, se peina hasta quedar en secuencia.
// Solo hay trayectorias: ninguna superficie, ningún objeto. La luz no viene de lámparas,
// viaja por los filamentos: en el nudo chispea sin orden; después avanza un paso cada vez.
//
//   crearMundo({ THREE, calidad, movimientoReducido? }) → { grupo, actualizar(t, progreso), liberar(), anclajes, presupuesto }
//
// Contenido en ±10 unidades locales. No toca la cámara ni el fondo de quien lo aloja.
// Sin Math.random(): todo sale de una semilla.

export const SEMILLA = 30;

const NIVELES = {
  // Con menos filamentos hay menos luz: cada nivel compensa con brillo y con un grosor mínimo mayor.
  alto: { columnas: 42, muestras: 220, motas: 1400, brillo: 1.0, pxMin: 1.6 },
  medio: { columnas: 28, muestras: 160, motas: 700, brillo: 1.15, pxMin: 1.7 },
  bajo: { columnas: 16, muestras: 110, motas: 260, brillo: 1.45, pxMin: 2.0 },
};

// ───────────────────────────── gramática del espacio ─────────────────────────────

const TAU = Math.PI * 2;
const NUDO = [-6.3, 0, 0];
const RADIO_NUDO = 2.5;
const X_SALIDA = -5.0;
const PASOS = [-3.5, -1.4, 0.5, 2.2, 3.7]; // cada vez más juntos: el ritmo se acelera…
const X_FIN = 9.3; // …y luego se suelta en un tramo largo y despejado
const NODOS = [X_SALIDA, ...PASOS, X_FIN]; // coordenada de paso c = 0…6
const ANCHO = [0.35, 0.55, 1.3, 2.6, 4.3, 6.0, 8.4]; // ancho del haz en cada nodo
const CAPA = [0.06, 0.12, 0.26, 0.48, 0.74, 0.92, 1.0]; // separación de capas en cada nodo
const HOLGURA = [0.9, 1.0, 0.68, 0.4, 0.18, 0.0]; // cuánto se desordena entre dos nodos
const CAPAS_Y = [-0.78, -0.3, 0.3, 0.78];
const COHORTES = [0, 4, 1, 5, 2, 6, 3]; // siete franjas; cada una va un paso por detrás de otra
const S_NUDO = 0.5; // mitad de las muestras de cada filamento viven en el nudo
const X_CABO = 6.4;
const CABO_ALTO = [3.0, -0.8];
const CABO_BAJO = [-2.6, 1.0];

const suave = (v) => { const x = Math.min(1, Math.max(0, v)); return x * x * (3 - 2 * x); };
const mezcla = (a, b, f) => a + (b - a) * f;

function azar(semilla) { // mulberry32
  let a = semilla >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Coordenada de paso de una x del cauce: entero en cada nodo, fracción entre dos. */
function pasoDe(x) {
  if (x <= NODOS[0]) return { i: 0, f: 0 };
  for (let i = 0; i < NODOS.length - 1; i++) {
    if (x <= NODOS[i + 1]) return { i, f: (x - NODOS[i]) / (NODOS[i + 1] - NODOS[i]) };
  }
  return { i: NODOS.length - 2, f: 1 };
}

/** El cauce se arquea y gira sobre su eje: nunca es una rejilla plana. */
function enCauce(x, oy, oz) {
  const u = Math.min(1, Math.max(0, (x - X_SALIDA) / (X_FIN - X_SALIDA)));
  const giro = -0.18 + 0.5 * u;
  const cs = Math.cos(giro);
  const sn = Math.sin(giro);
  return [x, 0.5 * Math.sin(u * Math.PI) + oy * cs - oz * sn, oy * sn + oz * cs];
}

/** Hueco de un filamento (capa, columna) en la sección del cauce a la altura x. */
function hueco(x, capa, zn, dz, dy) {
  const { i, f } = pasoDe(x);
  // Lineal entre nodos: con una curva suave, visto a lo largo del eje, cada tramo parecía un escalón.
  const ancho = mezcla(ANCHO[i], ANCHO[i + 1], f);
  const sep = mezcla(CAPA[i], CAPA[i + 1], f);
  // Sección en almendra: las capas se abren en el centro y se cierran en los bordes.
  const oy = (CAPAS_Y[capa] * (1 + 0.5 * (1 - zn * zn)) + dy) * sep;
  const oz = (zn * 0.5 + dz) * ancho;
  return { oy, oz, i, f };
}

/**
 * Traza todos los filamentos. Devuelve, por filamento, posiciones y datos por muestra.
 * Lo usan el mundo y el boceto de la dirección A.
 */
export function trazarFilamentos({ columnas, muestras, semilla = SEMILLA }) {
  const filamentos = [];
  const capas = CAPAS_Y.length;
  for (let capa = 0; capa < capas; capa++) {
    for (let col = 0; col < columnas; col++) {
      const r = azar(semilla * 7919 + capa * 613 + col * 31 + 1);
      const zn = columnas > 1 ? (col / (columnas - 1)) * 2 - 1 : 0;
      const dz = (r() - 0.5) * 0.3 / columnas;
      const dy = (r() - 0.5) * 0.06;
      // Nudo: deriva suave dentro de una esfera (suma de dos senos por eje).
      const k = [];
      for (let e = 0; e < 3; e++) k.push([0.8 + r() * 0.8, r() * TAU, 1.6 + r() * 1.4, r() * TAU]);
      // Holgura: una dirección propia por tramo entre nodos.
      const hol = [];
      for (let i = 0; i < HOLGURA.length; i++) hol.push([(r() * 2 - 1), (r() * 2 - 1) * 0.7]);
      const cabo = capa === 3 && col % 9 === 4 ? CABO_ALTO : capa === 0 && col % 9 === 1 ? CABO_BAJO : null;
      const semillaF = r();
      const cohorte = COHORTES[Math.min(6, Math.floor((col / columnas) * 7))];
      const lima = capa === 2 && col === Math.round(columnas * 0.62);

      const pos = new Float32Array(muestras * 3);
      const c = new Float32Array(muestras);
      const des = new Float32Array(muestras);
      for (let m = 0; m < muestras; m++) {
        const s = m / (muestras - 1);
        // cauce
        const v = Math.max(0, (s - S_NUDO) / (1 - S_NUDO));
        const x = X_SALIDA + (X_FIN - X_SALIDA) * Math.pow(v, 1.4);
        const h = hueco(x, capa, zn, dz, dy);
        const onda = Math.sin(Math.PI * h.f) ** 2;
        let oy = h.oy + HOLGURA[h.i] * onda * hol[h.i][0];
        let oz = h.oz + HOLGURA[h.i] * onda * hol[h.i][1];
        if (cabo && x > X_CABO) {
          const e = suave((x - X_CABO) / (X_FIN - X_CABO)) ** 2;
          oy += cabo[0] * e;
          oz += cabo[1] * e;
        }
        const pc = enCauce(x, oy, oz);
        // nudo
        const a = (s / S_NUDO) * TAU;
        // El filamento deja su deriva y entra en el haz antes de empezar a avanzar: el «ojo de la aguja».
        const d = 1 - suave((s - (S_NUDO - 0.14)) / 0.14);
        let px = pc[0];
        let py = pc[1];
        let pz = pc[2];
        if (d > 0) {
          const n = [0, 0, 0];
          for (let e = 0; e < 3; e++) {
            n[e] = NUDO[e] + RADIO_NUDO * (0.62 * Math.sin(k[e][0] * a + k[e][1]) + 0.38 * Math.sin(k[e][2] * a + k[e][3]));
          }
          px = mezcla(pc[0], n[0], d);
          py = mezcla(pc[1], n[1], d);
          pz = mezcla(pc[2], n[2], d);
        }
        pos[m * 3] = px;
        pos[m * 3 + 1] = py;
        pos[m * 3 + 2] = pz;
        c[m] = s <= S_NUDO ? -1 + s / S_NUDO : h.i + h.f;
        des[m] = Math.min(1, d + 0.7 * HOLGURA[h.i] * onda);
      }
      filamentos.push({ pos, c, des, semilla: semillaF, cohorte, lima, capa, col, zn, dz, dy, cabo: cabo === CABO_ALTO ? 'alto' : cabo ? 'bajo' : null });
    }
  }
  return filamentos;
}

// ───────────────────────────── sombreadores ─────────────────────────────

const GLSL_COMUN = /* glsl */ `
  const vec3 AZUL = vec3(0.035, 0.120, 0.620);
  const vec3 HIELO = vec3(0.420, 0.600, 1.000);
  const vec3 CALIDO = vec3(1.000, 0.580, 0.260);
  const vec3 LIMA = vec3(0.500, 0.860, 0.100);
  // La luz avanza un paso y se detiene: todo el mundo late a la vez.
  float pulso(float c, float cohorte, float sem, float t) {
    float tau = t * 0.26 + cohorte + (sem - 0.5) * 0.16;
    float k = floor(tau);
    float q = mod(k + smoothstep(0.0, 0.62, tau - k), 7.0);
    float d = c - q;
    return d < 0.0 ? exp(d / 0.30) : exp(-d * d / 0.0036);
  }
`;

const VERT_FILAMENTO = /* glsl */ `
  uniform float uT;
  uniform vec2 uLienzo;
  uniform float uAncho;
  uniform float uNiebla;
  uniform vec2 uPx;
  attribute vec3 tangente;
  attribute vec4 aDato;
  attribute float aLado;
  varying float vLado;
  varying vec4 vDato;
  varying float vAten;
  varying float vLima;
  varying float vFino;
  void main() {
    vLado = sign(aLado);
    vLima = step(1.5, abs(aLado));
    vDato = aDato;
    float des = aDato.y;
    float sem = aDato.z;
    vec3 vaiven = vec3(
      sin(uT * 0.21 + sem * 37.0 + position.y * 0.9),
      sin(uT * 0.17 + sem * 53.0 + position.z * 0.8),
      sin(uT * 0.13 + sem * 71.0 + position.x * 0.7));
    vec3 p = position + vaiven * (0.22 * des);
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    vec3 tv = (modelViewMatrix * vec4(tangente, 0.0)).xyz;
    vec3 n = cross(tv, mv.xyz);
    float ln = length(n);
    n = ln > 1e-6 ? n / ln : vec3(0.0, 1.0, 0.0);
    float px = 2.0 * max(-mv.z, 0.001) / (projectionMatrix[1][1] * uLienzo.y);
    float w = uAncho * length(modelMatrix[0].xyz) / px;
    float wpx = clamp(w, uPx.x, uPx.y);
    // Desde dentro, lo lejano se hunde en la oscuridad: lo ordenado y cercano es el protagonista.
    float niebla = 1.0 - 0.78 * uNiebla * smoothstep(3.5, 14.0, length(mv.xyz) / length(modelMatrix[0].xyz));
    vAten = min(1.0, w / wpx) * niebla;
    vFino = smoothstep(1.6, 4.0, wpx);
    mv.xyz += n * (vLado * 0.5 * wpx * px);
    gl_Position = projectionMatrix * mv;
  }
`;

const FRAG_FILAMENTO = /* glsl */ `
  uniform float uT;
  uniform float uRevelado;
  uniform float uBrillo;
  varying float vLado;
  varying vec4 vDato;
  varying float vAten;
  varying float vLima;
  varying float vFino;
  ${GLSL_COMUN}
  void main() {
    float c = vDato.x;
    float des = vDato.y;
    float sem = vDato.z;
    // Una cinta de menos de dos píxeles no puede resolver su perfil: se dibuja plana.
    float perfil = mix(0.62, exp(-vLado * vLado * 2.6) * (1.0 - vLado * vLado), vFino);
    float orden = 1.0 - des;
    // Nudo: destellos cortos que corren sin compás.
    float g = fract(c * 3.0 - uT * 0.3 * (0.5 + sem) + sem * 13.0);
    float chispa = smoothstep(0.94, 1.0, g) * des;
    float pl = pulso(c, vDato.w, sem, uT);
    // Donde el haz se aprieta se suman muchos filamentos: cada uno aporta menos para que el paso no se queme.
    float denso = mix(0.14, 1.0, smoothstep(0.0, 3.2, c));
    vec3 col = AZUL * mix(0.13, 0.40, orden) * denso;
    col += HIELO * chispa * 0.26;
    vec3 tono = mix(HIELO, CALIDO, smoothstep(0.6, 2.6, c) * 0.85);
    // La luz sustituye al azul en vez de sumarse: así el acento cálido no se vuelve blanco.
    vec3 luz = tono * (0.12 + 0.60 * orden) * mix(0.35, 1.0, denso);
    col = mix(col, luz + col * 0.25, min(1.0, pl));
    // La lima solo existe donde ya hay orden: en el nudo ese filamento es uno más.
    col = mix(col, LIMA * (0.14 + 0.9 * pl), vLima * 0.9 * smoothstep(0.6, 2.2, c));
    float limite = mix(3.2, 6.6, uRevelado);
    float a = perfil * vAten;
    a *= smoothstep(-1.0, -0.86, c);
    a *= 1.0 - smoothstep(5.7, 6.0, c);
    a *= 1.0 - smoothstep(limite - 0.9, limite, c);
    gl_FragColor = vec4(col * uBrillo, a);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const VERT_PUNTO = /* glsl */ `
  uniform float uT;
  uniform vec2 uLienzo;
  uniform float uTam;
  uniform float uNiebla;
  uniform vec2 uPx;
  attribute vec4 aDato;
  varying vec4 vDato;
  varying float vAten;
  void main() {
    vDato = aDato;
    float sem = aDato.z;
    float libre = aDato.y;
    vec3 deriva = vec3(
      sin(uT * 0.11 + sem * 41.0), sin(uT * 0.09 + sem * 67.0), sin(uT * 0.07 + sem * 89.0));
    vec4 mv = modelViewMatrix * vec4(position + deriva * (0.35 * libre), 1.0);
    float px = 2.0 * max(-mv.z, 0.001) / (projectionMatrix[1][1] * uLienzo.y);
    float w = uTam * (0.6 + 0.8 * sem) * length(modelMatrix[0].xyz) / px;
    float wpx = clamp(w, uPx.x, uPx.y);
    float niebla = 1.0 - 0.78 * uNiebla * smoothstep(3.5, 14.0, length(mv.xyz) / length(modelMatrix[0].xyz));
    vAten = min(1.0, (w * w) / (wpx * wpx)) * niebla;
    gl_PointSize = wpx;
    gl_Position = projectionMatrix * mv;
  }
`;

// Marca de paso: un punto por filamento donde el haz se aprieta. Se enciende cuando la luz se detiene en él.
const FRAG_MARCA = /* glsl */ `
  uniform float uT;
  uniform float uRevelado;
  uniform float uDetalle;
  uniform float uBrillo;
  varying vec4 vDato;
  varying float vAten;
  ${GLSL_COMUN}
  void main() {
    vec2 q = gl_PointCoord * 2.0 - 1.0;
    float r2 = dot(q, q);
    if (r2 > 1.0) discard;
    float c = vDato.x;
    float pl = pulso(c, vDato.w, vDato.z, uT);
    vec3 col = AZUL * 0.5 + mix(HIELO, CALIDO, 0.85) * pl * 0.75;
    col = mix(col, LIMA * (0.3 + 1.4 * pl), vDato.y);
    float limite = mix(3.2, 6.6, uRevelado);
    float a = exp(-r2 * 3.0) * (1.0 - r2) * vAten * (0.3 + 0.7 * uDetalle) * (0.35 + 0.65 * pl);
    a *= 1.0 - smoothstep(limite - 0.9, limite, c);
    gl_FragColor = vec4(col * uBrillo, a);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

// Motas: lo que todavía no pertenece a ningún filamento. Espesas en el nudo; el aire se limpia paso a paso.
const FRAG_MOTA = /* glsl */ `
  uniform float uT;
  uniform float uBrillo;
  varying vec4 vDato;
  varying float vAten;
  ${GLSL_COMUN}
  void main() {
    vec2 q = gl_PointCoord * 2.0 - 1.0;
    float r2 = dot(q, q);
    if (r2 > 1.0) discard;
    float sem = vDato.z;
    float titila = 0.55 + 0.45 * sin(uT * (0.3 + sem) + sem * 97.0);
    vec3 col = mix(AZUL, HIELO, 0.25 + 0.35 * sem) * 0.6;
    gl_FragColor = vec4(col * uBrillo, (1.0 - r2) * vAten * titila * 0.55);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

// Halo del nudo: lo que se ve de lejos. Un resplandor que se alarga hacia donde el nudo se devana.
const VERT_HALO = /* glsl */ `
  uniform float uRadio;
  varying vec2 vQ;
  varying vec3 vEje;
  void main() {
    vQ = position.xy * 2.0;
    vec4 centro = modelViewMatrix * vec4(${NUDO[0].toFixed(2)}, 0.0, 0.0, 1.0);
    vec2 eje = (modelViewMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xy;
    float e = length(modelMatrix[0].xyz);
    float le = length(eje) / e;
    vEje = vec3(le > 1e-4 ? eje / (le * e) : vec2(1.0, 0.0), le);
    centro.xy += position.xy * 2.0 * uRadio * e;
    gl_Position = projectionMatrix * centro;
  }
`;

const FRAG_HALO = /* glsl */ `
  uniform float uHalo;
  uniform float uT;
  varying vec2 vQ;
  varying vec3 vEje;
  ${GLSL_COMUN}
  void main() {
    float a = dot(vQ, vEje.xy);
    float b = dot(vQ, vec2(-vEje.y, vEje.x));
    // Cabeza recogida, cola larga hacia donde el nudo se devana (más cuanto más de lado se mira).
    float encoge = mix(1.9, 2.6, vEje.z);
    float la = a > 0.0 ? a * mix(1.9, 1.0, vEje.z) : a * encoge;
    float r = length(vec2(la, b * 1.9));
    float respira = 0.92 + 0.08 * sin(uT * 0.4);
    float velo = exp(-r * r * 9.0) * 0.10;
    float nucleo = exp(-r * 20.0) * 0.40 * respira;
    float borde = 1.0 - smoothstep(0.8, 1.0, length(vQ));
    vec3 col = AZUL * velo * 1.6 + mix(AZUL, HIELO, 0.7) * nucleo;
    gl_FragColor = vec4(col * uHalo * borde, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

// ───────────────────────────── construcción ─────────────────────────────

export function crearMundo({ THREE, calidad = 'alto', movimientoReducido } = {}) {
  const nivel = NIVELES[calidad] ?? NIVELES.alto;
  const reducido = movimientoReducido
    ?? (typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const grupo = new THREE.Group();
  grupo.name = 'mundo-operis';
  const liberables = [];

  const comunes = {
    uT: { value: 0 },
    uLienzo: { value: new THREE.Vector2(1280, 720) },
    uRevelado: { value: 1 },
    uDetalle: { value: 1 },
    uNiebla: { value: 0 },
    uBrillo: { value: nivel.brillo },
  };
  const material = (vertexShader, fragmentShader, propios) => {
    const m = new THREE.ShaderMaterial({
      uniforms: { ...comunes, ...propios },
      vertexShader,
      fragmentShader,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
    });
    liberables.push(m);
    return m;
  };
  const esfera = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 12.5);

  // ── filamentos: una sola malla de cintas que miran a la cámara ──
  const filamentos = trazarFilamentos({ columnas: nivel.columnas, muestras: nivel.muestras });
  const M = nivel.muestras;
  const F = filamentos.length;
  const posiciones = new Float32Array(F * M * 2 * 3);
  const tangentes = new Float32Array(F * M * 2 * 3);
  const datos = new Float32Array(F * M * 2 * 4);
  const lados = new Float32Array(F * M * 2);
  const indices = new Uint32Array(F * (M - 1) * 6);
  let iv = 0;
  let ii = 0;
  for (const fil of filamentos) {
    const base = iv;
    for (let m = 0; m < M; m++) {
      const a = Math.max(0, m - 1) * 3;
      const b = Math.min(M - 1, m + 1) * 3;
      let tx = fil.pos[b] - fil.pos[a];
      let ty = fil.pos[b + 1] - fil.pos[a + 1];
      let tz = fil.pos[b + 2] - fil.pos[a + 2];
      const l = Math.hypot(tx, ty, tz) || 1;
      tx /= l; ty /= l; tz /= l;
      for (let lado = -1; lado <= 1; lado += 2) {
        posiciones.set([fil.pos[m * 3], fil.pos[m * 3 + 1], fil.pos[m * 3 + 2]], iv * 3);
        tangentes.set([tx, ty, tz], iv * 3);
        datos.set([fil.c[m], fil.des[m], fil.semilla, fil.cohorte], iv * 4);
        lados[iv] = lado * (fil.lima ? 2 : 1);
        iv++;
      }
      if (m < M - 1) {
        const v = base + m * 2;
        indices.set([v, v + 1, v + 2, v + 1, v + 3, v + 2], ii);
        ii += 6;
      }
    }
  }
  const geoFil = new THREE.BufferGeometry();
  geoFil.setAttribute('position', new THREE.BufferAttribute(posiciones, 3));
  geoFil.setAttribute('tangente', new THREE.BufferAttribute(tangentes, 3));
  geoFil.setAttribute('aDato', new THREE.BufferAttribute(datos, 4));
  geoFil.setAttribute('aLado', new THREE.BufferAttribute(lados, 1));
  geoFil.setIndex(new THREE.BufferAttribute(indices, 1));
  geoFil.boundingSphere = esfera.clone();
  liberables.push(geoFil);
  const mallaFil = new THREE.Mesh(geoFil, material(VERT_FILAMENTO, FRAG_FILAMENTO, {
    uAncho: { value: 0.014 },
    uPx: { value: new THREE.Vector2(nivel.pxMin, 4.5) },
  }));
  mallaFil.name = 'filamentos';
  mallaFil.renderOrder = 1;
  // El grosor mínimo se mide en píxeles: hace falta el alto real del lienzo de quien dibuja.
  const tam = new THREE.Vector2();
  mallaFil.onBeforeRender = (renderer) => {
    const destino = renderer.getRenderTarget();
    if (destino) tam.set(destino.width, destino.height); else renderer.getDrawingBufferSize(tam);
    comunes.uLienzo.value.copy(tam);
  };
  grupo.add(mallaFil);

  // ── marcas de paso: donde el haz se aprieta ──
  const posMarca = new Float32Array(F * PASOS.length * 3);
  const datMarca = new Float32Array(F * PASOS.length * 4);
  let im = 0;
  for (const fil of filamentos) {
    for (let k = 0; k < PASOS.length; k++) {
      const h = hueco(PASOS[k], fil.capa, fil.zn, fil.dz, fil.dy);
      posMarca.set(enCauce(PASOS[k], h.oy, h.oz), im * 3);
      datMarca.set([k + 1, fil.lima ? 1 : 0, fil.semilla, fil.cohorte], im * 4);
      im++;
    }
  }
  const geoMarca = new THREE.BufferGeometry();
  geoMarca.setAttribute('position', new THREE.BufferAttribute(posMarca, 3));
  geoMarca.setAttribute('aDato', new THREE.BufferAttribute(datMarca, 4));
  geoMarca.boundingSphere = esfera.clone();
  liberables.push(geoMarca);
  // En las marcas aDato.y es la bandera lima, no la deriva: el sombreador de vértices la usa como «libre»,
  // así que la marca lima deriva un poco. Es deliberadamente la única que no está quieta.
  const marcas = new THREE.Points(geoMarca, material(VERT_PUNTO, FRAG_MARCA, {
    uTam: { value: 0.07 },
    uPx: { value: new THREE.Vector2(1.5, 6) },
  }));
  marcas.name = 'marcas-de-paso';
  marcas.renderOrder = 2;
  grupo.add(marcas);

  // ── motas ──
  const r = azar(SEMILLA * 104729 + 5);
  const gauss = () => (r() + r() + r() + r() - 2) / 2; // ≈ normal, acotada en ±1
  const posMota = new Float32Array(nivel.motas * 3);
  const datMota = new Float32Array(nivel.motas * 4);
  for (let i = 0; i < nivel.motas; i++) {
    let p;
    if (r() < 0.62) {
      p = [NUDO[0] + gauss() * 3.3, gauss() * 3.3, gauss() * 3.3];
    } else {
      const u = r() ** 1.8; // se enrarecen al avanzar
      const x = X_SALIDA + (X_FIN - X_SALIDA) * u;
      const { i: k, f } = pasoDe(x);
      const ancho = mezcla(ANCHO[k], ANCHO[k + 1], f);
      p = enCauce(x, gauss() * (1.2 + 1.6 * (1 - u)), gauss() * (0.9 + ancho * 0.6));
    }
    posMota.set(p, i * 3);
    datMota.set([0, 1, r(), 0], i * 4);
  }
  const geoMota = new THREE.BufferGeometry();
  geoMota.setAttribute('position', new THREE.BufferAttribute(posMota, 3));
  geoMota.setAttribute('aDato', new THREE.BufferAttribute(datMota, 4));
  geoMota.boundingSphere = esfera.clone();
  liberables.push(geoMota);
  const motas = new THREE.Points(geoMota, material(VERT_PUNTO, FRAG_MOTA, {
    uTam: { value: 0.035 },
    uPx: { value: new THREE.Vector2(1.2, 3.2) },
  }));
  motas.name = 'motas';
  motas.renderOrder = 0;
  grupo.add(motas);

  // ── halo del nudo ──
  const geoHalo = new THREE.PlaneGeometry(1, 1);
  geoHalo.boundingSphere = esfera.clone();
  liberables.push(geoHalo);
  const halo = new THREE.Mesh(geoHalo, material(VERT_HALO, FRAG_HALO, {
    uRadio: { value: 5.0 },
    uHalo: { value: 1 },
  }));
  halo.name = 'halo-del-nudo';
  halo.renderOrder = 0;
  grupo.add(halo);

  // ── anclajes: dónde se engancha lo demás (relaciones artísticas, no flujos de datos) ──
  const extremo = (tipo) => {
    const s = [0, 0, 0];
    let n = 0;
    for (const fil of filamentos) {
      if (fil.cabo !== tipo) continue;
      const m = (M - 1) * 3;
      s[0] += fil.pos[m]; s[1] += fil.pos[m + 1]; s[2] += fil.pos[m + 2];
      n++;
    }
    return s.map((v) => +(v / Math.max(1, n)).toFixed(3));
  };
  const unidad = (v) => { const l = Math.hypot(...v) || 1; return v.map((x) => +(x / l).toFixed(3)); };
  const suspension = enCauce(7.4, 0.0, 2.4).map((v) => +v.toFixed(3));
  const mirada = enCauce(2.4, 0.0, -1.8).map((v) => +v.toFixed(3));
  const alto = extremo('alto');
  const bajo = extremo('bajo');
  const anclajes = [
    { id: 'origen', posicion: [-9.4, 0.3, 0], direccion: [-1, 0, 0], papel: 'Por detrás del nudo: por aquí entra lo que llega enredado desde otro mundo.' },
    { id: 'suspension', posicion: suspension, direccion: unidad(mirada.map((v, i) => v - suspension[i])), papel: 'Entre las dos capas centrales del tramo despejado: donde se queda suspendido el colibrí y a donde llega la cámara, mirando hacia el nudo.' },
    { id: 'salida-alta', posicion: alto, direccion: unidad([0.55, 0.8, -0.2]), papel: 'Cabos ordenados que se sueltan hacia arriba: enganche hacia un mundo situado por encima.' },
    { id: 'salida-baja', posicion: bajo, direccion: unidad([0.55, -0.8, 0.25]), papel: 'Cabos ordenados que se sueltan hacia abajo: enganche hacia un mundo situado por debajo.' },
    { id: 'fin', posicion: enCauce(X_FIN, 0, 0).map((v) => +v.toFixed(3)), direccion: [1, 0, 0], papel: 'Final del cauce: por aquí sigue el viaje del colibrí hacia la escena siguiente.' },
  ];

  const presupuesto = {
    calidad: NIVELES[calidad] ? calidad : 'alto',
    filamentos: F,
    muestras_por_filamento: M,
    triangulos: F * (M - 1) * 2 + 2,
    vertices: F * M * 2 + 4,
    puntos: F * PASOS.length + nivel.motas,
    llamadas_de_dibujo: 4,
    texturas: 0,
    semilla: SEMILLA,
  };

  const T_QUIETO = 9.2; // instante compuesto para movimiento reducido: una franja detenida en cada paso
  function actualizar(t = 0, progreso = 1) {
    const p = Math.min(1, Math.max(0, progreso));
    comunes.uT.value = reducido ? T_QUIETO : t;
    comunes.uRevelado.value = suave(p / 0.42);
    comunes.uDetalle.value = suave((p - 0.4) / 0.5);
    comunes.uNiebla.value = suave((p - 0.62) / 0.33);
    halo.material.uniforms.uHalo.value = mezcla(1.0, 0.22, suave(p / 0.6));
  }
  actualizar(0, 1);

  function liberar() {
    for (const o of [...grupo.children]) grupo.remove(o);
    for (const x of liberables) x.dispose();
    liberables.length = 0;
    mallaFil.onBeforeRender = () => {};
  }

  return { grupo, actualizar, liberar, anclajes, presupuesto, movimientoReducido: Boolean(reducido) };
}
