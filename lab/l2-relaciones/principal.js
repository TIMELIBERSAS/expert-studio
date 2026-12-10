// ES-0031 · Página de estudios: filamentos, profundidad, partículas, campo y síntesis.
// Parámetros de URL: estudio, calidad (alto|medio|bajo), p (progreso inicial), t (congela el tiempo),
// mr (1 = movimiento reducido), semilla, y los de PARAMETROS de relaciones.js (grosor, niebla, foco…),
// más crece, retira, n (partículas creadas) y limpio (1 = sin rótulos ni mandos).
import * as THREE from 'three';
import { crearRelaciones, PARAMETROS } from './relaciones.js';

const FONDO = '#05070c';
const url = new URLSearchParams(location.search);
const num = (k, d) => {
  const v = parseFloat(url.get(k));
  return Number.isFinite(v) ? v : d;
};
const limitar = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mezcla = (a, b, t) => a + (b - a) * t;
const suave = (a, b, x) => {
  const t = limitar((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
const V = (x, y, z) => new THREE.Vector3(x, y, z);

const calidad = ['alto', 'medio', 'bajo'].includes(url.get('calidad')) ? url.get('calidad') : 'alto';
const movimientoReducido = url.get('mr') === '1'
  || (url.get('mr') !== '0' && matchMedia('(prefers-reduced-motion: reduce)').matches);
const tFijo = url.has('t') ? num('t', 0) : null;
const semilla = Math.floor(num('semilla', 31));

// Parámetros del módulo que la URL fija a mano (mandan sobre lo que decida el estudio).
const deUrl = {};
for (const k of Object.keys(PARAMETROS)) if (url.has(k)) deUrl[k] = num(k, undefined);

// ───────────────────────────── sustitutos ─────────────────────────────
// Volúmenes de relleno: NO son el colibrí ni los mundos; solo dan escala y oclusión.

const uNieblaVolumen = { value: PARAMETROS.niebla };
function volumen({ radio = 1, escala = [1, 1, 1], base = '#070b1c', borde = '#1d2f6e' }) {
  const seg = calidad === 'bajo' ? [16, 10] : [32, 20];
  const color = (hex) => {
    const n = parseInt(hex.slice(1), 16);
    return V(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
  };
  const m = new THREE.Mesh(
    new THREE.SphereGeometry(radio, seg[0], seg[1]),
    new THREE.ShaderMaterial({
      uniforms: { uBase: { value: color(base) }, uBorde: { value: color(borde) }, uFondo: { value: color(FONDO) }, uNiebla: uNieblaVolumen },
      vertexShader: /* glsl */ `
        varying vec3 vN; varying vec3 vV;
        void main() {
          vec4 mv = modelViewMatrix * vec4(position, 1.0);
          vN = normalMatrix * normal; vV = -mv.xyz;
          gl_Position = projectionMatrix * mv;
        }`,
      fragmentShader: /* glsl */ `
        uniform vec3 uBase; uniform vec3 uBorde; uniform vec3 uFondo; uniform float uNiebla;
        varying vec3 vN; varying vec3 vV;
        void main() {
          float borde = pow(1.0 - max(dot(normalize(vN), normalize(vV)), 0.0), 2.5);
          vec3 col = uBase + uBorde * borde;
          gl_FragColor = vec4(mix(uFondo, col, exp(-uNiebla * length(vV))), 1.0);
        }`,
      toneMapped: false,
    }),
  );
  m.scale.set(...escala);
  return m;
}
const ave = () => volumen({ radio: 0.42, escala: [1.35, 0.8, 0.8], base: '#0e1b58', borde: '#3d5fd0' });
const ancla = (p, radio = 0.16) => {
  const m = volumen({ radio, base: '#0a1130', borde: '#2a428f' });
  m.position.copy(p);
  return m;
};

// ───────────────────────────── estudios ─────────────────────────────
// Cada estudio devuelve: puntos, opciones del módulo, objetos de relleno y estado(p, t) →
// { camara: [posición, mira], ajustes, extra } para ese progreso y ese instante.

const ESTUDIOS = {
  filamentos: {
    titulo: 'Filamentos',
    leyenda: 'Un filamento entre dos anclajes. Progreso 0 → 0,55: nace y crece (la yema lima es la cabeza) · 0,45 → 0,75: se tensa · 0,78 → 1: se retira hebra a hebra.',
    montar() {
      const puntos = [V(-3.4, -0.5, 0), V(3.4, 0.6, -1.2)];
      return {
        puntos,
        opciones: { particulas: 0 },
        objetos: puntos.map((p) => ancla(p, 0.2)),
        estado: (p) => ({
          camara: [V(0, 0, 8.5), V(0, 0, -0.5)],
          ajustes: { grosor: 0.07, foco: 8.5, tension: mezcla(0.05, 0.85, suave(0.45, 0.75, p)) },
          extra: { crecimientos: [num('crece', suave(0, 0.55, p))], retiros: [num('retira', suave(0.78, 1, p))] },
        }),
      };
    },
  },

  profundidad: {
    titulo: 'Profundidad',
    leyenda: 'Tres filamentos idénticos a 8, 17 y 30 unidades de la cámara. El progreso desplaza la cámara (paralaje). Prueba ?niebla=0, ?atenua=0 o ?apertura=0 para quitar cada pista.',
    montar() {
      const puntos = [V(-2.6, -1.3, 0), V(2.4, -0.7, 0), V(-2.6, 0.5, -9), V(2.4, 1.1, -9), V(-2.6, 3.2, -22), V(2.4, 3.8, -22)];
      return {
        puntos,
        opciones: { enlaces: [[0, 1], [2, 3], [4, 5]] },
        objetos: puntos.map((p) => ancla(p, 0.2)),
        rotulos: [['cerca', V(2.9, -0.7, 0)], ['media', V(2.9, 1.1, -9)], ['lejos', V(2.9, 3.8, -22)]],
        estado: (p) => ({
          camara: [V(mezcla(-1.8, 1.8, p), 0.3, 8), V(0, 0.6, -6)],
          ajustes: { grosor: 0.07, foco: 8, apertura: 0.006, niebla: 0.05, tension: 0.3, atraccion: 0.7 },
          extra: { crecimientos: [1, 1, 1] },
        }),
      };
    },
  },

  particulas: {
    titulo: 'Partículas',
    leyenda: 'Un filamento y su medio. El progreso lleva la atracción de 0 a 1: el polvo cercano se posa junto al filamento. ?n= fija cuántas partículas hay (densidad).',
    montar() {
      const puntos = [V(-4, -0.8, -1), V(4, 0.9, -3)];
      return {
        puntos,
        opciones: { particulas: url.has('n') ? num('n', 0) : undefined },
        objetos: puntos.map((p) => ancla(p, 0.2)),
        estado: (p) => ({
          camara: [V(0, 0, 9), V(0, 0, -2)],
          ajustes: { grosor: 0.06, foco: 10.5, tension: 0.3, atraccion: p },
          extra: { crecimientos: [1] },
        }),
      };
    },
  },

  campo: {
    titulo: 'Campo de flujo',
    leyenda: 'El mismo campo mece filamentos y orienta partículas. El volumen claro (sustituto del colibrí) pasa y deja estela. El progreso calma el medio: menos deriva, más tensión.',
    montar() {
      const puntos = [V(0, -0.2, 0), V(-5, 1.5, -5), V(5, -1, -6), V(0.5, 2.8, -10)];
      const pajaro = ave();
      const trayecto = (t) => V(4.2 * Math.sin(0.5 * t), 0.2 + 0.6 * Math.sin(0.9 * t), -2.5 + 2 * Math.cos(0.5 * t));
      return {
        puntos,
        opciones: {},
        objetos: [...puntos.map((p) => ancla(p, 0.18)), pajaro],
        trayecto,
        estado: (p, t) => {
          const pos = trayecto(t);
          pajaro.position.copy(pos);
          pajaro.lookAt(trayecto(t + 0.05));
          pajaro.rotateY(-Math.PI / 2); // el eje largo del relleno es X
          return {
            camara: [V(0, 0.8, 9.5), V(0, 0.8, -4)],
            ajustes: { foco: 11, estira: mezcla(2.6, 1.2, p), deriva: 0.9, tension: mezcla(0.05, 0.6, p), atraccion: 0.6, radioEstela: 1.6, fuerzaEstela: 0.8 },
            extra: { crecimientos: [1, 1, 1], ave: pos },
          };
        },
      };
    },
  },

  sintesis: {
    titulo: 'Síntesis',
    leyenda: 'Propuesta: el colibrí (aquí, un volumen de relleno) y tres mundos lejanos. Los filamentos nacen del centro, uno tras otro; el medio se calma al avanzar. Nada viaja por ellos.',
    montar() {
      const centros = [V(0, 0, 0), V(-6.5, 1.4, -7), V(6, -1, -10), V(1.2, 3, -17)];
      const pajaro = ave();
      const mundos = centros.slice(1).map((p) => {
        const m = volumen({ radio: 1 });
        m.position.copy(p);
        return m;
      });
      // El filamento toca la superficie del mundo por el lado que mira al centro; no lo atraviesa.
      const puntos = centros.map((c, i) => (i === 0 ? c : c.clone().addScaledVector(c.clone().negate().normalize(), 0.97)));
      return {
        puntos,
        opciones: { vigores: [1, 1, 0.6] },
        objetos: [pajaro, ...mundos],
        rotulos: [['Gastro', V(-6.5, 2.8, -7)], ['Travel', V(6, 0.4, -10)], ['Operis', V(1.2, 4.4, -17)]],
        trayecto: (t) => V(0.1 * Math.sin(0.7 * t), 0.08 * Math.sin(1.1 * t), 0),
        estado: (p, t) => {
          // Suspendido y vivo: se mece con el tiempo aunque el progreso esté quieto.
          if (!movimientoReducido) pajaro.position.set(0.1 * Math.sin(0.7 * t), 0.08 * Math.sin(1.1 * t), 0);
          const q = suave(0, 1, p);
          return {
            camara: [V(mezcla(0.9, -1.3, q), mezcla(0.4, 1, q), mezcla(7.2, 9.8, q)), V(0, mezcla(0.5, 1.1, q), -6)],
            ajustes: { foco: mezcla(7.2, 12, q) },
            extra: {},
          };
        },
      };
    },
  },
};

const nombreEstudio = ESTUDIOS[url.get('estudio')] ? url.get('estudio') : 'sintesis';
const definicion = ESTUDIOS[nombreEstudio];

// ───────────────────────────── interfaz ─────────────────────────────

const el = (id) => document.getElementById(id);
if (url.get('limpio') === '1') for (const n of document.querySelectorAll('.capa, #rotulos')) n.hidden = true;
for (const [clave, e] of Object.entries(ESTUDIOS)) {
  const a = document.createElement('a');
  const destino = new URLSearchParams({ estudio: clave });
  if (calidad !== 'alto') destino.set('calidad', calidad);
  if (url.has('mr')) destino.set('mr', url.get('mr'));
  a.href = `?${destino}`;
  a.textContent = e.titulo;
  if (clave === nombreEstudio) a.setAttribute('aria-current', 'page');
  el('estudios').append(a);
}
el('leyenda').textContent = definicion.leyenda;

function avisar(texto) {
  el('aviso').textContent = texto;
  el('aviso').hidden = false;
  window.__medidas = { error: texto };
  window.__listo = true;
}

// ───────────────────────────── escena ─────────────────────────────

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: calidad !== 'bajo', powerPreference: 'high-performance' });
} catch (error) {
  avisar('Este navegador no pudo crear un contexto WebGL. Los estudios necesitan WebGL 2.');
}

if (renderer) {
  const TOPE_DPR = { alto: 2, medio: 1.5, bajo: 1 }[calidad];
  renderer.setClearColor(FONDO, 1);
  el('lienzo').append(renderer.domElement);

  const escena = new THREE.Scene();
  const camara = new THREE.PerspectiveCamera(35, 1, 0.1, 120);
  const montaje = definicion.montar();
  for (const o of montaje.objetos) escena.add(o);
  const rel = crearRelaciones({ THREE, puntos: montaje.puntos, calidad, semilla, movimientoReducido, ...montaje.opciones });
  escena.add(rel.grupo);

  const rotulos = (montaje.rotulos ?? []).map(([texto, punto]) => {
    const n = document.createElement('span');
    n.className = 'rotulo';
    n.textContent = texto;
    el('rotulos').append(n);
    return { n, punto };
  });

  let progreso = limitar(num('p', 0.6));
  let t = tFijo ?? 0;
  let pausado = false;
  let sucio = true;
  let ancho = 1;
  let alto = 1;
  let alejar = 1;

  function redimensionar() {
    ancho = Math.max(1, window.innerWidth);
    alto = Math.max(1, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, TOPE_DPR));
    renderer.setSize(ancho, alto, false);
    camara.aspect = ancho / alto;
    // En vertical se conserva el ancho de escena de un 16:10: primero abriendo el campo de visión
    // (hasta 64°) y, lo que falte, alejando la cámara de su punto de mira.
    const mitad = Math.tan(THREE.MathUtils.degToRad(35 / 2)) * 1.6;
    camara.fov = camara.aspect >= 1.6 ? 35 : Math.min(64, THREE.MathUtils.radToDeg(2 * Math.atan(mitad / camara.aspect)));
    alejar = Math.max(1, mitad / (Math.tan(THREE.MathUtils.degToRad(camara.fov / 2)) * camara.aspect));
    camara.updateProjectionMatrix();
    sucio = true;
  }
  window.addEventListener('resize', redimensionar);
  redimensionar();

  // Medición: tiempo de CPU de renderer.render (envío de órdenes; no es el coste de GPU).
  const tiempos = [];
  const proyectado = new THREE.Vector3();
  function dibujar() {
    const estado = montaje.estado(progreso, t);
    // Al alejar la cámara, foco y niebla se escalan con ella: la escena conserva su contraste.
    const niebla = deUrl.niebla ?? (estado.ajustes.niebla ?? PARAMETROS.niebla) / alejar;
    rel.ajustar({ ...estado.ajustes, foco: (estado.ajustes.foco ?? PARAMETROS.foco) * alejar, ...deUrl, niebla });
    uNieblaVolumen.value = niebla;
    camara.position.copy(estado.camara[1]).addScaledVector(estado.camara[0].clone().sub(estado.camara[1]), alejar);
    camara.lookAt(estado.camara[1]);
    rel.actualizar(t, progreso, estado.extra);
    const t0 = performance.now();
    renderer.render(escena, camara);
    tiempos.push(performance.now() - t0);
    if (tiempos.length > 180) tiempos.shift();
    for (const r of rotulos) {
      proyectado.copy(r.punto).project(camara);
      const visible = proyectado.z < 1 && Math.abs(proyectado.x) < 1.05 && Math.abs(proyectado.y) < 1.05;
      r.n.style.visibility = visible ? 'visible' : 'hidden';
      r.n.style.transform = `translate(${((proyectado.x + 1) / 2) * ancho}px, ${((1 - proyectado.y) / 2) * alto}px) translate(-50%, -50%)`;
    }
    sucio = false;
    publicarMedidas();
  }

  let ultimoTexto = 0;
  function publicarMedidas() {
    const orden = [...tiempos].sort((a, b) => a - b);
    const r2 = (x) => Math.round(x * 100) / 100;
    const info = renderer.info.render;
    const lienzo = renderer.getDrawingBufferSize(new THREE.Vector2());
    window.__medidas = {
      estudio: nombreEstudio,
      calidad,
      semilla,
      movimiento_reducido: movimientoReducido,
      tiempo_congelado: tFijo,
      progreso: r2(progreso),
      relaciones: rel.info(),
      cuadro_completo: { triangulos: info.triangles, puntos: info.points, llamadas: info.calls, nota: 'incluye los volúmenes de relleno' },
      lienzo: { ancho: lienzo.x, alto: lienzo.y, relacion_de_pixeles: renderer.getPixelRatio() },
      cpu_render_ms: orden.length
        ? { n: orden.length, media: r2(orden.reduce((a, b) => a + b, 0) / orden.length), p95: r2(orden[Math.min(orden.length - 1, Math.ceil(orden.length * 0.95) - 1)]) }
        : null,
      cpu_render_nota: 'performance.now() alrededor de renderer.render: envío de órdenes en CPU, no coste de GPU',
    };
    const ahora = performance.now();
    if (ahora - ultimoTexto > 500) {
      ultimoTexto = ahora;
      const m = window.__medidas;
      el('medidas').textContent = `${calidad} · relaciones: ${m.relaciones.triangulos} triángulos, ${m.relaciones.particulas} partículas, ${m.relaciones.llamadas} llamadas · cuadro: ${info.calls} llamadas${movimientoReducido ? ' · movimiento reducido: estado fijo' : ''}`;
    }
  }

  // Con el tiempo congelado, la estela se reconstruye recorriendo el segundo y medio anterior.
  if (tFijo !== null && montaje.trayecto && !movimientoReducido) {
    for (let k = 45; k >= 1; k--) rel.actualizar(tFijo - k / 30, progreso, { ave: montaje.trayecto(tFijo - k / 30) });
  }

  let anterior = null;
  function cuadro(ahora) {
    requestAnimationFrame(cuadro);
    const dt = anterior === null ? 0 : Math.min(0.1, (ahora - anterior) / 1000);
    anterior = ahora;
    const corre = !pausado && !movimientoReducido && tFijo === null;
    if (corre) t += dt;
    if (corre || sucio) dibujar();
  }

  // Progreso: el deslizador hace de scroll. Solo fija estado; nunca dispara una animación.
  const mando = el('c-progreso');
  function fijarProgreso(p) {
    progreso = limitar(p);
    mando.value = String(progreso);
    el('o-progreso').textContent = progreso.toFixed(2).replace('.', ',');
    sucio = true;
  }
  mando.addEventListener('input', () => fijarProgreso(parseFloat(mando.value)));
  renderer.domElement.addEventListener('wheel', (e) => {
    e.preventDefault();
    fijarProgreso(progreso + e.deltaY * 0.0006);
  }, { passive: false });
  fijarProgreso(progreso);

  const pausa = el('b-pausa');
  if (movimientoReducido || tFijo !== null) {
    pausa.disabled = true;
    pausa.textContent = movimientoReducido ? 'Movimiento reducido' : 'Tiempo congelado';
  } else {
    pausa.addEventListener('click', () => {
      pausado = !pausado;
      pausa.setAttribute('aria-pressed', String(pausado));
      pausa.textContent = pausado ? 'Reanudar' : 'Pausar';
    });
  }

  renderer.domElement.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    avisar('Se perdió el contexto WebGL. Recarga la página.');
  });

  window.__irA = (p) => {
    fijarProgreso(p);
    dibujar();
    return new Promise((resolver) => requestAnimationFrame(() => resolver()));
  };

  dibujar();
  requestAnimationFrame(cuadro);
  window.__listo = true;
}
