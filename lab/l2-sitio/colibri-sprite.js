// ES-0040 · El colibrí prerenderizado: hojas de sprites (color con alfa y, si se usa, normales en
// espacio de cámara) sobre un plano que mira a cámara. Método de la página híbrida de criatura-c
// (ES-0038, hibrido.js): alfa premultiplicado al subir la textura, reiluminación con el pase de
// normales, halo detrás y ningún fundido entre ángulos distintos.
//
// Mismo contrato que colibri.js (el GLB), para que pelicula.js no distinga:
//   crearColibriSprite({ manifiesto, nivel, formato, reducido })
//     → { grupo, archivo, bytes, triangulos, clips, fase, material, hojas,
//         actualizar(dt, estado), asentar(), revestir(), liberar() }
//   estado = { pos, rumbo, cabeceo, alabeo, volar, rapidez, animar, t, p, camara, mira }
//
// Coreografía, con solo dos secuencias:
//   · «suspension» (bucle por tiempo): en la apertura, en cada parada y al final.
//   · «giro» (ángulos horneados, gobernado por el avance): entre paradas. El ángulo sale de 0, llega
//     a ±giro_grados a mitad de tramo y vuelve a 0, así que enlaza con la suspensión (que es el
//     ángulo 0) en los dos extremos. El paso de una secuencia a otra es un fundido corto entre dos
//     imágenes del MISMO ángulo; entre ángulos se enseña siempre el más cercano, sin fundir.
//   · Media vuelta (por tiempo): cuando el colibrí cambia de sentido en pantalla no se espeja de
//     golpe; la hoja del giro lo lleva hasta quedar de frente, ahí se cruza con su espejo y sigue
//     hacia el otro lado.
//
// Qué se descarga: una secuencia no se pide hasta que hace falta (el giro, al acercarse el despegue),
// y la hoja de normales solo si se va a usar (no en el nivel bajo ni con movimiento reducido).
// Todo en valores de pantalla: las hojas ya traen el mapa de tonos de Blender.
import * as THREE from 'three';
import { ANCLAS, DESPEGUE, POSADA } from './camino.js';
import { rutaLocal } from './rutas.js';

const fijar = THREE.MathUtils.clamp;
const suave = (a, b, x) => { const t = fijar((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const LADO_REFERENCIA = 2.3; // lado del plano en la página híbrida: las medidas del halo y las cintas salen de ahí
const ANCHO_REFERENCIA = 1.0108; // «encuadre.ancho» con el que se fijó «lado»: el ave mide lo mismo con cualquier encuadre

/** Paradas del colibrí a lo largo del avance: entre dos consecutivas hay un tramo de traslación. */
const PARADAS = [DESPEGUE + 0.01, ANCLAS[2], ANCLAS[3], ANCLAS[4], POSADA];

function ajustes(manifiesto, nivel, formato, reducido) {
  const C = manifiesto.colibri_sprite;
  let variante = C.variante?.[nivel] ?? 'media';
  // En vertical nunca la hoja entera: el presupuesto del móvil son 1,5 MB entre todas las hojas.
  if (formato === 'movil' && variante === 'entera') variante = C.variante_movil ?? 'media';
  const normales = !reducido && C.normales?.[nivel] !== false;
  return { C, variante, normales };
}

/** Identidad de lo que habría que tener cargado: si coincide con colibri.archivo, no se vuelve a crear. */
export function claveSprite({ manifiesto, nivel, formato, reducido }) {
  const { C, variante, normales } = ajustes(manifiesto, nivel, formato, reducido);
  return `sprite:${C.ave}:${variante}:${normales ? 'color+normales' : 'color'}${reducido ? ':fijo' : ''}`;
}

// ───────────────────────────── sombreadores ─────────────────────────────

const VERT_PLANO = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

// A = suspensión (dos fotogramas vecinos del mismo ángulo, fundidos), B = giro (un ángulo, sin fundir).
const FRAG_AVE = /* glsl */ `
uniform sampler2D uColorA;
uniform sampler2D uColorB;
#ifdef RELUM
uniform sampler2D uNormalA;
uniform sampler2D uNormalB;
uniform vec3 uLuzV;
#endif
uniform vec2 uRejA;
uniform vec2 uRejB;
uniform float uLadoA;
uniform float uLadoB;
uniform float uA0;
uniform float uA1;
uniform float uMezcla;
uniform float uB0;
uniform float uSec;
uniform float uEscB;
uniform float uEspejo;
uniform float uCruce;
uniform float uCentro;
uniform float uRevela;
varying vec2 vUv;

vec2 celda(float f, vec2 rej, float lado, vec2 uv) {
  // +0.5: con 6 columnas, 18.0 / 6.0 puede dar 2.9999998 en la GPU y la celda caería fuera de la hoja (hibrido.md)
  float fila = floor((f + 0.5) / rej.x);
  vec2 c = vec2(f - fila * rej.x, fila);
  vec2 u = clamp(uv, 0.5 / lado, 1.0 - 0.5 / lado);
  return vec2((c.x + u.x) / rej.x, 1.0 - (c.y + 1.0 - u.y) / rej.y);
}

void main() {
  vec2 uv = vec2(uEspejo > 0.0 ? vUv.x : 1.0 - vUv.x, vUv.y);
  vec2 a0 = celda(uA0, uRejA, uLadoA, uv);
  vec2 a1 = celda(uA1, uRejA, uLadoA, uv);
  // El giro puede traer otro encuadre (otro «ancho»): se muestrea a la escala de la suspensión para
  // que el ave mida lo mismo en las dos secuencias; fuera de su hoja no hay nada.
  vec2 uvb = (uv - 0.5) * uEscB + 0.5;
  // Media vuelta: de frente el cuerpo no cae en el centro de la celda (uCentro lo corrige) y la
  // imagen se funde con su espejo en el cruce (uCruce llega a 0,5 justo ahí, igual por los dos lados).
  vec2 uvm = vec2(1.0 - uvb.x - uCentro, uvb.y);
  uvb.x -= uCentro;
  float dentro = step(0.0, uvb.x) * step(uvb.x, 1.0) * step(0.0, uvb.y) * step(uvb.y, 1.0);
  float dentroM = step(0.0, uvm.x) * step(uvm.x, 1.0) * step(0.0, uvm.y) * step(uvm.y, 1.0);
  vec2 b0 = celda(uB0, uRejB, uLadoB, uvb);
  vec2 bm = celda(uB0, uRejB, uLadoB, uvm);
  vec4 cb = mix(texture2D(uColorB, b0) * dentro, texture2D(uColorB, bm) * dentroM, uCruce);
  vec4 c = mix(mix(texture2D(uColorA, a0), texture2D(uColorA, a1), uMezcla), cb, uSec);
  #ifdef PROFUNDIDAD
  // Pasada previa: solo el cuerpo escribe profundidad, para que lo lejano no se pinte encima del ave.
  if (c.a < 0.5) discard;
  gl_FragColor = vec4(0.0);
  #else
  if (c.a < 0.004) discard;
  // Lo que el prerender dejó casi blanco se comprime; solo el exceso sin color (hibrido.js).
  float blanco = min(c.r, min(c.g, c.b)) / max(c.a, 1e-4);
  vec3 rgb = c.rgb - max(blanco - 0.55, 0.0) * 0.7 * c.a;
  #ifdef RELUM
  vec3 nm = texture2D(uNormalB, bm).xyz;
  nm.x = 1.0 - nm.x; // la copia espejada mira al otro lado también en la normal
  vec3 nb = mix(texture2D(uNormalB, b0).xyz, nm, uCruce);
  vec3 n = mix(mix(texture2D(uNormalA, a0).xyz, texture2D(uNormalA, a1).xyz, uMezcla), nb, uSec) * 2.0 - 1.0;
  n.z = -n.z; // Cycles: +Z de cámara hacia el fondo
  n.x *= uEspejo;
  n = normalize(n + vec3(0.0, 0.0, 1e-4));
  vec3 L = normalize(uLuzV);
  vec3 H = normalize(L + vec3(0.0, 0.0, 1.0));
  float da = smoothstep(-0.25, 0.9, dot(n, L));
  // La luz tiñe multiplicando: algo cálido donde da, más frío y oscuro donde no.
  rgb *= mix(vec3(0.55, 0.62, 0.90), vec3(1.30, 1.12, 1.00), da);
  float borde = pow(1.0 - max(n.z, 0.0), 3.0);
  float filo = borde * max(dot(normalize(n.xy + 1e-4), normalize(L.xy + 1e-4)), 0.0);
  vec3 extra = vec3(1.0, 0.70, 0.60) * filo * 0.20 + vec3(0.9, 0.8, 0.7) * pow(max(dot(n, H), 0.0), 40.0) * 0.18;
  rgb += extra * c.a;
  rgb += vec3(0.010, 0.018, 0.050) * c.a * (1.0 - max(n.z, 0.0));
  // Revelación: silueta oscura con el contorno encendido por la luz de detrás, que se va iluminando.
  rgb = rgb * mix(0.05, 1.0, uRevela) + vec3(0.42, 0.52, 1.0) * borde * 0.55 * c.a * (1.0 - uRevela);
  #else
  rgb *= mix(0.05, 1.0, uRevela);
  #endif
  gl_FragColor = vec4(rgb, c.a);
  #endif
}
`;

const FRAG_HALO = /* glsl */ `
uniform vec2 uDesvio;
uniform float uT;
uniform float uFuerza;
varying vec2 vUv;
float ruido(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  // Contraluz de atmósfera: se va al lado contrario de la luz, como si esta viniera de detrás del ave.
  vec2 d = (vUv * 2.0 - 1.0) + uDesvio + vec2(-0.05, -0.02);
  float r2 = dot(d, d);
  // Ronda 2: más pequeño, menos saturado y con caída suave; un aire azul, no un disco violeta.
  vec3 c = vec3(0.09, 0.14, 0.38) * exp(-r2 * 3.2) + vec3(0.08, 0.07, 0.14) * exp(-r2 * 9.0);
  c *= (0.85 + 0.15 * sin(uT * 0.7)) * uFuerza;
  // El borde del plano no se nota: se apaga, en redondo, mucho antes de llegar a él.
  c *= 1.0 - smoothstep(0.35, 0.98, length(vUv * 2.0 - 1.0));
  gl_FragColor = vec4(c + (ruido(gl_FragCoord.xy) - 0.5) / 255.0, 1.0);
}
`;

// Cintas del séquito: todas en una malla; cada una lleva sus parámetros en los vértices.
const VERT_CINTA = /* glsl */ `
attribute float aT;
attribute float aLado;
attribute vec4 aP; // fase, amplitud, largo, ancho
attribute vec4 aQ; // velocidad, y, z, fuerza
attribute float aInc;
attribute float aRev;
uniform float uT;
uniform float uFuerza;
uniform float uContraluz;
varying float vT;
varying float vLado;
varying float vCara;
varying float vFuerza;
vec3 curva(float t) {
  return vec3((t - 0.5) * aP.z,
    aP.y * sin(t * 5.0 + uT * aQ.x + aP.x) + 0.35 * aP.y * sin(t * 11.0 - uT * aQ.x * 1.7 + aP.x * 2.0),
    0.6 * aP.y * cos(t * 4.0 + uT * aQ.x * 0.8 + aP.x * 1.3));
}
void main() {
  vec3 c = curva(aT);
  vec3 tg = normalize(curva(aT + 0.01) - curva(aT - 0.01));
  float tw = aT * 6.0 + uT * 0.35 + aP.x;
  vec3 lat = normalize(cross(tg, vec3(0.0, 0.0, 1.0)) + vec3(0.0, 1e-4, 0.0)) * cos(tw) + vec3(0.0, 0.0, 1.0) * sin(tw);
  vec3 p = c + lat * aLado * aP.w * pow(max(sin(3.14159265 * aT), 0.0), 0.6);
  float ci = cos(aInc);
  float si = sin(aInc);
  p.xy = vec2(ci * p.x - si * p.y, si * p.x + ci * p.y);
  p += vec3(0.0, aQ.y, aQ.z);
  vT = aT;
  vLado = aLado;
  // La cinta de contraluz (aRev = 1) no se retuerce tanto: se ve siempre ancha detrás del ave.
  vCara = mix(abs(cos(tw)), 0.75 + 0.25 * abs(cos(tw)), aRev);
  vFuerza = aQ.w * mix(uFuerza, uContraluz, aRev);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
}
`;

const FRAG_CINTA = /* glsl */ `
varying float vT;
varying float vLado;
varying float vCara;
varying float vFuerza;
void main() {
  vec3 col = mix(vec3(0.03, 0.14, 0.62), vec3(0.34, 0.16, 0.62), smoothstep(0.2, 0.9, vT));
  float a = pow(max(sin(3.14159265 * vT), 0.0), 1.5) * (0.2 + 0.8 * vCara) * sqrt(max(0.0, 1.0 - vLado * vLado));
  gl_FragColor = vec4(col * a * vFuerza, 1.0);
}
`;

// z < 0: detrás del ave; z > 0: por delante. Que algo pase por delante es lo que la mete en el mundo.
// fase, amplitud, largo, ancho, velocidad, y, z, fuerza, inclinación
/** Cinta de contraluz: ancha, justo detrás del ave. En la apertura es ella la que recorta la silueta. */
const CINTA_CONTRALUZ = [0.6, 0.16, 9, 0.42, 0.16, 0.08, -0.7, 1, 0.2];
const CINTAS = [
  [2.1, 0.40, 10, 0.07, 0.30, -0.6, -2.2, 0.60, -0.18],
  [5.3, 0.20, 7, 0.022, 0.30, -0.7, 0.9, 0.55, 0.22],
  [4.0, 0.32, 9, 0.05, 0.26, 0.2, -1.3, 0.70, 0.30],
  [3.1, 0.25, 8, 0.018, 0.24, 0.85, 1.6, 0.45, -0.12],
];

function construirCintas(cantidad) {
  const SEG = 72;
  const lista = [CINTA_CONTRALUZ, ...CINTAS.slice(0, Math.max(0, cantidad))];
  const n = lista.length;
  const rev = new Float32Array(n * (SEG + 1) * 2);
  const porCinta = (SEG + 1) * 2;
  const pos = new Float32Array(n * porCinta * 3);
  const t = new Float32Array(n * porCinta);
  const lado = new Float32Array(n * porCinta);
  const P = new Float32Array(n * porCinta * 4);
  const Q = new Float32Array(n * porCinta * 4);
  const inc = new Float32Array(n * porCinta);
  const indices = new Uint16Array(n * SEG * 6);
  let v = 0;
  let k = 0;
  for (let c = 0; c < n; c++) {
    const d = lista[c];
    const base = v;
    for (let i = 0; i <= SEG; i++) {
      for (let s = -1; s <= 1; s += 2) {
        t[v] = i / SEG;
        lado[v] = s;
        P.set([d[0], d[1], d[2], d[3]], v * 4);
        Q.set([d[4], d[5], d[6], d[7]], v * 4);
        inc[v] = d[8];
        rev[v] = c === 0 ? 1 : 0;
        v++;
      }
      if (i < SEG) {
        const a = base + i * 2;
        indices.set([a, a + 1, a + 3, a, a + 3, a + 2], k);
        k += 6;
      }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aT', new THREE.BufferAttribute(t, 1));
  g.setAttribute('aLado', new THREE.BufferAttribute(lado, 1));
  g.setAttribute('aP', new THREE.BufferAttribute(P, 4));
  g.setAttribute('aQ', new THREE.BufferAttribute(Q, 4));
  g.setAttribute('aInc', new THREE.BufferAttribute(inc, 1));
  g.setAttribute('aRev', new THREE.BufferAttribute(rev, 1));
  g.setIndex(new THREE.BufferAttribute(indices, 1));
  return { geometria: g, triangulos: n * SEG * 2 };
}

// ───────────────────────────── carga ─────────────────────────────

/** Descarga una hoja (solo de la carpeta local del manifiesto) y devuelve la textura y sus bytes reales. */
async function cargarHoja(url, premultiplicar) {
  const respuesta = await fetch(url);
  if (!respuesta.ok) throw new Error(`No se pudo descargar ${url} (HTTP ${respuesta.status})`);
  const datos = await respuesta.blob();
  const local = URL.createObjectURL(datos);
  try {
    const textura = await new THREE.TextureLoader().loadAsync(local);
    textura.colorSpace = THREE.NoColorSpace;
    textura.premultiplyAlpha = premultiplicar; // el filtrado sobre alfa recto deja un filo en el recorte
    textura.minFilter = THREE.LinearFilter; // sin mipmaps: las celdas vecinas de la hoja no se mezclan
    textura.generateMipmaps = false;
    textura.needsUpdate = true;
    return { textura, bytes: datos.size };
  } finally {
    URL.revokeObjectURL(local);
  }
}

async function cargarSecuencia(base, C, clave, variante, normales) {
  const nombre = `${C.ave}-${C.secuencias[clave]}`;
  const respuesta = await fetch(rutaLocal(`${nombre}.json`, base));
  if (!respuesta.ok) throw new Error(`Falta el manifiesto ${nombre}.json (HTTP ${respuesta.status})`);
  const man = await respuesta.json();
  const V = man.variantes?.[variante];
  if (!V?.archivos?.color_webp) throw new Error(`${nombre}.json no trae la variante «${variante}» en WebP`);
  const hojas = [];
  const pedir = async (tipo, premultiplicar) => {
    const archivo = V.archivos[`${tipo}_webp`].archivo;
    if (/[\\/:]/.test(archivo)) throw new Error(`Nombre de hoja no admitido en ${nombre}.json: ${archivo}`);
    const r = await cargarHoja(rutaLocal(archivo, base), premultiplicar);
    hojas.push({ secuencia: clave, tipo, archivo, bytes: r.bytes, bytes_del_manifiesto: V.archivos[`${tipo}_webp`].bytes ?? null });
    return r.textura;
  };
  // Las dos a la vez; si una falla, la que sí cargó se libera antes de propagar el error.
  const quiereNormales = normales && Boolean(V.archivos.normales_webp);
  const [rc, rn] = await Promise.allSettled([pedir('color', true), quiereNormales ? pedir('normales', false) : null]);
  if (rc.status === 'rejected' || rn.status === 'rejected') {
    if (rc.status === 'fulfilled') rc.value?.dispose();
    if (rn.status === 'fulfilled') rn.value?.dispose();
    throw rc.status === 'rejected' ? rc.reason : rn.reason;
  }
  const color = rc.value;
  const normal = rn.value;
  return {
    man, color, normal, hojas,
    fotogramas: man.fotogramas,
    rejilla: new THREE.Vector2(man.columnas, man.filas),
    lado: V.lado,
    gpu_bytes: V.hoja[0] * V.hoja[1] * 4 * (normal ? 2 : 1),
    az: man.encuadre?.az ?? [],
    ancho: man.encuadre?.ancho ?? ANCHO_REFERENCIA,
  };
}

// ───────────────────────────── el colibrí ─────────────────────────────

export async function crearColibriSprite({ manifiesto, nivel, formato, reducido }) {
  const { C, variante, normales } = ajustes(manifiesto, nivel, formato, reducido);
  const base = rutaLocal(C.base, import.meta.url);
  const archivo = claveSprite({ manifiesto, nivel, formato, reducido });
  // Revelación (silueta a contraluz): secuencia propia y opcional. Se usa si «secuencias.revelacion»
  // la nombra en escena.json; si falta o no carga, la apertura se oscurece en el sombreador.
  // Se supone el mismo esquema de manifiesto, el mismo ángulo que la suspensión y que el fotograma 0
  // es la silueta y el último el ave ya iluminada (con un solo fotograma: silueta fija que funde).
  const [susp, rev] = await Promise.all([
    cargarSecuencia(base, C, 'suspension', variante, normales),
    C.secuencias.revelacion && !reducido
      ? cargarSecuencia(base, C, 'revelacion', variante, normales).catch((error) => {
        console.warn('No se pudo cargar la secuencia de revelación; la apertura usa el oscurecido del sombreador.', error);
        return null;
      })
      : null,
  ]);
  let giro = null; // se pide al acercarse el primer tramo de traslación
  let pidiendoGiro = false;
  let sinGiro = false; // la hoja no cargó
  let liberado = false;
  const hojas = [...susp.hojas, ...(rev?.hojas ?? [])];

  const U = {
    uColorA: { value: susp.color }, uColorB: { value: susp.color },
    uNormalA: { value: susp.normal }, uNormalB: { value: susp.normal },
    uRejA: { value: susp.rejilla }, uRejB: { value: susp.rejilla.clone() },
    uLadoA: { value: susp.lado }, uLadoB: { value: susp.lado },
    uA0: { value: 0 }, uA1: { value: 0 }, uMezcla: { value: 0 }, uB0: { value: 0 },
    uSec: { value: 0 }, uEscB: { value: 1 }, uEspejo: { value: 1 }, uRevela: { value: 0 },
    uCruce: { value: 0 }, uCentro: { value: 0 },
    uLuzV: { value: new THREE.Vector3(0.3, 0.5, 0.8) },
  };
  const definiciones = normales ? { RELUM: 1 } : {};
  const lado = C.lado ?? 1.5;
  const escala = lado / LADO_REFERENCIA;

  const grupo = new THREE.Group(); // posición del camino; se orienta hacia la cámara
  grupo.name = 'colibri-sprite';
  const cuerpo = new THREE.Group(); // cabeceo y tamaño del ave
  cuerpo.scale.setScalar((susp.ancho / ANCHO_REFERENCIA) * lado);
  grupo.add(cuerpo);
  const cuadrado = new THREE.PlaneGeometry(1, 1);

  // 1) profundidad del cuerpo, 2) color. Van antes que el resto de lo transparente: lo lejano que se
  // pinte después queda detrás del cuerpo y lo cercano (cintas, filamentos) pasa por delante.
  const matProfundidad = new THREE.ShaderMaterial({
    uniforms: U, defines: { ...definiciones, PROFUNDIDAD: 1 }, vertexShader: VERT_PLANO, fragmentShader: FRAG_AVE,
    colorWrite: false, depthWrite: true, transparent: true, toneMapped: false,
  });
  const matColor = new THREE.ShaderMaterial({
    uniforms: U, defines: definiciones, vertexShader: VERT_PLANO, fragmentShader: FRAG_AVE,
    transparent: true, premultipliedAlpha: true, depthWrite: false, toneMapped: false,
  });
  const profundidad = new THREE.Mesh(cuadrado, matProfundidad);
  profundidad.renderOrder = -1.5;
  const plano = new THREE.Mesh(cuadrado, matColor);
  plano.renderOrder = -1;
  cuerpo.add(profundidad, plano);

  const UH = { uDesvio: { value: new THREE.Vector2() }, uT: { value: 0 }, uFuerza: { value: 1 } };
  const matHalo = new THREE.ShaderMaterial({
    uniforms: UH, vertexShader: VERT_PLANO, fragmentShader: FRAG_HALO,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  });
  const halo = new THREE.Mesh(cuadrado, matHalo);
  halo.scale.setScalar(lado * 2.1 * (C.halo_radio ?? 0.6));
  halo.position.z = -0.25 * escala;
  halo.renderOrder = -1.7;
  grupo.add(halo);

  // Séquito: cintas finas que acompañan al ave con retraso (por eso no cuelgan de «grupo»).
  const nCintas = Math.max(0, Math.floor(C.cintas?.[nivel] ?? 2));
  let sequito = null;
  let matCinta = null;
  let triCintas = 0;
  {
    const c = construirCintas(nCintas); // siempre lleva, además, la cinta de contraluz
    triCintas = c.triangulos;
    matCinta = new THREE.ShaderMaterial({
      uniforms: { uT: UH.uT, uFuerza: { value: 1 }, uContraluz: { value: 1 } }, vertexShader: VERT_CINTA, fragmentShader: FRAG_CINTA,
      transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true,
      blending: THREE.AdditiveBlending, toneMapped: false,
    });
    sequito = new THREE.Mesh(c.geometria, matCinta);
    sequito.name = 'sequito';
    sequito.frustumCulled = false;
    sequito.scale.setScalar(escala);
  }
  const raiz = new THREE.Group(); // lo que pelicula.js añade a la escena
  raiz.name = 'colibri';
  raiz.add(grupo);
  if (sequito) raiz.add(sequito);

  // Luz: la del puntero (o una deriva lenta si nadie lo mueve) más la del mundo al que mira.
  const puntero = { x: 0.35, y: 0.3, sx: 0.35, sy: 0.3, ultimo: -1e9 };
  const alMover = (e) => {
    puntero.x = (e.clientX / Math.max(1, innerWidth)) * 2 - 1;
    puntero.y = 1 - (e.clientY / Math.max(1, innerHeight)) * 2;
    puntero.ultimo = performance.now();
  };
  if (normales) window.addEventListener('pointermove', alMover, { passive: true });

  /** La ranura B del sombreador sirve a la revelación (apertura) y después al giro: nunca a la vez. */
  let enB = null;
  function ponerEnB(sec) {
    if (enB === sec) return;
    enB = sec;
    U.uColorB.value = sec.color;
    U.uNormalB.value = sec.normal ?? susp.normal;
    U.uRejB.value.copy(sec.rejilla);
    U.uLadoB.value = sec.lado;
    U.uEscB.value = susp.ancho / sec.ancho;
  }

  async function pedirGiro() {
    if (giro || pidiendoGiro || reducido) return;
    pidiendoGiro = true;
    try {
      const g = await cargarSecuencia(base, C, 'giro', variante, normales);
      if (liberado) { g.color.dispose(); g.normal?.dispose(); return; }
      giro = g;
      hojas.push(...g.hojas);
    } catch (error) {
      sinGiro = true;
      console.warn('No se pudo cargar el giro del colibrí; entre paradas sigue la suspensión.', error);
    }
  }

  /** Qué secuencia toca en el avance p: peso del giro (0 = suspensión) y ángulo pedido en grados. */
  const G = C.giro_grados ?? 30;
  const MARGEN = C.margen ?? 0.06;
  function tramo(p) {
    for (let i = 0; i < PARADAS.length - 1; i++) {
      const a = PARADAS[i];
      const b = PARADAS[i + 1];
      if (p <= a || p >= b) continue;
      const u = (p - a) / (b - a);
      const peso = suave(MARGEN - 0.03, MARGEN, u) * (1 - suave(1 - MARGEN, 1 - MARGEN + 0.03, u));
      const ug = fijar((u - MARGEN) / (1 - 2 * MARGEN), 0, 1);
      return { peso, grados: G * Math.sin(Math.PI * ug) * (C.sentidos?.[i] ?? 1) };
    }
    return { peso: 0, grados: 0 };
  }
  function anguloMasCercano(grados) {
    let mejor = 0;
    let menor = Infinity;
    for (let i = 0; i < giro.az.length; i++) {
      const d = Math.abs(giro.az[i] - grados);
      if (d < menor) { menor = d; mejor = i; }
    }
    return Math.min(giro.fotogramas - 1, mejor);
  }

  const FPS = C.fps ?? 12;
  const frente = new THREE.Vector3();
  const derecha = new THREE.Vector3();
  const v3 = new THREE.Vector3();
  const destino = new THREE.Vector3();
  let sentido = 1; // 1: avanza hacia la derecha de la pantalla
  let vuelta = 0; // media vuelta en curso: 0 = como está en la hoja, 1 = espejado
  const DURACION_VUELTA = C.vuelta_segundos ?? 1.4;
  const CENTRO_FRENTE = C.vuelta_centrado ?? 0.05; // cuánto se corre el cuerpo del centro de la celda visto de frente
  const ESCALA_CUERPO = (susp.ancho / ANCHO_REFERENCIA) * lado;
  let vivo = 0; // segundos con las animaciones en marcha: gobierna la revelación
  let primera = true;
  const mira = C.mira === 'izquierda' ? -1 : 1; // hacia dónde mira el ave en la hoja

  function actualizar(dt, e) {
    const p = e.p ?? 0;
    const camara = e.camara;
    if (e.animar) vivo += dt;
    UH.uT.value = e.t;
    // El giro se pide al primer desplazamiento: la media vuelta lo necesita antes del despegue.
    if (p > 0.005 || vivo > 4) pedirGiro();

    // Posición: la del camino más un flotar leve (también durante el giro, que es una pose quieta).
    const flotar = e.animar ? 1 : 0;
    grupo.position.copy(e.pos);
    grupo.position.y += flotar * 0.035 * Math.sin(e.t * 1.1);
    if (camara) {
      grupo.quaternion.copy(camara.quaternion);
      grupo.position.addScaledVector(derecha.setFromMatrixColumn(camara.matrixWorld, 0), flotar * 0.02 * Math.sin(e.t * 0.7));
      // Sentido en pantalla, con histéresis: cuando vuela casi hacia la cámara o de espaldas no titubea.
      frente.set(Math.cos(e.rumbo), 0, Math.sin(e.rumbo));
      const d = frente.dot(derecha.setFromMatrixColumn(camara.matrixWorld, 0));
      if (d > 0.12) sentido = 1; else if (d < -0.12) sentido = -1;
    }
    // Media vuelta hacia el sentido nuevo. Sin animaciones, o si la hoja no llega a estar de frente,
    // el cambio es directo; mientras la hoja carga, el ave espera mirando donde estaba.
    const meta = sentido * mira > 0 ? 0 : 1;
    const azFrente = giro ? Math.max(...giro.az) : 0;
    // La vuelta espera a que acabe la revelación: comparten ranura y la silueta se encendería de golpe.
    const revelada = !rev || Math.max(suave(0.6, 3.2, vivo), suave(0.015, 0.1, p)) > 0.97;
    if (primera || !e.animar || reducido || sinGiro || (giro && azFrente < 45)) {
      vuelta = meta;
    } else if (giro && revelada) {
      const paso = Math.min(dt, 0.05) / DURACION_VUELTA;
      vuelta = meta > vuelta ? Math.min(meta, vuelta + paso) : Math.max(meta, vuelta - paso);
    }
    const v = suave(0, 1, vuelta);
    const deFrente = 1 - Math.abs(2 * v - 1); // 0 en reposo, 1 mirando a cámara
    U.uEspejo.value = v < 0.5 ? 1 : -1;
    U.uCentro.value = CENTRO_FRENTE * deFrente;
    U.uCruce.value = 0.5 * (1 - suave(0, 0.12, Math.abs(v - 0.5)));
    cuerpo.rotation.z = fijar((e.cabeceo ?? 0) * 0.6, -0.35, 0.35) * (1 - 2 * v) * mira;
    // Trayectoria de la vuelta: sube un poco y se acerca mientras gira.
    grupo.position.y += 0.09 * deFrente;
    cuerpo.scale.setScalar(ESCALA_CUERPO * (1 + 0.06 * deFrente));

    // Séquito: sigue al ave con retraso y mira a la cámara; al saltar de plano, llega de golpe.
    if (sequito) {
      destino.copy(grupo.position);
      if (primera || !e.animar) sequito.position.copy(destino);
      else sequito.position.lerp(destino, 1 - Math.exp(-dt * 3));
      if (camara) sequito.quaternion.copy(camara.quaternion);
    }
    primera = false;

    // Fotograma. (Si toca la revelación, más abajo se cambia lo que hay en B.)
    const T = giro ? tramo(p) : { peso: 0, grados: 0 };
    U.uSec.value = Math.max(T.peso, suave(0, 0.07, deFrente));
    if (giro) U.uB0.value = anguloMasCercano(T.grados + (azFrente - T.grados) * deFrente);
    const N = susp.fotogramas;
    if (reducido) {
      // Un fotograma fijo por parada (distinto en cada una), sin bucle.
      const fijo = (Math.round(p * (ANCLAS.length - 1)) * 5) % N;
      U.uA0.value = fijo;
      U.uA1.value = fijo;
      U.uMezcla.value = 0;
    } else {
      const f = (e.t * FPS) % N;
      const a = Math.min(N - 1, Math.floor(f));
      U.uA0.value = a;
      U.uA1.value = (a + 1) % N;
      U.uMezcla.value = f - a; // vecinos del mismo ángulo: el fundido vale
    }

    // Revelación: empieza a contraluz y se ilumina sola al poco de llegar, o al empezar a desplazarse.
    const revela = reducido ? 0.3 + 0.7 * suave(0, 0.1, p) : Math.max(suave(0.6, 3.2, vivo), suave(0.015, 0.1, p));
    // Con secuencia de revelación propia el oscurecido lo trae la hoja; sin ella, lo hace el sombreador.
    const conHoja = Boolean(rev) && revela < 1 && deFrente < 0.001; // la ranura B la necesita la vuelta
    U.uRevela.value = rev ? 1 : revela;
    if (conHoja) {
      ponerEnB(rev);
      const n = rev.fotogramas;
      U.uB0.value = n > 1 ? Math.round(revela * (n - 1)) : 0;
      U.uSec.value = 1 - (n > 1 ? suave(0.85, 1, revela) : suave(0.5, 1, revela));
    } else if (giro) {
      ponerEnB(giro);
    }
    // En la apertura la silueta la recorta la cinta de contraluz, no el halo: este entra después.
    UH.uFuerza.value = (C.halo ?? 0.55) * (0.25 + 0.75 * revela);
    matCinta.uniforms.uFuerza.value = 0.35 + 0.65 * revela;
    matCinta.uniforms.uContraluz.value = (C.contraluz ?? 1.7) * (1 - revela) + 0.22;

    // Luz en espacio de vista.
    if (normales && camara) {
      const libre = performance.now() - puntero.ultimo > 4000;
      const ox = libre ? 0.55 * Math.sin(e.t * 0.23) : puntero.x;
      const oy = libre ? 0.25 + 0.35 * Math.sin(e.t * 0.31 + 1.0) : puntero.y;
      const k = e.animar ? 1 - Math.exp(-dt * 4) : 1;
      puntero.sx += (ox - puntero.sx) * k;
      puntero.sy += (oy - puntero.sy) * k;
      const L = U.uLuzV.value.set(puntero.sx * 1.4, 0.35 + puntero.sy * 0.9, 0.9);
      if (e.mira) {
        v3.copy(e.mira).sub(e.pos);
        const lejos = v3.length();
        if (lejos > 0.5) L.addScaledVector(v3.divideScalar(lejos).transformDirection(camara.matrixWorldInverse), 0.7);
      }
      L.normalize();
      UH.uDesvio.value.set(L.x * 0.16, L.y * 0.16);
    }
  }

  const info = () => ({
    variante, lado_px: susp.lado, normales, cintas: nCintas,
    secuencias: ['suspension', ...(rev ? ['revelacion'] : []), ...(giro ? ['giro'] : [])],
    revelacion: rev ? 'secuencia propia' : 'oscurecido en el sombreador',
    hojas, bytes_descargados: hojas.reduce((s, h) => s + h.bytes, 0),
    memoria_gpu_bytes: susp.gpu_bytes + (giro?.gpu_bytes ?? 0) + (rev?.gpu_bytes ?? 0),
    llamadas_de_dibujo: 3 + (sequito ? 1 : 0),
  });

  return {
    grupo: raiz,
    archivo,
    get bytes() { return hojas.reduce((s, h) => s + h.bytes, 0); },
    triangulos: 6 + triCintas,
    clips: [],
    /** Tiempo vivo (la revelación): el sustituto de otro nivel lo hereda y no vuelve a empezar a contraluz. */
    get fase() { return vivo; },
    set fase(valor) { vivo = Math.max(0, Number(valor) || 0); },
    get material() { return `prerenderizado ${variante}${normales ? ' + normales' : ''}`; },
    get hojas() { return info(); },
    /** Lado del plano en unidades de escena: pelicula.js lo usa para mantener al ave dentro del margen seguro. */
    lado,
    actualizar,
    asentar() {},
    async revestir() { return false; },
    liberar() {
      liberado = true;
      window.removeEventListener('pointermove', alMover);
      raiz.removeFromParent();
      cuadrado.dispose();
      for (const m of [matProfundidad, matColor, matHalo, matCinta]) m?.dispose();
      sequito?.geometry.dispose();
      for (const s of [susp, giro, rev]) { s?.color.dispose(); s?.normal?.dispose(); }
    },
  };
}
