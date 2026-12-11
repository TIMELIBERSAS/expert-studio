// Una sola experiencia espacial y una sola cámara: descubrir → filosofía → ecosistema → propósito.
// El texto vive en el HTML; aquí se unen las piezas y se pinta el espacio que hay detrás.
// La cámara (camara.js, ES-0047) decide cómo se viaja; la página ya no hace scroll.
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
import { subirUna } from './texturas.js';

const q = new URLSearchParams(location.search);
const quieto = q.has('quieto') || matchMedia('(prefers-reduced-motion: reduce)').matches;
if (q.has('limpio')) document.body.classList.add('limpio');
if (quieto) document.body.classList.add('quieto');
// ?descripcion=a muestra la descripción del fundador; ?descripcion=b, la recomendada
if (['a', 'b'].includes(q.get('descripcion'))) {
  for (const p of document.querySelectorAll('[data-descripcion]')) p.hidden = p.dataset.descripcion !== q.get('descripcion');
}

const $ = (id) => document.getElementById(id);
const secciones = [...document.querySelectorAll('main > section')];
const ids = secciones.map((s) => s.id);
const textos = secciones.map((s) => s.querySelector('.texto'));
const enlacesMomento = [...document.querySelectorAll('.menu a, .barra a')];
const ECO = ids.indexOf('ecosistema');
const suave = (x) => { const t = Math.min(Math.max(x, 0), 1); return t * t * (3 - 2 * t); };
const sinGl = () => document.body.classList.contains('sin-gl');
// Centro del recorte del ave respecto del centro de su imagen, a talla 1 (unidades de la escena).
const AVE = { x: 1.04, y: 0.095 };

let camara = null;
let explorador = null;
let escena = null;

// ---------- la cámara y la dirección ----------
// dónde abre: #momento, #ecosistema/producto o ?s=2
function momentoInicial() {
  const [id, producto] = location.hash.slice(1).split('/');
  if (producto) return ECO;
  const i = q.has('s') ? Math.round(Number(q.get('s'))) : ids.indexOf(id);
  return i >= 0 && i < ids.length ? i : 0;
}

function marcar(i) {
  for (const a of enlacesMomento) a.setAttribute('aria-current', String(a.hash === `#${ids[i]}`));
}

function anotar(i) {
  marcar(i);
  if (!explorador?.abierto && location.hash !== `#${ids[i]}`) history.replaceState(null, '', `#${ids[i]}`);
}

/** Lo que diga la dirección (Atrás, Adelante o alguien que la escribe). */
function segunDireccion() {
  const [id, producto] = location.hash.slice(1).split('/');
  if (producto && explorador.abrir(producto, { enfocar: false })) return;
  const i = ids.indexOf(id || ids[0]);
  // el foco solo vuelve a su cúpula si se vuelve al ecosistema; si no, arrastraría la cámara
  explorador.cerrar({ devolverFoco: i === ECO });
  if (i >= 0 && !sinGl() && camara.avanzar().hacia !== i) camara.ir(i);
}
addEventListener('popstate', segunDireccion);
addEventListener('hashchange', segunDireccion);

// Salto directo desde cualquier enlace a un momento.
document.addEventListener('click', (e) => {
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || sinGl()) return;
  const a = e.target.closest('a[href^="#"]');
  const i = a ? ids.indexOf(a.hash.slice(1)) : -1;
  if (i < 0) return;
  e.preventDefault();
  explorador.cerrar({ devolverFoco: false });
  explorador.cerrarPanel();
  camara.ir(i);
  history.replaceState(null, '', `#${ids[i]}`);
  // el foco acompaña al salto: con teclado se sigue desde donde se llegó
  textos[i].inert = false;
  secciones[i].querySelector('h1, h2').focus({ preventScroll: true });
});

function pintarHtml(c) {
  textos.forEach((t, i) => {
    const o = camara.texto(i);
    t.style.opacity = o.toFixed(3);
    t.inert = o < 0.5 && i !== c.hacia;
    secciones[i].classList.toggle('activo', o > 0.5);
  });
  // cuánto se está en el ecosistema: allí el velo de lectura se aparta para no apagar el valle
  document.body.style.setProperty('--eco', (1 - suave((Math.abs(c.p - ECO) - 0.1) / 0.5)).toFixed(3));
}

// ---------- la escena ----------
async function crearEscena() {
  const config = await (await fetch('momentos.json', { cache: 'no-cache' })).json();
  const defs = config.momentos;
  const lienzo = $('lienzo');

  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.setClearColor(0x030c1f);
  const escena3d = new THREE.Scene();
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
    escena3d.add(imagen.grupo, tejido.atras, tejido.delante);
    return { def, imagen, tejido, enc: null };
  });
  const entreMomentos = crearRelaciones(materiales, puentes(defs.length), { ...calidad, motas: 0 }, 99);
  escena3d.add(entreMomentos.atras);
  const ave = crearAve(uniformes, config.ave);
  escena3d.add(ave.grupo);
  const constelacion = crearConstelacion({
    escena: escena3d, uniformes, config, explorador,
    lista: $('mundos'), paginador: $('paginas'), ficha: $('ficha'), indice: ECO, quieto, tope,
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
      en(2, 0.155, 0.31, 0.29),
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
    }
    entreMomentos.ajustar(vertical);
    poses = posesDelAve();

    // el campo donde viven las cúpulas: a la derecha del título, o debajo de él en vertical
    const cabecera = document.querySelector('header').getBoundingClientRect().bottom;
    const barra = document.querySelector('.barra').offsetHeight;
    const visible = innerHeight;
    let campo;
    if (vertical) {
      const arriba = textos[ECO].getBoundingClientRect().bottom + 8;
      campo = { x: 6, y: arriba, w: ancho - 12, h: visible - arriba - barra - 14 };
    } else {
      const x = Math.round(ancho * 0.29);
      campo = { x, y: cabecera + 8, w: ancho - x - 14, h: visible - cabecera - barra - 26 };
    }
    constelacion.ajustar({ ancho, alto, vista: vistaDe(momentos[ECO].enc), campo, cabecera, dpr: ratio });
  }

  /** Todo se trae por adelantado y no se suelta: viajar nunca espera a una imagen (ES-0047). */
  function cargarMomentos() {
    return momentos.map((m) => m.imagen.cargar(vertical, m.enc.escala * renderer.getPixelRatio(), tope));
  }

  function dibujar(t, c, intro, dt) {
    const pos = c.p;
    const ahora = performance.now();
    const ocio = suave((ahora - ultimaEntrada - 2500) / 3000);
    // en el ecosistema la cámara se mece menos: hay que poder apuntar a una cúpula
    const calma = 1 - 0.72 * (1 - suave(Math.abs(pos - ECO)));
    const autoX = quieto ? 0 : Math.sin(W0 * t) * 0.32;
    const autoY = quieto ? 0 : Math.sin(W0 * t + 1.57) * 0.16;
    const k = dt > 0 ? 1 - Math.exp(-dt * 3.6) : 1;
    mira.x += (objetivo.x * (1 - ocio) + autoX * ocio - mira.x) * k;
    mira.y += (objetivo.y * (1 - ocio) + autoY * ocio - mira.y) * k;
    toque.f += (toque.fObj - toque.f) * (dt > 0 ? 1 - Math.exp(-dt * 6) : 1);

    const ultimo = momentos.length - 1;
    const i0 = Math.min(Math.max(Math.floor(pos), 0), ultimo);
    const i1 = Math.min(i0 + 1, ultimo);
    const f = Math.min(Math.max(pos - i0, 0), 1);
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

    const foco = constelacion.actualizar({ s: pos, dt, t, camara: camara3d, focos: c.focos, mira });

    // En horizontal el ave del ecosistema está a la izquierda y mira hacia las cúpulas (en espejo).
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

    renderer.render(escena3d, camara3d);
  }

  // ---------- ciclo ----------
  let reloj = 0;
  let nacimiento = performance.now();
  let anterior = performance.now();
  let cuadros = 0;
  const medidas = { n: 0, desde: performance.now(), intervalos: [] };

  function ciclo(ahora) {
    if (sinGl()) return;
    requestAnimationFrame(ciclo);
    const intervalo = ahora - anterior;
    const dt = Math.min(Math.max(intervalo / 1000, 0), 0.05);
    anterior = ahora;
    if (document.hidden) return;
    const c = camara.avanzar(ahora);
    // subir una imagen a la tarjeta gráfica cuesta: solo con la cámara quieta, y de una en una
    if (c.enReposo) subirUna(renderer);
    reloj += dt * (quieto ? 0.2 : 1);
    const edad = (ahora - nacimiento) / 1000;
    const intro = quieto || c.p > 0.2 ? 1 : 1 - Math.pow(1 - Math.min(Math.max(edad / 2.8, 0), 1), 3);
    pintarHtml(c);
    // con movimiento reducido no hay viaje: corte y fundido
    lienzo.style.opacity = c.fundido < 0.999 ? c.fundido.toFixed(3) : '';
    dibujar(reloj, c, intro, dt);
    cuadros++;
    medir(ahora, intervalo, c);
  }

  // Medidor real en el aparato (?medir=1). Si no llega a unos 40 cuadros, baja la resolución.
  function medir(ahora, intervalo, c) {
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
    if (c.enReposo && mediana > 26 && ratioMax > 1 && cuadros > 180 && !q.has('fija')) {
      ratioMax = Math.max(1, Math.min(ratioMax, devicePixelRatio) - 0.25);
      redimensionar();
    }
    medidas.n = 0;
    medidas.intervalos.length = 0;
    medidas.desde = ahora;
  }

  // ---------- puntero e inclinación ----------
  let bajada = null;
  let barrido = -1e9;
  const enEcosistema = () => secciones[ECO].classList.contains('activo');

  function apuntar(e) {
    objetivo.x = toque.x = (e.clientX / ancho) * 2 - 1;
    objetivo.y = toque.y = 1 - (e.clientY / alto) * 2;
    ultimaEntrada = performance.now();
  }
  addEventListener('pointerdown', (e) => {
    const sobreControl = Boolean(e.target.closest('a, button, #ficha, #productos'));
    bajada = { t: performance.now(), x: e.clientX, y: e.clientY, sobreControl };
    apuntar(e);
    constelacion.puntero(e.clientX, e.clientY);
    if (!sobreControl) toque.fObj = 1;
  });
  addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse' && !bajada) return;
    apuntar(e);
    constelacion.puntero(e.clientX, e.clientY);
    toque.fObj = bajada && !bajada.sobreControl ? 1 : 0.6;
  });
  function soltar(e) {
    if (bajada && e.type === 'pointerup') {
      const dx = e.clientX - bajada.x, dy = e.clientY - bajada.y;
      if (!explorador.abierto && enEcosistema() && constelacion.paginas > 1 && Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) {
        // deslizar de lado pasa de página
        constelacion.pasarPagina(dx < 0 ? 1 : -1);
        barrido = performance.now();
      } else if (!bajada.sobreControl && performance.now() - bajada.t < 350 && Math.hypot(dx, dy) < 16) {
        // un toque en el vacío con un lugar abierto vuelve al ecosistema
        if (explorador.abierto) explorador.volver();
        else pulso = { t0: performance.now(), x: toque.x, y: toque.y };
      }
    }
    if (e.pointerType !== 'mouse') constelacion.puntero(null);
    bajada = null;
    toque.fObj = 0;
  }
  addEventListener('pointerup', soltar);
  addEventListener('pointercancel', soltar);
  document.documentElement.addEventListener('pointerleave', () => {
    constelacion.puntero(null);
    if (!bajada) toque.fObj = 0;
  });
  // el clic que cierra un deslizamiento no abre nada
  addEventListener('click', (e) => {
    if (performance.now() - barrido < 350) { e.preventDefault(); e.stopPropagation(); }
  }, true);

  let rueda = { acumulado: 0, ultimo: 0, gastado: false };
  addEventListener('wheel', (e) => {
    if (explorador.abierto || !enEcosistema() || constelacion.paginas < 2 || Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
    e.preventDefault();
    const ahora = performance.now();
    if (ahora - rueda.ultimo > 220) rueda = { acumulado: 0, ultimo: ahora, gastado: false };
    rueda.ultimo = ahora;
    rueda.acumulado += e.deltaX;
    if (!rueda.gastado && Math.abs(rueda.acumulado) > 70) {
      rueda.gastado = true;
      constelacion.pasarPagina(Math.sign(rueda.acumulado));
    }
  }, { passive: false });

  for (const boton of $('paginas').querySelectorAll('button')) {
    boton.addEventListener('click', () => constelacion.pasarPagina(Number(boton.dataset.paso)));
  }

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
    if (sinGl() || (innerWidth === ancho && Math.abs((lienzo.clientHeight || innerHeight) - alto) < 2)) return;
    redimensionar();
    cargarMomentos();
  });
  lienzo.addEventListener('webglcontextlost', sinEscena);

  redimensionar();
  return {
    constelacion,
    async empezar() {
      // primero solo lo que se va a ver al abrir
      const inicial = momentoInicial();
      const m = momentos[inicial];
      if (inicial === ECO) constelacion.cargar();
      await Promise.all([m.imagen.cargar(vertical, m.enc.escala * renderer.getPixelRatio(), tope), ave.cargar()]);
      nacimiento = performance.now();
      anterior = nacimiento;
      requestAnimationFrame(ciclo);
      // y, ya con eso a la vista, todo lo demás (la marca la leen las pruebas para medir las dos cosas)
      performance.mark('a-la-vista');
      cargarMomentos();
      constelacion.cargar();
    },
  };
}

/** Sin WebGL la página sigue entera: texto, lista del ecosistema y fichas sobre fondo azul. */
function sinEscena() {
  document.body.classList.add('sin-gl');
  camara?.destruir(); // devuelve el scroll normal
  for (const t of textos) {
    t.inert = false;
    t.style.opacity = '';
  }
  $('mundos').inert = false;
  $('mundos').style.opacity = '';
  for (const s of secciones) s.classList.add('activo');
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

  const inicial = momentoInicial();
  camara = crearCamara({
    momentos: ids,
    exploracion: 'ecosistema',
    inicio: inicial,
    reducido: quieto || undefined,
    alSalir: ({ hacia }) => anotar(hacia),
    alLlegar: ({ indice }) => anotar(indice),
    // la cámara soltó el lugar (gesto claro, menú): la ficha se retira
    alEnfocar: (id) => { if (id === null) explorador?.soltar(); },
  });
  marcar(inicial);

  explorador = crearExplorador({
    entradas: catalogo.entradas,
    lista: $('lugares'),
    panel: $('productos'),
    botonPanel: $('b-productos'),
    ficha: $('ficha'),
    principal: document.querySelector('main'),
    alAbrir: (item) => {
      camara.enfocar(item.entrada.id);
      escena?.constelacion.abrir(item);
    },
    alCerrar: () => {
      camara.enfocar(null);
      escena?.constelacion.cerrar();
    },
    alEnfocarLugar: (item) => {
      escena?.constelacion.mostrarPaginaDe(item.entrada.id);
      if (!sinGl() && camara.avanzar().hacia !== ECO) camara.ir(ECO);
    },
    alPanel: (abierto) => camara.bloquear(abierto),
  });

  // las medidas del texto dependen de la tipografía: se espera, pero no para siempre
  await Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 1500))]);
  try {
    escena = await crearEscena();
  } catch (e) {
    console.error(e);
    sinEscena();
  }

  const producto = location.hash.slice(1).split('/')[1];
  if (producto) explorador.abrir(producto, { enfocar: false });

  if (escena) await escena.empezar();
  document.body.classList.add('listo');

  // lo leen las pruebas automáticas
  window.__estado = () => {
    const c = camara.avanzar();
    return {
      s: c.p,
      hacia: c.hacia,
      enReposo: c.enReposo,
      foco: c.foco,
      elegido: explorador.abierto?.entrada.id ?? null,
      entradas: explorador.items.length,
      gl: !sinGl(),
      pagina: escena?.constelacion.pagina ?? 0,
      paginas: escena?.constelacion.paginas ?? 1,
    };
  };
}

arrancar().catch((e) => {
  console.error(e);
  sinEscena();
});
