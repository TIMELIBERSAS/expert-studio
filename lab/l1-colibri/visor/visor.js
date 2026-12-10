// Visor 3D del laboratorio. Se importa de forma diferida desde principal.js.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { AJUSTES, APARIENCIAS, BLENDER_LACA, RECETAS, crearMaterial, leerMaterial, leerMaterialesGLB, sustitutoOpaco, traeApariencia, vestir } from './materiales.js';
import { crearEntorno } from './entorno.js';
import { montarLuzExperiencia } from './luz-experiencia.js';
import { exigirAutocontenido, soloMismoOrigen } from './glb-seguro.js';
import { estadisticas, medirImagen, memoriaJS, redondear } from './medicion.js';

const FONDO = '#0e1013';

/**
 * Niveles de calidad: qué cambia cada uno. `apariencia` vale para los trajes por piezas (n, laca,
 * nucleo): qué transmisión usan y si llevan capa transparente (MeshPhysicalMaterial) o el estándar.
 */
export const NIVELES = {
  alto: { rotulo: 'Alto', dpr: 2, nivel_modelo: 'heroe', antialias: true, transmision: true, escala_transmision: 1, apariencia: { transmision: 'barata', capa: true } },
  medio: { rotulo: 'Medio', dpr: 1.5, nivel_modelo: 'movil', antialias: true, transmision: true, escala_transmision: 0.5, apariencia: { transmision: 'barata', capa: true } },
  bajo: { rotulo: 'Bajo', dpr: 1, nivel_modelo: 'lejano', antialias: false, transmision: false, escala_transmision: 0.5, apariencia: { transmision: 'barata', capa: false } },
};
/** Barrido de la medición real: cada fila fuerza un nivel (y, si se indica, la transmisión). */
const BARRIDO = [
  { nombre: 'Alto + transmisión real', nivel: 'alto', transmision: 'real' },
  { nombre: 'Alto', nivel: 'alto', transmision: 'barata' },
  { nombre: 'Medio', nivel: 'medio', transmision: 'barata' },
  { nombre: 'Bajo', nivel: 'bajo', transmision: 'barata' },
];
const ORDEN = ['alto', 'medio', 'bajo'];
/** Si la media del tiempo de cuadro pasa de este umbral (≈ 40 cuadros por segundo) se baja un nivel. Juicio propio. */
const UMBRAL_MS = 25;
const VIGILANCIA = { descartar: 30, ventana: 120, ventanas_lentas: 2, pausa_ms: 500 };
/** Prueba: giro completo del modelo repartido por número de cuadro (no por tiempo), tras un calentamiento. */
const PRUEBA = { calentamiento: 30, cuadros: 180, tope_ms: 30000 };
const TONOS = {
  ninguno: THREE.NoToneMapping,
  aces: THREE.ACESFilmicToneMapping,
  agx: THREE.AgXToneMapping,
  neutral: THREE.NeutralToneMapping,
};
const FAMILIA_AUTOMATICA = 'B';
const VARIANTE_AUTOMATICA = 'laca';
/** Los trajes por piezas van sobre la malla V2: la segunda pasada (r2) donde exista y, si no, la primera. */
const FAMILIAS_DE_TRAJE = ['v2r2', 'v2'];
const esTraje = (clave) => Object.hasOwn(APARIENCIAS, clave);

const $ = (id) => document.getElementById(id);
const fmt = (x, d = 1) => (Number.isFinite(x) ? x.toLocaleString('es', { maximumFractionDigits: d }) : '—');

const E = {
  cfg: null,
  ctx: null,
  manifiesto: null,
  renderer: null,
  lienzo: null,
  antialias: null,
  controles: null,
  entorno: null,
  escuchas: null,
  escena: new THREE.Scene(),
  camara: new THREE.PerspectiveCamera(30, 1, 0.01, 100),
  objetivo: new THREE.Vector3(),
  raiz: new THREE.Group(),
  modelo: null,
  modeloForzado: null,
  fichaCarga: 0,
  material: { pedido: 'auto', resuelto: null, reconstruido: null, traje: null, sustitutos: new Map(), valores: structuredClone(RECETAS) },
  barriendo: false,
  calidad: { nivel: 'alto', forzada: false, motivo: '', descensos: [] },
  vista: 'inicio',
  encuadrado: false,
  giro: false,
  reducido: false,
  prueba: null,
  vigia: { n: 0, suma: 0, cuenta: 0, lentas: 0 },
  vivos: [],
  ultimoCpu: 0,
  tPrevio: null,
  tPanel: 0,
  detenido: false,
  medidas: {},
};
E.escena.add(E.raiz);

const decir = (texto) => { $('estado').textContent = texto; };

// ───────────────────────────── Modelos ─────────────────────────────

function modeloParaNivel(nivel) {
  const orden = [nivel, ...['heroe', 'movil', 'lejano'].filter((n) => n !== nivel)];
  if (esTraje(E.material.pedido)) {
    for (const n of orden) for (const familia of FAMILIAS_DE_TRAJE) {
      const elegido = E.manifiesto.modelos.find((m) => m.familia === familia && m.nivel === n && !m.variante && !m.draco);
      if (elegido) return elegido;
    }
  }
  const lista = E.manifiesto.modelos.filter((m) => m.familia === FAMILIA_AUTOMATICA && !m.draco);
  for (const n of orden) {
    const delNivel = lista.filter((m) => m.nivel === n);
    const elegido = delNivel.find((m) => m.variante === VARIANTE_AUTOMATICA) ?? delNivel.find((m) => !m.variante);
    if (elegido) return elegido;
  }
  return E.manifiesto.modelos[0];
}

function contarTriangulos(objeto) {
  let total = 0;
  let mallas = 0;
  objeto.traverse((o) => {
    if (!o.isMesh) return;
    mallas++;
    const g = o.geometry;
    const tri = (g.index ? g.index.count : g.attributes.position.count) / 3;
    total += tri * (o.isInstancedMesh ? o.count : 1);
  });
  return { triangulos: Math.round(total), mallas };
}

/** Libera material y texturas propias (nunca la del entorno, que pertenece al renderizador). */
function liberarMaterial(material) {
  for (const valor of Object.values(material)) {
    if (valor?.isTexture && valor !== E.entorno?.textura) valor.dispose();
  }
  material.dispose();
}

/** Libera geometrías, materiales, texturas y esqueletos (su textura de huesos) de un modelo. */
function liberarObjeto(objeto) {
  objeto.traverse((o) => {
    if (!o.isMesh) return;
    o.geometry.dispose();
    for (const m of [].concat(o.material)) liberarMaterial(m);
    if (o.isSkinnedMesh) o.skeleton?.dispose();
  });
}

/** Única puerta de entrada de un GLB: primero se exige que sea autocontenido, luego se analiza. */
async function analizarGlb(datos, base) {
  exigirAutocontenido(datos);
  return E.cargador.parseAsync(datos, base);
}

// ───────────────────────────── Película (animación horneada) ─────────────────────────────

/** Cámara con la que se dibuja: la del GLB en modo película, la del visor en el resto. */
const camaraActiva = () => E.pelicula?.camara ?? E.camara;

/** Prepara el mezclador con todos los clips del GLB; el tiempo lo fija el avance (0–1), no un reloj. */
function prepararPelicula(gltf) {
  E.pelicula = null;
  $('pelicula-caja').hidden = true;
  if (E.controles) E.controles.enabled = true;
  if (!gltf.animations.length) return;
  const mezclador = new THREE.AnimationMixer(gltf.scene);
  let huesos = 0;
  gltf.scene.traverse((o) => { if (o.isSkinnedMesh) huesos = Math.max(huesos, o.skeleton.bones.length); });
  E.pelicula = {
    mezclador,
    acciones: new Map(gltf.animations.map((c) => [c.name, mezclador.clipAction(c)])),
    duracion: 0,
    clip: null,
    clips: gltf.animations.map((c) => ({ nombre: c.name, duracion_s: redondear(c.duration, 3), pistas: c.tracks.length })),
    huesos,
    camara: gltf.cameras[0] ?? null,
    avance: 0,
    ultimoCpu: 0,
  };
  if (E.controles) E.controles.enabled = !E.pelicula.camara;
  // Con cámara horneada es una película: todos los clips a la vez. Sin ella (esqueleto), un clip cada vez.
  const sel = $('c-clip');
  sel.replaceChildren(new Option('Todas a la vez', ''), ...gltf.animations.map((c) => new Option(c.name, c.name)));
  const pedido = E.pelicula.acciones.has(E.cfg.clip) ? E.cfg.clip : null;
  elegirClip(pedido ?? (E.pelicula.camara ? '' : gltf.animations[0].name));
  $('pelicula-caja').hidden = false;
}

function elegirClip(nombre) {
  const P = E.pelicula;
  P.mezclador.stopAllAction();
  const elegidas = nombre ? [P.acciones.get(nombre)] : [...P.acciones.values()];
  for (const accion of elegidas) accion.play();
  P.clip = nombre || null;
  P.duracion = Math.max(...elegidas.map((a) => a.getClip().duration));
  $('c-clip').value = nombre;
  ponerAvance(E.cfg.avance);
}

function ponerAvance(avance) {
  const P = E.pelicula;
  if (!P) return;
  P.avance = THREE.MathUtils.clamp(avance, 0, 1);
  const a = performance.now();
  // Un pelo antes del final: con el bucle por defecto, el tiempo exacto de la duración volvería al principio.
  P.mezclador.setTime(Math.min(P.avance * P.duracion, P.duracion - 1e-4));
  P.ultimoCpu = performance.now() - a;
  $('c-avance').value = P.avance;
  $('o-avance').textContent = `${fmt(P.avance * 100, 1)} % · ${fmt(P.avance * P.duracion, 2)} s`;
}

function retirarModelo() {
  if (!E.modelo) return;
  if (E.pelicula) {
    E.pelicula.mezclador.stopAllAction();
    E.pelicula.mezclador.uncacheRoot(E.modelo.gltf.scene);
  }
  E.pelicula = null;
  E.material.traje?.liberar();
  E.material.traje = null;
  E.material.reconstruido?.dispose();
  E.material.reconstruido = null;
  for (const s of E.material.sustitutos.values()) s.dispose();
  E.material.sustitutos.clear();
  for (const [malla, original] of E.modelo.originales) malla.material = original;
  E.raiz.remove(E.modelo.gltf.scene);
  liberarObjeto(E.modelo.gltf.scene);
  E.modelo = null;
}

async function cargarModelo(entrada) {
  const ficha = ++E.fichaCarga;
  decir(`Cargando ${entrada.archivo}…`);
  const base = new URL('modelos/', location.href).href;
  const url = base + entrada.archivo;
  const t0 = performance.now();
  const respuesta = await fetch(url);
  if (!respuesta.ok) throw new Error(`No se pudo descargar ${entrada.archivo} (HTTP ${respuesta.status})`);
  const datos = await respuesta.arrayBuffer();
  const t1 = performance.now();
  const gltf = await analizarGlb(datos, base);
  const t2 = performance.now();
  if (ficha !== E.fichaCarga) { liberarObjeto(gltf.scene); return; }

  retirarModelo();
  const originales = new Map();
  gltf.scene.traverse((o) => { if (o.isMesh) originales.set(o, o.material); });
  // El giro se hace alrededor del centro de la caja; con giro 0 el modelo queda donde lo dejó el GLB.
  const centro = new THREE.Box3().setFromObject(gltf.scene).getCenter(new THREE.Vector3());
  E.raiz.position.copy(centro);
  gltf.scene.position.copy(centro).negate();
  E.raiz.add(gltf.scene);
  E.modelo = { entrada, gltf, json: gltf.parser.json, originales, ...contarTriangulos(gltf.scene) };

  aplicarMaterial();
  if (!E.encuadrado) { encuadrar(E.cfg.vista); E.encuadrado = true; }
  prepararPelicula(gltf);
  ajustarTamano();

  const r0 = performance.now();
  E.renderer.render(E.escena, camaraActiva());
  const r1 = performance.now();
  await new Promise(requestAnimationFrame);
  const t3 = performance.now();
  const recurso = performance.getEntriesByName(url).at(-1);
  E.medidas.carga = {
    archivo: entrada.archivo,
    bytes: datos.byteLength,
    descarga_ms: redondear(t1 - t0),
    analisis_ms: redondear(t2 - t1),
    primer_render_cpu_ms: redondear(r1 - r0),
    primer_cuadro_desde_carga_ms: redondear(t3 - t0),
    primer_cuadro_desde_navegacion_ms: redondear(t3),
    transferido_bytes: recurso?.transferSize ?? null,
    triangulos: E.modelo.triangulos,
    mallas: E.modelo.mallas,
    extensiones_gltf: E.modelo.json.extensionsUsed ?? [],
    notas: 'descarga = fetch + lectura del cuerpo; análisis = GLTFLoader.parseAsync (incluye Draco si lo hay); primer render = render() síncrono con compilación de sombreadores; primer cuadro = siguiente requestAnimationFrame.',
  };
  if (!E.medidas.primera_carga) E.medidas.primera_carga = { ...E.medidas.carga };
  decir(`${entrada.archivo} · calidad ${NIVELES[E.calidad.nivel].rotulo.toLowerCase()}`);
  pintarModelo();
  reiniciarVigia();
}

// ───────────────────────────── Material ─────────────────────────────

function aplicarMaterial() {
  if (!E.modelo) return;
  const M = E.material;
  let resuelto = M.pedido;
  if (resuelto === 'auto') resuelto = traeApariencia(E.modelo.json) ? 'glb' : 'laca-v1';
  M.traje?.liberar(); // devuelve los materiales originales a las mallas
  M.traje = null;
  M.reconstruido?.dispose();
  M.reconstruido = null;
  for (const s of M.sustitutos.values()) s.dispose();
  M.sustitutos.clear();
  const conTransmision = NIVELES[E.calidad.nivel].transmision;
  if (esTraje(resuelto)) {
    const A = NIVELES[E.calidad.nivel].apariencia;
    for (const [malla, original] of E.modelo.originales) malla.material = original; // vestir() lee los nombres originales
    M.traje = vestir(E.modelo.gltf.scene, resuelto, { transmision: E.cfg.transmision ?? A.transmision, capa: E.cfg.capa ?? A.capa });
  } else if (resuelto === 'glb') {
    for (const [malla, original] of E.modelo.originales) {
      let material = original;
      if (!conTransmision && original.transmission > 0) {
        if (!M.sustitutos.has(original)) M.sustitutos.set(original, sustitutoOpaco(original));
        material = M.sustitutos.get(original);
      }
      malla.material = material;
    }
  } else {
    M.reconstruido = crearMaterial(resuelto, M.valores[resuelto], { transmision: NIVELES[E.calidad.nivel].transmision });
    for (const malla of E.modelo.originales.keys()) malla.material = M.reconstruido;
  }
  M.resuelto = resuelto;
  pintarMaterial();
  reiniciarVigia();
}

/** Materiales distintos que hay ahora mismo en pantalla, en orden de aparición. */
const materialesActuales = () => {
  if (E.material.traje) return E.material.traje.materiales;
  const vistos = new Set();
  for (const malla of E.modelo?.originales.keys() ?? []) for (const m of [].concat(malla.material)) vistos.add(m);
  return [...vistos];
};

// ───────────────────────────── Luz, color y vista ─────────────────────────────

function aplicarLuz() {
  const c = E.cfg;
  if (!E.entorno || E.entorno.clave !== c.entorno) {
    E.entorno?.liberar();
    if (c.entorno === 'experiencia') {
      // La misma función que importará el prototipo del sitio; el visor conserva sus propios controles de tono.
      const luz = montarLuzExperiencia(E.renderer, E.escena, { intensidad: c.luz, giro: THREE.MathUtils.degToRad(c.giro_luz), fondo: false, tono: false });
      E.entorno = { clave: 'experiencia', textura: luz.entorno, fondo: luz.fondo, liberar: luz.liberar };
    } else {
      E.escena.environmentRotation.set(0, 0, 0);
      E.entorno = { ...crearEntorno(E.renderer, c.entorno), fondo: FONDO };
    }
  }
  E.escena.environment = E.entorno.textura;
  E.escena.environmentIntensity = c.luz;
  if (c.fondo) {
    E.escena.background = E.entorno.textura;
    E.escena.backgroundBlurriness = 0.35;
    E.escena.backgroundIntensity = c.luz;
  } else {
    E.escena.background = new THREE.Color(E.entorno.fondo);
  }
  $('lienzo-marco').style.background = E.entorno.fondo;
  E.renderer.toneMapping = TONOS[c.tono];
  E.renderer.toneMappingExposure = c.exposicion;
  reiniciarVigia();
}

function ajustarTamano() {
  if (!E.renderer) return;
  const marco = $('lienzo-marco');
  const ancho = Math.max(1, marco.clientWidth);
  const alto = Math.max(1, marco.clientHeight);
  E.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, NIVELES[E.calidad.nivel].dpr));
  E.renderer.setSize(ancho, alto, false);
  E.camara.aspect = ancho / alto;
  if (E.vista === 'heroe') E.camara.fov = fovHeroe(E.camara.aspect);
  E.camara.updateProjectionMatrix();
  const delGlb = E.pelicula?.camara;
  if (delGlb?.isPerspectiveCamera) {
    // La cámara del GLB conserva su campo de visión vertical; solo se adapta la proporción al lienzo.
    delGlb.aspect = ancho / alto;
    delGlb.updateProjectionMatrix();
  }
}

// Cámara del plano héroe de Blender (malla_comun.camara_heroe, 16:9): lente de 56 mm sobre sensor
// de 36 mm, guiñada de 20°, a 9 unidades, con el objeto escalado ×3,2. Aquí el modelo no se
// escala, así que se dividen las posiciones entre 3,2. El sensor de Blender se ajusta al lado mayor.
function fovHeroe(aspecto) {
  const mitad = Math.atan(18 / 56);
  return THREE.MathUtils.radToDeg(2 * (aspecto >= 1 ? Math.atan(Math.tan(mitad) / aspecto) : mitad));
}

const DIRECCION_HEROE = (() => {
  const a = THREE.MathUtils.degToRad(20);
  // Blender (x, y, z) → Three.js (x, z, −y)
  return {
    hacia: new THREE.Vector3(Math.sin(a), 0.06, Math.cos(a)),
    derecha: new THREE.Vector3(Math.cos(a), 0, -Math.sin(a)),
  };
})();

function encuadrar(vista) {
  E.vista = vista;
  const caja = new THREE.Box3().setFromObject(E.raiz);
  const esfera = caja.getBoundingSphere(new THREE.Sphere());
  const aspecto = E.camara.aspect;
  let distancia;
  if (vista === 'heroe') {
    const k = 1 / 3.2;
    E.objetivo.copy(DIRECCION_HEROE.derecha).multiplyScalar(k);
    E.camara.position.copy(DIRECCION_HEROE.hacia).multiplyScalar(9 * k).add(E.objetivo);
    E.camara.fov = fovHeroe(aspecto);
    distancia = E.camara.position.distanceTo(E.objetivo);
  } else {
    E.camara.fov = 30;
    const vertical = THREE.MathUtils.degToRad(30);
    const horizontal = 2 * Math.atan(Math.tan(vertical / 2) * aspecto);
    distancia = (esfera.radius / Math.sin(Math.min(vertical, horizontal) / 2)) * 1.02 * E.cfg.distancia;
    E.objetivo.copy(esfera.center);
    E.objetivo.y += E.cfg.objetivo_y; // para acercarse a una pieza (p. ej. el tentáculo)
    const hacia =DIRECCION_HEROE.hacia.clone().normalize();
    if (E.cfg.azimut !== null) {
      // Azimut 0° = cámara lateral (+Z), 90° = de frente al pico (+X), 270° = por detrás.
      const a = THREE.MathUtils.degToRad(E.cfg.azimut);
      const h = THREE.MathUtils.degToRad(E.cfg.elevacion);
      hacia.set(Math.sin(a) * Math.cos(h), Math.sin(h), Math.cos(a) * Math.cos(h));
    }
    E.camara.position.copy(hacia).multiplyScalar(distancia).add(E.objetivo);
  }
  E.camara.near = distancia / 100;
  E.camara.far = distancia * 100;
  E.camara.updateProjectionMatrix();
  E.raiz.rotation.y = 0;
  if (E.controles) {
    E.controles.target.copy(E.objetivo);
    E.controles.minDistance = esfera.radius * 0.4;
    E.controles.maxDistance = esfera.radius * 14;
    E.controles.update();
  }
}

function acercar(factor) {
  const c = E.controles;
  const brazo = E.camara.position.clone().sub(c.target);
  brazo.setLength(THREE.MathUtils.clamp(brazo.length() * factor, c.minDistance, c.maxDistance));
  E.camara.position.copy(c.target).add(brazo);
  c.update();
}

function moverVista(accion) {
  if (!E.controles) return;
  if (E.pelicula?.camara) {
    // Con la cámara del GLB no se orbita: izquierda y derecha recorren la película.
    if (accion === 'izq') ponerAvance(E.pelicula.avance - 0.01);
    if (accion === 'der') ponerAvance(E.pelicula.avance + 0.01);
    if (accion === 'inicio') ponerAvance(0);
    return;
  }
  const paso = THREE.MathUtils.degToRad(6);
  switch (accion) {
    case 'izq': E.controles.rotateLeft(paso); break;
    case 'der': E.controles.rotateLeft(-paso); break;
    case 'arriba': E.controles.rotateUp(paso); break;
    case 'abajo': E.controles.rotateUp(-paso); break;
    case 'acercar': acercar(1 / 1.15); break;
    case 'alejar': acercar(1.15); break;
    case 'inicio': encuadrar('inicio'); ajustarTamano(); break;
    case 'heroe': encuadrar('heroe'); break;
    default:
  }
}

const TECLAS = {
  ArrowLeft: 'izq', ArrowRight: 'der', ArrowUp: 'arriba', ArrowDown: 'abajo',
  '+': 'acercar', '=': 'acercar', '-': 'alejar', Home: 'inicio',
};

function alPulsarTecla(evento) {
  const accion = TECLAS[evento.key];
  if (!accion || evento.ctrlKey || evento.metaKey || evento.altKey) return;
  evento.preventDefault();
  moverVista(accion);
}

// ───────────────────────────── Renderizador y calidad ─────────────────────────────

function destruirRenderer() {
  if (!E.renderer) return;
  E.escuchas.abort();
  E.objetivo.copy(E.controles.target);
  E.controles.dispose();
  E.entorno?.liberar();
  E.entorno = null;
  E.escena.environment = null;
  E.escena.background = null;
  E.renderer.dispose();
  E.renderer.forceContextLoss();
  E.renderer = null;
  E.controles = null;
}

/** El antialias es un atributo del contexto WebGL: cambiarlo obliga a crear lienzo y renderizador nuevos. */
function crearRenderer() {
  const conFoco = document.activeElement === E.lienzo;
  const minimo = E.controles?.minDistance;
  const maximo = E.controles?.maxDistance;
  destruirRenderer();
  const antialias = NIVELES[E.calidad.nivel].antialias;
  const lienzo = document.createElement('canvas');
  lienzo.id = 'lienzo';
  lienzo.tabIndex = 0;
  lienzo.setAttribute('role', 'application');
  lienzo.setAttribute('aria-label', 'Visor 3D del colibrí');
  lienzo.setAttribute('aria-describedby', 'ayuda-lienzo');
  $('lienzo-marco').replaceChildren(lienzo);

  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias, alpha: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  E.escuchas = new AbortController();
  const { signal } = E.escuchas;
  lienzo.addEventListener('webglcontextlost', (e) => { e.preventDefault(); alPerderContexto(); }, { signal });
  lienzo.addEventListener('keydown', alPulsarTecla, { signal });

  E.renderer = renderer;
  E.lienzo = lienzo;
  E.antialias = antialias;
  E.controles = new OrbitControls(E.camara, lienzo);
  E.controles.enableDamping = false; // sin inercia: no hay movimiento que el usuario no haya pedido
  E.controles.enablePan = false;
  E.controles.target.copy(E.objetivo);
  if (minimo) { E.controles.minDistance = minimo; E.controles.maxDistance = maximo; }
  E.controles.update();
  aplicarLuz();
  ajustarTamano();
  if (conFoco) lienzo.focus();
}

function alPerderContexto() {
  E.detenido = true;
  E.ctx.mostrarEstatico('Se perdió el contexto gráfico; se muestra una imagen fija. Recarga la página para volver al visor 3D.');
  E.medidas.contexto_perdido = true;
  publicar();
}

function calidadInicial() {
  if (E.cfg.calidad) return { nivel: E.cfg.calidad, forzada: true, motivo: 'forzada con ?calidad=' };
  if (E.ctx.webgl.software) return { nivel: 'bajo', forzada: false, motivo: 'el navegador dibuja por software' };
  const nucleos = navigator.hardwareConcurrency ?? null;
  const memoria = navigator.deviceMemory ?? null;
  const tactilPequena = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600;
  if (tactilPequena) return { nivel: 'medio', forzada: false, motivo: 'pantalla táctil pequeña' };
  if (memoria !== null && memoria <= 4) return { nivel: 'medio', forzada: false, motivo: `memoria del dispositivo ≤ ${memoria} GB` };
  if (nucleos !== null && nucleos <= 4) return { nivel: 'medio', forzada: false, motivo: `${nucleos} núcleos lógicos` };
  return { nivel: 'alto', forzada: false, motivo: 'equipo con GPU y pantalla de escritorio' };
}

async function aplicarCalidad(nivel) {
  E.calidad.nivel = nivel;
  const N = NIVELES[nivel];
  if (!E.renderer || E.antialias !== N.antialias) crearRenderer();
  E.renderer.transmissionResolutionScale = N.escala_transmision;
  ajustarTamano();
  const entrada = E.modeloForzado ?? modeloParaNivel(N.nivel_modelo);
  if (!E.modelo || E.modelo.entrada.archivo !== entrada.archivo) await cargarModelo(entrada);
  else aplicarMaterial();
  pintarCalidad();
  reiniciarVigia();
}

function reiniciarVigia() {
  E.vigia = { n: 0, suma: 0, cuenta: 0, lentas: 0 };
}

async function bajarCalidad(media, origen) {
  const i = ORDEN.indexOf(E.calidad.nivel);
  if (i >= ORDEN.length - 1) return false;
  E.calidad.descensos.push({
    de: ORDEN[i], a: ORDEN[i + 1], media_cuadro_ms: redondear(media), umbral_ms: UMBRAL_MS, origen,
    en_ms: redondear(performance.now()),
  });
  await aplicarCalidad(ORDEN[i + 1]);
  return true;
}

/** Vigilancia en uso normal: dos ventanas seguidas por encima del umbral bajan un nivel. */
function vigilar(dt) {
  if (E.calidad.forzada || E.cfg.auto || E.barriendo || dt > VIGILANCIA.pausa_ms) return;
  const V = E.vigia;
  if (++V.n <= VIGILANCIA.descartar) return;
  V.suma += dt;
  if (++V.cuenta < VIGILANCIA.ventana) return;
  const media = V.suma / V.cuenta;
  V.suma = 0;
  V.cuenta = 0;
  V.lentas = media > UMBRAL_MS ? V.lentas + 1 : 0;
  if (V.lentas >= VIGILANCIA.ventanas_lentas) {
    V.lentas = 0;
    bajarCalidad(media, 'vigilancia').catch(alFallar);
  }
}

// ───────────────────────────── Bucle y prueba ─────────────────────────────

function infoRenderer() {
  const i = E.renderer.info;
  return {
    llamadas_de_dibujo: i.render.calls,
    triangulos: i.render.triangles,
    geometrias: i.memory.geometries,
    texturas: i.memory.textures,
    programas: i.programs?.length ?? null,
  };
}

function infoLienzo() {
  return {
    ancho_px: E.lienzo.width,
    alto_px: E.lienzo.height,
    ancho_css: E.lienzo.clientWidth,
    alto_css: E.lienzo.clientHeight,
    relacion_pixeles_usada: E.renderer.getPixelRatio(),
    relacion_pixeles_dispositivo: window.devicePixelRatio,
    antialias: E.antialias,
  };
}

function cuadro(t) {
  if (E.detenido) return;
  requestAnimationFrame(cuadro);
  if (!E.renderer || !E.modelo) return;
  const dt = E.tPrevio === null ? null : t - E.tPrevio;
  E.tPrevio = t;
  const P = E.prueba;
  if (P && E.pelicula) {
    // Prueba en modo película: el avance recorre 0→1 por número de cuadro (salvo movimiento reducido).
    if (P.giro) {
      ponerAvance(Math.min(1, P.i / (PRUEBA.calentamiento + PRUEBA.cuadros - 1)));
      P.mezclador.push(E.pelicula.ultimoCpu);
    }
  } else if (P) {
    if (P.giro) E.raiz.rotation.y = P.angulo0 + 2 * Math.PI * (P.i / PRUEBA.cuadros);
  } else if (E.giro && !E.reducido && !E.pelicula && dt !== null) {
    E.raiz.rotation.y += Math.min(dt, 100) * 0.0004;
  }
  const a = performance.now();
  E.renderer.render(E.escena, camaraActiva());
  E.ultimoCpu = performance.now() - a;
  if (dt === null) return;
  E.vivos.push(dt);
  if (E.vivos.length > 60) E.vivos.shift();
  if (P) pasoPrueba(P, dt, E.ultimoCpu);
  else vigilar(dt);
  if (t - E.tPanel > 500) { E.tPanel = t; pintarMedidas(); }
}

function pasoPrueba(P, dt, cpu) {
  if (P.i >= PRUEBA.calentamiento) { P.dts.push(dt); P.cpu.push(cpu); }
  P.i++;
  const agotado = performance.now() - P.inicio > PRUEBA.tope_ms;
  if (P.dts.length < PRUEBA.cuadros && !agotado) return;
  E.prueba = null;
  E.raiz.rotation.y = P.angulo0;
  const cuadros = estadisticas(P.dts);
  P.resolver({
    calidad: E.calidad.nivel,
    modelo: E.modelo.entrada.archivo,
    material: E.material.resuelto,
    apariencia: infoTraje(),
    giro: P.giro,
    cuadros_medidos: P.dts.length,
    cuadros_previstos: PRUEBA.cuadros,
    cuadros_de_calentamiento: PRUEBA.calentamiento,
    ventana_completa: P.dts.length >= PRUEBA.cuadros,
    duracion_ms: redondear(performance.now() - P.inicio),
    cuadros_por_segundo: cuadros.media ? redondear(1000 / cuadros.media, 1) : null,
    cuadro_ms: cuadros,
    render_cpu_ms: estadisticas(P.cpu),
    pelicula: E.pelicula ? {
      duracion_s: redondear(E.pelicula.duracion, 3),
      clip: E.pelicula.clip ?? 'todas a la vez',
      huesos: E.pelicula.huesos,
      clips: E.pelicula.clips,
      camara_del_glb: Boolean(E.pelicula.camara),
      mezclador_cpu_ms: estadisticas(P.dts.length ? P.mezclador.slice(-P.dts.length) : []),
      nota: 'El avance recorre 0→1 por número de cuadro; mezclador_cpu_ms = duración de AnimationMixer.setTime() por cuadro.',
    } : null,
    renderer_info: infoRenderer(),
    lienzo: infoLienzo(),
    memoria_js: memoriaJS(),
    metodo: P.giro
      ? 'Giro completo del modelo repartido por número de cuadro; cuadro_ms = diferencia entre marcas de requestAnimationFrame (limitada por el refresco de pantalla); render_cpu_ms = duración de render() en el hilo principal, sin esperar a la GPU.'
      : 'Movimiento reducido: sin giro, pose fija dibujada en cada cuadro; mismas definiciones.',
  });
}

function infoTraje() {
  const T = E.material.traje;
  return T ? {
    clave: T.clave, transmision: T.transmision, capa: T.capa, materiales: T.materiales.map((m) => m.name),
    nucleos_generados: T.nucleos.length, nucleo_ms: T.nucleo_ms, vertices_de_union: T.vertices_de_union,
  } : null;
}

/** Color del fondo que hay ahora detrás del colibrí (para medir la imagen). */
const fondoActual = () => E.entorno?.fondo ?? FONDO;

const unaPrueba = () => new Promise((resolver) => {
  E.prueba = {
    i: 0, dts: [], cpu: [], mezclador: [], inicio: performance.now(), giro: !E.reducido,
    angulo0: E.raiz.rotation.y, resolver,
  };
});

let pruebaEnCurso = false;
/** Ejecuta la prueba; si la calidad no está forzada y la media supera el umbral, baja un nivel y repite. */
async function ejecutarPrueba() {
  if (pruebaEnCurso) return;
  pruebaEnCurso = true;
  $('b-prueba').disabled = true;
  try {
    if (E.cfg.imagen) E.medidas.imagen = medirImagen(E.renderer, E.escena, camaraActiva(), fondoActual());
    const pruebas = [];
    for (;;) {
      decir(`Midiendo · calidad ${NIVELES[E.calidad.nivel].rotulo.toLowerCase()}…`);
      const r = await unaPrueba();
      pruebas.push(r);
      const lenta = (r.cuadro_ms.media ?? Infinity) > UMBRAL_MS;
      if (E.calidad.forzada || !lenta) break;
      if (!(await bajarCalidad(r.cuadro_ms.media ?? Infinity, 'prueba'))) break;
    }
    E.medidas.prueba = pruebas.at(-1);
    E.medidas.pruebas_previas = pruebas.slice(0, -1);
    decir(`${E.modelo.entrada.archivo} · calidad ${NIVELES[E.calidad.nivel].rotulo.toLowerCase()} · medido`);
    publicar();
    $('medidas-json').value = JSON.stringify(window.__medidas, null, 1);
    pintarMedidas();
    pintarResultado();
  } finally {
    pruebaEnCurso = false;
    $('b-prueba').disabled = false;
  }
}

/**
 * Barrido: mide cada fila de BARRIDO con el nivel forzado, una detrás de otra, y deja la calidad
 * como estaba. Es lo que se quiere de un equipo real: qué cuesta cada nivel en ese equipo.
 */
async function ejecutarBarrido() {
  if (pruebaEnCurso) return;
  pruebaEnCurso = true;
  E.barriendo = true;
  $('b-prueba').disabled = true;
  $('b-barrido').disabled = true;
  const previo = { calidad: { ...E.calidad }, transmision: E.cfg.transmision };
  try {
    const filas = [];
    for (const fila of BARRIDO) {
      if (fila.transmision === 'real' && !esTraje(E.material.pedido)) continue;
      decir(`Barrido · ${fila.nombre}…`);
      E.cfg.transmision = fila.transmision;
      await aplicarCalidad(fila.nivel);
      await new Promise(requestAnimationFrame);
      filas.push({ nombre: fila.nombre, ...(await unaPrueba()) });
      E.medidas.barrido = filas;
      publicar();
      pintarResultado();
    }
  } finally {
    E.cfg.transmision = previo.transmision;
    Object.assign(E.calidad, previo.calidad);
    await aplicarCalidad(E.calidad.nivel);
    E.barriendo = false;
    pruebaEnCurso = false;
    $('b-prueba').disabled = false;
    $('b-barrido').disabled = false;
    decir(`${E.modelo.entrada.archivo} · calidad ${NIVELES[E.calidad.nivel].rotulo.toLowerCase()} · barrido medido`);
    publicar();
    $('medidas-json').value = JSON.stringify(window.__medidas, null, 1);
    pintarResultado();
  }
}

/** Tarjeta de resultado: lo mínimo para leerlo en la pantalla de un teléfono y copiarlo. */
function pintarResultado() {
  const caja = $('resultado');
  const p = E.medidas.prueba;
  if (!E.cfg.tarjeta || (!p && !E.medidas.barrido)) return;
  const w = E.ctx.webgl;
  const filas = [['Equipo (WebGL)', w.renderizador]];
  if (p) {
    filas.push(['Calidad', `${NIVELES[p.calidad].rotulo}${E.calidad.forzada ? ' (forzada)' : ''}${E.calidad.descensos.length ? ` tras ${E.calidad.descensos.length} descenso(s)` : ''}`]);
    filas.push(['Cuadros por segundo', fmt(p.cuadros_por_segundo)]);
    filas.push(['Cuadro', `${fmt(p.cuadro_ms.media)} ms de media · ${fmt(p.cuadro_ms.p95)} ms p95`]);
    filas.push(['Lienzo', `${p.lienzo.ancho_px} × ${p.lienzo.alto_px} px (×${fmt(p.lienzo.relacion_pixeles_usada, 2)})`]);
    filas.push(['Modelo', `${p.modelo} · ${fmt(p.renderer_info.triangulos, 0)} tri`]);
    if (p.apariencia) filas.push(['Material', `${p.apariencia.clave} · transmisión ${p.apariencia.transmision} · ${p.apariencia.capa ? 'con' : 'sin'} capa`]);
    if (!p.ventana_completa) filas.push(['Aviso', 'La prueba se cortó por tiempo: ventana incompleta']);
  }
  if (w.software) filas.push(['Aviso', 'Dibujado por software: no vale como equipo real']);
  $('resultado-lista').replaceChildren(...filas.flatMap(([rotulo, valor]) => {
    const dt = document.createElement('dt');
    dt.textContent = rotulo;
    const dd = document.createElement('dd');
    dd.textContent = valor;
    return [dt, dd];
  }));
  const tabla = $('resultado-barrido');
  const b = E.medidas.barrido;
  tabla.hidden = !b?.length;
  if (b?.length) {
    const cuerpo = document.createElement('tbody');
    for (const f of b) cuerpo.append(filaDeTabla([[f.nombre], [fmt(f.cuadros_por_segundo)], [`${fmt(f.cuadro_ms.media)} / ${fmt(f.cuadro_ms.p95)}`], [fmt(f.render_cpu_ms.media, 2)]]));
    const cabeza = document.createElement('thead');
    cabeza.append(filaDeTabla([['Nivel'], ['c/s'], ['Cuadro ms (media / p95)'], ['render() ms']], 'th'));
    tabla.replaceChildren(cabeza, cuerpo);
  }
  caja.hidden = false;
}

/** Envía las medidas al servidor de medición (solo con ?enviar=1 y `medir.mjs --servir`). */
async function enviarMedidas() {
  publicar();
  const estado = $('resultado-estado');
  try {
    const r = await fetch('resultado', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(window.__medidas) });
    const datos = await r.json().catch(() => ({}));
    estado.textContent = r.ok ? `Guardado en el equipo: ${datos.archivo}` : `El servidor no guardó el resultado (HTTP ${r.status}). Usa «Copiar resultado».`;
  } catch {
    estado.textContent = 'No se pudo enviar el resultado. Usa «Copiar resultado».';
  }
}

function publicar() {
  const c = E.cfg;
  window.__medidas = JSON.parse(JSON.stringify({
    encargo: 'ES-0026',
    modo: '3d',
    tomado: new Date().toISOString(),
    url: location.search,
    three: THREE.REVISION,
    webgl: E.ctx.webgl,
    advertencia: E.ctx.webgl.software
      ? 'WebGL por software (SwiftShader/llvmpipe): estas cifras no representan un equipo real.'
      : null,
    navegador: {
      agente: navigator.userAgent,
      nucleos_logicos: navigator.hardwareConcurrency ?? null,
      memoria_dispositivo_gb: navigator.deviceMemory ?? null,
      automatizado: navigator.webdriver === true,
      pantalla: [screen.width, screen.height],
      movimiento_reducido: E.reducido,
    },
    pagina: {
      pintura: E.ctx.pintura,
      importacion_3d_inicio_ms: redondear(E.ctx.importacion_inicio_ms),
      nota: 'El 3D se importa después del primer cuadro pintado; compara first-contentful-paint con importacion_3d_inicio_ms.',
    },
    configuracion: {
      modelo: E.modelo?.entrada.archivo ?? null,
      modelo_forzado: Boolean(E.modeloForzado),
      material_pedido: E.material.pedido,
      material: E.material.resuelto,
      apariencia: infoTraje(),
      camara: { azimut_grados: c.azimut, elevacion_grados: c.elevacion, distancia: c.distancia },
      entorno: c.entorno,
      mapeo_de_tonos: c.tono,
      exposicion: c.exposicion,
      intensidad_entorno: c.luz,
      fondo_entorno: c.fondo,
      vista: E.vista,
      espacio_de_salida: E.renderer?.outputColorSpace ?? null,
    },
    calidad: {
      nivel: E.calidad.nivel,
      forzada: E.calidad.forzada,
      motivo: E.calidad.motivo,
      ajustes: NIVELES[E.calidad.nivel],
      transmision_activa: NIVELES[E.calidad.nivel].transmision,
      umbral_descenso_ms: UMBRAL_MS,
      descensos: E.calidad.descensos,
    },
    materiales_glb: E.modelo ? leerMaterialesGLB(E.modelo.json) : null,
    materiales_three: materialesActuales().map(leerMaterial),
    lienzo: E.renderer ? infoLienzo() : null,
    renderer_info: E.renderer ? infoRenderer() : null,
    memoria_js: memoriaJS(),
    ...E.medidas,
  }));
}

// ───────────────────────────── Interfaz ─────────────────────────────

function rotuloModelo(m) {
  const partes = [m.familia ? `${m.familia} · ${m.nivel}` : m.archivo.replace(/\.glb$/, '')];
  if (m.variante) partes.push(m.variante.replaceAll('_', ' '));
  if (m.draco) partes.push('Draco');
  const datos = [];
  if (m.bytes) datos.push(`${fmt(m.bytes / 1024, 0)} kB`);
  if (m.triangulos) datos.push(`${fmt(m.triangulos, 0)} tri`);
  return `${partes.join(' · ')}${datos.length ? ` (${datos.join(', ')})` : ''}`;
}

function pintarModelo() {
  const sel = $('c-modelo');
  sel.value = E.modeloForzado ? E.modeloForzado.archivo : '';
  const m = E.modelo;
  $('modelo-nota').textContent = m
    ? `En pantalla: ${m.entrada.archivo} · ${fmt(m.triangulos, 0)} triángulos en ${m.mallas} mallas${E.modeloForzado ? '' : ' (elegido por la calidad)'}.`
    : '';
}

function pintarCalidad() {
  const C = E.calidad;
  const N = NIVELES[C.nivel];
  $('c-calidad').value = C.forzada ? C.nivel : 'auto';
  const bajadas = C.descensos.length ? ` Descensos: ${C.descensos.map((d) => `${d.de}→${d.a} (${fmt(d.media_cuadro_ms)} ms)`).join(', ')}.` : '';
  $('calidad-nota').textContent = `${N.rotulo}: píxeles ×${fmt(Math.min(window.devicePixelRatio || 1, N.dpr), 2)} (tope ${fmt(N.dpr)}), modelo «${N.nivel_modelo}», antialias ${N.antialias ? 'sí' : 'no'}, transmisión ${N.transmision ? 'sí' : 'no'}. ${C.forzada ? 'Forzada' : 'Automática'}: ${C.motivo}.${bajadas}`;
}

const FILAS_MATERIAL = [
  ['Nombre', 'nombre'], ['Color base', 'color'], ['Rugosidad', 'roughness'], ['Metal', 'metalness'],
  ['Capa (clearcoat)', 'clearcoat'], ['Rugosidad de capa', 'clearcoatRoughness'], ['IOR', 'ior'],
  ['Transmisión', 'transmission'], ['Espesor', 'thickness'], ['Dist. de atenuación', 'attenuationDistance'],
  ['Color de atenuación', 'attenuationColor'], ['Dos caras', 'doubleSided'],
];

function textoValor(v, ausente) {
  if (v === undefined || v === null) return ausente;
  if (typeof v === 'boolean') return v ? 'sí' : 'no';
  if (typeof v === 'number') return fmt(v, 3);
  return String(v);
}

const iguales = (a, b) => (typeof a === 'number' && typeof b === 'number' ? Math.abs(a - b) < 5e-3 : a === b);

function filaDeTabla(celdas, tipo = 'td') {
  const tr = document.createElement('tr');
  for (const [texto, clase] of celdas) {
    const celda = document.createElement(tipo);
    celda.textContent = texto;
    if (tipo === 'th') celda.scope = 'col';
    if (clase) celda.className = clase;
    tr.append(celda);
  }
  return tr;
}

/** Una tabla por material: lo escrito en el GLB, lo que queda en Three.js y, si se conoce, el origen de Blender. */
function tablaDeMaterial(glb, actual, conBlender) {
  const tabla = document.createElement('table');
  const titulo = document.createElement('caption');
  titulo.textContent = actual?.nombre ?? glb?.nombre ?? 'material';
  const cabeza = document.createElement('thead');
  cabeza.append(filaDeTabla([['Propiedad'], ['GLB (JSON)'], ['Three.js'], ...(conBlender ? [['Blender, 1.ª ronda']] : [])], 'th'));
  const cuerpo = document.createElement('tbody');
  for (const [rotulo, clave] of FILAS_MATERIAL) {
    const b = conBlender && clave !== 'nombre' ? BLENDER_LACA[clave] : undefined;
    const difiere = b !== undefined && actual?.[clave] !== undefined && !iguales(actual[clave], b);
    cuerpo.append(filaDeTabla([
      [rotulo],
      [glb ? textoValor(glb[clave], 'no escrito') : '—'],
      [textoValor(actual?.[clave], '—'), difiere ? 'dif' : ''],
      ...(conBlender ? [[textoValor(b, '—')]] : []),
    ]));
  }
  tabla.append(titulo, cabeza, cuerpo);
  return tabla;
}

function pintarMaterial() {
  const M = E.material;
  const delGlb = leerMaterialesGLB(E.modelo.json);
  const actuales = materialesActuales().map(leerMaterial);
  const tablas = [];
  let hayBlender = false;
  if (M.traje) {
    for (const actual of actuales) tablas.push(tablaDeMaterial(null, actual, false));
  } else if (M.resuelto === 'glb') {
    // Cada material en pantalla se empareja por nombre con el del JSON (el sustituto opaco conserva el nombre con sufijo).
    for (const actual of actuales) {
      const glb = delGlb.find((g) => g.nombre === actual.nombre.replace(/-opaco$/, ''));
      const conBlender = glb?.nombre === 'laca-azul-tinta';
      hayBlender ||= conBlender;
      tablas.push(tablaDeMaterial(glb, actual, conBlender));
    }
  } else {
    hayBlender = M.resuelto === 'laca-v1';
    tablas.push(tablaDeMaterial(null, actuales[0], hayBlender));
  }
  $('material-tablas').replaceChildren(...tablas);

  $('c-material').value = M.pedido;
  const notas = [];
  if (M.traje) {
    const T = M.traje;
    notas.push(`${APARIENCIAS[T.clave].rotulo}: un material por pieza. Transmisión ${T.transmision === 'real' ? `real (piel de cristal y ${T.nucleos.length} núcleo generado en ${fmt(T.nucleo_ms)} ms)` : 'sustituida (sin pase extra)'}; ${T.capa ? 'con' : 'sin'} capa transparente.`);
    if (T.vertices_de_union !== null) notas.push(T.vertices_de_union ? `Unión cuerpo–tentáculo fundida sobre ${T.vertices_de_union} vértices compartidos.` : 'El tentáculo no comparte vértices con el cuerpo: la unión queda como corte.');
  }
  if (M.pedido === 'auto') notas.push(M.resuelto === 'glb' ? 'El GLB trae apariencia propia: se muestra tal cual.' : 'El GLB solo trae el gris del modelado: se muestra la laca reconstruida.');
  if (M.resuelto === 'glb' && delGlb.length > 1) notas.push(`El GLB tiene ${delGlb.length} materiales: una tabla por cada uno en uso.`);
  if (actuales.some((a) => a.sustituto_opaco)) notas.push('La calidad actual apaga la transmisión: se muestra un sustituto opaco.');
  if (hayBlender) notas.push('En ámbar, lo que en Three.js difiere del origen de Blender (laca de la primera ronda).');
  $('material-nota').textContent = notas.join(' ');
  pintarAjustes();
}

function pintarAjustes() {
  const caja = $('material-ajustes');
  const clave = E.material.resuelto;
  if (clave === 'glb' || esTraje(clave)) { caja.replaceChildren(); caja.dataset.clave = ''; return; }
  if (caja.dataset.clave === clave) return; // los controles ya son los de este material
  caja.dataset.clave = clave;
  caja.replaceChildren();
  const valores = E.material.valores[clave];
  for (const [prop, rotulo, tipo, min, max, paso] of AJUSTES) {
    const id = `a-${prop}`;
    const etiqueta = document.createElement('label');
    etiqueta.htmlFor = id;
    etiqueta.textContent = `${rotulo} `;
    const entrada = document.createElement('input');
    entrada.id = id;
    if (tipo === 'color') {
      entrada.type = 'color';
      entrada.value = valores[prop];
    } else {
      entrada.type = 'range';
      entrada.min = min;
      entrada.max = max;
      entrada.step = paso;
      entrada.value = valores[prop];
      const salida = document.createElement('output');
      salida.htmlFor = id;
      salida.textContent = fmt(valores[prop], 2);
      etiqueta.append(salida);
    }
    entrada.addEventListener('input', () => {
      valores[prop] = tipo === 'color' ? entrada.value : parseFloat(entrada.value);
      if (tipo !== 'color') etiqueta.querySelector('output').textContent = fmt(valores[prop], 2);
      aplicarMaterial();
    });
    caja.append(etiqueta, entrada);
  }
}

function pintarMedidas() {
  const lista = $('medidas-lista');
  const filas = [];
  const w = E.ctx.webgl;
  filas.push(['Renderizador WebGL', w.renderizador]);
  if (E.renderer) {
    const l = infoLienzo();
    filas.push(['Lienzo', `${l.ancho_px} × ${l.alto_px} px · píxeles ×${fmt(l.relacion_pixeles_usada, 2)} (dispositivo ×${fmt(l.relacion_pixeles_dispositivo, 2)})`]);
  }
  const c = E.medidas.carga;
  if (c) {
    filas.push(['Descarga', `${fmt(c.descarga_ms)} ms · ${fmt(c.bytes / 1024, 0)} kB`]);
    filas.push(['Análisis del GLB', `${fmt(c.analisis_ms)} ms`]);
    filas.push(['Primer cuadro', `${fmt(c.primer_cuadro_desde_carga_ms)} ms desde la carga · ${fmt(c.primer_cuadro_desde_navegacion_ms)} ms desde la navegación`]);
  }
  if (E.vivos.length) {
    const media = E.vivos.reduce((s, v) => s + v, 0) / E.vivos.length;
    filas.push(['Ahora', `${fmt(1000 / media, 0)} c/s · ${fmt(media)} ms por cuadro · render() ${fmt(E.ultimoCpu)} ms`]);
  }
  if (E.renderer) {
    const i = infoRenderer();
    filas.push(['Llamadas de dibujo', fmt(i.llamadas_de_dibujo, 0)]);
    filas.push(['Triángulos', fmt(i.triangulos, 0)]);
    filas.push(['Geometrías · texturas · programas', `${i.geometrias} · ${i.texturas} · ${i.programas ?? '—'}`]);
  }
  const m = memoriaJS();
  filas.push(['Memoria JS', m ? `${fmt(m.usado_mb)} MB usados` : 'el navegador no la expone']);
  const p = E.medidas.prueba;
  if (p) {
    filas.push(['Prueba', `${fmt(p.cuadros_por_segundo)} c/s · cuadro ${fmt(p.cuadro_ms.media)} ms de media, ${fmt(p.cuadro_ms.p95)} ms p95 · ${p.cuadros_medidos} cuadros${p.giro ? '' : ' · sin giro'}${p.ventana_completa ? '' : ' · ventana incompleta'}`]);
  }
  lista.replaceChildren(...filas.flatMap(([rotulo, valor]) => {
    const dt = document.createElement('dt');
    dt.textContent = rotulo;
    const dd = document.createElement('dd');
    dd.textContent = valor;
    return [dt, dd];
  }));
}

async function copiarMedidas(evento) {
  publicar();
  const texto = JSON.stringify(window.__medidas, null, 1);
  const area = $('medidas-json');
  area.value = texto;
  const estado = evento?.currentTarget?.id === 'b-copiar-resultado' ? $('resultado-estado') : $('copiar-estado');
  try {
    await navigator.clipboard.writeText(texto);
    estado.textContent = `Medidas copiadas al portapapeles (${fmt(texto.length / 1024, 1)} kB de JSON).`;
  } catch {
    area.closest('details').open = true;
    area.focus();
    area.select();
    estado.textContent = 'No se pudo copiar automáticamente: el JSON está seleccionado en «Medidas»; cópialo a mano.';
  }
}

function alFallar(error) {
  decir(`Error: ${error?.message ?? error}`);
  E.medidas.errores = [...(E.medidas.errores ?? []), String(error?.message ?? error)];
  publicar();
}

function prepararInterfaz() {
  const c = E.cfg;
  const sel = $('c-modelo');
  const auto = new Option('Automático (según la calidad)', '');
  sel.replaceChildren(auto, ...E.manifiesto.modelos.map((m) => new Option(rotuloModelo(m), m.archivo)));
  sel.addEventListener('change', () => {
    E.modeloForzado = E.manifiesto.modelos.find((m) => m.archivo === sel.value) ?? null;
    aplicarCalidad(E.calidad.nivel).catch(alFallar);
  });

  $('c-material').value = c.material;
  // El material puede cambiar de malla (los trajes van sobre la V2), así que pasa por aplicarCalidad.
  $('c-material').addEventListener('change', (e) => { E.material.pedido = e.target.value; aplicarCalidad(E.calidad.nivel).catch(alFallar); });

  const enlazar = (id, clave, leer, salida) => {
    const el = $(id);
    if (el.type === 'checkbox') el.checked = c[clave]; else el.value = c[clave];
    const pintar = () => { if (salida) $(salida).textContent = fmt(c[clave], 2); };
    pintar();
    el.addEventListener('input', () => { c[clave] = leer(el); pintar(); aplicarLuz(); });
  };
  enlazar('c-entorno', 'entorno', (el) => el.value);
  enlazar('c-tono', 'tono', (el) => el.value);
  enlazar('c-exposicion', 'exposicion', (el) => parseFloat(el.value), 'o-exposicion');
  enlazar('c-luz', 'luz', (el) => parseFloat(el.value), 'o-luz');
  enlazar('c-fondo', 'fondo', (el) => el.checked);

  $('c-calidad').addEventListener('change', (e) => {
    const v = e.target.value;
    if (v === 'auto') {
      E.cfg.calidad = null;
      Object.assign(E.calidad, calidadInicial());
    } else {
      Object.assign(E.calidad, { nivel: v, forzada: true, motivo: 'elegida en el panel' });
    }
    aplicarCalidad(E.calidad.nivel).catch(alFallar);
  });

  for (const boton of document.querySelectorAll('[data-vista]')) {
    boton.addEventListener('click', () => moverVista(boton.dataset.vista));
  }

  const medio = matchMedia('(prefers-reduced-motion: reduce)');
  const alCambiarMovimiento = () => {
    E.reducido = medio.matches;
    const casilla = $('c-giro');
    casilla.disabled = E.reducido;
    if (E.reducido) { casilla.checked = false; E.giro = false; }
    $('giro-nota').textContent = E.reducido ? 'Tu sistema pide menos movimiento: no hay giro automático, solo la pose fija.' : '';
  };
  medio.addEventListener('change', alCambiarMovimiento);
  alCambiarMovimiento();
  $('c-giro').addEventListener('change', (e) => { E.giro = e.target.checked && !E.reducido; });

  $('c-avance').addEventListener('input', (e) => { E.cfg.avance = parseFloat(e.target.value); ponerAvance(E.cfg.avance); });
  $('c-clip').addEventListener('change', (e) => elegirClip(e.target.value));
  $('b-prueba').addEventListener('click', () => ejecutarPrueba().catch(alFallar));
  $('b-copiar').addEventListener('click', copiarMedidas);
  $('b-copiar-resultado').addEventListener('click', copiarMedidas);
  $('b-barrido').addEventListener('click', () => ejecutarBarrido().catch(alFallar));
  $('b-cerrar-resultado').addEventListener('click', () => { $('resultado').hidden = true; });

  if (E.ctx.webgl.software) {
    const aviso = $('aviso-software');
    aviso.textContent = 'El navegador dibuja por software (SwiftShader/llvmpipe). Las cifras no representan un equipo real.';
    aviso.hidden = false;
  }
  new ResizeObserver(ajustarTamano).observe($('lienzo-marco'));
}

// ───────────────────────────── Arranque ─────────────────────────────

export async function iniciar(cfg, ctx) {
  E.cfg = cfg;
  E.ctx = ctx;
  E.material.pedido = cfg.material;
  E.medidas.importacion_3d_ms = redondear(performance.now() - ctx.importacion_inicio_ms);

  const respuesta = await fetch('modelos.json');
  if (!respuesta.ok) throw new Error(`No se pudo leer modelos.json (HTTP ${respuesta.status})`);
  E.manifiesto = await respuesta.json();
  if (!E.manifiesto.modelos?.length) throw new Error('modelos.json no lista ningún modelo');

  if (cfg.pelicula && !cfg.modelo) cfg.modelo = 'estados'; // previsualización de ES-0022
  if (cfg.modelo) {
    E.modeloForzado = E.manifiesto.modelos.find((m) => m.archivo === `${cfg.modelo}.glb`) ?? null;
    if (!E.modeloForzado) E.medidas.avisos = [`?modelo=${cfg.modelo} no está en modelos.json; se usa el automático.`];
  }

  const draco = new DRACOLoader().setDecoderPath('./node_modules/three/examples/jsm/libs/draco/gltf/');
  // Segunda barrera: el gestor de carga de GLTFLoader no deja salir ninguna URL de otro origen.
  E.urls_bloqueadas = [];
  const gestor = new THREE.LoadingManager();
  gestor.setURLModifier((url) => soloMismoOrigen(url, E.urls_bloqueadas));
  E.cargador = new GLTFLoader(gestor).setDRACOLoader(draco);

  // Gancho para la comprobación automática: pasa un GLB (en base64) por la misma puerta que cargarModelo.
  window.__probarGlb = async (base64) => {
    const bytes = Uint8Array.from(atob(base64), (c) => c.charCodeAt(0));
    try {
      const gltf = await analizarGlb(bytes.buffer, new URL('modelos/', location.href).href);
      const { triangulos } = contarTriangulos(gltf.scene);
      liberarObjeto(gltf.scene);
      return { aceptado: true, triangulos, urls_bloqueadas: [...E.urls_bloqueadas] };
    } catch (error) {
      return { aceptado: false, motivo: String(error?.message ?? error), urls_bloqueadas: [...E.urls_bloqueadas] };
    }
  };

  prepararInterfaz();
  Object.assign(E.calidad, calidadInicial());
  await aplicarCalidad(E.calidad.nivel);
  pintarMedidas();
  publicar();

  window.__publicar = publicar; // para la comprobación automática: refresca window.__medidas
  window.__estado = () => ({
    azimut: E.controles.getAzimuthalAngle(),
    polar: E.controles.getPolarAngle(),
    distancia: E.controles.getDistance(),
    giro_modelo: E.raiz.rotation.y,
    memoria_gpu: { geometrias: E.renderer.info.memory.geometries, texturas: E.renderer.info.memory.textures },
    giro_automatico: E.giro,
    movimiento_reducido: E.reducido,
    calidad: E.calidad.nivel,
    modelo: E.modelo.entrada.archivo,
    material: E.material.resuelto,
    foco: document.activeElement?.id ?? null,
  });

  requestAnimationFrame(cuadro);
  if (cfg.auto) {
    await ejecutarPrueba();
    if (cfg.barrido) await ejecutarBarrido();
    if (cfg.enviar) await enviarMedidas();
  } else if (cfg.imagen) {
    // Solo la medida de la imagen (comparación de color), sin la prueba de cuadros.
    await new Promise(requestAnimationFrame);
    E.medidas.imagen = medirImagen(E.renderer, E.escena, camaraActiva(), fondoActual());
    publicar();
  }
  window.__listo = true;
}
