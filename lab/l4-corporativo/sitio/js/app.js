// Una sola experiencia espacial y una sola cámara: descubrir → filosofía → ecosistema → propósito.
// El texto vive en el HTML; aquí se unen las piezas y se pinta el espacio que hay detrás.
import * as THREE from '../local/three.module.js';
import { encuadre, vistaDe, aplicarCamara, uniformesDeEscena, SEPARACION, W0 } from './comun.js';
import { crearMateriales, crearRelaciones } from './hilos.js';
import { TEJIDOS, puentes } from './trazos.js';
import { crearMomento } from './capas.js';
import { crearAve } from './ave.js';
import { crearCamara } from './camara.js';
import { leerCatalogo } from './catalogo.js';
import { crearExplorador } from './explorar.js';
import { crearConstelacion } from './constelacion.js';

const q = new URLSearchParams(location.search);
const quieto = q.has('quieto') || matchMedia('(prefers-reduced-motion: reduce)').matches;
if (q.has('limpio')) document.body.classList.add('limpio');
// ?descripcion=a muestra la descripción del fundador; ?descripcion=b, la recomendada
if (['a', 'b'].includes(q.get('descripcion'))) {
  for (const p of document.querySelectorAll('[data-descripcion]')) p.hidden = p.dataset.descripcion !== q.get('descripcion');
}

const $ = (id) => document.getElementById(id);
const secciones = [...document.querySelectorAll('main > section')];
const ids = secciones.map((s) => s.id);
const textos = secciones.map((s) => s.querySelector('.texto'));
const enlaces = [...document.querySelectorAll('#momentos a')];
const ECO = ids.indexOf('ecosistema');
const suave = (x) => { const t = Math.min(Math.max(x, 0), 1); return t * t * (3 - 2 * t); };
// Centro del recorte del ave respecto del centro de su imagen, a talla 1 (unidades de la escena).
const AVE = { x: 1.04, y: 0.095 };

const camara = crearCamara(secciones, { quieto });
let explorador = null;

// ---------- navegación ----------
function anotar(hash) {
  if (location.hash !== hash) history.replaceState(null, '', hash);
}

/** Salto directo a un momento y, en el ecosistema, a un producto. */
function irA(id, producto, opciones) {
  const i = ids.indexOf(id);
  if (i < 0) return false;
  if (!producto) explorador?.cerrar({ devolverFoco: false });
  camara.saltar(i, opciones);
  if (producto) explorador?.elegir(producto);
  anotar(producto ? `#${id}/${producto}` : `#${id}`);
  return true;
}

document.addEventListener('click', (e) => {
  const a = e.target.closest('a[href^="#"]');
  if (!a) return;
  const [id, producto] = a.hash.slice(1).split('/');
  if (!irA(id, producto)) return;
  e.preventDefault();
  // el foco acompaña al salto: con teclado se sigue desde donde se llegó
  if (!producto) secciones[ids.indexOf(id)].querySelector('h1, h2').focus({ preventScroll: true });
});
addEventListener('hashchange', () => irA(...location.hash.slice(1).split('/')));

// Si el foco del teclado entra en otro momento, la cámara va allí.
secciones.forEach((seccion, i) => seccion.addEventListener('focusin', () => {
  if (Math.abs(camara.destino() - i) > 0.3) camara.saltar(i);
}));

let momentoMarcado = -1;
function pintarHtml(s) {
  textos.forEach((t, i) => {
    const d = Math.abs(s - i);
    t.style.opacity = String(1 - suave((d - 0.08) / 0.34));
    secciones[i].classList.toggle('activo', d < 0.35);
  });
  // cuánto se está en el ecosistema: allí el velo de lectura se aparta para no apagar los mundos
  document.body.style.setProperty('--eco', (1 - suave((Math.abs(s - ECO) - 0.1) / 0.5)).toFixed(3));
  const cerca = Math.round(s);
  if (cerca !== momentoMarcado) {
    const primera = momentoMarcado === -1;
    momentoMarcado = cerca;
    enlaces.forEach((a, i) => a.setAttribute('aria-current', String(i === cerca)));
    if (!primera && !explorador?.elegido) anotar(`#${ids[cerca]}`);
  }
  // la ficha se cierra sola si la persona sigue de largo
  if (explorador?.elegido && Math.abs(camara.destino() - ECO) > 0.35 && Math.abs(s - ECO) > 0.35) {
    explorador.cerrar({ devolverFoco: false });
  }
}

// ---------- la escena ----------
async function crearEscena() {
  const config = await (await fetch('momentos.json', { cache: 'no-cache' })).json();
  const defs = config.momentos;
  const lienzo = $('lienzo');

  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.setClearColor(0x030c1f);
  const escena = new THREE.Scene();
  const camara3d = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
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
    const tejido = crearRelaciones(materiales, TEJIDOS[def.tejido], calidad, 44 + i * 7);
    tejido.atras.position.z = tejido.delante.position.z = -i * SEPARACION;
    escena.add(imagen.grupo, tejido.atras, tejido.delante);
    return { def, imagen, tejido, enc: null, cargando: null };
  });
  const entreMomentos = crearRelaciones(materiales, puentes(defs.length), { ...calidad, motas: 0 }, 99);
  escena.add(entreMomentos.atras);
  const ave = crearAve(uniformes, config.ave);
  escena.add(ave.grupo);
  const constelacion = crearConstelacion({
    escena, uniformes, calidad, mundos: config.mundos, explorador,
    lista: $('mundos'), rotuloCapacidades: $('t-capacidades'), ficha: $('ficha'), indice: ECO, quieto, tope,
  });

  let ancho = 0, alto = 0, vertical = false;
  let ratioMax = 1.75;
  let poses = [];
  const mira = { x: 0, y: 0 };
  const objetivo = { x: 0, y: 0 };
  const toque = { x: 9, y: 9, f: 0, fObj: 0 };
  let pulso = { t0: -1e9, x: 0, y: 0 };
  let ultimaEntrada = -1e9;

  /** Un solo colibrí acompaña todo el recorrido: grande al llegar, de guía en medio, y vuelve al final. */
  function posesDelAve() {
    // x, y: dónde queda el centro del ave en el espacio de ese momento
    // aquí se da en fracciones de pantalla (fx, fy), con fh como alto del ave
    const en = (i, fx, fy, fh, alfa = 1) => {
      const { escala, ox, oy } = vistaDe(momentos[i].enc);
      return {
        talla: Math.min(fh * alto, ancho * 0.64) / (904 * escala),
        x: (fx * ancho - ancho / 2 + ox) / (100 * escala),
        y: (alto / 2 - fy * alto - oy) / (100 * escala),
        alfa, alza: 0,
      };
    };
    // la apertura conserva la composición de la versión anterior
    const apertura = (talla, x, y, alza) => ({ talla, x: x + AVE.x * talla, y: y + AVE.y * talla, alfa: 1, alza });
    if (vertical) {
      return [
        apertura(1, 0, 0, momentos[0].enc.alza),
        en(1, 0.56, 0.3, 0.34),
        en(2, 0.5, 0.2, 0.2, 0),
        en(3, 0.54, 0.33, 0.4),
      ];
    }
    return [
      apertura(0.9, 0.7, 0.4, 0),
      en(1, 0.73, 0.38, 0.52),
      en(2, 0.17, 0.36, 0.34),
      en(3, 0.7, 0.42, 0.64),
    ];
  }

  function redimensionar() {
    ancho = innerWidth;
    alto = lienzo.clientHeight || innerHeight;
    vertical = ancho / alto < 1.05;
    const ratio = Math.min(devicePixelRatio || 1, ratioMax);
    renderer.setPixelRatio(ratio);
    renderer.setSize(ancho, alto, false);
    renderer.getDrawingBufferSize(uniformes.uResol.value);
    uniformes.uAspecto.value = ancho / alto;
    for (const m of momentos) {
      m.enc = encuadre(m.def.encuadre === 'ave' ? 'ave' : 'marco', ancho, alto);
      m.tejido.ajustar(vertical);
      m.cargando = null;
    }
    entreMomentos.ajustar(vertical);
    poses = posesDelAve();
    constelacion.ajustar({
      ancho,
      alto,
      visible: innerHeight,
      escala: momentos[ECO].enc.escala,
      arriba: document.querySelector('header').getBoundingClientRect().bottom,
      bajoTexto: textos[ECO].getBoundingClientRect().bottom,
    });
  }

  /** Carga las capas cercanas y suelta las lejanas, para no llenar la memoria del aparato. */
  function administrar(pos) {
    const esperas = [];
    momentos.forEach((m, i) => {
      const lejos = Math.abs(pos - i);
      if (lejos < 1.6) {
        if (!m.cargando) m.cargando = m.imagen.cargar(vertical, m.enc.escala * renderer.getPixelRatio(), tope);
        esperas.push(m.cargando);
      } else if (lejos > 2.4 && m.cargando) {
        m.imagen.liberar();
        m.cargando = null;
      }
    });
    if (pos > 0.6) constelacion.cargar(renderer.getPixelRatio());
    return Promise.all(esperas);
  }

  function dibujar(t, pos, intro, dt) {
    const ahora = performance.now();
    const ocio = suave((ahora - ultimaEntrada - 2500) / 3000);
    // en el ecosistema la cámara se mece menos: hay que poder apuntar a un mundo
    const calma = 1 - 0.75 * (1 - suave(Math.abs(pos - ECO)));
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
    uniformes.uToqueF.value = toque.f * calma;
    uniformes.uPxRef.value = vista.escala * renderer.getPixelRatio();
    const edad = (ahora - pulso.t0) / 1000;
    uniformes.uOnda.value.set(pulso.x, pulso.y, edad < 2.6 ? edad : -1, 1);

    // entre un momento y otro la cámara no va en línea recta: se ladea siguiendo los hilos
    const curva = quieto ? 0 : Math.sin(f * Math.PI) * (i0 % 2 ? -1 : 1);
    aplicarCamara(camara3d, ancho, alto, vista, {
      x: mira.x * 1.25 * calma + curva * 0.9,
      y: mira.y * 0.7 * calma + Math.abs(curva) * 0.35,
      z: (quieto ? 0 : Math.sin(W0 * t + 1.3) * 0.28 * calma) + (1 - intro) * 1.6,
    }, z);
    camara3d.updateMatrixWorld();

    const aparece = suave(intro * 1.5);
    momentos.forEach((m, i) => {
      const d = pos - i;
      const visible = d > -0.999 && d < 0.999;
      m.imagen.grupo.visible = visible;
      m.tejido.atras.visible = m.tejido.delante.visible = Math.abs(d) < 1.3;
      if (!visible) return;
      m.imagen.grupo.position.z = z;
      m.imagen.actualizar(d, aparece, mira);
    });

    const foco = constelacion.actualizar({ s: pos, dt, t, camara: camara3d, dpr: renderer.getPixelRatio() });

    // En horizontal el ave del ecosistema está a la izquierda y mira hacia los mundos (en espejo).
    // Para darse la vuelta sale de escena a mitad del viaje y regresa mirando al otro lado.
    const espejo = !vertical && Math.round(pos) === ECO;
    const vuelta = vertical ? 1 : suave(Math.abs(Math.abs(pos - ECO) - 0.5) / 0.3);
    const p0 = poses[i0], p1 = poses[i1];
    const entre = (clave) => p0[clave] + (p1[clave] - p0[clave]) * f;
    const vuelo = quieto ? 0 : Math.sin(f * Math.PI);
    const talla = entre('talla');
    const cx = entre('x') + vuelo * (i0 % 2 ? -0.8 : 0.8);
    const u = ave.u;
    u.uEscala.value = talla;
    u.uMueve.value.set((espejo ? -cx : cx) - AVE.x * talla, entre('y') + vuelo * 0.9 - AVE.y * talla);
    ave.grupo.scale.x = espejo ? -1 : 1;
    u.uAlza.value = entre('alza');
    u.uVida.value = quieto ? 0.2 : 1;
    u.uLuz.value.set(0.8 + mira.x * 0.7, 0.55 + mira.y * 0.6).normalize();
    u.uIris.value.set(mira.x, mira.y);
    u.uAparece.value = aparece * entre('alfa') * vuelta * (1 - foco);
    u.uOndaLuz.value = edad < 1.6 ? Math.sin((edad / 1.6) * Math.PI) : 0;
    ave.grupo.position.z = z;
    ave.grupo.visible = u.uAparece.value > 0.004;

    renderer.render(escena, camara3d);
  }

  // ---------- ciclo ----------
  let reloj = 0;
  let nacimiento = performance.now();
  let anterior = performance.now();
  let cuadros = 0;
  const medidas = { n: 0, desde: performance.now(), intervalos: [] };

  function ciclo(ahora) {
    requestAnimationFrame(ciclo);
    const intervalo = ahora - anterior;
    const dt = Math.min(Math.max(intervalo / 1000, 0), 0.05);
    anterior = ahora;
    if (document.hidden) return;
    const s = camara.paso(dt);
    administrar(s);
    reloj += dt * (quieto ? 0.2 : 1);
    const edad = (ahora - nacimiento) / 1000;
    const intro = quieto || s > 0.2 ? 1 : 1 - Math.pow(1 - Math.min(Math.max(edad / 2.8, 0), 1), 3);
    pintarHtml(s);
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
    if (e.target.closest('button, a, #ficha')) return;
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
      // un toque en el vacío con un mundo enfocado vuelve al ecosistema
      if (explorador.elegido) explorador.cerrar({ devolverFoco: false });
      else pulso = { t0: performance.now(), x: toque.x, y: toque.y };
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
    administrar(camara.s);
  });
  lienzo.addEventListener('webglcontextlost', () => document.body.classList.add('sin-gl'));

  redimensionar();
  return {
    async empezar() {
      await Promise.all([administrar(camara.s), ave.cargar()]);
      nacimiento = performance.now();
      anterior = nacimiento;
      requestAnimationFrame(ciclo);
    },
  };
}

// ---------- arranque ----------
async function arrancar() {
  let catalogo = { entradas: [], provisional: false, prueba: false };
  try {
    catalogo = await leerCatalogo(q.get('catalogo'));
  } catch (e) {
    console.error(e);
    $('sin-catalogo').hidden = false;
  }
  if (catalogo.prueba || catalogo.provisional) {
    $('aviso').textContent = catalogo.prueba ? 'Catálogo de prueba' : 'Borrador · textos y catálogo provisionales';
    $('aviso').hidden = false;
  }
  explorador = crearExplorador({
    entradas: catalogo.entradas,
    productos: $('lista-productos'),
    capacidades: $('lista-capacidades'),
    rotuloCapacidades: $('t-capacidades'),
    ficha: $('ficha'),
    alElegir: (item) => {
      if (Math.abs(camara.destino() - ECO) > 0.3) camara.saltar(ECO);
      anotar(`#ecosistema/${item.entrada.id}`);
    },
    alCerrar: () => { if (Math.round(camara.destino()) === ECO) anotar('#ecosistema'); },
  });

  let escena = null;
  try {
    escena = await crearEscena();
  } catch (e) {
    // sin WebGL la página sigue entera: texto, lista del ecosistema y fichas sobre fondo azul
    console.error(e);
    document.body.classList.add('sin-gl');
  }

  // dónde abre: #momento, #ecosistema/producto o ?s=2
  const [id, producto] = location.hash.slice(1).split('/');
  const inicial = q.has('s') ? Math.round(Number(q.get('s'))) : ids.indexOf(id);
  if (inicial >= 0) camara.saltar(inicial, { inmediato: true });
  else camara.saltar(Math.round(camara.delScroll()), { inmediato: true });
  if (producto) explorador.elegir(producto, { enfocar: false });

  if (escena) {
    await escena.empezar();
  } else {
    let antes = performance.now();
    const seguir = (ahora) => {
      pintarHtml(camara.paso(Math.min((ahora - antes) / 1000, 0.05)));
      antes = ahora;
      requestAnimationFrame(seguir);
    };
    requestAnimationFrame(seguir);
  }
  pintarHtml(camara.s);
  document.body.classList.add('listo');
  // lo leen las pruebas automáticas
  window.__estado = () => ({
    s: camara.s,
    elegido: explorador.elegido?.entrada.id ?? null,
    entradas: explorador.items.length,
    gl: !document.body.classList.contains('sin-gl'),
  });
}

arrancar().catch((e) => {
  console.error(e);
  document.body.classList.add('sin-gl');
});
