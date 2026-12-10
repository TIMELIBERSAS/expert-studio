// ES-0028 · Banco de pruebas del mundo de Gastro. La página solo aloja el módulo mundo.js:
// pone cámara, fondo, órbita libre y el recorrido de llegada. Nada de aquí viaja con el módulo.
//
// Parámetros: ?calidad=alto|medio|bajo  ?p=0…1  ?boceto=a|b|c  ?panel=0  ?llegar=0
// Contrato con capturar.mjs: window.__listo, window.__irA(p), window.__medidas.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { crearMundo, presupuesto, PALETA } from './mundo.js';
import { crearBoceto, BOCETOS } from './bocetos.js';

window.__listo = false;
window.__medidas = null;

const $ = (id) => document.getElementById(id);
const consulta = new URLSearchParams(location.search);
const reducido = matchMedia('(prefers-reduced-motion: reduce)').matches;
const boceto = BOCETOS[consulta.get('boceto')] ? consulta.get('boceto') : null;

function calidadAutomatica() {
  if (matchMedia('(pointer: coarse)').matches || Math.min(innerWidth, innerHeight) < 700) return 'bajo';
  if ((navigator.deviceMemory ?? 8) <= 4 || (navigator.hardwareConcurrency ?? 8) <= 4) return 'medio';
  return 'alto';
}
const TOPE_DPR = { alto: 2, medio: 1.75, bajo: 1.5 };
let calidad = ['alto', 'medio', 'bajo'].includes(consulta.get('calidad')) ? consulta.get('calidad') : calidadAutomatica();

const lienzo = $('lienzo');
const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, powerPreference: 'high-performance' });
renderer.setClearColor(0x04060b, 1);
renderer.toneMapping = THREE.NoToneMapping;

const escena = new THREE.Scene();
const camara = new THREE.PerspectiveCamera(35, 1, 0.05, 4000);

// ── Fondo de la página: oscuridad con profundidad (no pertenece al módulo) ──
const fondo = new THREE.Mesh(
  new THREE.SphereGeometry(1800, 32, 16),
  new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false,
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * (modelViewMatrix * vec4(position, 1.0)); }',
    fragmentShader: `varying vec3 vD;
      void main(){
        vec3 d = normalize(vD);
        float foco = pow(max(0.0, dot(d, normalize(vec3(-0.55, -0.25, -0.8)))), 2.0);
        vec3 c = mix(vec3(0.0011, 0.0016, 0.0032), vec3(0.0028, 0.0055, 0.017), foco);
        c += (0.5 + 0.5 * d.y) * vec3(0.0004, 0.0006, 0.0015);
        gl_FragColor = vec4(max(c, 0.0), 1.0);
        #include <colorspace_fragment>
      }`,
  }),
);
fondo.renderOrder = -10;
fondo.frustumCulled = false;
escena.add(fondo);

// Polvo lejano y escaso: da paralaje durante la llegada.
{
  let s = 97;
  const r = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const n = 260;
  const p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2;
    const y = r() * 2 - 1;
    const rad = 30 + 600 * r() ** 1.5;
    const h = Math.sqrt(1 - y * y);
    p.set([rad * h * Math.cos(a), rad * y, rad * h * Math.sin(a)], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const polvo = new THREE.Points(g, new THREE.PointsMaterial({ color: 0x5f7fc0, size: 1.4, sizeAttenuation: false, transparent: true, opacity: 0.28, depthWrite: false }));
  polvo.frustumCulled = false;
  escena.add(polvo);
}

// ── El mundo (o un boceto de dirección) ──
let mundo = null;
function montar() {
  mundo?.liberar();
  mundo = boceto ? crearBoceto({ THREE, cual: boceto }) : crearMundo({ THREE, calidad, movimientoReducido: reducido });
  escena.add(mundo.grupo);
  renderer.setPixelRatio(Math.min(devicePixelRatio, TOPE_DPR[calidad]));
  ajustar();
}

// ── Recorrido de llegada: lejos → medio → dentro ──
const LEJOS = 480;
const d0 = new THREE.Vector3(0.75, 0.42, 0.52).normalize();
const d1 = new THREE.Vector3(0.5, 0.62, 0.6).normalize();
const q0 = new THREE.Quaternion();
const q1 = new THREE.Quaternion().setFromUnitVectors(d0, d1);
const qi = new THREE.Quaternion();
const suave = (x) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
const CELDA = crearMundo({ THREE, calidad: 'bajo', movimientoReducido: true }); // solo para leer su geometría de reposo
const DENTRO = CELDA.puntoCelda(0.8, 0.02, 0.2);
const UMBRAL = CELDA.puntoCelda(1.0, 0.62, 0.45).multiplyScalar(1.45);
const HOMBRO = CELDA.puntoCelda(0.9, 0.42, 0.42);
const COLUMNA = CELDA.puntoLocal(CELDA.eje.x, 0.8, 0);
CELDA.liberar();

function camino(p, destino, mira) {
  const aspecto = camara.aspect;
  const medio = Math.max(40, 36 / aspecto);
  if (p <= 0.5) {
    const u = suave(p / 0.5);
    qi.slerpQuaternions(q0, q1, u);
    destino.copy(d0).applyQuaternion(qi).multiplyScalar(Math.exp(Math.log(LEJOS) + (Math.log(medio) - Math.log(LEJOS)) * u));
  } else {
    const curva = new THREE.CatmullRomCurve3([d1.clone().multiplyScalar(medio), UMBRAL, HOMBRO, DENTRO], false, 'centripetal');
    curva.getPoint(suave((p - 0.5) / 0.5), destino);
  }
  mira.set(0, 0, 0).lerp(COLUMNA, suave((p - 0.45) / 0.55));
  camara.fov = 35 + 19 * suave((p - 0.6) / 0.4); // dentro, la lente se abre para que quepa la bóveda
  camara.updateProjectionMatrix();
}

const controles = new OrbitControls(camara, lienzo);
controles.enableDamping = !reducido;
controles.dampingFactor = 0.08;
controles.minDistance = 0.4;
controles.maxDistance = 900;
controles.zoomSpeed = 0.8;

let progreso = Math.min(1, Math.max(0, Number(consulta.get('p') ?? 0) || 0));
function situar(p) {
  progreso = Math.min(1, Math.max(0, p));
  camino(progreso, camara.position, controles.target);
  controles.update();
  $('c-progreso').value = String(progreso);
  $('o-progreso').textContent = progreso.toFixed(2).replace('.', ',');
}

function ajustar() {
  const w = lienzo.clientWidth || innerWidth;
  const h = lienzo.clientHeight || innerHeight;
  renderer.setSize(w, h, false);
  camara.aspect = w / h;
  camara.updateProjectionMatrix();
}
addEventListener('resize', () => { ajustar(); if (!orbitado) situar(progreso); });

// ── Tiempo: el mundo corre por tiempo; el acercamiento, por el deslizador ──
let t = 0;
let pausado = false;
let llegada = null; // { inicio, desde }
let orbitado = false;
let anterior = performance.now();
const intervalos = [];
const costes = [];
let cuadros = 0;
let espera = [];

function cuadro(ahora) {
  const dt = Math.min(0.1, (ahora - anterior) / 1000);
  intervalos.push(ahora - anterior);
  if (intervalos.length > 120) intervalos.shift();
  anterior = ahora;
  if (!pausado && !reducido) t += dt;
  if (llegada) {
    const u = (ahora - llegada.inicio) / 18000;
    situar(llegada.desde + (1 - llegada.desde) * Math.min(1, u));
    if (u >= 1) llegada = null;
  }
  controles.update();
  // El acercamiento que ve el mundo sale de la distancia real: así también responde a la órbita libre.
  const dist = camara.position.length();
  const cercania = 1 - Math.min(1, Math.max(0, Math.log(dist / 7) / Math.log(LEJOS / 7)));
  mundo.actualizar(t, cercania);
  const antes = performance.now();
  renderer.render(escena, camara);
  costes.push(performance.now() - antes);
  if (costes.length > 120) costes.shift();
  cuadros++;
  if (cuadros % 20 === 0) publicar(cercania);
  if (espera.length) {
    espera = espera.filter((e) => { if (--e.quedan > 0) return true; e.resolver(); return false; });
  }
  requestAnimationFrame(cuadro);
}

const media = (v) => (v.length ? Math.round((v.reduce((a, b) => a + b, 0) / v.length) * 100) / 100 : null);
function publicar(cercania) {
  const info = renderer.info.render;
  window.__medidas = {
    encargo: 'ES-0028',
    que_muestra: boceto ? `boceto ${boceto}: ${BOCETOS[boceto].nombre}` : 'mundo',
    calidad: boceto ? 'boceto' : calidad,
    progreso_de_llegada: Math.round(progreso * 1000) / 1000,
    cercania_que_recibe_el_mundo: Math.round(cercania * 1000) / 1000,
    movimiento_reducido: reducido,
    pausado,
    lienzo: { ancho: renderer.domElement.width, alto: renderer.domElement.height, relacion_de_pixeles: renderer.getPixelRatio() },
    modulo: mundo.presupuesto,
    niveles: boceto ? null : { alto: presupuesto('alto'), medio: presupuesto('medio'), bajo: presupuesto('bajo') },
    escena_completa: { triangulos: info.triangles, puntos: info.points, llamadas_de_dibujo: info.calls, nota: 'leído de renderer.info tras el último cuadro; incluye el fondo y el polvo de la página, que no son del módulo' },
    pagina: { cuadro_ms_media_ultimos_120: media(intervalos), render_cpu_ms_media_ultimos_120: media(costes), nota: 'render_cpu_ms es el tiempo de render() en el hilo principal, no el coste de GPU' },
  };
  if ($('panel').hidden) return;
  const c = media(intervalos);
  $('cifras').textContent = `${mundo.presupuesto.triangulos.toLocaleString('es')} triángulos · ${mundo.presupuesto.puntos.toLocaleString('es')} puntos · ${mundo.presupuesto.llamadas_de_dibujo} llamadas · ${c ? Math.round(1000 / c) : '–'} c/s`;
}

/** Lleva la cámara al punto p de la llegada y espera a que esté pintado. */
window.__irA = (p) => {
  llegada = null;
  orbitado = false;
  situar(Number(p));
  return new Promise((resolver) => espera.push({ quedan: 3, resolver }));
};

// ── Controles ──
$('c-progreso').addEventListener('input', (e) => { llegada = null; orbitado = false; situar(Number(e.target.value)); });
$('b-llegar').addEventListener('click', () => {
  orbitado = false;
  if (reducido) { situar(1); return; }
  llegada = { inicio: performance.now(), desde: progreso >= 0.999 ? 0 : progreso };
});
$('b-pausa').addEventListener('click', (e) => {
  pausado = !pausado;
  e.currentTarget.setAttribute('aria-pressed', String(pausado));
  e.currentTarget.textContent = pausado ? 'Reanudar' : 'Pausar';
});
$('c-calidad').addEventListener('change', (e) => { calidad = e.target.value; montar(); });
controles.addEventListener('start', () => { llegada = null; orbitado = true; });
lienzo.addEventListener('keydown', (e) => {
  const paso = { ArrowLeft: [-0.08, 0], ArrowRight: [0.08, 0], ArrowUp: [0, -0.06], ArrowDown: [0, 0.06] }[e.key];
  if (paso) {
    const esf = new THREE.Spherical().setFromVector3(camara.position.clone().sub(controles.target));
    esf.theta += paso[0];
    esf.phi = Math.min(Math.PI - 0.05, Math.max(0.05, esf.phi + paso[1]));
    camara.position.setFromSpherical(esf).add(controles.target);
    llegada = null; orbitado = true; e.preventDefault();
  } else if (e.key === '+' || e.key === '-') {
    llegada = null; orbitado = false; situar(progreso + (e.key === '+' ? 0.04 : -0.04)); e.preventDefault();
  } else if (e.key === 'Home') { llegada = null; orbitado = false; situar(0); e.preventDefault(); }
});

// ── Arranque ──
if (consulta.get('panel') === '0') $('panel').hidden = true;
if (boceto) {
  $('panel').querySelector('h1').textContent = `Boceto ${boceto.toUpperCase()} · ${BOCETOS[boceto].nombre}`;
  $('subtitulo').textContent = BOCETOS[boceto].idea;
  $('c-calidad').disabled = true;
}
$('c-calidad').value = calidad;
montar();
situar(progreso);
if (reducido) { $('b-pausa').disabled = true; $('b-pausa').textContent = 'Movimiento reducido'; }
else if (!consulta.has('p') && consulta.get('llegar') !== '0') llegada = { inicio: performance.now() + 600, desde: 0 };
$('estado').textContent = '';
requestAnimationFrame((ahora) => {
  anterior = ahora;
  requestAnimationFrame(cuadro);
  espera.push({ quedan: 2, resolver: () => { window.__listo = true; } });
});
void PALETA;
