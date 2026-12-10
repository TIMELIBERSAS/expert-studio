// Motor de la película. Se importa de forma diferida desde arranque.js, después de la primera pintura.
// El scroll (arranque.js) da el avance p; aquí se suaviza y se convierte en cámara, posición del
// colibrí, niebla y revelación de los mundos. Las animaciones persistentes corren por tiempo.
import * as THREE from 'three';
import { ANCLAS, DESPEGUE, POSADA, crearCamino } from './camino.js';
import { crearColibri } from './colibri.js';
import { crearPolvo } from './polvo.js';

/** Niveles de calidad: qué cambia cada uno (además del GLB, que elige escena.json). */
export const NIVELES = {
  alto: { dpr: 2, antialias: true },
  medio: { dpr: 1.5, antialias: true },
  bajo: { dpr: 1, antialias: false },
};
const ORDEN = ['alto', 'medio', 'bajo'];
/** Dos ventanas seguidas con la media por encima de este umbral (≈ 40 cuadros por segundo) bajan un nivel. Juicio propio. */
const UMBRAL_MS = 25;
const VIGILANCIA = { descartar: 40, ventana: 90, ventanas_lentas: 2, pausa_ms: 400 };
const SUAVIZADO_S = 0.16;

const redondear = (x, c = 2) => Math.round(x * 10 ** c) / 10 ** c;

function estadisticas(lista) {
  if (!lista.length) return null;
  const orden = [...lista].sort((a, b) => a - b);
  const media = lista.reduce((s, v) => s + v, 0) / lista.length;
  return { media: redondear(media), p95: redondear(orden[Math.min(orden.length - 1, Math.ceil(orden.length * 0.95) - 1)]), max: redondear(orden.at(-1)), cuadros: lista.length };
}

export async function iniciar(ctx) {
  const { manifiesto, marco } = ctx;
  const S = {
    nivel: 'alto', forzada: false, motivo: '', descensos: [],
    camino: null, formato: null, colibri: null, mundos: [], relaciones: null, polvo: null, luz: null,
    p: ctx.leer().p, t: 0, previo: null, sucio: true, saltar: true, indice: -1,
    vigia: { n: 0, suma: 0, cuenta: 0, lentas: 0 }, cuadros: [], cpu: [], montando: Promise.resolve(), detenido: false,
  };

  // ───────── calidad inicial ─────────
  const pedida = ctx.config.calidad;
  if (pedida) Object.assign(S, { nivel: pedida, forzada: true, motivo: 'forzada con ?calidad=' });
  else if (ctx.webgl.software) Object.assign(S, { nivel: 'bajo', motivo: 'el navegador dibuja por software' });
  else if (matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600) Object.assign(S, { nivel: 'medio', motivo: 'pantalla táctil pequeña' });
  else if ((navigator.deviceMemory ?? 8) <= 4) Object.assign(S, { nivel: 'medio', motivo: `memoria del dispositivo ≤ ${navigator.deviceMemory} GB` });
  else if ((navigator.hardwareConcurrency ?? 8) <= 4) Object.assign(S, { nivel: 'medio', motivo: `${navigator.hardwareConcurrency} núcleos lógicos` });
  else S.motivo = 'equipo con GPU y pantalla de escritorio';

  // ───────── renderizador y escena ─────────
  const lienzo = document.createElement('canvas');
  marco.replaceChildren(lienzo);
  // El antialias es un atributo del contexto: se decide con la calidad inicial y no cambia al bajar.
  const antialias = NIVELES[S.nivel].antialias;
  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias, alpha: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const escena = new THREE.Scene();
  const fondo = new THREE.Color(manifiesto.luz.fondo ?? '#04060a');
  escena.background = fondo;
  escena.fog = new THREE.FogExp2(fondo, 0.016);
  const camara = new THREE.PerspectiveCamera(30, 1, 0.1, 900);

  const { crearLuz } = await import(new URL(manifiesto.luz.modulo, import.meta.url).href);
  S.luz = crearLuz({ THREE, renderer, escena, ajustes: manifiesto.luz });

  lienzo.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    S.detenido = true;
    ctx.alPerderContexto();
  });

  function ajustarTamano() {
    const ancho = Math.max(1, marco.clientWidth);
    const alto = Math.max(1, marco.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, NIVELES[S.nivel].dpr));
    renderer.setSize(ancho, alto, false);
    camara.aspect = ancho / alto;
    S.sucio = true;
  }

  // ───────── montaje: todo lo que depende de la calidad o del formato ─────────
  async function montarAhora() {
    const formato = ctx.leer().formato;
    S.camino = crearCamino(formato);
    S.formato = formato;
    for (const m of S.mundos) { escena.remove(m.mod.grupo); m.mod.liberar(); }
    S.mundos = await Promise.all(manifiesto.mundos.map(async (def) => {
      const { crearMundo } = await import(new URL(def.modulo, import.meta.url).href);
      const mod = crearMundo({ THREE, calidad: S.nivel });
      mod.grupo.position.copy(S.camino.mundos[def.id]);
      escena.add(mod.grupo);
      return { id: def.id, mod };
    }));
    if (S.relaciones) { escena.remove(S.relaciones.grupo); S.relaciones.liberar(); }
    const { crearRelaciones } = await import(new URL(manifiesto.relaciones.modulo, import.meta.url).href);
    S.relaciones = crearRelaciones({ THREE, puntos: S.camino.orden.map((id) => S.camino.mundos[id].clone()), calidad: S.nivel });
    escena.add(S.relaciones.grupo);
    if (S.polvo) { escena.remove(S.polvo.grupo); S.polvo.liberar(); }
    ajustarTamano();
    S.polvo = crearPolvo({ THREE, camino: S.camino, calidad: S.nivel, relacionPixeles: renderer.getPixelRatio() });
    escena.add(S.polvo.grupo);

    const archivo = manifiesto.colibri.archivos[S.nivel] ?? manifiesto.colibri.archivos.alto;
    if (!S.colibri || S.colibri.archivo !== archivo) {
      const nuevo = await crearColibri({ manifiesto, nivel: S.nivel });
      if (S.colibri) { escena.remove(S.colibri.grupo); S.colibri.liberar(); }
      S.colibri = nuevo;
      escena.add(nuevo.grupo);
    }
    S.saltar = true;
    S.sucio = true;
    S.vigia = { n: 0, suma: 0, cuenta: 0, lentas: 0 };
  }
  const montar = () => (S.montando = S.montando.then(montarAhora));

  async function bajarCalidad(media) {
    const i = ORDEN.indexOf(S.nivel);
    if (i >= ORDEN.length - 1) return;
    S.descensos.push({ de: ORDEN[i], a: ORDEN[i + 1], media_cuadro_ms: redondear(media), umbral_ms: UMBRAL_MS, en_ms: Math.round(performance.now()) });
    S.nivel = ORDEN[i + 1];
    await montar();
  }

  function vigilar(dt) {
    if (S.forzada || dt > VIGILANCIA.pausa_ms) return;
    const V = S.vigia;
    if (++V.n <= VIGILANCIA.descartar) return;
    V.suma += dt;
    if (++V.cuenta < VIGILANCIA.ventana) return;
    const media = V.suma / V.cuenta;
    V.suma = 0;
    V.cuenta = 0;
    V.lentas = media > UMBRAL_MS ? V.lentas + 1 : 0;
    if (V.lentas >= VIGILANCIA.ventanas_lentas) { V.lentas = 0; bajarCalidad(media).catch(ctx.alFallar); }
  }

  // ───────── un cuadro ─────────
  const derecha = new THREE.Vector3();
  const arriba = new THREE.Vector3();
  const mira = new THREE.Vector3();

  function componer(p, dt, animar, rapidez) {
    const E = S.camino.evaluar(p);
    escena.fog.density = E.niebla;

    S.colibri.actualizar(dt, {
      pos: E.ave, rumbo: E.rumbo, cabeceo: E.cabeceo, alabeo: E.alabeo,
      volar: p > DESPEGUE && p < POSADA, rapidez, animar, t: S.t,
    });

    // Cámara: mira al punto de interés y luego lo desplaza en el encuadre (cx, cy) para dejar aire al texto.
    camara.fov = E.campo;
    camara.updateProjectionMatrix();
    camara.position.copy(E.camara);
    camara.lookAt(E.mira);
    camara.updateMatrixWorld();
    derecha.setFromMatrixColumn(camara.matrixWorld, 0);
    arriba.setFromMatrixColumn(camara.matrixWorld, 1);
    const mitad = Math.tan(THREE.MathUtils.degToRad(E.campo) / 2) * E.camara.distanceTo(E.mira);
    mira.copy(E.mira).addScaledVector(derecha, -E.cx * mitad * camara.aspect).addScaledVector(arriba, -E.cy * mitad);
    camara.lookAt(mira);

    for (const m of S.mundos) {
      const r = E.mundos[m.id] ?? 0;
      m.mod.grupo.visible = r > 0.001;
      if (m.mod.grupo.visible) m.mod.actualizar(S.t, r);
    }
    S.relaciones.grupo.visible = E.relaciones > 0;
    if (S.relaciones.grupo.visible) S.relaciones.actualizar(S.t, E.relaciones);
    S.luz.actualizar(camara, E.ave);
  }

  function cuadro(ahora) {
    if (S.detenido) return;
    requestAnimationFrame(cuadro);
    if (!S.colibri || !S.camino) return;
    const dtMs = S.previo === null ? 16.7 : ahora - S.previo;
    S.previo = ahora;
    const dt = Math.min(dtMs, 100) / 1000;
    const L = ctx.leer();
    if (L.formato !== S.formato) { montar().catch(ctx.alFallar); return; }

    // Avance: suavizado y reversible; con movimiento reducido, solo los seis encuadres fijos.
    let objetivo = L.p;
    if (L.reducido) {
      const indice = Math.round(L.p * (ANCLAS.length - 1));
      objetivo = ANCLAS[indice];
      if (indice !== S.indice) { S.indice = indice; S.saltar = true; ctx.alCortar(); }
    }
    const antes = S.p;
    if (S.saltar || L.reducido) S.p = objetivo;
    else S.p += (objetivo - S.p) * (1 - Math.exp(-dt / SUAVIZADO_S));
    if (Math.abs(objetivo - S.p) < 1e-5) S.p = objetivo;
    const seMueve = S.p !== antes;

    const animar = !L.reducido && !L.pausado;
    if (!animar && !seMueve && !S.sucio && !S.saltar) return; // nada cambia: no se dibuja
    if (animar) S.t += dt;
    const instantaneo = !animar || S.saltar;
    componer(S.p, dt, !instantaneo, Math.abs(S.p - antes) / Math.max(dt, 1e-3));
    // Movimiento reducido: pose fija elegida. Con las animaciones detenidas a mano, la pose se congela donde estaba.
    if (L.reducido) S.colibri.asentar(S.p > DESPEGUE && S.p < POSADA);
    S.saltar = false;
    S.sucio = false;

    const a = performance.now();
    renderer.render(escena, camara);
    S.cpu.push(performance.now() - a);
    if (S.cpu.length > 120) S.cpu.shift();
    ctx.alAvanzar(S.p);
    if (animar || seMueve) {
      S.cuadros.push(dtMs);
      if (S.cuadros.length > 120) S.cuadros.shift();
      vigilar(dtMs);
    }
    if (ahora - (S.tMedidas ?? 0) > 500) { S.tMedidas = ahora; publicar(); }
  }

  function publicar() {
    const i = renderer.info;
    const L = ctx.leer();
    window.__medidas = {
      encargo: 'ES-0027',
      modo: '3d',
      three: THREE.REVISION,
      webgl: ctx.webgl,
      advertencia: ctx.webgl.software ? 'WebGL por software (SwiftShader/llvmpipe): estas cifras no representan un equipo real.' : null,
      formato: S.formato,
      avance: redondear(S.p, 4),
      movimiento_reducido: L.reducido,
      animaciones_detenidas: L.pausado,
      calidad: { nivel: S.nivel, forzada: S.forzada, motivo: S.motivo, ajustes: NIVELES[S.nivel], antialias_del_contexto: antialias, umbral_descenso_ms: UMBRAL_MS, descensos: S.descensos },
      colibri: S.colibri ? { archivo: S.colibri.archivo, bytes: S.colibri.bytes, triangulos: S.colibri.triangulos, clips: S.colibri.clips, fase_de_vuelo: redondear(S.colibri.fase) } : null,
      renderer_info: { llamadas_de_dibujo: i.render.calls, triangulos: i.render.triangles, puntos: i.render.points, lineas: i.render.lines, geometrias: i.memory.geometries, texturas: i.memory.textures, programas: i.programs?.length ?? null },
      lienzo: { ancho_px: lienzo.width, alto_px: lienzo.height, relacion_pixeles_usada: renderer.getPixelRatio(), relacion_pixeles_dispositivo: window.devicePixelRatio },
      cuadro_ms: estadisticas(S.cuadros),
      render_cpu_ms: estadisticas(S.cpu),
      pagina: { pintura: ctx.pintura, importacion_3d_inicio_ms: redondear(ctx.importacion_inicio_ms), lista_ms: S.lista_ms ?? null },
      nota: 'cuadro_ms = diferencia entre marcas de requestAnimationFrame de los últimos cuadros dibujados (hasta 120); render_cpu_ms = duración de render() en el hilo principal, sin esperar a la GPU. renderer_info es del último cuadro.',
    };
  }

  // ───────── arranque ─────────
  new ResizeObserver(ajustarTamano).observe(marco);
  await montar();
  requestAnimationFrame(cuadro);
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  S.lista_ms = Math.round(performance.now());
  publicar();

  return {
    /** Lleva la película al avance p sin transición y resuelve cuando el encuadre está dibujado. */
    async asentar() {
      await S.montando;
      S.saltar = true;
      S.sucio = true;
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      publicar();
    },
    marcarSucio() { S.sucio = true; },
  };
}
