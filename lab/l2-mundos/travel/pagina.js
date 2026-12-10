// ES-0029 · Banco de pruebas del mundo de Travel. La página solo aloja el módulo mundo.js:
// pone cámara, fondo, órbita libre y el recorrido de llegada (lejos → dentro).
//
// Parámetros de la URL:
//   calidad=alto|medio|bajo   (sin él: bajo en pantallas táctiles o estrechas, alto en el resto)
//   boceto=a|b|c              muestra uno de los tres bocetos de dirección en vez del mundo
//   p=0…1                     progreso inicial de la llegada (sin él, la llegada se recorre sola)
//   mandos=0                  oculta rótulo y mandos (para capturas)
//
// Para capturar.mjs: window.__listo, window.__irA(p), window.__medidas.

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { crearMundo, medidasDelMundo } from './mundo.js';
import { crearBoceto, DIRECCIONES } from './bocetos.js';

const consulta = new URLSearchParams(location.search);
const reducido = matchMedia('(prefers-reduced-motion: reduce)').matches;
const tactil = matchMedia('(pointer: coarse)').matches || innerWidth < 600;
const calidad = ['alto', 'medio', 'bajo'].includes(consulta.get('calidad')) ? consulta.get('calidad') : (tactil ? 'bajo' : 'alto');
const boceto = ['a', 'b', 'c'].includes(consulta.get('boceto')) ? consulta.get('boceto') : null;
const TOPE_DPR = { alto: 2, medio: 1.5, bajo: 1.25 };
const FOV = 35;

if (consulta.get('mandos') === '0') document.body.classList.add('sin-mandos');
const marco = document.getElementById('marco');
const cLlegada = document.getElementById('c-llegada');
const cCalidad = document.getElementById('c-calidad');
const bRecorrer = document.getElementById('b-recorrer');
const bTiempo = document.getElementById('b-tiempo');
const salidaMedidas = document.getElementById('medidas');
cCalidad.value = calidad;
if (boceto) {
  document.getElementById('titulo').textContent = `Boceto de dirección · ${DIRECCIONES[boceto].nombre}`;
  document.getElementById('subtitulo').textContent = DIRECCIONES[boceto].idea;
}

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: calidad !== 'bajo', powerPreference: 'high-performance' });
} catch {
  document.getElementById('aviso').hidden = false;
  window.__medidas = { modo: 'sin-webgl' };
  window.__listo = true;
  throw new Error('sin WebGL');
}
renderer.setPixelRatio(Math.min(devicePixelRatio, TOPE_DPR[calidad]));
renderer.outputColorSpace = THREE.SRGBColorSpace;
marco.append(renderer.domElement);
renderer.domElement.tabIndex = 0;
renderer.domElement.setAttribute('role', 'img');
renderer.domElement.setAttribute('aria-label', boceto
  ? `Boceto ${DIRECCIONES[boceto].nombre}. ${DIRECCIONES[boceto].idea}`
  : 'Mundo de Travel: un tonel hueco tejido con tramos de luz azul que gira despacio a través de una costura cálida fija. Flechas para orbitar, más y menos para acercar.');

const escena = new THREE.Scene();
const camara = new THREE.PerspectiveCamera(FOV, 1, 0.1, 6000);

// Fondo del banco de pruebas (es de la página, no del módulo): oscuridad con algo de profundidad.
const fondo = new THREE.Mesh(
  new THREE.SphereGeometry(3000, 32, 16),
  new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false,
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec3 vD;
      void main(){
        float k = smoothstep(-0.9, 0.8, dot(normalize(vD), normalize(vec3(0.35, 0.3, -1.0))));
        vec3 c = mix(vec3(0.0004, 0.0007, 0.0018), vec3(0.0022, 0.0045, 0.013), k * k);
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
      }`,
  }),
);
fondo.renderOrder = -10;
fondo.frustumCulled = false;
escena.add(fondo);

const mundo = boceto ? crearBoceto({ THREE, cual: boceto }) : crearMundo({ THREE, calidad, movimientoReducido: reducido });
escena.add(mundo.grupo);

const controles = new OrbitControls(camara, renderer.domElement);
controles.enableDamping = true;
controles.dampingFactor = 0.08;
controles.minDistance = 0.6;
controles.maxDistance = 1500;
controles.enablePan = false;
controles.listenToKeyEvents(renderer.domElement);

// ───────────────────────────── recorrido de llegada ─────────────────────────────

const V = (a) => new THREE.Vector3(...a);
const eje = V(medidasDelMundo.eje);
const costura = V(medidasDelMundo.costura);
const centro = new THREE.Vector3();
const dirLejos = new THREE.Vector3(0.1, 0.22, 1).normalize();
const dirMedio = new THREE.Vector3(0.04, 0.16, 1).normalize();
const miraDentro = costura.clone().multiplyScalar(medidasDelMundo.radio * 0.92).addScaledVector(eje, -4.5);
const posDentro = eje.clone().multiplyScalar(5.4).addScaledVector(costura, 1.8);
let distMedio = 38;
let curvaEntrada = null;

function prepararRecorrido() {
  const mitadV = THREE.MathUtils.degToRad(FOV / 2);
  const mitadH = Math.atan(Math.tan(mitadV) * camara.aspect);
  distMedio = (medidasDelMundo.radioEnvolvente / Math.tan(Math.min(mitadV, mitadH))) * 1.22;
  curvaEntrada = new THREE.CatmullRomCurve3([
    dirMedio.clone().multiplyScalar(distMedio),
    eje.clone().multiplyScalar(medidasDelMundo.semialto + 9).addScaledVector(dirMedio, distMedio * 0.25),
    eje.clone().multiplyScalar(medidasDelMundo.semialto + 1.5),
    posDentro,
  ], false, 'centripetal');
}

const suave = (x) => x * x * (3 - 2 * x);
let progreso = 0;

function colocar(p) {
  progreso = Math.min(1, Math.max(0, p));
  if (progreso <= 0.5) {
    const k = suave(progreso * 2);
    const d = Math.exp(THREE.MathUtils.lerp(Math.log(distMedio * 11), Math.log(distMedio), k));
    camara.position.copy(dirLejos).lerp(dirMedio, k).normalize().multiplyScalar(d);
    controles.target.copy(centro);
  } else {
    const k = (progreso - 0.5) * 2;
    curvaEntrada.getPoint(suave(k), camara.position);
    controles.target.copy(centro).lerp(miraDentro, suave(Math.min(1, k * 1.15)));
  }
  camara.lookAt(controles.target);
  controles.update();
  cLlegada.value = String(progreso);
}

// ───────────────────────────── bucle ─────────────────────────────

let tiempo = 0;
let anterior = performance.now();
let detenido = reducido;
let recorriendo = false;
const costes = [];

function redimensionar() {
  const ancho = marco.clientWidth;
  const alto = marco.clientHeight;
  if (!ancho || !alto) return;
  renderer.setSize(ancho, alto, false);
  camara.aspect = ancho / alto;
  camara.updateProjectionMatrix();
  prepararRecorrido();
}

function cuadro(ahora) {
  const dt = Math.min(0.1, (ahora - anterior) / 1000);
  anterior = ahora;
  if (!detenido) tiempo += dt;
  if (recorriendo) {
    colocar(progreso + dt / 16);
    if (progreso >= 1) recorriendo = false;
  } else {
    controles.update();
  }
  mundo.actualizar(tiempo, progreso);
  const t0 = performance.now();
  renderer.render(escena, camara);
  costes.push(performance.now() - t0);
  if (costes.length > 180) costes.shift();
  requestAnimationFrame(cuadro);
}

function publicarMedidas() {
  const orden = [...costes].sort((a, b) => a - b);
  const r2 = (x) => Math.round(x * 100) / 100;
  const info = renderer.info.render;
  const tam = renderer.getDrawingBufferSize(new THREE.Vector2());
  window.__medidas = {
    encargo: 'ES-0029',
    que: boceto ? `boceto ${boceto}` : 'mundo',
    calidad,
    three: THREE.REVISION,
    progreso: r2(progreso),
    movimiento_reducido: reducido,
    lienzo_px: [tam.x, tam.y],
    relacion_de_pixeles: renderer.getPixelRatio(),
    por_cuadro: { llamadas_de_dibujo: info.calls, triangulos: info.triangles, lineas: info.lines, puntos: info.points },
    de_las_que_son_del_banco_de_pruebas: { llamadas_de_dibujo: 1, triangulos: fondo.geometry.index.count / 3 },
    presupuesto_del_modulo: mundo.presupuesto ?? null,
    render_cpu_ms: orden.length ? { media: r2(orden.reduce((a, b) => a + b, 0) / orden.length), p95: r2(orden[Math.ceil(orden.length * 0.95) - 1]), cuadros: orden.length } : null,
    nota: 'render_cpu_ms es el coste de render() en el hilo principal; no incluye el trabajo de la GPU.',
  };
  if (window.__medidas.render_cpu_ms) {
    salidaMedidas.textContent = `${calidad} · ${info.triangles} tri · ${info.calls} llamadas · render ${window.__medidas.render_cpu_ms.media} ms`;
  }
}

new ResizeObserver(redimensionar).observe(marco);
redimensionar();

cLlegada.addEventListener('input', () => { recorriendo = false; colocar(Number(cLlegada.value)); });
controles.addEventListener('start', () => { recorriendo = false; });
bRecorrer.addEventListener('click', () => { colocar(0); recorriendo = true; });
bTiempo.addEventListener('click', () => {
  detenido = !detenido;
  bTiempo.setAttribute('aria-pressed', String(detenido));
  bTiempo.textContent = detenido ? 'Reanudar el movimiento' : 'Detener el movimiento';
});
if (reducido) {
  bTiempo.setAttribute('aria-pressed', 'true');
  bTiempo.textContent = 'Reanudar el movimiento';
}
cCalidad.addEventListener('change', () => {
  consulta.set('calidad', cCalidad.value);
  location.search = consulta.toString();
});
renderer.domElement.addEventListener('keydown', (e) => {
  if (e.key === '+' || e.key === '=') { recorriendo = false; colocar(progreso + 0.03); } else if (e.key === '-') { recorriendo = false; colocar(progreso - 0.03); }
});

const pInicial = consulta.has('p') ? Number(consulta.get('p')) : (boceto ? 0.5 : 0);
colocar(Number.isFinite(pInicial) ? pInicial : 0);
recorriendo = !consulta.has('p') && !boceto && !reducido;

/** Lleva la llegada al paso p (0 lejos · 0,5 silueta · 1 dentro) y espera a que esté pintado. */
window.__irA = (p) => {
  recorriendo = false;
  colocar(Number(p));
  return new Promise((resolver) => requestAnimationFrame(() => requestAnimationFrame(() => { publicarMedidas(); resolver(); })));
};
setInterval(publicarMedidas, 500);
requestAnimationFrame((ahora) => {
  anterior = ahora;
  cuadro(ahora);
  requestAnimationFrame(() => { publicarMedidas(); window.__listo = true; });
});
