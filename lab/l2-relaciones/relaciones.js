// ES-0031 · Relaciones: filamentos orgánicos, partículas y campo de flujo.
// Módulo integrable, sin dependencias propias: recibe THREE (0.187.0) desde quien lo usa.
//
//   const rel = crearRelaciones({ THREE, puntos, calidad });
//   escena.add(rel.grupo);
//   rel.actualizar(t, progreso);      // t en segundos (tiempo), progreso 0–1 (scroll)
//   rel.liberar();
//
// Dos llamadas de dibujo en total: una malla con todas las hebras y una nube de puntos.
// Todo el movimiento se calcula en el shader a partir de (semilla, t, progreso): no hay estado
// que integrar, así que ir hacia atrás con el scroll devuelve exactamente la imagen anterior.
//
// Significado (ver relaciones.md): un filamento dice «pertenece a la misma casa», no «intercambia
// datos». Por eso nada viaja a lo largo del filamento: las partículas se posan junto a él, no lo recorren.

export const NIVELES = {
  alto: { hebras: 5, segmentos: 64, particulas: 1400, estela: 4, foco: true, trazo: true },
  medio: { hebras: 3, segmentos: 40, particulas: 700, estela: 2, foco: true, trazo: true },
  bajo: { hebras: 2, segmentos: 24, particulas: 280, estela: 0, foco: false, trazo: false },
};

/** Valores por defecto de los parámetros ajustables (unidades de escena salvo indicación). */
export const PARAMETROS = {
  grosor: 0.05, // ancho de la hebra principal
  vaiven: 0.22, // amplitud con que el campo mece los filamentos
  deriva: 0.6, // amplitud con que el campo desplaza las partículas
  tension: null, // 0 laxo … 1 tenso; null = sale del progreso
  niebla: 0.045, // densidad de la niebla exponencial (por unidad de distancia)
  atenua: 1, // 1 = el tamaño cae con la distancia; 0 = tamaño constante en pantalla
  foco: 8, // distancia enfocada
  apertura: 0.004, // desenfoque por unidad de distancia fuera de foco
  atraccion: 1, // cuánto se posan las partículas ligadas junto a su filamento
  radio: 0.22, // radio del halo de partículas alrededor del filamento
  tam: 0.035, // diámetro de una partícula
  estira: 1.4, // alargamiento de la partícula en la dirección del campo (0 = redonda)
  escalaCampo: 0.55, // frecuencia espacial del campo
  intensidad: 0.85, // opacidad de los filamentos
  intensidadParticulas: 0.7, // opacidad de las partículas
  radioEstela: 1.1, // alcance de la estela del colibrí
  fuerzaEstela: 0.45, // desplazamiento máximo que produce la estela
  densidad: null, // partículas dibujadas; null = todas las creadas
};

// Colores en valores de pantalla (sRGB): el shader no convierte el espacio de color.
// El lima es provisional: no se leyó el token de marca en este encargo.
export const COLORES = {
  filamento: '#2f55c8',
  nucleo: '#a3b9ff',
  lejos: '#16255e',
  particula: '#8ea6f0',
  lima: '#c6f24e',
};

const T_FIJO = 7; // instante congelado para movimiento reducido
const PASO_ESTELA = 0.22; // segundos entre muestras de la estela
const DOS_PI = Math.PI * 2;

/** Generador con semilla (mulberry32). Nunca Math.random(). */
function azar(semilla) {
  let a = semilla >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const suave = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

function hexAVector(THREE, hex) {
  const n = parseInt(hex.slice(1), 16);
  return new THREE.Vector3(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
}

/** Curva de un filamento: Bézier cúbica laxa y su versión recta (tensa), con trenzado por hebra. */
function crearCurva(THREE, A, B, rng) {
  const d = new THREE.Vector3().subVectors(B, A);
  const L = d.length() || 1;
  const dir = d.clone().divideScalar(L);
  const ref = Math.abs(dir.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
  const e1 = new THREE.Vector3().crossVectors(dir, ref).normalize();
  const e2 = new THREE.Vector3().crossVectors(dir, e1).normalize();
  // Sale con libertad y llega más recogido: así no rodea el destino antes de tocarlo.
  const holgura = Math.min(0.16 * L, 1.4);
  const control = (u, k) => A.clone().addScaledVector(d, u)
    .addScaledVector(e1, (rng() * 2 - 1) * holgura * k)
    .addScaledVector(e2, (rng() * 2 - 1) * holgura * k);
  const c1 = control(0.3, 1);
  const c2 = control(0.7, 0.5);
  return {
    L,
    punto(u, hebra, recta, salida) {
      const v = 1 - u;
      if (recta) salida.copy(A).addScaledVector(d, u);
      else {
        salida.set(0, 0, 0).addScaledVector(A, v * v * v).addScaledVector(c1, 3 * v * v * u)
          .addScaledVector(c2, 3 * v * u * u).addScaledVector(B, u * u * u);
      }
      if (hebra && hebra.radio > 0) {
        const r = hebra.radio * L * Math.pow(Math.max(0, Math.sin(Math.PI * u)), 0.7) * (recta ? 0.35 : 1);
        const ang = hebra.fase + hebra.vueltas * DOS_PI * u;
        salida.addScaledVector(e1, Math.cos(ang) * r).addScaledVector(e2, Math.sin(ang) * r);
      }
      return salida;
    },
  };
}

// ───────────────────────────── GLSL ─────────────────────────────

// Campo ABC (Arnold–Beltrami–Childress): tres senos, sin divergencia, así que las partículas
// no se amontonan ni dejan huecos. Lo comparten filamentos y partículas: se mecen juntos.
const GLSL_COMUN = /* glsl */ `
uniform float uT;
uniform float uEscalaCampo;
uniform float uRadioEstela;
#if NE > 0
uniform vec4 uEstela[NE];
uniform vec3 uEstelaVel[NE];
#endif

vec3 campo(vec3 p, float t) {
  vec3 q = p * uEscalaCampo;
  float a = q.z + t * 0.31;
  float b = q.x + t * 0.27;
  float c = q.y - t * 0.23;
  return vec3(sin(a) + 0.61 * cos(c), 0.82 * sin(b) + cos(a), 0.61 * sin(c) + 0.82 * cos(b));
}

// Estela: cada muestra reciente del paso del colibrí empuja en su dirección y arremolina alrededor.
vec3 estela(vec3 p) {
  vec3 d = vec3(0.0);
  #if NE > 0
  for (int i = 0; i < NE; i++) {
    vec3 r = p - uEstela[i].xyz;
    float w = uEstela[i].w * exp(-dot(r, r) / (uRadioEstela * uRadioEstela));
    d += w * (uEstelaVel[i] + cross(uEstelaVel[i], r) * (0.9 / uRadioEstela));
  }
  #endif
  return d;
}
`;

const VERT_FILAMENTO = /* glsl */ `
attribute vec3 aRecta;
attribute vec3 aTan;
attribute vec3 aTanR;
attribute vec4 aDatos; // u, lado, (libre), índice de filamento
attribute vec4 aHebra; // retraso 0–1, grosor relativo, fase, (libre)
uniform float uCrece[NF];
uniform float uRetira[NF];
uniform float uTension;
uniform float uGrosor;
uniform float uVaiven;
uniform float uNiebla;
uniform float uFoco;
uniform float uApertura;
uniform float uAtenua;
uniform float uPxAlto;
varying float vLado;
varying float vAlfa;
varying float vDetras;
varying float vYema;
varying float vHalo;
varying float vNiebla;
${GLSL_COMUN}
void main() {
  float u = aDatos.x;
  float lado = aDatos.y;
  int f = int(aDatos.w + 0.5);
  float g = uCrece[f];
  float ret = uRetira[f];
  // La hebra exploradora (retraso 0) llega primero y es la última en retirarse.
  float gh = clamp(g * 1.35 - aHebra.x * 0.35, 0.0, 1.0);
  float rh = clamp(ret * 1.5 - (1.0 - aHebra.x) * 0.5, 0.0, 1.0);

  float tens = clamp(uTension, 0.0, 1.0);
  vec3 c = mix(position, aRecta, tens);
  vec3 tg = normalize(mix(aTan, aTanR, tens));
  float amarre = sin(3.14159265 * u); // los extremos no se mueven
  c += (campo(c, uT) * uVaiven * (1.0 - 0.75 * tens) + estela(c)) * amarre;

  vec4 mv = modelViewMatrix * vec4(c, 1.0);
  float dist = max(-mv.z, 0.05);
  vec3 tv = normalize((modelViewMatrix * vec4(tg, 0.0)).xyz);
  vec3 lat = normalize(cross(tv, normalize(mv.xyz)) + vec3(0.0, 1e-4, 0.0));

  float detras = gh - u; // > 0: la cabeza ya pasó por aquí
  float punta = smoothstep(0.0, 0.10, detras);
  float madurez = 0.35 + 0.65 * smoothstep(0.0, 0.55, detras); // engorda por detrás de la cabeza
  float raiz = 0.3 + 0.7 * smoothstep(0.0, 0.10, u) * smoothstep(0.0, 0.10, 1.0 - u);
  float onda = 0.72 + 0.28 * sin(u * 11.0 + aHebra.z * 6.2831853 + uT * 0.25);
  float exploradora = step(aHebra.x, 0.01);
  float creciendo = smoothstep(0.0, 0.03, g) * (1.0 - smoothstep(0.93, 1.0, g));
  // Yema: mientras crece, la cabeza de la hebra exploradora no se afila; se redondea en un tramo corto.
  float yema = exploradora * creciendo * exp(-pow(detras / 0.045, 2.0));
  float cuerpo = mix(punta * madurez, smoothstep(0.0, 0.02, detras), yema) * raiz * onda * (1.0 + 0.5 * yema);
  // La hebra principal lleva un halo: el triple de ancho, con el núcleo en el tercio central.
  float w = uGrosor * aHebra.y * cuerpo * step(0.0, detras) * (1.0 - rh) * (1.0 + 2.0 * exploradora);

  float pxU = uPxAlto * projectionMatrix[1][1] / (2.0 * dist); // píxeles por unidad a esta distancia
  float w0 = mix(w * dist / max(uFoco, 0.01), w, uAtenua);
  float wf = w0 + uApertura * abs(dist - uFoco);
  float alfa = w0 / max(wf, 1e-5); // desenfocar reparte la misma luz en más ancho
  float wpx = wf * pxU;
  if (wpx < 1.5) { // nunca más fino que 1,5 px: se apaga en vez de parpadear
    alfa *= wpx / 1.5;
    wf = 1.5 / pxU;
  }
  mv.xyz += lat * lado * 0.5 * wf;

  vLado = lado;
  vAlfa = alfa * (1.0 - rh);
  vDetras = detras;
  vYema = exploradora * creciendo;
  vHalo = exploradora;
  vNiebla = exp(-uNiebla * dist);
  gl_Position = projectionMatrix * mv;
}
`;

const FRAG_FILAMENTO = /* glsl */ `
uniform vec3 uColor;
uniform vec3 uColorNucleo;
uniform vec3 uColorLejos;
uniform vec3 uLima;
uniform float uIntensidad;
varying float vLado;
varying float vAlfa;
varying float vDetras;
varying float vYema;
varying float vHalo;
varying float vNiebla;
void main() {
  if (vDetras <= 0.0) discard;
  float ancho = 1.0 - vLado * vLado;
  float l = vLado * (1.0 + 2.0 * vHalo);
  float nucleo = 1.0 - min(l * l, 1.0);
  nucleo *= nucleo;
  float perfil = nucleo + vHalo * 0.16 * ancho * ancho;
  float yema = vYema * exp(-pow(vDetras / 0.022, 2.0)); // único acento lima: la yema que crece
  vec3 col = mix(uColor, uColorNucleo, nucleo * 0.55);
  col = mix(uColorLejos, col, vNiebla);
  col = mix(col, uLima, yema);
  float alfa = vAlfa * perfil * uIntensidad * vNiebla * (1.0 + 0.8 * yema) * smoothstep(0.0, 0.008, vDetras);
  gl_FragColor = vec4(col, alfa);
}
`;

const VERT_PARTICULA = /* glsl */ `
attribute vec3 aAncla;
attribute vec3 aAnclaR;
attribute vec4 aDatos; // semilla, u de su ancla, índice de filamento (−1 = libre), tamaño relativo
uniform float uCrece[NF];
uniform float uRetira[NF];
uniform float uTension;
uniform float uVaiven;
uniform float uDeriva;
uniform float uAtraccion;
uniform float uRadio;
uniform float uTam;
uniform float uNiebla;
uniform float uFoco;
uniform float uApertura;
uniform float uAtenua;
uniform float uEstira;
uniform float uPxAlto;
uniform float uAspecto;
varying float vAlfa;
varying vec2 vDir;
varying float vEstira;
${GLSL_COMUN}
void main() {
  float s = aDatos.x;
  vec3 F = campo(position, uT);
  vec3 p = position + F * uDeriva;
  vec3 est = estela(p);
  p += est;

  float at = 0.0;
  if (aDatos.z > -0.5) {
    int f = int(aDatos.z + 0.5);
    float tens = clamp(uTension, 0.0, 1.0);
    vec3 a0 = mix(aAncla, aAnclaR, tens);
    a0 += (campo(a0, uT) * uVaiven * (1.0 - 0.75 * tens) + estela(a0)) * sin(3.14159265 * aDatos.y);
    vec3 dirS = normalize(vec3(sin(s * 91.7), cos(s * 53.3), sin(s * 27.1 + 1.0))
      + 0.35 * campo(a0 * 2.0 + s * 10.0, uT * 0.6));
    float crecido = smoothstep(0.0, 0.10, uCrece[f] - aDatos.y); // solo donde el filamento ya existe
    at = uAtraccion * crecido * (1.0 - uRetira[f]);
    vec3 cerca = a0 + dirS * uRadio * (0.25 + 0.75 * fract(s * 7.13));
    p = mix(p, cerca, at * (0.55 + 0.45 * fract(s * 3.7)));
  }

  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  float dist = max(-mv.z, 0.05);
  float escala = uPxAlto * projectionMatrix[1][1] * 0.5;
  float pxU = escala / dist;
  float tam = aDatos.w * uTam;
  float px0 = mix(tam * escala / max(uFoco, 0.01), tam * pxU, uAtenua);
  float px = px0 + uApertura * abs(dist - uFoco) * pxU;
  float alfa = (px0 * px0) / max(px * px, 1e-5);
  if (px < 2.0) {
    alfa *= (px * px) / 4.0;
    px = 2.0;
  }
  px = min(px, 48.0);

  // Dirección del campo en pantalla, para alargar la partícula a lo largo de él.
  vec3 v = F * uDeriva + est * 2.0 + vec3(1e-4, 0.0, 0.0);
  vec4 c0 = projectionMatrix * mv;
  vec4 c1 = projectionMatrix * (mv + vec4((modelViewMatrix * vec4(normalize(v), 0.0)).xyz * 0.1, 0.0));
  vec2 d2 = c1.xy / c1.w - c0.xy / c0.w;
  d2.x *= uAspecto;
  vDir = dot(d2, d2) > 1e-12 ? normalize(d2) : vec2(1.0, 0.0);
  vEstira = uEstira * (1.0 - at); // posada junto al filamento vuelve a ser redonda
  vAlfa = alfa * exp(-uNiebla * dist) * (0.55 + 0.45 * fract(s * 5.3)) * (1.0 + 0.6 * at);
  gl_PointSize = px * (1.0 + vEstira);
  gl_Position = c0;
}
`;

const FRAG_PARTICULA = /* glsl */ `
uniform vec3 uColorP;
uniform float uIntensidadP;
varying float vAlfa;
varying vec2 vDir;
varying float vEstira;
void main() {
  vec2 q = gl_PointCoord - 0.5;
  q.y = -q.y;
  float a = dot(q, vDir);
  float b = dot(q, vec2(-vDir.y, vDir.x)) * (1.0 + vEstira);
  float m = exp(-(a * a + b * b) * 18.0) - 0.011;
  if (m <= 0.0) discard;
  gl_FragColor = vec4(uColorP, vAlfa * m * uIntensidadP);
}
`;

// ───────────────────────────── geometría ─────────────────────────────

function construirFilamentos(THREE, curvas, vigores, nivel, rng) {
  const H = nivel.hebras;
  const S = nivel.segmentos;
  const porHebra = (S + 1) * 2;
  const nV = curvas.length * H * porHebra;
  const pos = new Float32Array(nV * 3);
  const recta = new Float32Array(nV * 3);
  const tan = new Float32Array(nV * 3);
  const tanR = new Float32Array(nV * 3);
  const datos = new Float32Array(nV * 4);
  const hebras = new Float32Array(nV * 4);
  const indices = new (nV > 65535 ? Uint32Array : Uint16Array)(curvas.length * H * S * 6);
  const p = new THREE.Vector3();
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const EPS = 0.5 / S;
  let v = 0;
  let k = 0;
  curvas.forEach((curva, f) => {
    for (let h = 0; h < H; h++) {
      const exploradora = h === 0;
      const hebra = {
        fase: rng() * DOS_PI,
        radio: exploradora ? 0 : 0.008 + 0.012 * rng(),
        vueltas: (0.6 + 0.8 * rng()) * (rng() < 0.5 ? -1 : 1),
      };
      const retraso = H > 1 ? h / (H - 1) : 0;
      const grosorRel = (exploradora ? 1 : 0.45 + 0.35 * rng()) * (vigores[f] ?? 1);
      const fase = rng();
      const base = v;
      for (let i = 0; i <= S; i++) {
        const u = i / S;
        const u0 = Math.max(0, u - EPS);
        const u1 = Math.min(1, u + EPS);
        for (let lado = -1; lado <= 1; lado += 2) {
          curva.punto(u, hebra, false, p).toArray(pos, v * 3);
          curva.punto(u1, hebra, false, a).sub(curva.punto(u0, hebra, false, b)).normalize().toArray(tan, v * 3);
          curva.punto(u, hebra, true, p).toArray(recta, v * 3);
          curva.punto(u1, hebra, true, a).sub(curva.punto(u0, hebra, true, b)).normalize().toArray(tanR, v * 3);
          datos.set([u, lado, 0, f], v * 4);
          hebras.set([retraso, grosorRel, fase, 0], v * 4);
          v++;
        }
        if (i < S) {
          const j = base + i * 2;
          indices.set([j, j + 1, j + 2, j + 1, j + 3, j + 2], k);
          k += 6;
        }
      }
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aRecta', new THREE.BufferAttribute(recta, 3));
  g.setAttribute('aTan', new THREE.BufferAttribute(tan, 3));
  g.setAttribute('aTanR', new THREE.BufferAttribute(tanR, 3));
  g.setAttribute('aDatos', new THREE.BufferAttribute(datos, 4));
  g.setAttribute('aHebra', new THREE.BufferAttribute(hebras, 4));
  g.setIndex(new THREE.BufferAttribute(indices, 1));
  return g;
}

function construirParticulas(THREE, puntos, curvas, cantidad, ligadas, rng) {
  const caja = new THREE.Box3().setFromPoints(puntos);
  const lado = caja.getSize(new THREE.Vector3());
  caja.expandByScalar(2.5 + 0.15 * Math.max(lado.x, lado.y, lado.z));
  caja.getSize(lado);
  const pos = new Float32Array(cantidad * 3);
  const ancla = new Float32Array(cantidad * 3);
  const anclaR = new Float32Array(cantidad * 3);
  const datos = new Float32Array(cantidad * 4);
  const p = new THREE.Vector3();
  const q = new THREE.Vector3();
  const total = curvas.reduce((s, c) => s + c.L, 0);
  for (let i = 0; i < cantidad; i++) {
    const semilla = rng();
    const tam = 0.6 + 0.8 * rng() + (rng() < 0.06 ? 1.2 : 0);
    let f = -1;
    let u = 0;
    if (curvas.length && rng() < ligadas) {
      // Filamento elegido en proporción a su longitud: misma densidad lineal en todos.
      let r = rng() * total;
      f = 0;
      while (f < curvas.length - 1 && r > curvas[f].L) { r -= curvas[f].L; f++; }
      u = rng();
      const curva = curvas[f];
      curva.punto(u, null, false, p).toArray(ancla, i * 3);
      curva.punto(u, null, true, q).toArray(anclaR, i * 3);
      // Parte de cerca: posarse es una condensación local, no un viaje.
      const radio = (0.5 + 0.1 * curva.L) * Math.sqrt(rng());
      const z = rng() * 2 - 1;
      const ang = rng() * DOS_PI;
      const h = Math.sqrt(1 - z * z);
      p.x += Math.cos(ang) * h * radio;
      p.y += Math.sin(ang) * h * radio;
      p.z += z * radio;
    } else {
      p.set(caja.min.x + rng() * lado.x, caja.min.y + rng() * lado.y, caja.min.z + rng() * lado.z);
    }
    p.toArray(pos, i * 3);
    datos.set([semilla, u, f, tam], i * 4);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aAncla', new THREE.BufferAttribute(ancla, 3));
  g.setAttribute('aAnclaR', new THREE.BufferAttribute(anclaR, 3));
  g.setAttribute('aDatos', new THREE.BufferAttribute(datos, 4));
  return g;
}

// ───────────────────────────── API ─────────────────────────────

/**
 * @param {object} o
 * @param {object} o.THREE              Three.js 0.187.0
 * @param {Array}  o.puntos             posiciones de anclaje (Vector3 o [x, y, z])
 * @param {string} [o.calidad]          'alto' | 'medio' | 'bajo'
 * @param {Array}  [o.enlaces]          pares [de, a] de índices; por defecto, del punto 0 a cada uno de los demás
 * @param {Array}  [o.vigores]          grosor relativo por enlace (1 por defecto)
 * @param {number} [o.semilla]
 * @param {boolean} [o.movimientoReducido]  estado fijo: sin deriva, sin vaivén en el tiempo y sin estela
 * @param {number} [o.particulas]       cantidad creada (por defecto, la del nivel)
 * @param {number} [o.ligadas]          fracción de partículas asociadas a un filamento (0,45)
 * @param {object} [o.colores]          sustituye entradas de COLORES
 * @returns {{grupo, actualizar(t, progreso, extra?), ajustar(parametros), info(), liberar()}}
 */
export function crearRelaciones({
  THREE, puntos, calidad = 'alto', enlaces, vigores = [], semilla = 31,
  movimientoReducido = false, particulas, ligadas = 0.45, colores = {},
}) {
  const nivel = NIVELES[calidad] ?? NIVELES.alto;
  const pts = puntos.map((p) => (Array.isArray(p) ? new THREE.Vector3(...p) : p.clone()));
  const pares = (enlaces ?? pts.slice(1).map((_, i) => [0, i + 1]))
    .filter(([a, b]) => pts[a] && pts[b] && a !== b);
  const paleta = { ...COLORES, ...colores };
  const param = { ...PARAMETROS };
  const NF = Math.max(1, pares.length);
  const NE = movimientoReducido ? 0 : nivel.estela;

  // Flujos de azar separados: cambiar las partículas no desplaza los filamentos.
  const rngCurvas = azar(semilla);
  const rngHebras = azar(semilla + 101);
  const rngParticulas = azar(semilla + 202);
  const curvas = pares.map(([a, b]) => crearCurva(THREE, pts[a], pts[b], rngCurvas));

  const U = {
    uT: { value: 0 },
    uEscalaCampo: { value: param.escalaCampo },
    uRadioEstela: { value: param.radioEstela },
    uEstela: { value: Array.from({ length: Math.max(1, NE) }, () => new THREE.Vector4()) },
    uEstelaVel: { value: Array.from({ length: Math.max(1, NE) }, () => new THREE.Vector3()) },
    uCrece: { value: new Float32Array(NF) },
    uRetira: { value: new Float32Array(NF) },
    uTension: { value: 0 },
    uGrosor: { value: param.grosor },
    uVaiven: { value: param.vaiven },
    uDeriva: { value: param.deriva },
    uAtraccion: { value: param.atraccion },
    uRadio: { value: param.radio },
    uTam: { value: param.tam },
    uNiebla: { value: param.niebla },
    uFoco: { value: param.foco },
    uApertura: { value: param.apertura },
    uAtenua: { value: param.atenua },
    uEstira: { value: param.estira },
    uPxAlto: { value: 900 },
    uAspecto: { value: 1.6 },
    uIntensidad: { value: param.intensidad },
    uIntensidadP: { value: param.intensidadParticulas },
    uColor: { value: hexAVector(THREE, paleta.filamento) },
    uColorNucleo: { value: hexAVector(THREE, paleta.nucleo) },
    uColorLejos: { value: hexAVector(THREE, paleta.lejos) },
    uColorP: { value: hexAVector(THREE, paleta.particula) },
    uLima: { value: hexAVector(THREE, paleta.lima) },
  };
  const comun = {
    uniforms: U,
    defines: { NF, NE },
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    toneMapped: false,
  };

  const grupo = new THREE.Group();
  grupo.name = 'relaciones';
  const tamano = new THREE.Vector2();
  const medirLienzo = (renderer) => {
    renderer.getDrawingBufferSize(tamano);
    U.uPxAlto.value = tamano.y;
    U.uAspecto.value = tamano.x / Math.max(1, tamano.y);
  };

  let malla = null;
  if (curvas.length) {
    malla = new THREE.Mesh(
      construirFilamentos(THREE, curvas, vigores, nivel, rngHebras),
      new THREE.ShaderMaterial({ ...comun, vertexShader: VERT_FILAMENTO, fragmentShader: FRAG_FILAMENTO, side: THREE.DoubleSide }),
    );
    malla.name = 'filamentos';
    malla.frustumCulled = false; // el shader desplaza los vértices
    malla.onBeforeRender = medirLienzo;
    grupo.add(malla);
  }

  const cantidad = Math.max(0, Math.floor(particulas ?? nivel.particulas));
  let nube = null;
  if (cantidad > 0) {
    nube = new THREE.Points(
      construirParticulas(THREE, pts, curvas, cantidad, ligadas, rngParticulas),
      new THREE.ShaderMaterial({ ...comun, vertexShader: VERT_PARTICULA, fragmentShader: FRAG_PARTICULA }),
    );
    nube.name = 'particulas';
    nube.frustumCulled = false;
    nube.onBeforeRender = medirLienzo;
    grupo.add(nube);
  }

  // Estela: anillo de muestras de la posición del colibrí, tomadas a paso fijo.
  const estela = {
    indice: -1, tMuestra: -Infinity, tPrevio: null, previa: new THREE.Vector3(),
    nacidas: new Array(Math.max(1, NE)).fill(-Infinity),
    empujes: Array.from({ length: Math.max(1, NE) }, () => new THREE.Vector3()),
  };
  const vel = new THREE.Vector3();
  function actualizarEstela(t, ave) {
    if (NE === 0) return;
    if (estela.tPrevio !== null && t < estela.tPrevio) { // el tiempo retrocedió: se olvida la estela
      estela.nacidas.fill(-Infinity);
      estela.tMuestra = -Infinity;
      estela.tPrevio = null;
    }
    if (ave) {
      if (estela.tPrevio !== null && t - estela.tMuestra >= PASO_ESTELA) {
        const dt = Math.max(1e-3, t - estela.tPrevio);
        vel.subVectors(ave, estela.previa).divideScalar(dt);
        const rapidez = vel.length();
        if (rapidez > 1e-4) vel.multiplyScalar(Math.min(rapidez, 4) / 4 / rapidez); // dirección × rapidez relativa (tope 4 u/s)
        estela.indice = (estela.indice + 1) % NE;
        U.uEstela.value[estela.indice].set(ave.x, ave.y, ave.z, 0);
        estela.empujes[estela.indice].copy(vel);
        estela.nacidas[estela.indice] = t;
        estela.tMuestra = t;
        estela.previa.copy(ave);
        estela.tPrevio = t;
      } else if (estela.tPrevio === null) {
        estela.previa.copy(ave);
        estela.tPrevio = t;
        estela.tMuestra = t;
      }
    }
    const vida = NE * PASO_ESTELA;
    for (let i = 0; i < NE; i++) {
      const edad = t - estela.nacidas[i];
      // Entra suave y llega a cero justo antes de ser sustituida: sin saltos.
      U.uEstela.value[i].w = Number.isFinite(edad) ? suave(0, PASO_ESTELA, edad) * (1 - suave(vida - PASO_ESTELA, vida, edad)) : 0;
      U.uEstelaVel.value[i].copy(estela.empujes[i]).multiplyScalar(param.fuerzaEstela);
    }
  }

  /** Ventana de crecimiento del filamento i dentro del progreso: escalonadas, uno tras otro. */
  const ventana = (i, progreso) => {
    const inicio = 0.08 + (0.5 * i) / NF;
    return suave(inicio, inicio + 0.38, progreso);
  };

  return {
    grupo,
    nivel: { nombre: NIVELES[calidad] ? calidad : 'alto', ...nivel },

    /**
     * @param {number} t         segundos (se ignora con movimiento reducido)
     * @param {number} progreso  0–1, cuánto se ha revelado
     * @param {object} [extra]   { crecimientos: number[], retiros: number[], ave: Vector3 }
     */
    actualizar(t, progreso, extra = {}) {
      const p = Math.min(1, Math.max(0, progreso));
      const tt = movimientoReducido ? T_FIJO : t;
      U.uT.value = tt;
      for (let i = 0; i < NF; i++) {
        U.uCrece.value[i] = Math.min(1, Math.max(0, extra.crecimientos?.[i] ?? ventana(i, p)));
        U.uRetira.value[i] = Math.min(1, Math.max(0, extra.retiros?.[i] ?? 0));
      }
      // El progreso calma el medio: menos deriva, más tensión. Es estado, no animación.
      // Tope bajo a propósito: un filamento del todo recto se lee como línea de diagrama.
      U.uTension.value = param.tension ?? 0.12 + 0.33 * suave(0.2, 1, p);
      U.uDeriva.value = movimientoReducido ? 0 : param.deriva * (1 - 0.55 * p);
      U.uVaiven.value = param.vaiven;
      U.uGrosor.value = param.grosor;
      U.uAtraccion.value = param.atraccion;
      U.uRadio.value = param.radio;
      U.uTam.value = param.tam;
      U.uNiebla.value = param.niebla;
      U.uAtenua.value = param.atenua;
      U.uFoco.value = param.foco;
      U.uApertura.value = nivel.foco ? param.apertura : 0;
      U.uEstira.value = nivel.trazo && !movimientoReducido ? param.estira : 0;
      U.uEscalaCampo.value = param.escalaCampo;
      U.uRadioEstela.value = param.radioEstela;
      U.uIntensidad.value = param.intensidad;
      U.uIntensidadP.value = param.intensidadParticulas;
      if (nube) nube.geometry.setDrawRange(0, Math.min(cantidad, Math.max(0, Math.floor(param.densidad ?? cantidad))));
      actualizarEstela(tt, extra.ave);
    },

    /** Cambia parámetros de PARAMETROS (los desconocidos se ignoran). */
    ajustar(valores = {}) {
      for (const [k, v] of Object.entries(valores)) if (k in PARAMETROS && v !== undefined) param[k] = v;
    },

    /** Coste geométrico propio (no depende del renderizador). */
    info() {
      const dibujadas = nube ? nube.geometry.drawRange.count : 0;
      return {
        filamentos: curvas.length,
        hebras_por_filamento: nivel.hebras,
        triangulos: malla ? malla.geometry.index.count / 3 : 0,
        vertices: malla ? malla.geometry.attributes.position.count : 0,
        particulas: Number.isFinite(dibujadas) ? dibujadas : cantidad,
        llamadas: (malla ? 1 : 0) + (nube && cantidad ? 1 : 0),
        muestras_de_estela: NE,
        movimiento_reducido: movimientoReducido,
      };
    },

    liberar() {
      for (const o of [malla, nube]) {
        if (!o) continue;
        grupo.remove(o);
        o.geometry.dispose();
        o.material.dispose();
      }
      grupo.removeFromParent();
    },
  };
}
