// Una sola página, la misma composición, tres maneras de producirla.
import * as THREE from '../local/three.module.js';
import { REF, encuadre, aplicarCamara, uniformesDeEscena, W0 } from './comun.js';
import { crearRelaciones } from './hilos.js';
import { crearAveCapas } from './ave-capas.js';
import { crearAmbiente } from './ambiente.js';

const q = new URLSearchParams(location.search);
const paraRender = q.has('render'); // lo usa herramientas/foto.py para fijar el reloj desde fuera
const quieto = q.has('quieto') || matchMedia('(prefers-reduced-motion: reduce)').matches;
if (q.has('limpio')) document.body.classList.add('limpio');

const $ = (id) => document.getElementById(id);
const escenaDom = $('escena');
const lienzo = $('lienzo');
const video = $('video');

const NOTAS = {
  '3d': [
    'Todo calculado en vivo. Arrastra y el ave gira de verdad; toca para enviar un pulso.',
    'Se queda corto en el ave: las plumas parecen recortes repetidos, sin barbas ni plumón; las alas no dejan pasar la luz como en la referencia. Se ve como un buen modelo de videojuego, no como la foto.',
  ],
  video: [
    'Bucle de 8 segundos grabado de antemano. No responde al dedo.',
    'Se queda corto: no reacciona, y solo existe en horizontal y en vertical, así que en otras pantallas se recorta.',
  ],
  hibrido: [
    'Ave y fondo prerenderizados; hilos calculados en vivo. Arrastra para mover la mirada y apartar los hilos; toca para enviar un pulso.',
    'Se queda corto: el ave no puede girar ni cambiar de pose (el aleteo es una deformación pequeña) y los hilos de la derecha son menos densos y nítidos que en la referencia.',
  ],
};

let renderer = null;
let escena, camara, uniformes, relaciones, ambiente, aveCapas, ave3d = null;

function iniciarGL() {
  renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: paraRender });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  escena = new THREE.Scene();
  camara = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  uniformes = uniformesDeEscena();
  relaciones = crearRelaciones(uniformes, paraRender ? { hilos: 1.2, segmentos: 220, motas: 44 } : { hilos: 1, segmentos: 130, motas: 38 });
  ambiente = crearAmbiente(uniformes);
  aveCapas = crearAveCapas(uniformes);
  aveCapas.grupo.visible = false;
  escena.add(ambiente.grupo, relaciones.atras, aveCapas.grupo, relaciones.delante);
}

// ---------- estado ----------
let modo = null;
let enc = null;
let ancho = innerWidth, alto = innerHeight;
let ratioMax = paraRender ? 4 : 1.75;
const mira = { x: 0, y: 0 };
const objetivo = { x: 0, y: 0 };
const toque = { x: 9, y: 9, f: 0, fObj: 0 };
let pulso = { t0: -1e9, x: 0, y: 0 };
let ultimaEntrada = -1e9;
let comparando = false;
let corte = 0.5;
let reloj = q.has('t') ? Number(q.get('t')) : 0;
const congelado = q.has('t') || paraRender;
let nacimiento = performance.now();
let anterior = performance.now();
let cuadro = 0;
const medidas = { cuadros: 0, desde: performance.now(), intervalos: [] };

function redimensionar() {
  ancho = innerWidth;
  alto = innerHeight;
  enc = encuadre(ancho, alto);
  if (renderer) {
    const ratio = Math.min(devicePixelRatio || 1, ratioMax);
    renderer.setPixelRatio(ratio);
    renderer.setSize(ancho, alto, false);
    renderer.getDrawingBufferSize(uniformes.uResol.value);
    uniformes.uAspecto.value = ancho / alto;
    uniformes.uPxRef.value = enc.escala * ratio;
    relaciones.ajustar(enc.vertical);
    aveCapas.u.uAlza.value = enc.alza;
    ave3d?.ajustar(enc.alza);
  }
  if (modo === 'video') ponerFuenteVideo();
  colocarReferencia();
}

// ---------- video ----------
function formatoVideo() {
  return innerWidth / innerHeight >= 1 ? { src: 'local/bucle-16x9.mp4', w: 1280, h: 720 } : { src: 'local/bucle-9x16.mp4', w: 720, h: 1280 };
}
function ponerFuenteVideo() {
  const f = formatoVideo();
  if (video.dataset.src !== f.src) {
    video.dataset.src = f.src;
    video.src = f.src;
  }
  video.play().catch(() => {});
}

// ---------- comparación con la referencia ----------
function colocarReferencia() {
  const caja = $('referencia');
  if (!comparando) { caja.hidden = true; return; }
  caja.hidden = false;
  const img = caja.querySelector('img');
  if (!img.src) img.src = 'local/referencia.jpg';
  let escala, izq, arriba;
  if (modo === 'video') {
    const f = formatoVideo();
    const e = encuadre(f.w, f.h);
    const s = Math.max(ancho / f.w, alto / f.h);
    escala = e.escala * s;
    izq = (ancho - f.w * s) / 2 + (f.w / 2 - e.cx * e.escala) * s;
    arriba = (alto - f.h * s) / 2 + (f.h / 2 - e.cy * e.escala) * s;
  } else {
    escala = enc.escala;
    izq = ancho / 2 - enc.cx * escala;
    arriba = alto / 2 - enc.cy * escala;
  }
  Object.assign(img.style, { width: `${REF.ancho * escala}px`, left: `${izq}px`, top: `${arriba}px` });
  caja.style.setProperty('--corte', `${corte * 100}%`);
}

// ---------- modos ----------
let promesa3D = null;
function cargarAve3D() {
  promesa3D ||= import('./ave-3d.js').then(({ crearAve3D }) => {
    ave3d = crearAve3D(uniformes);
    ave3d.grupo.visible = false;
    ave3d.ajustar(enc.alza);
    escena.add(ave3d.grupo);
  });
  return promesa3D;
}

async function ponerModo(m) {
  if (!NOTAS[m]) m = 'hibrido';
  modo = m;
  document.querySelectorAll('#modos button').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.modo === m)));
  $('nota-que').textContent = NOTAS[m][0];
  $('nota-falta').textContent = NOTAS[m][1];
  document.body.dataset.modo = m;
  const aviso = $('cargando');
  aviso.hidden = false;
  aviso.textContent = 'Cargando…';
  try {
    if (m === 'video') {
      lienzo.hidden = true;
      video.hidden = false;
      ponerFuenteVideo();
      await new Promise((ok, mal) => {
        if (video.readyState >= 2) return ok();
        video.addEventListener('loadeddata', ok, { once: true });
        video.addEventListener('error', () => mal(new Error('no se pudo cargar el video')), { once: true });
      });
    } else {
      video.pause();
      video.hidden = true;
      lienzo.hidden = false;
      if (!renderer) { iniciarGL(); redimensionar(); }
      if (m === 'hibrido') await Promise.all([ambiente.cargarPlaca(), aveCapas.cargar()]);
      else await cargarAve3D();
      if (modo !== m) return;
      ambiente.usarPlaca(m === 'hibrido');
      aveCapas.grupo.visible = m === 'hibrido';
      if (ave3d) ave3d.grupo.visible = m === '3d';
      nacimiento = performance.now();
    }
    aviso.hidden = true;
  } catch (e) {
    console.error(e);
    aviso.textContent = 'No se pudo cargar este modo en este navegador.';
  }
  colocarReferencia();
  const u = new URL(location.href);
  u.searchParams.set('modo', m);
  history.replaceState(null, '', u);
}

// ---------- dibujo ----------
const suave = (x) => { const t = Math.min(Math.max(x, 0), 1); return t * t * (3 - 2 * t); };

function dibujar(t, intro, aparece, dt) {
  const ahora = performance.now();
  const ocio = paraRender ? 1 : suave((ahora - ultimaEntrada - 2500) / 3000);
  const autoX = quieto ? 0 : Math.sin(W0 * t) * (paraRender ? 0.5 : 0.32);
  const autoY = quieto ? 0 : Math.sin(W0 * t + 1.57) * (paraRender ? 0.22 : 0.16);
  const ox = comparando ? 0 : objetivo.x * (1 - ocio) + autoX * ocio;
  const oy = comparando ? 0 : objetivo.y * (1 - ocio) + autoY * ocio;
  const k = dt > 0 ? 1 - Math.exp(-dt * 3.6) : 1;
  mira.x += (ox - mira.x) * k;
  mira.y += (oy - mira.y) * k;
  toque.f += (toque.fObj - toque.f) * (dt > 0 ? 1 - Math.exp(-dt * 6) : 1);

  uniformes.uT.value = t;
  uniformes.uCrece.value = intro;
  uniformes.uToque.value.set(toque.x, toque.y);
  uniformes.uToqueF.value = toque.f;
  const edad = (ahora - pulso.t0) / 1000;
  uniformes.uOnda.value.set(pulso.x, pulso.y, edad < 2.6 ? edad : -1, 1);

  const mueve = quieto || comparando ? 0 : 1;
  const desvio = {
    x: mira.x * 1.25 * (comparando ? 0 : 1),
    y: mira.y * 0.7 * (comparando ? 0 : 1),
    z: (Math.sin(W0 * t + 1.3) * (paraRender ? 0.55 : 0.28)) * mueve + (1 - intro) * 1.6,
  };
  aplicarCamara(camara, ancho, alto, enc, desvio);

  const luz = aveCapas.u.uLuz.value.set(0.8 + mira.x * 0.7, 0.55 + mira.y * 0.6).normalize();
  aveCapas.u.uIris.value.set(mira.x, mira.y);
  aveCapas.u.uVida.value = quieto ? 0.2 : 1;
  aveCapas.u.uAparece.value = aparece;
  aveCapas.u.uOndaLuz.value = edad < 1.6 ? Math.sin((edad / 1.6) * Math.PI) : 0;
  ambiente.iris.set(mira.x, mira.y);
  ave3d?.actualizar(t, { luz, mira, aparece, vida: quieto ? 0.2 : 1 });
  renderer.render(escena, camara);
}

function ciclo(ahora) {
  requestAnimationFrame(ciclo);
  const dt = Math.min((ahora - anterior) / 1000, 0.05);
  const intervalo = ahora - anterior;
  anterior = ahora;
  if (!renderer || modo === 'video' || document.hidden || congelado) return;
  reloj += dt * (quieto ? 0.2 : 1);
  const edad = (ahora - nacimiento) / 1000;
  const intro = quieto ? 1 : 1 - Math.pow(1 - Math.min(Math.max(edad / 2.8, 0), 1), 3);
  dibujar(reloj, intro, suave(edad / 0.9), dt);
  cuadro++;
  medir(ahora, intervalo);
}

// Medidor real en el aparato (?medir=1). Si no llega a unos 40 cuadros, baja la resolución.
function medir(ahora, intervalo) {
  medidas.cuadros++;
  medidas.intervalos.push(intervalo);
  const lapso = ahora - medidas.desde;
  if (lapso < 2000) return;
  const orden = medidas.intervalos.slice().sort((a, b) => a - b);
  const mediana = orden[orden.length >> 1];
  if (q.has('medir')) {
    const p = $('medidor');
    p.hidden = false;
    const b = renderer.getDrawingBufferSize(new THREE.Vector2());
    p.textContent = `${(medidas.cuadros / lapso * 1000).toFixed(0)} cuadros/s en este aparato · mediana ${mediana.toFixed(1)} ms · lienzo ${b.x}×${b.y}`;
  }
  if (mediana > 26 && ratioMax > 1 && cuadro > 180 && !q.has('fija')) {
    ratioMax = Math.max(1, Math.min(ratioMax, devicePixelRatio) - 0.25);
    redimensionar();
  }
  medidas.cuadros = 0;
  medidas.intervalos.length = 0;
  medidas.desde = ahora;
}

// ---------- entrada ----------
let bajada = null;
function apuntar(e) {
  const x = (e.clientX / ancho) * 2 - 1;
  const y = 1 - (e.clientY / alto) * 2;
  objetivo.x = x;
  objetivo.y = y;
  toque.x = x;
  toque.y = y;
  ultimaEntrada = performance.now();
}
escenaDom.addEventListener('pointerdown', (e) => {
  if (e.target.closest('#referencia .barra')) return;
  bajada = { t: performance.now(), x: e.clientX, y: e.clientY };
  apuntar(e);
  toque.fObj = 1;
});
escenaDom.addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse' && !bajada) return;
  apuntar(e);
  toque.fObj = bajada ? 1 : 0.6;
});
function soltar(e) {
  if (bajada && e.type === 'pointerup' && performance.now() - bajada.t < 350 && Math.hypot(e.clientX - bajada.x, e.clientY - bajada.y) < 16) {
    pulso = { t0: performance.now(), x: toque.x, y: toque.y };
  }
  bajada = null;
  toque.fObj = 0;
}
addEventListener('pointerup', soltar);
addEventListener('pointercancel', soltar);
escenaDom.addEventListener('pointerleave', () => { if (!bajada) toque.fObj = 0; });

// Inclinar la tableta también mueve la mirada (solo donde el navegador lo permite: https o localhost).
let inclinacion0 = null;
addEventListener('deviceorientation', (e) => {
  if (e.gamma == null || bajada || quieto) return;
  const h = screen.orientation?.angle || 0;
  const gx = h === 90 ? e.beta : h === 270 ? -e.beta : e.gamma;
  const gy = h === 90 ? -e.gamma : h === 270 ? e.gamma : e.beta;
  inclinacion0 ||= { x: gx, y: gy };
  const dx = (gx - inclinacion0.x) / 18, dy = (gy - inclinacion0.y) / 18;
  if (Math.abs(dx) + Math.abs(dy) < 0.12) return;
  objetivo.x = Math.max(-1, Math.min(1, dx));
  objetivo.y = Math.max(-1, Math.min(1, -dy));
  ultimaEntrada = performance.now() - 1500;
});

document.querySelectorAll('#modos button').forEach((b) => b.addEventListener('click', () => ponerModo(b.dataset.modo)));
$('comparar').addEventListener('click', () => {
  comparando = !comparando;
  $('comparar').setAttribute('aria-pressed', String(comparando));
  colocarReferencia();
});
const barra = document.querySelector('#referencia .barra');
barra.addEventListener('pointerdown', (e) => {
  barra.setPointerCapture(e.pointerId);
  const mover = (ev) => { corte = Math.min(0.97, Math.max(0.03, ev.clientX / ancho)); colocarReferencia(); };
  barra.addEventListener('pointermove', mover);
  barra.addEventListener('pointerup', () => barra.removeEventListener('pointermove', mover), { once: true });
});
$('mas').addEventListener('click', () => {
  const n = $('nota');
  n.hidden = !n.hidden;
  $('mas').setAttribute('aria-expanded', String(!n.hidden));
});
addEventListener('resize', redimensionar);

// ---------- arranque y gancho de captura ----------
window.__cuadro = async (t, o = {}) => {
  if (modo === 'video') {
    video.pause();
    await new Promise((ok) => { video.addEventListener('seeked', ok, { once: true }); video.currentTime = t % (video.duration || 8); });
    return true;
  }
  mira.x = objetivo.x = o.px || 0;
  mira.y = objetivo.y = o.py || 0;
  // con puntero indicado manda él; sin puntero, la cámara sigue su recorrido propio
  ultimaEntrada = o.px === undefined ? -1e9 : performance.now();
  if (o.toque) { toque.x = o.toque[0]; toque.y = o.toque[1]; toque.f = toque.fObj = 1; } else { toque.f = toque.fObj = 0; }
  pulso = o.pulso ? { t0: performance.now() - o.pulso[2] * 1000, x: o.pulso[0], y: o.pulso[1] } : { t0: -1e9, x: 0, y: 0 };
  dibujar(t, 1, 1, 0);
  return true;
};

redimensionar();
ponerModo(q.get('modo') || 'hibrido').then(async () => {
  if (q.has('comparar')) { comparando = true; corte = Number(q.get('comparar')) || 0.5; colocarReferencia(); }
  if (congelado && renderer) await window.__cuadro(reloj);
  window.__listo = true;
});
requestAnimationFrame(ciclo);
