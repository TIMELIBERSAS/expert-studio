// Un solo recorrido, una sola cámara: el scroll la lleva hacia delante por seis momentos.
// El texto vive en el HTML; aquí solo se pinta el espacio que hay detrás.
import * as THREE from '../local/three.module.js';
import { encuadre, vistaDe, aplicarCamara, uniformesDeEscena, SEPARACION, W0 } from './comun.js';
import { crearMateriales, crearRelaciones } from './hilos.js';
import { TEJIDOS, puentes } from './trazos.js';
import { crearMomento } from './capas.js';
import { crearAve } from './ave.js';

const q = new URLSearchParams(location.search);
const paraRender = q.has('render'); // lo usa la herramienta de capturas para fijar reloj y posición
const quieto = q.has('quieto') || matchMedia('(prefers-reduced-motion: reduce)').matches;
if (q.has('limpio')) document.body.classList.add('limpio');

const $ = (id) => document.getElementById(id);
const lienzo = $('lienzo');
const secciones = [...document.querySelectorAll('main > section')];
const textos = secciones.map((s) => s.querySelector('.texto'));
const puntos = [...document.querySelectorAll('#puntos button')];
const suave = (x) => { const t = Math.min(Math.max(x, 0), 1); return t * t * (3 - 2 * t); };

// ---------- scroll ----------
// Cada momento tiene un tramo de reposo (para leer) y uno de viaje hacia el siguiente.
const REPOSO = 0.14;
const VIAJE = 0.72;
function posicionDeScroll() {
  const y = scrollY;
  let i = 0;
  while (i < secciones.length - 1 && y >= secciones[i + 1].offsetTop) i++;
  if (i === secciones.length - 1) return i;
  const a = secciones[i].offsetTop;
  const f = (y - a) / (secciones[i + 1].offsetTop - a);
  return i + suave((f - REPOSO) / VIAJE);
}
function scrollDe(s) {
  const i = Math.min(Math.floor(s), secciones.length - 1);
  const resto = s - i;
  const a = secciones[i].offsetTop;
  if (resto < 1e-4 || i === secciones.length - 1) return a;
  const inversa = 0.5 - Math.sin(Math.asin(1 - 2 * resto) / 3);
  return a + (REPOSO + VIAJE * inversa) * (secciones[i + 1].offsetTop - a);
}

puntos.forEach((b, i) => b.addEventListener('click', () => {
  scrollTo({ top: secciones[i].offsetTop, behavior: quieto ? 'auto' : 'smooth' });
}));

let momentoMarcado = -1;
function pintarHtml(s, defs) {
  textos.forEach((t, i) => {
    const d = Math.abs(s - i);
    t.style.opacity = String(1 - suave((d - 0.08) / 0.34));
  });
  const cerca = Math.round(s);
  if (cerca !== momentoMarcado) {
    momentoMarcado = cerca;
    puntos.forEach((b, i) => b.setAttribute('aria-current', String(i === cerca)));
    if (defs) $('provisional').hidden = !defs[cerca]?.provisional;
  }
}

// ---------- arranque ----------
async function arrancar() {
  const config = await (await fetch('momentos.json', { cache: 'no-cache' })).json();
  const defs = config.momentos;

  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: paraRender });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.setClearColor(0x030c1f);
  const escena = new THREE.Scene();
  const camara = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
  const uniformes = uniformesDeEscena();
  const materiales = crearMateriales(uniformes);
  const movil = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600;
  const calidad = movil ? { hilos: 0.85, segmentos: 100, motas: 0.7 } : { hilos: 1, segmentos: 130, motas: 1 };

  // Ancho máximo de imagen: 4K solo en pantallas grandes y con memoria para ello.
  let tope = 3840;
  if (movil || (navigator.deviceMemory || 8) <= 4 || renderer.capabilities.maxTextureSize < 4096) tope = 2560;
  if (navigator.connection?.saveData) tope = 1920;

  const momentos = defs.map((def, i) => {
    const imagen = crearMomento(def, i, uniformes);
    const tejido = crearRelaciones(materiales, TEJIDOS[def.id] || TEJIDOS.universo, calidad, 44 + i * 7);
    tejido.atras.position.z = tejido.delante.position.z = -i * SEPARACION;
    escena.add(imagen.grupo, tejido.atras, tejido.delante);
    const ave = def.ave ? crearAve(uniformes, def.ave) : null;
    if (ave) imagen.grupo.add(ave.grupo);
    return { def, imagen, tejido, ave, enc: null, cargando: null };
  });
  const entreMomentos = crearRelaciones(materiales, puentes(defs.length), { ...calidad, motas: 0 }, 99);
  escena.add(entreMomentos.atras);

  let ancho = 0, alto = 0, vertical = false;
  let ratioMax = paraRender ? 4 : 1.75;
  let s = q.has('s') ? Number(q.get('s')) : null;
  const mira = { x: 0, y: 0 };
  const objetivo = { x: 0, y: 0 };
  const toque = { x: 9, y: 9, f: 0, fObj: 0 };
  let pulso = { t0: -1e9, x: 0, y: 0 };
  let ultimaEntrada = -1e9;
  let forzada = null;

  function redimensionar() {
    const nuevoAncho = innerWidth;
    const nuevoAlto = lienzo.clientHeight || innerHeight;
    ancho = nuevoAncho;
    alto = nuevoAlto;
    vertical = ancho / alto < 1.05;
    const ratio = Math.min(devicePixelRatio || 1, ratioMax);
    renderer.setPixelRatio(ratio);
    renderer.setSize(ancho, alto, false);
    renderer.getDrawingBufferSize(uniformes.uResol.value);
    uniformes.uAspecto.value = ancho / alto;
    for (const m of momentos) {
      // el ave provisional se recompone desde la imagen horizontal; lo demás trae su propio vertical
      const tipo = m.ave || (m.def.capas['16x9'] && !m.def.capas['9x16']) ? 'ave' : 'marco';
      m.enc = encuadre(tipo, ancho, alto);
      m.tejido.ajustar(vertical);
      m.cargando = null;
    }
    entreMomentos.ajustar(vertical);
  }

  /** Carga las capas cercanas y suelta las lejanas, para no llenar la memoria del aparato. */
  function administrar(pos) {
    const esperas = [];
    momentos.forEach((m, i) => {
      const lejos = Math.abs(pos - i);
      if (lejos < 1.6) {
        if (!m.cargando) {
          const escalaPx = m.enc.escala * renderer.getPixelRatio();
          m.cargando = Promise.all([m.imagen.cargar(vertical, escalaPx, tope), m.ave?.cargar()]);
        }
        esperas.push(m.cargando);
      } else if (lejos > 2.4 && m.cargando) {
        m.imagen.liberar();
        m.cargando = null;
      }
    });
    return Promise.all(esperas);
  }

  function dibujar(t, pos, intro, dt) {
    const ahora = performance.now();
    const ocio = paraRender ? 1 : suave((ahora - ultimaEntrada - 2500) / 3000);
    const autoX = quieto ? 0 : Math.sin(W0 * t) * 0.32;
    const autoY = quieto ? 0 : Math.sin(W0 * t + 1.57) * 0.16;
    const k = dt > 0 ? 1 - Math.exp(-dt * 3.6) : 1;
    mira.x += (objetivo.x * (1 - ocio) + autoX * ocio - mira.x) * k;
    mira.y += (objetivo.y * (1 - ocio) + autoY * ocio - mira.y) * k;
    toque.f += (toque.fObj - toque.f) * (dt > 0 ? 1 - Math.exp(-dt * 6) : 1);

    const i0 = Math.min(Math.floor(pos), momentos.length - 1);
    const i1 = Math.min(i0 + 1, momentos.length - 1);
    const f = pos - i0;
    const a = vistaDe(momentos[i0].enc), b = vistaDe(momentos[i1].enc);
    const vista = { escala: a.escala * Math.pow(b.escala / a.escala, f), ox: a.ox + (b.ox - a.ox) * f, oy: a.oy + (b.oy - a.oy) * f };
    const z = -pos * SEPARACION;

    uniformes.uT.value = t;
    uniformes.uCrece.value = intro;
    uniformes.uToque.value.set(toque.x, toque.y);
    uniformes.uToqueF.value = toque.f;
    uniformes.uPxRef.value = vista.escala * renderer.getPixelRatio();
    const edad = (ahora - pulso.t0) / 1000;
    uniformes.uOnda.value.set(pulso.x, pulso.y, edad < 2.6 ? edad : -1, 1);

    // Entre un momento y otro la cámara no va en línea recta: se ladea siguiendo los hilos.
    const curva = quieto ? 0 : Math.sin(f * Math.PI) * (i0 % 2 ? -1 : 1);
    aplicarCamara(camara, ancho, alto, vista, {
      x: mira.x * 1.25 + curva * 0.9,
      y: mira.y * 0.7 + Math.abs(curva) * 0.35,
      z: (quieto ? 0 : Math.sin(W0 * t + 1.3) * 0.28) + (1 - intro) * 1.6,
    }, z);

    const aparece = suave(intro * 1.5);
    momentos.forEach((m, i) => {
      const d = pos - i;
      const visible = d > -0.999 && d < 0.999;
      m.imagen.grupo.visible = visible;
      m.tejido.atras.visible = m.tejido.delante.visible = Math.abs(d) < 1.3;
      if (!visible) return;
      m.imagen.grupo.position.z = z;
      m.imagen.actualizar(d, aparece, mira, quieto ? 0 : W0 * t);
      if (m.ave) {
        const u = m.ave.u;
        const sale = Math.max(d, 0);
        u.uAlza.value = m.enc.alza;
        u.uVida.value = quieto ? 0.2 : 1;
        u.uLuz.value.set(0.8 + mira.x * 0.7, 0.55 + mira.y * 0.6).normalize();
        u.uIris.value.set(mira.x, mira.y);
        u.uAparece.value = aparece * (1 - suave((sale - 0.14) / 0.46));
        u.uOndaLuz.value = edad < 1.6 ? Math.sin((edad / 1.6) * Math.PI) : 0;
        // despega: sube hacia la derecha y se acerca mientras la cámara lo sigue
        // en pantalla ancha, algo más pequeña y hacia arriba a la derecha: deja aire al titular
        const [base, dx, dy] = vertical ? [1, 0, 0] : [0.9, 0.7, 0.4];
        u.uEscala.value = base * (1 + 0.25 * sale + 0.5 * sale * sale);
        u.uMueve.value.set(dx + sale * 2.4, dy + sale * sale * 3.2);
      }
    });
    renderer.render(escena, camara);
  }

  // ---------- ciclo ----------
  let reloj = q.has('t') ? Number(q.get('t')) : 0;
  const congelado = q.has('t') || paraRender;
  let nacimiento = performance.now();
  let anterior = performance.now();
  let cuadros = 0;
  const medidas = { n: 0, desde: performance.now(), intervalos: [] };

  function ciclo(ahora) {
    requestAnimationFrame(ciclo);
    const intervalo = ahora - anterior;
    const dt = Math.min(intervalo / 1000, 0.05);
    anterior = ahora;
    if (document.hidden || congelado) return;
    const meta = forzada ?? posicionDeScroll();
    // la cámara tiene peso: alcanza al scroll sin saltos
    s = quieto ? meta : s + (meta - s) * (1 - Math.exp(-dt * 5.5));
    if (Math.abs(meta - s) < 0.0005) s = meta;
    administrar(s);
    reloj += dt * (quieto ? 0.2 : 1);
    const edad = (ahora - nacimiento) / 1000;
    const intro = quieto || s > 0.2 ? 1 : 1 - Math.pow(1 - Math.min(Math.max(edad / 2.8, 0), 1), 3);
    pintarHtml(s, defs);
    dibujar(reloj, s, intro, dt);
    cuadros++;
    medir(ahora, intervalo);
  }

  // Medidor real en el aparato (?medir=1). Si no llega a unos 40 cuadros, baja la resolución.
  function medir(ahora, intervalo) {
    medidas.n++;
    medidas.intervalos.push(intervalo);
    const lapso = ahora - medidas.desde;
    if (lapso < 2000) return;
    const mediana = medidas.intervalos.sort((x, y) => x - y)[medidas.intervalos.length >> 1];
    if (q.has('medir')) {
      const p = $('medidor');
      p.hidden = false;
      const b = uniformes.uResol.value;
      p.textContent = `${(medidas.n / lapso * 1000).toFixed(0)} cuadros/s en este aparato · mediana ${mediana.toFixed(1)} ms · lienzo ${b.x}×${b.y}`;
    }
    if (mediana > 26 && ratioMax > 1 && cuadros > 180 && !q.has('fija')) {
      ratioMax = Math.max(1, Math.min(ratioMax, devicePixelRatio) - 0.25);
      const antes = momentos.map((m) => m.cargando);
      redimensionar();
      momentos.forEach((m, i) => { m.cargando = antes[i]; });
    }
    medidas.n = 0;
    medidas.intervalos.length = 0;
    medidas.desde = ahora;
  }

  // ---------- puntero e inclinación ----------
  let bajada = null;
  function apuntar(e) {
    objetivo.x = toque.x = (e.clientX / ancho) * 2 - 1;
    objetivo.y = toque.y = 1 - (e.clientY / alto) * 2;
    ultimaEntrada = performance.now();
  }
  addEventListener('pointerdown', (e) => {
    if (e.target.closest('button, a')) return;
    bajada = { t: performance.now(), x: e.clientX, y: e.clientY };
    apuntar(e);
    toque.fObj = 1;
  });
  addEventListener('pointermove', (e) => {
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
  document.documentElement.addEventListener('pointerleave', () => { if (!bajada) toque.fObj = 0; });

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

  // En el móvil la barra del navegador cambia el alto al deslizar: solo se rehace si cambia de verdad.
  addEventListener('resize', () => {
    if (innerWidth === ancho && Math.abs((lienzo.clientHeight || innerHeight) - alto) < 2) return;
    redimensionar();
    administrar(s);
    if (congelado) dibujar(reloj, s, 1, 0);
  });
  lienzo.addEventListener('webglcontextlost', () => document.body.classList.add('sin-gl'));

  // ---------- gancho de captura ----------
  window.__cuadro = async (t, o = {}) => {
    const pos = o.s ?? s;
    s = forzada = pos;
    scrollTo(0, scrollDe(pos));
    await administrar(pos);
    mira.x = objetivo.x = o.px || 0;
    mira.y = objetivo.y = o.py || 0;
    ultimaEntrada = o.px === undefined ? -1e9 : performance.now();
    if (o.toque) { toque.x = o.toque[0]; toque.y = o.toque[1]; toque.f = toque.fObj = 1; } else { toque.f = toque.fObj = 0; }
    pulso = o.pulso ? { t0: performance.now() - o.pulso[2] * 1000, x: o.pulso[0], y: o.pulso[1] } : { t0: -1e9, x: 0, y: 0 };
    pintarHtml(pos, defs);
    dibujar(t, pos, 1, 0);
    return true;
  };

  redimensionar();
  if (s === null) s = posicionDeScroll();
  else scrollTo(0, scrollDe(s));
  await administrar(s);
  nacimiento = performance.now();
  pintarHtml(s, defs);
  if (congelado) await window.__cuadro(reloj, { s });
  document.body.classList.add('listo');
  window.__listo = true;
  requestAnimationFrame(ciclo);
}

arrancar().catch((e) => {
  // Sin WebGL o sin configuración la página sigue siendo legible: texto sobre fondo azul.
  console.error(e);
  document.body.classList.add('sin-gl');
  const pintar = () => pintarHtml(posicionDeScroll());
  addEventListener('scroll', pintar, { passive: true });
  pintar();
  window.__listo = true;
});
