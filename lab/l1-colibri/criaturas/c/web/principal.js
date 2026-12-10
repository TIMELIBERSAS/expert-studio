// ES-0034 — lookdev de plumaje en tiempo real. Three.js 0.187.0, sin dependencias nuevas.
// Un parche de pecho cubierto de plumas instanciadas (InstancedMesh), tres niveles y tres sombreados.
// Parámetros: ?nivel=heroe|medio|modesto  ?material=pelicula|iridiscencia|plano  ?vista=matriz  ?p=0…1 (ángulo fijo)
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { VERTICE, FRAGMENTO } from './pelicula.js';

const q = new URLSearchParams(location.search);
const NIVELES = { heroe: { filas: 30, nu: 9, nv: 5 }, medio: { filas: 18, nu: 4, nv: 3 }, modesto: { filas: 30 }, pila: {} };
const PILA = Math.min(30, Math.max(1, Math.round(Number(q.get('pila')) || 8))); // tarjetas superpuestas del nivel «pila»
const MATERIALES = ['pelicula', 'iridiscencia', 'plano'];
const estado = {
  nivel: NIVELES[q.get('nivel')] ? q.get('nivel') : 'heroe',
  material: MATERIALES.includes(q.get('material')) ? q.get('material') : 'pelicula',
  matriz: q.get('vista') === 'matriz',
  p: q.has('p') ? Math.min(1, Math.max(0, Number(q.get('p')) || 0)) : null,
  pausa: matchMedia('(prefers-reduced-motion: reduce)').matches,
};

const lienzo = document.getElementById('lienzo');
let renderer;
try {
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
renderer.toneMappingExposure = 1.0;
renderer.setClearColor(0x020306);
renderer.info.autoReset = false;

const escena = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
escena.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
escena.environmentIntensity = 0.25;
pmrem.dispose();
const camara = new THREE.PerspectiveCamera(30, 1, 0.1, 20);
camara.position.set(0, 0, 3.6);

// Luz de la experiencia: principal lateral y contraluz de borde, sobre negro.
const LUCES = [
  { dir: new THREE.Vector3(-1.3, 0.7, 1.0).normalize(), col: new THREE.Color(1.0, 0.97, 0.94).multiplyScalar(3.0) },
  { dir: new THREE.Vector3(1.2, 0.9, -0.5).normalize(), col: new THREE.Color(0.85, 0.92, 1.0).multiplyScalar(3.5) },
];
for (const l of LUCES) {
  const d = new THREE.DirectionalLight(l.col.clone().multiplyScalar(1 / Math.max(l.col.r, l.col.g, l.col.b)), Math.max(l.col.r, l.col.g, l.col.b));
  d.position.copy(l.dir);
  escena.add(d);
}

// ───────────────────────── geometría ─────────────────────────
const azar = (() => { let s = 20261210; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();
const perfil = (u) => { const a = 0.55, b = 0.26, um = a / (a + b); return (u ** a * (1 - u) ** b) / (um ** a * (1 - um) ** b); };

/** Pluma de contorno: largo 1 sobre +X, ancho sobre Y, cara +Z, combada y con la punta hacia el cuerpo. */
function geometriaPluma(nu, nv) {
  const pos = [], uv = [], col = [], idx = [], tan = [];
  for (let i = 0; i < nu; i++) {
    const u = 0.02 + 0.975 * (1 - (1 - i / (nu - 1)) ** 1.7);
    const w = 0.4 * perfil(u);
    for (let j = 0; j < nv; j++) {
      const v = -1 + 2 * j / (nv - 1);
      pos.push(u, v * w, -0.35 * w * v * v - 0.07 * u * u + 0.012 * (1 - Math.abs(v)));
      uv.push(u, v * 0.5 + 0.5);
      tan.push(1, 0, 0, 1); // la anisotropía exige tangentes: siguen el raquis
      const c = 0.3 + 0.7 * Math.min(1, u / 0.6); // la raíz, tapada por la fila de encima, más oscura
      col.push(c, c, c);
    }
  }
  for (let i = 0; i < nu - 1; i++) for (let j = 0; j < nv - 1; j++) {
    const a = i * nv + j, b = a + nv;
    idx.push(a, b, b + 1, a, b + 1, a + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('tangent', new THREE.Float32BufferAttribute(tan, 4));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

/** Tarjeta de pluma: un rectángulo; la forma la da el recorte por alfa (alphaTest + alphaToCoverage, sin mezcla). */
function geometriaTarjeta() {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, -0.4, 0, 1, -0.4, 0, 1, 0.4, 0, 0, 0.4, 0], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(new Array(12).fill(1), 3));
  g.setAttribute('tangent', new THREE.Float32BufferAttribute([1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1], 4));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
}

function mascaraPluma(tam = 256) {
  const d = new Uint8Array(tam * tam * 4);
  for (let y = 0; y < tam; y++) for (let x = 0; x < tam; x++) {
    const u = 0.02 + 0.975 * (x + 0.5) / tam, v = Math.abs((y + 0.5) / tam - 0.5) * 2;
    const a = Math.min(1, Math.max(0, (perfil(u) - v) * 24 + 0.5)) * 255;
    d.set([a, a, a, 255], (y * tam + x) * 4); // alphaMap lee el canal verde
  }
  const t = new THREE.DataTexture(d, tam, tam, THREE.RGBAFormat);
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}

/** Pila de tarjetas superpuestas: el peor caso de coste por píxel del material (?pila=N). */
function pilaDeTarjetas(n, material) {
  const malla = new THREE.InstancedMesh(geometriaTarjeta(), material, n);
  const azares = new Float32Array(n), m = new THREE.Matrix4(), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    m.makeRotationZ(-0.5 + i * 0.37).scale(new THREE.Vector3(1.7, 1.7, 1.7)).setPosition(-0.75 * Math.cos(-0.5 + i * 0.37), -0.75 * Math.sin(-0.5 + i * 0.37), i * 0.015);
    malla.setMatrixAt(i, m);
    azares[i] = azar();
    malla.setColorAt(i, c.setScalar(0.75 + 0.25 * azares[i]));
  }
  malla.geometry.setAttribute('aAzar', new THREE.InstancedBufferAttribute(azares, 1));
  malla.frustumCulled = false;
  malla.userData = { plumas: n, tri_por_pluma: 2 };
  return malla;
}

const TH = 0.85, PH = 0.62; // semiángulos del parche (pecho): casquete de radio 1
const sobre = (th, ph) => new THREE.Vector3(Math.sin(th) * Math.cos(ph), Math.sin(ph), Math.cos(th) * Math.cos(ph));
const columnasDe = (filas) => Math.round((2 * TH) / (0.44 * largoDe(filas)));
const largoDe = (filas) => ((2 * PH) / filas) / 0.45;

function plumasInstanciadas(nivel, material) {
  const { filas, nu, nv } = NIVELES[nivel];
  const cols = columnasDe(filas), L = largoDe(filas);
  const geo = geometriaPluma(nu, nv);
  const malla = new THREE.InstancedMesh(geo, material, filas * cols);
  const azares = new Float32Array(filas * cols);
  const m = new THREE.Matrix4(), c = new THREE.Color();
  let n = 0;
  for (let i = 0; i < filas; i++) for (let j = 0; j < cols; j++) {
    const ph = PH - (2 * PH) * (i + 0.5 + (azar() - 0.5) * 0.3) / filas;
    const th = -TH + (2 * TH) * (j + 0.5 * (i % 2) + 0.25 + (azar() - 0.5) * 0.4) / cols;
    const p = sobre(th, ph), nr = p.clone();
    const d = new THREE.Vector3(Math.sin(th) * Math.sin(ph), -Math.cos(ph), Math.cos(th) * Math.sin(ph)).normalize();
    const lado = new THREE.Vector3().crossVectors(nr, d);
    d.addScaledVector(lado, (azar() - 0.5) * 0.3).normalize();
    const alza = THREE.MathUtils.degToRad(13 + (azar() - 0.5) * 8);
    const X = d.clone().multiplyScalar(Math.cos(alza)).addScaledVector(nr, Math.sin(alza));
    const Z = nr.clone().multiplyScalar(Math.cos(alza)).addScaledVector(d, -Math.sin(alza));
    const Y = new THREE.Vector3().crossVectors(Z, X);
    const e = L * (0.8 + 0.4 * azar());
    m.makeBasis(X.multiplyScalar(e), Y.multiplyScalar(e), Z.multiplyScalar(e)).setPosition(p.addScaledVector(nr, 0.002));
    malla.setMatrixAt(n, m);
    const a = azar();
    azares[n] = a;
    malla.setColorAt(n, c.setScalar(0.75 + 0.25 * a));
    n++;
  }
  geo.setAttribute('aAzar', new THREE.InstancedBufferAttribute(azares, 1));
  malla.frustumCulled = false;
  malla.userData = { plumas: n, tri_por_pluma: geo.index.count / 3 };
  return malla;
}

/** Superficie lisa del parche, con uv y tangentes (para el mapa de normales del nivel modesto). */
function geometriaBase(seg, radio = 1) {
  const pos = [], nor = [], uv = [], tan = [], idx = [];
  for (let i = 0; i <= seg; i++) for (let j = 0; j <= seg; j++) {
    const a = j / seg, b = i / seg;
    const th = -TH * 1.06 + 2 * TH * 1.06 * a, ph = -PH * 1.12 + 2 * PH * 1.12 * b;
    const p = sobre(th, ph);
    pos.push(p.x * radio, p.y * radio, p.z * radio);
    nor.push(p.x, p.y, p.z);
    uv.push(a, b);
    tan.push(Math.cos(th), 0, -Math.sin(th), 1);
  }
  for (let i = 0; i < seg; i++) for (let j = 0; j < seg; j++) {
    const a = i * (seg + 1) + j, b = a + seg + 1;
    idx.push(a, a + 1, b + 1, a, b + 1, b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('tangent', new THREE.Float32BufferAttribute(tan, 4));
  g.setIndex(idx);
  return g;
}

/** Mapas del nivel modesto: normales de plumas imbricadas y datos por pluma (lado, azar, avance). */
function mapasModestos(filas, tam = 512) {
  const cols = columnasDe(filas);
  const alto = new Float32Array(tam * tam), datos = new Uint8Array(tam * tam * 4), normal = new Uint8Array(tam * tam * 4);
  const semilla = (r, c) => { const s = Math.sin(r * 127.1 + c * 311.7) * 43758.5453; return s - Math.floor(s); };
  for (let y = 0; y < tam; y++) for (let x = 0; x < tam; x++) {
    const u = (x + 0.5) / tam, baja = 1 - (y + 0.5) / tam; // baja: 0 arriba, 1 abajo (las plumas apuntan abajo)
    const fr = baja * filas * 1.12 - 0.06 * filas, k = y * tam + x;
    let h = 0, lado = 0.5, az = 0.5, av = 0;
    for (let rr = Math.floor(fr) - 2; rr <= Math.floor(fr); rr++) { // la fila de más arriba tapa a las de abajo
      const av0 = (fr - rr) / 2.2;
      if (av0 < 0 || av0 > 1) continue;
      const cu = (u * 1.06 - 0.03) * cols - 0.5 * (((rr % 2) + 2) % 2) - 0.25, cc = Math.round(cu - 0.5);
      const cruz = (cu - 0.5 - cc) / 0.9, ancho = perfil(0.02 + 0.975 * av0);
      if (Math.abs(cruz) > ancho) continue;
      const v = cruz / ancho;
      h = 0.25 * (2 - (Math.floor(fr) - rr)) + av0 * 0.5 - 0.12 * v * v + 0.03 * (1 - Math.abs(v));
      lado = v * 0.5 + 0.5; az = semilla(rr, cc); av = av0;
      break;
    }
    alto[k] = h;
    datos.set([lado * 255, az * 255, av * 255, 255], k * 4);
  }
  const fuerza = 2.2;
  for (let y = 0; y < tam; y++) for (let x = 0; x < tam; x++) {
    const k = y * tam + x;
    const dx = alto[y * tam + Math.min(tam - 1, x + 1)] - alto[y * tam + Math.max(0, x - 1)];
    const dy = alto[Math.min(tam - 1, y + 1) * tam + x] - alto[Math.max(0, y - 1) * tam + x];
    const n = new THREE.Vector3(-dx * fuerza, -dy * fuerza, 1).normalize();
    normal.set([(n.x * 0.5 + 0.5) * 255, (n.y * 0.5 + 0.5) * 255, (n.z * 0.5 + 0.5) * 255, 255], k * 4);
  }
  const tex = (d) => {
    const t = new THREE.DataTexture(d, tam, tam, THREE.RGBAFormat);
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true;
    t.needsUpdate = true;
    return t;
  };
  return { normal: tex(normal), datos: tex(datos), bytes: tam * tam * 4 * 2 };
}

// ───────────────────────── materiales ─────────────────────────
/** Dirección de anisotropía por lado del vexilo: el brillo se estira a través de las barbas (juicio propio). */
function mapaBarbas() {
  const s = Math.sin(THREE.MathUtils.degToRad(35)), c = Math.cos(THREE.MathUtils.degToRad(35));
  const px = (x, y) => [(x * 0.5 + 0.5) * 255, (y * 0.5 + 0.5) * 255, 255, 255];
  const d = new Uint8Array([...px(-s, c), ...px(-s, c), ...px(s, c), ...px(s, c)]); // 2×2: fila v<0,5 y fila v>0,5
  const t = new THREE.DataTexture(d, 2, 2, THREE.RGBAFormat);
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
}
const BARBAS = mapaBarbas();
let MODESTOS = null;

let MASCARA = null;
function material(tipo, nivel) {
  const modesto = nivel === 'modesto', tarjeta = nivel === 'pila';
  if (modesto) MODESTOS ??= mapasModestos(NIVELES.modesto.filas);
  if (tarjeta) MASCARA ??= mascaraPluma();
  // Recorte + cobertura (el lienzo se crea con antialias: true → MSAA); nunca mezcla alfa: no hay orden por cara.
  const recorte = tarjeta ? { alphaMap: MASCARA, alphaTest: 0.5, alphaToCoverage: true } : {};
  if (tipo === 'pelicula') {
    return new THREE.ShaderMaterial({
      vertexShader: VERTICE, fragmentShader: FRAGMENTO, side: modesto ? THREE.FrontSide : THREE.DoubleSide,
      defines: modesto ? { MODESTO: 1 } : (tarjeta ? { TARJETA: 1 } : {}),
      uniforms: {
        uLuzDir: { value: LUCES.map((l) => l.dir) }, uLuzCol: { value: LUCES.map((l) => new THREE.Vector3(l.col.r, l.col.g, l.col.b)) },
        uBase: { value: new THREE.Vector3(0.012, 0.016, 0.03) }, uGrosor: { value: 150 }, uCapas: { value: 5 },
        uInclina: { value: 0.24 }, uNormal: { value: MODESTOS?.normal ?? null }, uDatos: { value: MODESTOS?.datos ?? null },
      },
    });
  }
  if (tipo === 'iridiscencia') {
    const m = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(0.05, 0.065, 0.11), metalness: 0.85, roughness: 0.34,
      iridescence: 1, iridescenceIOR: 1.5,
      anisotropy: 0.7, side: modesto ? THREE.FrontSide : THREE.DoubleSide, vertexColors: !modesto, ...recorte,
    });
    // r187: mínimo y máximo sustituyen a iridescenceThicknessRange; sin mapa de grosor rige el máximo.
    m.iridescenceThicknessMinimum = 150;
    m.iridescenceThicknessMaximum = 150;
    if (modesto) { m.normalMap = MODESTOS.normal; m.normalScale.set(1, 1); } else m.anisotropyMap = BARBAS;
    return m;
  }
  const m = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0.03, 0.09, 0.32), metalness: 0, roughness: 0.5,
    side: modesto ? THREE.FrontSide : THREE.DoubleSide, vertexColors: !modesto, ...recorte,
  });
  if (modesto) m.normalMap = MODESTOS.normal;
  return m;
}

// ───────────────────────── sobredibujado ─────────────────────────
// Se dibuja la misma escena con un material plano aditivo (8/255 por fragmento) en un destino aparte y se leen
// los píxeles: capas = valor / 8. Sin prueba de profundidad da la complejidad de profundidad (todas las capas);
// con ella, los fragmentos que de verdad llegan a sombrearse en el orden de envío (sin pasada previa de Z).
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
    renderer.setViewport(0, 0, w, h);
    renderer.clear();
    renderer.render(escena, camara);
    renderer.readRenderTargetPixels(rt, 0, 0, w, h, px);
    let cubiertos = 0, suma = 0, max = 0;
    for (let i = 0; i < px.length; i += 4) { const c = px[i] / 8; if (c > 0) { cubiertos++; suma += c; if (c > max) max = c; } }
    salida[nombre] = { capas_medias_por_pixel_cubierto: cubiertos ? Math.round((suma / cubiertos) * 100) / 100 : 0,
      capas_max: Math.round(max), fragmentos_por_pixel_de_pantalla: Math.round((suma / (w * h)) * 100) / 100,
      pantalla_cubierta: Math.round((cubiertos / (w * h)) * 1000) / 1000, saturado: max >= 31 };
  }
  escena.overrideMaterial = null;
  renderer.setRenderTarget(null);
  renderer.setClearColor(fondo);
  rt.dispose();
  salida.nota = `destino de ${w}×${h}; cuenta también los fragmentos que el recorte por alfa descarta (se ejecutan hasta el descarte); tope de 31 capas`;
  return salida;
}

// ───────────────────────── montaje ─────────────────────────
const NUCLEO = new THREE.MeshStandardMaterial({ color: 0x010203, roughness: 0.6 });
const cache = new Map();
function conjunto(nivel, tipo) {
  const clave = `${nivel}/${tipo}`;
  if (cache.has(clave)) return cache.get(clave);
  const g = new THREE.Group();
  const mat = material(tipo, nivel);
  if (nivel === 'modesto') {
    g.add(new THREE.Mesh(geometriaBase(32), mat));
    g.userData = { plumas: 0, tri_por_pluma: 0, textura_bytes: MODESTOS.bytes };
  } else if (nivel === 'pila') {
    const pila = pilaDeTarjetas(PILA, mat);
    g.add(pila);
    g.userData = { ...pila.userData, textura_bytes: 256 * 256 * 4, fija: true };
  } else {
    const plumas = plumasInstanciadas(nivel, mat);
    g.add(plumas, new THREE.Mesh(geometriaBase(16, 0.992), NUCLEO));
    g.userData = { ...plumas.userData, textura_bytes: 0 };
  }
  g.visible = false;
  escena.add(g);
  cache.set(clave, g);
  return g;
}

const CELDAS = estado.matriz
  ? ['heroe', 'medio', 'modesto'].flatMap((n, i) => ['pelicula', 'iridiscencia'].map((t, j) => ({ nivel: n, tipo: t, col: i, fila: j })))
  : null;
if (CELDAS) {
  document.getElementById('panel').style.display = 'none';
  for (const c of CELDAS) {
    const r = document.createElement('div');
    r.className = 'rotulo';
    r.textContent = `${c.nivel} · ${c.tipo === 'pelicula' ? 'película propia' : 'iridescence'}`;
    r.style.left = `calc(${(c.col * 100) / 3}vw + 10px)`;
    r.style.top = `calc(${c.fila * 50}vh + 10px)`;
    document.body.append(r);
  }
}

const selNivel = document.getElementById('nivel'), selMat = document.getElementById('material'), btnPausa = document.getElementById('pausa');
selNivel.value = estado.nivel; selMat.value = estado.material;
selNivel.addEventListener('change', () => { estado.nivel = selNivel.value; });
selMat.addEventListener('change', () => { estado.material = selMat.value; });
const pintarPausa = () => { btnPausa.textContent = estado.pausa ? 'Reanudar giro' : 'Pausar giro'; btnPausa.setAttribute('aria-pressed', String(estado.pausa)); };
btnPausa.addEventListener('click', () => { estado.pausa = !estado.pausa; pintarPausa(); });
pintarPausa();

function ajustar() {
  renderer.setSize(innerWidth, innerHeight, false);
}
addEventListener('resize', ajustar);
ajustar();

const cifras = document.getElementById('cifras');
let fase = 0.5, anterior = performance.now(), claveSobre = '', sobredibujado = null;
// El ángulo va por tiempo; ?p o __irA lo fijan (0 → −55°, 1 → +55°) para comparar la dependencia del ángulo.
window.__irA = (p) => { estado.p = Math.min(1, Math.max(0, Number(p) || 0)); };

function cuadro(ahora) {
  const dt = Math.min(0.1, (ahora - anterior) / 1000);
  anterior = ahora;
  if (estado.p === null && !estado.pausa) fase += dt * 0.12;
  const p = estado.p ?? (0.5 + 0.5 * Math.sin(fase * Math.PI * 2));
  const giro = THREE.MathUtils.degToRad(-55 + 110 * p);
  for (const g of cache.values()) g.visible = false;
  renderer.info.reset();
  const ancho = innerWidth, alto = innerHeight; // setViewport trabaja en píxeles CSS
  if (CELDAS) {
    renderer.setScissorTest(true);
    for (const c of CELDAS) {
      const g = conjunto(c.nivel, c.tipo);
      for (const o of cache.values()) o.visible = o === g;
      g.rotation.set(0.12, giro, 0);
      const w = Math.floor(ancho / 3), h = Math.floor(alto / 2);
      renderer.setViewport(c.col * w, (1 - c.fila) * h, w, h);
      renderer.setScissor(c.col * w, (1 - c.fila) * h, w, h);
      camara.aspect = w / h; camara.position.z = w / h < 1.2 ? 4.6 : 3.6; camara.updateProjectionMatrix();
      renderer.render(escena, camara);
    }
  } else {
    const g = conjunto(estado.nivel, estado.material);
    g.visible = true;
    g.rotation.set(g.userData.fija ? 0 : 0.12, g.userData.fija ? giro * 0.35 : giro, 0);
    renderer.setScissorTest(false);
    renderer.setViewport(0, 0, ancho, alto);
    camara.aspect = ancho / alto; camara.position.z = ancho / alto < 1.2 ? 5.2 : 3.6; camara.updateProjectionMatrix();
    // El sobredibujado se mide al cambiar de configuración o de ángulo fijado, no en cada cuadro.
    const clave = `${estado.nivel}/${estado.material}/${estado.p}/${ancho}x${alto}`;
    if (clave !== claveSobre) { claveSobre = clave; sobredibujado = medirSobredibujado(); renderer.info.reset(); }
    renderer.setViewport(0, 0, ancho, alto);
    renderer.render(escena, camara);
    const i = renderer.info;
    window.__medidas = {
      sobredibujado,
      nivel: estado.nivel, material: estado.material, plumas: g.userData.plumas, triangulos_por_pluma: g.userData.tri_por_pluma,
      llamadas_de_dibujo: i.render.calls, triangulos: i.render.triangles, geometrias: i.memory.geometries, texturas: i.memory.textures,
      programas: i.programs?.length ?? null, textura_de_plumaje_bytes: g.userData.textura_bytes,
      lienzo_px: [renderer.domElement.width, renderer.domElement.height], relacion_de_pixeles: renderer.getPixelRatio(), angulo_grados: Math.round(-55 + 110 * p),
      nota: 'llamadas y triángulos salen de renderer.info de un cuadro; no son rendimiento',
    };
    cifras.textContent = `${estado.nivel} · ${g.userData.plumas} plumas · ${i.render.calls} llamadas de dibujo · ${i.render.triangles.toLocaleString('es')} triángulos`
      + ` · ${sobredibujado.sin_prueba_de_profundidad.capas_medias_por_pixel_cubierto} capas por píxel cubierto`;
  }
  if (CELDAS) cifras.textContent = 'Arriba: película delgada propia · abajo: iridescence de MeshPhysicalMaterial';
  window.__listo = true;
  requestAnimationFrame(cuadro);
}
requestAnimationFrame(cuadro);
