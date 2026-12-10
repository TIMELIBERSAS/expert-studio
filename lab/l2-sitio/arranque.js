// Arranque ligero (no importa Three.js): scroll → avance, texto, navegación por teclado, movimiento
// reducido, control de animaciones y alternativa estática. El 3D se importa después de la primera pintura.
//
// Parámetros de la URL: calidad=alto|medio|bajo · estatico=1 · reducido=1 (fuerza movimiento reducido)
// · universo=lamina (variante de ES-0039) · descenso=0.45,0.65 (ensayo: baja un nivel al pasar por cada avance).
// Para la captura automática: window.__listo, window.__irA(p) y window.__medidas.

const q = new URLSearchParams(location.search);
const config = {
  calidad: ['alto', 'medio', 'bajo'].includes(q.get('calidad')) ? q.get('calidad') : null,
  estatico: q.get('estatico') === '1',
  reducido: q.get('reducido') === '1',
  luz: q.get('luz'), // clave de «luz.opciones» en escena.json (p. ej. es-0026)
  material: q.get('material') === 'es-0026' ? 'es-0026' : null,
  colibri: q.get('colibri') === 'glb' ? 'glb' : null, // glb = el modelo anterior, para comparar; por defecto, el prerenderizado
  captura: q.get('captura') === 'cierre' ? 'cierre' : null, // para el guion de capturas: el paso 1 se va al cierre de la página
  universo: q.get('universo'), // clave de «universos» en escena.json (p. ej. lamina); sin ella, lo de siempre
  // Ensayo (ES-0039): avances en los que se fuerza un descenso de calidad, p. ej. ?descenso=0.45,0.65
  fallo: q.get('descenso') ? q.get('fallo') : null, // ensayo: id del mundo cuyo montaje falla tras un descenso; solo junto a ?descenso=
  descenso: (q.get('descenso') ?? '').split(',').filter(Boolean).map(Number).filter((x) => Number.isFinite(x) && x >= 0 && x <= 1).sort((a, b) => a - b),
};

const raiz = document.documentElement;
const marco = document.getElementById('lienzo-marco');
const recorrido = document.getElementById('recorrido');
const planos = [...document.querySelectorAll('.plano')];
const enlaces = [...document.querySelectorAll('.momentos a')];
const enlacesCabecera = [...document.querySelectorAll('.cabecera a[data-paso]')];
const cierre = document.getElementById('cierre');

// Prototipo: los accesos y la llamada a la acción aún no llevan a ninguna parte.
for (const a of document.querySelectorAll('a[data-provisional]')) a.addEventListener('click', (e) => e.preventDefault());
const boton = document.getElementById('b-animacion');
const estado = document.getElementById('estado');
const ULTIMO = planos.length - 1;

window.__listo = false;
window.__medidas = null;

const medioReducido = matchMedia('(prefers-reduced-motion: reduce)');
const medioVertical = matchMedia('(max-aspect-ratio: 4/5)');
const E = { p: 0, pausado: false, reducido: config.reducido || medioReducido.matches, formato: medioVertical.matches ? 'movil' : 'escritorio' };
let pelicula = null;

// ───────── marcas de pintura (el 3D no debe retrasar la primera) ─────────
const pintura = {};
let avisarPintado;
const pintado = new Promise((r) => { avisarPintado = r; });
try {
  new PerformanceObserver((lista) => {
    for (const e of lista.getEntries()) {
      pintura[e.name] = Math.round(e.startTime * 10) / 10;
      if (e.name === 'first-contentful-paint') avisarPintado('marca');
    }
  }).observe({ type: 'paint', buffered: true });
} catch { /* el navegador no expone las marcas de pintura */ }
requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() => avisarPintado('reserva'), 250)));

function sondearWebGL() {
  try {
    const gl = document.createElement('canvas').getContext('webgl2');
    if (!gl) return null;
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    const info = {
      version: gl.getParameter(gl.VERSION),
      renderizador: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
      proveedor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
    };
    info.software = /swiftshader|llvmpipe|softpipe|software/i.test(`${info.renderizador} ${info.proveedor}`);
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return info;
  } catch {
    return null;
  }
}

// ───────── scroll → avance ─────────
// Cada tramo del recorrido es un intervalo entre dos anclas: p = (índice + fracción) / 5.
// El desplazamiento es el nativo: no se intercepta la rueda ni el tacto.
const tramos = [...recorrido.children];
const cimas = () => tramos.map((t) => t.offsetTop + recorrido.offsetTop);

function leerAvance() {
  const y = window.scrollY;
  const c = cimas();
  for (let i = ULTIMO; i >= 0; i--) {
    if (y >= c[i]) {
      if (i === ULTIMO) return 1;
      return (i + Math.min(1, (y - c[i]) / (c[i + 1] - c[i]))) / ULTIMO;
    }
  }
  return 0;
}
const alturaDe = (p) => {
  const c = cimas();
  const x = Math.min(1, Math.max(0, p)) * ULTIMO;
  const i = Math.min(ULTIMO - 1, Math.floor(x));
  return c[i] + (c[i + 1] - c[i]) * (x - i);
};

/** Texto: cada plano es visible alrededor de su ancla y se funde antes de que llegue el siguiente. */
function pintarTexto(p) {
  let actual = 0;
  for (const [i, plano] of planos.entries()) {
    const d = Math.abs(p * ULTIMO - i);
    const t = Math.min(1, Math.max(0, (d - 0.24) / 0.2));
    const opacidad = E.reducido ? (d < 0.5 ? 1 : 0) : 1 - t * t * (3 - 2 * t);
    plano.style.opacity = opacidad.toFixed(3);
    // Entrada coordinada con el avance: el plano que llega sube desde abajo y el que se va sigue subiendo.
    const y = E.reducido ? 0 : Math.max(-1, Math.min(1, i - p * ULTIMO)) * 28;
    plano.style.setProperty('--y', y.toFixed(1));
    if (d < Math.abs(p * ULTIMO - actual)) actual = i;
  }
  for (const [i, a] of enlaces.entries()) {
    if (i === actual) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  }
  for (const a of enlacesCabecera) {
    if (a.classList.contains('marca')) continue;
    if (Number(a.dataset.paso) === actual) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  }
}

function alDesplazar() {
  E.p = leerAvance();
  // El cierre ya ocupa casi toda la pantalla (de la película solo asoma la franja de su degradado
  // de entrada, que queda quieta): pelicula.js deja de animar y de dibujar mientras se lee.
  E.oculto = cierre.getBoundingClientRect().top <= 0.15 * window.innerHeight;
  if (!pelicula) pintarTexto(E.p);
}

function irAlMomento(i, conFoco) {
  window.scrollTo({ top: alturaDe(i / ULTIMO), behavior: E.reducido ? 'instant' : 'smooth' });
  if (conFoco) planos[i].querySelector('h1, h2')?.focus({ preventScroll: true });
}

// ───────── alternativa estática ─────────
function ponerEstatico(codigo, motivo) {
  raiz.classList.remove('pelicula');
  raiz.classList.add('estatico');
  boton.hidden = true;
  const [carpeta, perfil] = E.formato === 'movil' ? ['capturas-movil', 'movil'] : ['capturas', 'escritorio'];
  for (const [i, plano] of planos.entries()) {
    plano.style.opacity = '';
    const img = plano.querySelector('.fotograma');
    const titulo = plano.querySelector('h1, h2').textContent;
    img.alt = `Fotograma del recorrido: ${titulo}`;
    img.addEventListener('load', () => plano.classList.add('con-fotograma'), { once: true });
    img.addEventListener('error', () => { img.hidden = true; }, { once: true });
    img.hidden = false;
    img.src = `${carpeta}/${perfil}-p${String(Math.round((i / ULTIMO) * 100)).padStart(3, '0')}.png`;
  }
  estado.textContent = motivo;
  window.__medidas = { encargo: 'ES-0035', modo: 'estatico', motivo: codigo, pintura };
  window.__irA = async (p) => {
    const destino = config.captura === 'cierre' && p >= 1 ? cierre : planos[Math.round(p * ULTIMO)];
    destino.scrollIntoView({ behavior: 'instant', block: 'start' });
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  };
  window.__listo = true;
}

// ───────── película ─────────
async function iniciarPelicula(webgl, senal) {
  pintura.senal_de_inicio = senal;
  const importacion_inicio_ms = performance.now();
  const respuesta = await fetch('escena.json');
  if (!respuesta.ok) throw new Error(`No se pudo leer escena.json (HTTP ${respuesta.status})`);
  const manifiesto = await respuesta.json();
  // La variante de universo trae su fondo: el cierre y los velos de la página lo siguen.
  const fondoUniverso = config.universo ? manifiesto.universos?.[config.universo]?.fondo : null;
  if (/^#[0-9a-f]{6}$/i.test(fondoUniverso ?? '')) raiz.style.setProperty('--fondo', fondoUniverso);
  const { iniciar } = await import('./pelicula.js');
  pelicula = await iniciar({
    manifiesto, marco, config, webgl, pintura, importacion_inicio_ms,
    leer: () => E,
    alAvanzar: pintarTexto,
    alCortar: () => {}, // corte seco: con movimiento reducido no se anima nada, tampoco la opacidad
    alPerderContexto: () => ponerEstatico('contexto-perdido', 'Se perdió el contexto gráfico: se muestran los fotogramas fijos. Recarga la página para volver a la película.'),
    alFallar: (error) => { console.error(error); },
  });
  marco.classList.add('visible');
  boton.hidden = E.reducido;
  window.__irA = async (p) => {
    // ?captura=cierre: el paso 1 baja hasta el cierre de la página (la película queda en su final).
    const alCierre = config.captura === 'cierre' && p >= 1;
    window.scrollTo({ top: alCierre ? cierre.offsetTop : alturaDe(p), behavior: 'instant' });
    alDesplazar();
    await pelicula.asentar();
  };
  window.__listo = true;
}

const webgl = config.estatico ? null : sondearWebGL();

if (config.estatico) {
  ponerEstatico('pedido', 'Versión estática pedida con ?estatico=1.');
} else if (!webgl) {
  ponerEstatico('sin-webgl', 'Este navegador no ofrece WebGL 2: se muestran los fotogramas fijos del recorrido.');
} else {
  raiz.classList.add('pelicula');
  if (E.reducido) raiz.classList.add('reducido');
  history.scrollRestoration = 'manual';
  E.p = leerAvance();
  pintarTexto(E.p);
  window.addEventListener('scroll', alDesplazar, { passive: true });
  window.addEventListener('resize', alDesplazar, { passive: true });

  for (const [i, a] of enlaces.entries()) {
    a.addEventListener('click', (e) => {
      if (!raiz.classList.contains('pelicula')) return; // en estático, el ancla nativa basta
      e.preventDefault();
      irAlMomento(i, true);
    });
  }
  // La cabecera lleva a los mismos momentos (la marca, a la apertura); «Contacto» es un ancla normal al cierre.
  for (const a of enlacesCabecera) {
    a.addEventListener('click', (e) => {
      if (!raiz.classList.contains('pelicula')) return;
      e.preventDefault();
      irAlMomento(Number(a.dataset.paso), true);
    });
  }

  boton.addEventListener('click', () => {
    E.pausado = !E.pausado;
    boton.setAttribute('aria-pressed', String(E.pausado));
    boton.textContent = E.pausado ? 'Reanudar animaciones' : 'Detener animaciones';
    estado.textContent = E.pausado ? 'Animaciones detenidas. El recorrido sigue respondiendo al desplazamiento.' : 'Animaciones en marcha.';
    pelicula?.marcarSucio();
  });

  const alCambiarMovimiento = () => {
    E.reducido = config.reducido || medioReducido.matches;
    raiz.classList.toggle('reducido', E.reducido);
    if (pelicula) boton.hidden = E.reducido;
    pintarTexto(E.p);
    pelicula?.marcarSucio();
  };
  medioReducido.addEventListener('change', alCambiarMovimiento);
  medioVertical.addEventListener('change', () => { E.formato = medioVertical.matches ? 'movil' : 'escritorio'; });

  // El 3D empieza cuando la página ya se ha pintado, y en una tarea aparte.
  pintado.then((senal) => setTimeout(() => {
    iniciarPelicula(webgl, senal).catch((error) => {
      console.error(error);
      ponerEstatico('error', 'No se pudo iniciar la película: se muestran los fotogramas fijos.');
    });
  }, 0));
}
