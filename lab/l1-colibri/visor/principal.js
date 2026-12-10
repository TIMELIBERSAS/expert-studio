// Arranque ligero: lee la URL, decide entre visor 3D e imagen fija y solo entonces,
// después de la primera pintura, importa Three.js. Este módulo no importa nada pesado.

const q = new URLSearchParams(location.search);
const num = (clave, defecto) => {
  const v = parseFloat(q.get(clave));
  return Number.isFinite(v) ? v : defecto;
};
const uno = (clave, validos, defecto) => (validos.includes(q.get(clave)) ? q.get(clave) : defecto);

export const config = {
  modelo: q.get('modelo') ? q.get('modelo').replace(/\.glb$/i, '') : null,
  calidad: uno('calidad', ['alto', 'medio', 'bajo'], null),
  material: uno('material', ['auto', 'glb', 'laca', 'cristal', 'hibrido'], 'auto'),
  entorno: uno('entorno', ['estudio', 'sala'], 'estudio'),
  tono: uno('tono', ['ninguno', 'aces', 'agx', 'neutral'], 'agx'),
  exposicion: num('exposicion', 1),
  luz: num('luz', 1),
  vista: uno('vista', ['inicio', 'heroe'], 'inicio'),
  fondo: q.get('fondo') === '1',
  auto: q.get('auto') === '1',
  imagen: q.get('imagen') === '1',
  estatico: q.get('estatico') === '1',
  pelicula: q.get('pelicula') === '1',
  clip: q.get('clip'),
  avance: Math.min(1, Math.max(0, num('avance', 0))),
  panel: q.get('panel') !== '0',
};

const estado = document.getElementById('estado');
window.__listo = false;
window.__medidas = null;

if (!config.panel) document.body.classList.add('sin-panel');

// Marcas de pintura del navegador (para comprobar que el 3D no retrasa la primera pintura).
const pintura = {};
let avisarPintado;
const pintado = new Promise((resolver) => { avisarPintado = resolver; });
try {
  new PerformanceObserver((lista) => {
    for (const e of lista.getEntries()) {
      pintura[e.name] = Math.round(e.startTime * 10) / 10;
      if (e.name === 'first-contentful-paint') avisarPintado('marca');
    }
  }).observe({ type: 'paint', buffered: true });
} catch { /* el navegador no expone las marcas de pintura */ }
// Reserva por si el navegador no da la marca: dos cuadros y un margen.
requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() => avisarPintado('reserva'), 250)));

/** Comprueba WebGL 2 con un contexto de usar y tirar y lee qué renderizador informa el navegador. */
function sondearWebGL() {
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl2');
    if (!gl) return null;
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    const info = {
      version: gl.getParameter(gl.VERSION),
      renderizador: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
      proveedor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
      sin_enmascarar: Boolean(ext),
      textura_max: gl.getParameter(gl.MAX_TEXTURE_SIZE),
    };
    info.software = /swiftshader|llvmpipe|softpipe|software/i.test(`${info.renderizador} ${info.proveedor}`);
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return info;
  } catch {
    return null;
  }
}

export function mostrarEstatico(motivo) {
  document.getElementById('lienzo-marco').hidden = true;
  const figura = document.getElementById('estatico');
  document.getElementById('estatico-img').src = 'estatico/colibri.png';
  document.getElementById('estatico-motivo').textContent = motivo;
  figura.hidden = false;
  estado.textContent = '';
  // Los controles gobiernan el 3D: sin él no hacen nada, así que se desactivan.
  document.getElementById('panel').querySelectorAll('select, input, button').forEach((el) => {
    el.disabled = true;
  });
}

function terminarEnEstatico(codigo, motivo) {
  mostrarEstatico(motivo);
  window.__medidas = { encargo: 'ES-0021', modo: 'estatico', motivo: codigo, pintura, url: location.search };
  window.__listo = true;
}

const webgl = config.estatico ? null : sondearWebGL();

if (config.estatico) {
  terminarEnEstatico('pedido', 'Imagen fija pedida con ?estatico=1. El visor 3D no se ha cargado.');
} else if (!webgl) {
  terminarEnEstatico('sin-webgl', 'Este navegador no ofrece WebGL 2, así que se muestra una imagen fija en lugar del visor 3D.');
} else {
  // El 3D empieza cuando la página ya se ha pintado, y en una tarea aparte.
  pintado.then((senal) => setTimeout(() => iniciar3d(senal), 0));
}

async function iniciar3d(senal) {
  {
    pintura.senal_de_inicio = senal;
    const importacion_inicio_ms = performance.now();
    try {
      const { iniciar } = await import('./visor.js');
      await iniciar(config, { webgl, pintura, importacion_inicio_ms, mostrarEstatico });
    } catch (error) {
      console.error(error);
      mostrarEstatico('No se pudo iniciar el visor 3D; se muestra una imagen fija.');
      window.__medidas = { encargo: 'ES-0021', modo: 'estatico', motivo: 'error', error: String(error?.message ?? error) };
      window.__listo = true;
    }
  }
}
