// ES-0034 — viabilidad técnica del plumaje en tiempo real (entregable 7). Three.js 0.187.0, sin dependencias nuevas.
// Muestra: un parche de escamas pequeñas tipo garganta (InstancedMesh) y una pluma larga tipo primaria.
// Parámetros:
//   ?nivel=heroe|medio|modesto|pila   ?material=pelicula|iridiscencia|plano   ?p=0…1 (ángulo fijo)
//   ?vista=matriz (niveles × sombreados)   ?vista=khr (iridescence a seis grosores)   ?vista=barrido (mide todo)
//   ?grosor=nm (película propia)  ?grosor_khr=nm (iridescence)  ?pila=N (tarjetas superpuestas)
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { VERTICE, FRAGMENTO } from './pelicula.js';

const q = new URLSearchParams(location.search);
const NIVELES = {
  // escamas grandes en pantalla: deben leerse una a una, como las de una garganta en primer plano
  heroe: { filas: 20, esc: [9, 7], prim: [28, 9] },
  medio: { filas: 20, esc: [4, 3], prim: [10, 3] },
  modesto: { filas: 20, prim: [2, 2] },
  pila: {},
};
const MATERIALES = ['pelicula', 'iridiscencia', 'plano'];
const nm = (clave, defecto) => Math.min(1200, Math.max(50, Number(q.get(clave)) || defecto));
const GROSOR = nm('grosor', 150), GROSOR_KHR = nm('grosor_khr', 150);
const PILA = Math.min(30, Math.max(1, Math.round(Number(q.get('pila')) || 8)));
const VISTA = ['matriz', 'khr', 'barrido'].includes(q.get('vista')) ? q.get('vista') : 'una';
const estado = {
  nivel: NIVELES[q.get('nivel')] ? q.get('nivel') : 'heroe',
  material: MATERIALES.includes(q.get('material')) ? q.get('material') : 'pelicula',
  p: q.has('p') ? Math.min(1, Math.max(0, Number(q.get('p')) || 0)) : null,
  pausa: matchMedia('(prefers-reduced-motion: reduce)').matches,
};

const lienzo = document.getElementById('lienzo');
let renderer;
try {
  // antialias: true → contexto con MSAA, condición de alphaToCoverage
  renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, powerPreference: 'high-performance' });
} catch (e) {
  const f = document.getElementById('fallo');
  f.style.display = 'grid';
  f.textContent = 'Este navegador no ofrece WebGL: no se puede mostrar la prueba.';
  window.__listo = true;
  window.__medidas = { error: 'sin WebGL' };
  throw e;
}
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.AgXToneMapping;
renderer.setClearColor(0x020306);
renderer.info.autoReset = false;

const escena = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
escena.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
escena.environmentIntensity = 0.22;
pmrem.dispose();
const camara = new THREE.PerspectiveCamera(30, 1, 0.1, 30);

// Luz de la experiencia: principal lateral neutra y contraluz de borde cálido rosado, sobre negro.
const LUCES = [
  { dir: new THREE.Vector3(-1.3, 0.7, 1.0).normalize(), col: new THREE.Color(1.0, 0.97, 0.94), fuerza: 3.0 },
  { dir: new THREE.Vector3(1.2, 0.9, -0.5).normalize(), col: new THREE.Color(1.0, 0.8, 0.82), fuerza: 3.5 },
];
for (const l of LUCES) {
  const d = new THREE.DirectionalLight(l.col, l.fuerza);
  d.position.copy(l.dir);
  escena.add(d);
}

// ───────────────────────── formas ─────────────────────────
const azar = (() => { let s = 20261210; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();
const curva = (a, b) => { const um = a / (a + b), pm = um ** a * (1 - um) ** b; return (u) => (u ** a * (1 - u) ** b) / pm; };
const perfil = curva(0.55, 0.5);       // escama de contorno: punta redonda
const perfilPrim = curva(0.22, 0.45);  // primaria: hoja larga y estrecha
const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Color de vértice: raíz oscura (queda tapada) y punta que vira a violeta. */
const tinte = (u, k) => { const c = 0.3 + 0.7 * Math.min(1, u / 0.6), v = k * suave(0.55, 1, u); return [c * (1 + 0.5 * v), c * (1 - 0.35 * v), c * (1 + 0.1 * v)]; };

function geometria(pos, uv, col, tan, idx, normales) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('tangent', new THREE.Float32BufferAttribute(tan, 4)); // la anisotropía exige tangentes
  g.setIndex(idx);
  if (normales) g.setAttribute('normal', new THREE.Float32BufferAttribute(normales, 3)); else g.computeVertexNormals();
  return g;
}
const rejilla = (nu, nv) => { const idx = []; for (let i = 0; i < nu - 1; i++) for (let j = 0; j < nv - 1; j++) { const a = i * nv + j, b = a + nv; idx.push(a, b, b + 1, a, b + 1, a + 1); } return idx; };

/** Escama: largo 1 sobre +X, ancho sobre Y, cara +Z, combada y con la punta hacia el cuerpo. */
function geometriaEscama(nu, nv) {
  const pos = [], uv = [], col = [], tan = [];
  for (let i = 0; i < nu; i++) {
    const u = 0.02 + 0.975 * (1 - (1 - i / (nu - 1)) ** 1.7), w = 0.5 * perfil(u);
    for (let j = 0; j < nv; j++) {
      const v = -1 + 2 * j / (nv - 1);
      pos.push(u, v * w, -0.2 * w * v * v - 0.07 * u * u + 0.012 * (1 - Math.abs(v)));
      uv.push(u, v * 0.5 + 0.5); col.push(...tinte(u, 0.5)); tan.push(1, 0, 0, 1);
    }
  }
  return geometria(pos, uv, col, tan, rejilla(nu, nv));
}

/** Tarjeta rectangular para la pila: la forma la da el recorte. */
function geometriaTarjeta() {
  return geometria([0, -0.5, 0, 0, 0.5, 0, 1, -0.5, 0, 1, 0.5, 0], [0, 0, 0, 1, 1, 0, 1, 1], new Array(12).fill(1),
    [1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1], [0, 2, 3, 0, 3, 1], [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]);
}

const textura = (d, w, h, mip = true) => {
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat);
  t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter;
  t.magFilter = mip ? THREE.LinearFilter : THREE.NearestFilter;
  t.generateMipmaps = mip;
  t.needsUpdate = true;
  return t;
};
const normalesDe = (alto, w, h, fuerza) => {
  const d = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = alto[y * w + Math.min(w - 1, x + 1)] - alto[y * w + Math.max(0, x - 1)];
    const dy = alto[Math.min(h - 1, y + 1) * w + x] - alto[Math.max(0, y - 1) * w + x];
    const n = new THREE.Vector3(-dx * fuerza, -dy * fuerza, 1).normalize();
    d.set([(n.x * 0.5 + 0.5) * 255, (n.y * 0.5 + 0.5) * 255, (n.z * 0.5 + 0.5) * 255, 255], (y * w + x) * 4);
  }
  return d;
};

let MASCARA = null;
function mascaraEscama(tam = 256) {
  const d = new Uint8Array(tam * tam * 4);
  for (let y = 0; y < tam; y++) for (let x = 0; x < tam; x++) {
    const a = Math.min(1, Math.max(0, (perfil(0.02 + 0.975 * (x + 0.5) / tam) - Math.abs((y + 0.5) / tam - 0.5) * 2) * 24 + 0.5)) * 255;
    d.set([a, a, a, 255], (y * tam + x) * 4); // alphaMap lee el canal verde
  }
  return textura(d, tam, tam);
}

// ── parche de garganta ──
const TH = 0.85, PH = 0.62; // semiángulos del casquete (radio 1)
const sobre = (th, ph) => new THREE.Vector3(Math.sin(th) * Math.cos(ph), Math.sin(ph), Math.cos(th) * Math.cos(ph));
const largoDe = (filas) => ((2 * PH) / filas) / 0.45;
const columnasDe = (filas) => Math.round((2 * TH) / (0.44 * largoDe(filas)));

function escamasInstanciadas(nivel, material) {
  const { filas, esc } = NIVELES[nivel];
  const cols = columnasDe(filas), L = largoDe(filas), geo = geometriaEscama(...esc);
  const malla = new THREE.InstancedMesh(geo, material, filas * cols);
  const azares = new Float32Array(filas * cols), m = new THREE.Matrix4(), c = new THREE.Color();
  let n = 0;
  for (let i = 0; i < filas; i++) for (let j = 0; j < cols; j++) {
    const ph = PH - (2 * PH) * (i + 0.5 + (azar() - 0.5) * 0.3) / filas;
    const th = -TH + (2 * TH) * (j + 0.5 * (i % 2) + 0.25 + (azar() - 0.5) * 0.4) / cols;
    const p = sobre(th, ph), nr = p.clone();
    const d = new THREE.Vector3(Math.sin(th) * Math.sin(ph), -Math.cos(ph), Math.cos(th) * Math.sin(ph)).normalize();
    d.addScaledVector(new THREE.Vector3().crossVectors(nr, d), (azar() - 0.5) * 0.3).normalize();
    const alza = THREE.MathUtils.degToRad(9 + (azar() - 0.5) * 6);
    const X = d.clone().multiplyScalar(Math.cos(alza)).addScaledVector(nr, Math.sin(alza));
    const Z = nr.clone().multiplyScalar(Math.cos(alza)).addScaledVector(d, -Math.sin(alza));
    const Y = new THREE.Vector3().crossVectors(Z, X), e = L * (0.8 + 0.4 * azar());
    m.makeBasis(X.multiplyScalar(e), Y.multiplyScalar(e), Z.multiplyScalar(e)).setPosition(p.addScaledVector(nr, 0.002));
    malla.setMatrixAt(n, m);
    azares[n] = azar();
    malla.setColorAt(n, c.setScalar(0.75 + 0.25 * azares[n]));
    n++;
  }
  geo.setAttribute('aAzar', new THREE.InstancedBufferAttribute(azares, 1));
  malla.frustumCulled = false;
  return malla;
}

/** Superficie lisa del parche, con uv y tangentes (soporte del mapa de normales del nivel modesto). */
function geometriaBase(seg, radio = 1, mt = 1.06, mp = 1.12) {
  const pos = [], nor = [], uv = [], tan = [], col = [];
  for (let i = 0; i <= seg; i++) for (let j = 0; j <= seg; j++) {
    const a = j / seg, b = i / seg, p = sobre(-TH * mt + 2 * TH * mt * a, -PH * mp + 2 * PH * mp * b);
    pos.push(p.x * radio, p.y * radio, p.z * radio); nor.push(p.x, p.y, p.z); uv.push(a, b); col.push(1, 1, 1);
    const th = -TH * mt + 2 * TH * mt * a;
    tan.push(Math.cos(th), 0, -Math.sin(th), 1);
  }
  const idx = [];
  for (let i = 0; i < seg; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + seg + 1; idx.push(a, a + 1, b + 1, a, b + 1, b); }
  return geometria(pos, uv, col, tan, idx, nor);
}

/** Mapas del nivel modesto: normales de escamas imbricadas y datos por escama (lado, azar, avance). */
let MODESTOS = null;
function mapasModestos(filas, tam = 1024) {
  const cols = columnasDe(filas), alto = new Float32Array(tam * tam), datos = new Uint8Array(tam * tam * 4);
  const semilla = (r, c) => { const s = Math.sin(r * 127.1 + c * 311.7) * 43758.5453; return s - Math.floor(s); };
  for (let y = 0; y < tam; y++) for (let x = 0; x < tam; x++) {
    const u = (x + 0.5) / tam, fr = (1 - (y + 0.5) / tam) * filas * 1.12 - 0.06 * filas, k = y * tam + x;
    let h = 0, lado = 0.5, az = 0.5, av = 0;
    for (let rr = Math.floor(fr) - 2; rr <= Math.floor(fr); rr++) { // la fila de más arriba tapa a las de abajo
      const av0 = (fr - rr) / 2.2;
      if (av0 < 0 || av0 > 1) continue;
      const cu = (u * 1.06 - 0.03) * cols - 0.5 * (((rr % 2) + 2) % 2) - 0.25, cc = Math.round(cu - 0.5);
      const cruz = (cu - 0.5 - cc) / 1.1, ancho = perfil(0.02 + 0.975 * av0);
      if (Math.abs(cruz) > ancho) continue;
      const v = cruz / ancho;
      h = 0.25 * (2 - (Math.floor(fr) - rr)) + av0 * 0.5 - 0.12 * v * v + 0.03 * (1 - Math.abs(v));
      lado = v * 0.5 + 0.5; az = semilla(rr, cc); av = av0;
      break;
    }
    alto[k] = h;
    datos.set([lado * 255, az * 255, av * 255, 255], k * 4);
  }
  return { normal: textura(normalesDe(alto, tam, tam, 2.2), tam, tam), datos: textura(datos, tam, tam), bytes: tam * tam * 4 * 2 };
}

// ── pluma larga tipo primaria ──
const PR = { W: 0.075, asim: 0.35, barr: 0.09 };
PR.y0 = -PR.W * (1 - PR.asim) - 0.006; PR.y1 = PR.W * (1 + PR.asim) + PR.barr + 0.006;
function geometriaPrimaria(nu, nv) {
  const pos = [], uv = [], col = [], tan = [];
  for (let i = 0; i < nu; i++) {
    const t = i / (nu - 1), u = 0.02 + 0.975 * t, w = PR.W * perfilPrim(u);
    for (let j = 0; j < nv; j++) {
      const v = -1 + 2 * j / (nv - 1);
      const y = nu === 2 ? (j ? PR.y1 : PR.y0) : v * w * (v < 0 ? 1 - PR.asim : 1 + PR.asim) + PR.barr * u * u;
      pos.push(u, y, nu === 2 ? 0 : -0.3 * w * v * v - 0.03 * u * u);
      uv.push(t, (y - PR.y0) / (PR.y1 - PR.y0)); col.push(...tinte(u, 1)); tan.push(1, 0, 0, 1);
    }
  }
  return geometria(pos, uv, col, tan, rejilla(nu, nv));
}

/** Mapas de la primaria: raquis y barbas estriadas (normal), lado/grupo de barbas/avance, dirección de anisotropía y máscara. */
let PRIMAPAS = null;
function mapasPrimaria(w = 1024, h = 256) {
  const alto = new Float32Array(w * h), datos = new Uint8Array(w * h * 4), aniso = new Uint8Array(w * h * 4), masc = new Uint8Array(w * h * 4);
  const s35 = Math.sin(0.61), c35 = Math.cos(0.61), t35 = Math.tan(0.61);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = 0.02 + 0.975 * (x + 0.5) / w, yy = PR.y0 + ((y + 0.5) / h) * (PR.y1 - PR.y0), dy = yy - PR.barr * u * u;
    const lado = dy < 0 ? -1 : 1, lim = PR.W * perfilPrim(u) * (lado < 0 ? 1 - PR.asim : 1 + PR.asim), k = y * w + x;
    const barba = u - Math.abs(dy) / t35; // constante a lo largo de cada barba
    const grupo = Math.sin(Math.floor(barba * 26 + (lado > 0 ? 7 : 0)) * 91.7) * 43758.5453;
    alto[k] = 0.6 * Math.exp(-((dy / 0.005) ** 2)) * (1 - 0.7 * u) + 0.1 * Math.sin(barba * 2 * Math.PI * 110);
    datos.set([lado > 0 ? 191 : 64, (grupo - Math.floor(grupo)) * 255, ((x + 0.5) / w) * 255, 255], k * 4);
    aniso.set([(-lado * s35 * 0.5 + 0.5) * 255, (c35 * 0.5 + 0.5) * 255, 255, 255], k * 4);
    const a = Math.min(1, Math.max(0, (lim - Math.abs(dy)) / 0.003 + 0.5)) * 255;
    masc.set([a, a, a, 255], k * 4);
  }
  return { normal: textura(normalesDe(alto, w, h, 1.6), w, h), datos: textura(datos, w, h), aniso: textura(aniso, w, h), mascara: textura(masc, w, h), bytes: w * h * 4 * 4 };
}

/** Pila de tarjetas superpuestas: el peor caso de coste por píxel del material. */
function pilaDeTarjetas(n, material) {
  const malla = new THREE.InstancedMesh(geometriaTarjeta(), material, n);
  const azares = new Float32Array(n), m = new THREE.Matrix4(), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const a = -0.5 + i * 0.37;
    m.makeRotationZ(a).scale(new THREE.Vector3(2.2, 2.2, 2.2)).setPosition(-1.0 * Math.cos(a), -1.0 * Math.sin(a), i * 0.015);
    malla.setMatrixAt(i, m);
    azares[i] = azar();
    malla.setColorAt(i, c.setScalar(0.75 + 0.25 * azares[i]));
  }
  malla.geometry.setAttribute('aAzar', new THREE.InstancedBufferAttribute(azares, 1));
  malla.frustumCulled = false;
  return malla;
}

// ───────────────────────── materiales ─────────────────────────
/** Anisotropía de las escamas: el brillo se estira a través de las barbas, a cada lado del raquis (juicio propio). */
const BARBAS = (() => {
  const s = Math.sin(0.61), c = Math.cos(0.61), px = (x, y) => [(x * 0.5 + 0.5) * 255, (y * 0.5 + 0.5) * 255, 255, 255];
  return textura(new Uint8Array([...px(s, c), ...px(s, c), ...px(-s, c), ...px(-s, c)]), 2, 2, false); // fila v<0,5 y fila v>0,5
})();

// pieza: 'escamas' | 'parche' (malla lisa del modesto) | 'primaria' | 'primaria-tarjeta' | 'pila'
function material(tipo, pieza, grosorKhr = GROSOR_KHR) {
  const prim = pieza.startsWith('primaria'), recorta = pieza === 'primaria-tarjeta' || pieza === 'pila';
  const mapaNormal = pieza === 'parche' ? MODESTOS.normal : (prim ? PRIMAPAS.normal : null);
  const mascara = pieza === 'pila' ? (MASCARA ??= mascaraEscama()) : (recorta ? PRIMAPAS.mascara : null);
  const lado = pieza === 'parche' ? THREE.FrontSide : THREE.DoubleSide;
  // Recorte + cobertura; nunca mezcla alfa: three.js ordena por objeto, no por cara.
  const recorte = recorta ? { alphaMap: mascara, alphaTest: 0.5, alphaToCoverage: true } : {};
  if (tipo === 'pelicula') {
    const defines = {};
    if (mapaNormal) defines.MODESTO = 1;
    if (prim) defines.RAQUIS_T = 1;
    if (recorta) defines.TARJETA = 1;
    return new THREE.ShaderMaterial({
      vertexShader: VERTICE, fragmentShader: FRAGMENTO, side: lado, defines,
      uniforms: {
        uLuzDir: { value: LUCES.map((l) => l.dir) },
        uLuzCol: { value: LUCES.map((l) => new THREE.Vector3(l.col.r, l.col.g, l.col.b).multiplyScalar(l.fuerza)) },
        uBase: { value: new THREE.Vector3(0.010, 0.014, 0.034) }, uGrosor: { value: GROSOR }, uCapas: { value: 5 },
        uInclina: { value: 0.35 }, uPunta: { value: prim ? 1.0 : 0.4 },
        uNormal: { value: mapaNormal }, uDatos: { value: pieza === 'parche' ? MODESTOS.datos : (prim ? PRIMAPAS.datos : null) },
        uMascara: { value: mascara },
      },
    });
  }
  const comun = { side: lado, vertexColors: true, ...recorte };
  if (mapaNormal) comun.normalMap = mapaNormal;
  if (tipo === 'iridiscencia') {
    const m = new THREE.MeshPhysicalMaterial({
      ...comun, color: new THREE.Color(0.03, 0.10, 0.55), metalness: 0.85, roughness: 0.32, // cobalto como reflejo sobre base oscura
      iridescence: 1, iridescenceIOR: 1.5, anisotropy: pieza === 'parche' ? 0.4 : 0.7,
    });
    // r187: mínimo y máximo sustituyen a iridescenceThicknessRange; sin mapa de grosor rige el máximo.
    m.iridescenceThicknessMinimum = grosorKhr;
    m.iridescenceThicknessMaximum = grosorKhr;
    if (prim) m.anisotropyMap = PRIMAPAS.aniso; else if (pieza !== 'parche') m.anisotropyMap = BARBAS;
    return m;
  }
  return new THREE.MeshStandardMaterial({ ...comun, color: new THREE.Color(0.02, 0.07, 0.42), metalness: 0, roughness: 0.5 });
}

// ───────────────────────── montaje ─────────────────────────
const NUCLEO = new THREE.MeshStandardMaterial({ color: 0x010203, roughness: 0.7 });
const cache = new Map();
function conjunto(nivel, tipo, grosorKhr = GROSOR_KHR) {
  const clave = `${nivel}/${tipo}/${grosorKhr}`;
  if (cache.has(clave)) return cache.get(clave);
  const g = new THREE.Group();
  if (nivel === 'pila') {
    g.add(pilaDeTarjetas(PILA, material(tipo, 'pila', grosorKhr)));
    g.userData = { escamas: PILA, triangulos_por_escama: 2, triangulos_primaria: 0, texturas_bytes: 256 * 256 * 4, fija: true };
  } else {
    PRIMAPAS ??= mapasPrimaria();
    const parche = new THREE.Group();
    let texturas = PRIMAPAS.bytes, escamas = 0, tri = 0;
    if (nivel === 'modesto') {
      MODESTOS ??= mapasModestos(NIVELES.modesto.filas);
      parche.add(new THREE.Mesh(geometriaBase(32), material(tipo, 'parche', grosorKhr)));
      texturas += MODESTOS.bytes;
    } else {
      const e = escamasInstanciadas(nivel, material(tipo, 'escamas', grosorKhr));
      parche.add(e, new THREE.Mesh(geometriaBase(16, 0.992, 1.0, 0.97), NUCLEO));
      escamas = e.count; tri = e.geometry.index.count / 3;
    }
    parche.position.set(-0.36, 0.0, 0);
    parche.scale.setScalar(1.1);
    const [nu, nv] = NIVELES[nivel].prim;
    const primaria = new THREE.Mesh(geometriaPrimaria(nu, nv), material(tipo, nu === 2 ? 'primaria-tarjeta' : 'primaria', grosorKhr));
    primaria.scale.setScalar(1.75);
    primaria.position.set(1.0, -0.88, 0.3);
    primaria.rotation.set(0.05, -0.12, THREE.MathUtils.degToRad(100));
    g.add(parche, primaria);
    g.userData = { escamas, triangulos_por_escama: tri, triangulos_primaria: primaria.geometry.index.count / 3, texturas_bytes: texturas };
  }
  g.visible = false;
  escena.add(g);
  cache.set(clave, g);
  return g;
}
const solo = (g) => { for (const o of cache.values()) o.visible = o === g; };
const encuadrar = (aspecto, k = 4.7) => { camara.aspect = aspecto; camara.position.set(0, 0, Math.max(k / aspecto, 3.7)); /* la muestra (2,5 × 1,9) llena el encuadre */ camara.updateProjectionMatrix(); };
const girar = (g, p) => { const a = THREE.MathUtils.degToRad(-35 + 70 * p); g.rotation.set(g.userData.fija ? 0 : 0.1, g.userData.fija ? a * 0.35 : a, 0); };

// ───────────────────────── medidas ─────────────────────────
// Sobredibujado: la misma escena con un material plano aditivo (8/255 por fragmento) en un destino aparte; capas = valor/8.
// Sin prueba de profundidad: complejidad de profundidad. Con ella: fragmentos que llegan a sombrearse en el orden de envío.
// LÍMITE: el material del contador no lleva la máscara de recorte; en las tarjetas (primaria-tarjeta, pila) cuenta la
// tarjeta completa, no lo que sobrevive al recorte. Para ellas la cifra es un techo de fragmentos rasterizados.
const CONTADOR = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(8 / 255, 8 / 255, 8 / 255, THREE.LinearSRGBColorSpace),
  blending: THREE.AdditiveBlending, transparent: true, side: THREE.DoubleSide, toneMapped: false });
function medirSobredibujado() {
  const w = 512, h = Math.max(2, Math.round((512 * innerHeight) / innerWidth));
  const rt = new THREE.WebGLRenderTarget(w, h, { colorSpace: THREE.LinearSRGBColorSpace });
  const px = new Uint8Array(w * h * 4), fondo = renderer.getClearColor(new THREE.Color()), salida = {};
  renderer.setClearColor(0x000000);
  escena.overrideMaterial = CONTADOR;
  for (const [nombre, prueba] of [['sin_prueba_de_profundidad', false], ['con_prueba_de_profundidad', true]]) {
    CONTADOR.depthTest = prueba; CONTADOR.depthWrite = prueba;
    renderer.setRenderTarget(rt);
    renderer.setScissorTest(false);
    renderer.clear();
    renderer.render(escena, camara);
    renderer.readRenderTargetPixels(rt, 0, 0, w, h, px);
    let cubiertos = 0, suma = 0, max = 0;
    for (let i = 0; i < px.length; i += 4) { const c = px[i] / 8; if (c > 0) { cubiertos++; suma += c; if (c > max) max = c; } }
    const r2 = (x) => Math.round(x * 100) / 100;
    salida[nombre] = { capas_medias_por_pixel_cubierto: cubiertos ? r2(suma / cubiertos) : 0, capas_max: Math.round(max),
      fragmentos_por_pixel_de_pantalla: r2(suma / (w * h)), pantalla_cubierta: r2(cubiertos / (w * h)), saturado: max >= 31 };
  }
  escena.overrideMaterial = null;
  renderer.setRenderTarget(null);
  renderer.setClearColor(fondo);
  rt.dispose();
  return salida;
}

/** Coste relativo del material: N cuadros seguidos y una lectura de píxel que obliga a la GPU a terminar. No es fps. */
function medirCoste(n = 40) {
  const gl = renderer.getContext(), px = new Uint8Array(4);
  const leer = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  renderer.render(escena, camara); leer(); // compila y calienta
  const t0 = performance.now();
  for (let i = 0; i < n; i++) renderer.render(escena, camara);
  leer();
  return Math.round(((performance.now() - t0) / n) * 1000) / 1000;
}

function medirConfiguracion(nivel, tipo) {
  const g = conjunto(nivel, tipo);
  solo(g);
  girar(g, 0.5);
  renderer.setScissorTest(false);
  renderer.setViewport(0, 0, innerWidth, innerHeight);
  encuadrar(innerWidth / innerHeight);
  const coste = medirCoste();
  renderer.info.reset();
  renderer.render(escena, camara);
  const i = renderer.info.render, u = g.userData;
  return { nivel, material: tipo, escamas: u.escamas, triangulos_por_escama: u.triangulos_por_escama, triangulos_primaria: u.triangulos_primaria,
    llamadas_de_dibujo: i.calls, triangulos: i.triangles, texturas_propias_bytes: u.texturas_bytes,
    ms_por_cuadro_forzado: coste, sobredibujado: medirSobredibujado() };
}

// ───────────────────────── vistas ─────────────────────────
const CELDAS = VISTA === 'matriz'
  ? ['heroe', 'medio', 'modesto'].flatMap((n, i) => ['pelicula', 'iridiscencia'].map((t, j) => ({ nivel: n, tipo: t, col: i, fila: j, khr: GROSOR_KHR })))
  : VISTA === 'khr' ? [150, 220, 290, 360, 430, 500].map((k, i) => ({ nivel: 'heroe', tipo: 'iridiscencia', col: i % 3, fila: Math.floor(i / 3), khr: k })) : null;
if (VISTA !== 'una') document.getElementById('panel').style.display = 'none';
if (CELDAS) for (const c of CELDAS) {
  const r = document.createElement('div');
  r.className = 'rotulo';
  r.textContent = `${c.nivel} · ${c.tipo === 'pelicula' ? `película propia ${GROSOR} nm` : `iridescence ${c.khr} nm`}`;
  r.style.left = `calc(${(c.col * 100) / 3}vw + 10px)`;
  r.style.top = `calc(${c.fila * 50}vh + 10px)`;
  document.body.append(r);
}

const selNivel = document.getElementById('nivel'), selMat = document.getElementById('material'), btnPausa = document.getElementById('pausa');
selNivel.value = estado.nivel; selMat.value = estado.material;
selNivel.addEventListener('change', () => { estado.nivel = selNivel.value; });
selMat.addEventListener('change', () => { estado.material = selMat.value; });
const pintarPausa = () => { btnPausa.textContent = estado.pausa ? 'Reanudar giro' : 'Pausar giro'; btnPausa.setAttribute('aria-pressed', String(estado.pausa)); };
btnPausa.addEventListener('click', () => { estado.pausa = !estado.pausa; pintarPausa(); });
pintarPausa();
const ajustar = () => renderer.setSize(innerWidth, innerHeight, false);
addEventListener('resize', ajustar);
ajustar();

const cifras = document.getElementById('cifras');
const contexto = () => ({ lienzo_px: [renderer.domElement.width, renderer.domElement.height], relacion_de_pixeles: renderer.getPixelRatio(),
  three: THREE.REVISION, nota: 'llamadas y triángulos salen de renderer.info de un cuadro; ms_por_cuadro_forzado es un coste relativo en este equipo, no rendimiento real' });

if (VISTA === 'barrido') {
  const filas = [];
  for (const n of ['heroe', 'medio', 'modesto', 'pila']) for (const t of MATERIALES) filas.push(medirConfiguracion(n, t));
  window.__medidas = { ...contexto(), pila_tarjetas: PILA, barrido: filas };
  estado.p ??= 0.5;
  cifras.textContent = `Barrido medido: ${filas.length} configuraciones (ver window.__medidas)`;
}

let fase = 0.5, anterior = performance.now(), claveMedida = '', medida = null;
// El ángulo va por tiempo; ?p o __irA lo fijan (0 → −35°, 1 → +35°) para comparar la dependencia del ángulo.
window.__irA = (p) => { estado.p = Math.min(1, Math.max(0, Number(p) || 0)); };

function cuadro(ahora) {
  const dt = Math.min(0.1, (ahora - anterior) / 1000);
  anterior = ahora;
  if (estado.p === null && !estado.pausa) fase += dt * 0.12;
  const p = estado.p ?? (0.5 + 0.5 * Math.sin(fase * Math.PI * 2));
  const ancho = innerWidth, alto = innerHeight; // setViewport trabaja en píxeles CSS
  if (CELDAS) {
    renderer.setScissorTest(true);
    const w = Math.floor(ancho / 3), h = Math.floor(alto / 2);
    for (const c of CELDAS) {
      const g = conjunto(c.nivel, c.tipo, c.khr);
      solo(g);
      girar(g, p);
      renderer.setViewport(c.col * w, (1 - c.fila) * h, w, h);
      renderer.setScissor(c.col * w, (1 - c.fila) * h, w, h);
      encuadrar(w / h, 5.5); /* celda casi cuadrada: más lejos para que el parche no se corte por la izquierda */
      renderer.render(escena, camara);
    }
    cifras.textContent = VISTA === 'khr' ? 'iridescence de MeshPhysicalMaterial, nivel héroe, a seis grosores de película'
      : 'Arriba: película delgada propia · abajo: iridescence de MeshPhysicalMaterial';
  } else {
    const clave = `${estado.nivel}/${estado.material}/${ancho}x${alto}`;
    if (VISTA === 'una' && clave !== claveMedida) { claveMedida = clave; medida = medirConfiguracion(estado.nivel, estado.material); window.__medidas = { ...contexto(), ...medida }; }
    const g = conjunto(estado.nivel, estado.material);
    solo(g);
    girar(g, p);
    renderer.setScissorTest(false);
    renderer.setViewport(0, 0, ancho, alto);
    encuadrar(ancho / alto);
    renderer.info.reset();
    renderer.render(escena, camara);
    if (medida) cifras.textContent = `${medida.nivel} · ${medida.escamas} escamas · ${medida.llamadas_de_dibujo} llamadas de dibujo · ${medida.triangulos.toLocaleString('es')} triángulos`
      + ` · ${medida.sobredibujado.sin_prueba_de_profundidad.capas_medias_por_pixel_cubierto} capas por píxel cubierto`;
  }
  window.__listo = true;
  requestAnimationFrame(cuadro);
}
requestAnimationFrame(cuadro);
