// Motor de la película. Se importa de forma diferida desde arranque.js, después de la primera pintura.
// El scroll (arranque.js) da el avance p; aquí se suaviza y se convierte en cámara, posición del
// colibrí, niebla, mundos y relaciones. Las animaciones persistentes corren por tiempo.
//
// ES-0035: los mundos y las relaciones son los módulos reales (escena.json). Coste: un mundo se
// monta cuando el avance se acerca a su tramo y, fuera de él, queda congelado (invisible, sin
// actualizar, cero llamadas de dibujo). Solo se libera al cambiar de calidad, de formato o de
// preferencia de movimiento: liberarlo en marcha obligaría a reconstruirlo para el plano de cierre.
import * as THREE from 'three';
import { ANCLAS, DESPEGUE, POSADA, crearCamino } from './camino.js';
import { crearPolvo } from './polvo.js';
import { montarMundo, orientar } from './mundos.js';
import { rutaLocal } from './rutas.js';

/** Niveles de calidad: qué cambia cada uno (además del GLB, de los mundos y de las relaciones, que reciben el mismo nivel). */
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
/** Montajes fallidos seguidos de un mundo sin relevo antes de dejar de reintentarlo (hasta el siguiente montaje de escena). */
const REINTENTOS = 3;

const redondear = (x, c = 2) => Math.round(x * 10 ** c) / 10 ** c;
const dosCuadros = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));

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
    camino: null, formato: null, reducido: null, colibri: null, polvo: null, luz: null, luzUsada: null,
    mundos: new Map(), // id → { estado: 'montando' | 'listo', m, cupula, promesa, visible, progreso, montaje_ms }
    rel: { modulo: null, paradas: [], cierre: null },
    // Relevos (ES-0039): lo que estaba en cuadro al cambiar de calidad sigue dibujándose hasta que su
    // sustituto del nivel nuevo está listo. id → { e, haz }; el haz de cierre va aparte.
    // El mapa se crea con el primer relevo y la lista de ensayo solo con ?descenso=.
    relevos: null, relevoCierre: null,
    fallos: null, // id → montajes fallidos seguidos desde el último montaje de escena (se crea con el primero)
    ensayoFallo: ctx.config.fallo ?? null,
    modoColibri: ctx.config.colibri === 'glb' || !manifiesto.colibri_sprite ? 'glb' : 'sprite',
    ambiente: null, montajes: 0, ensayo: ctx.config.descenso?.length ? [...ctx.config.descenso] : null,
    pendientes: new Set(), generacion: 0,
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

  // ───────── variante de universo (ES-0039): solo con ?universo=<clave>; si falla, lo de siempre ─────────
  let universo = ctx.config.universo ? manifiesto.universos?.[ctx.config.universo] ?? null : null;
  let moduloUniverso = null;
  if (universo?.modulo) {
    try {
      moduloUniverso = await import(rutaLocal(universo.modulo, import.meta.url));
    } catch (error) {
      console.warn(`No se pudo cargar el universo «${ctx.config.universo}»; se muestra el de siempre.`, error);
      universo = null;
    }
  } else universo = null;

  // ───────── renderizador y escena ─────────
  const lienzo = document.createElement('canvas');
  marco.replaceChildren(lienzo);
  // El antialias es un atributo del contexto: se decide con la calidad inicial y no cambia al bajar.
  const antialias = NIVELES[S.nivel].antialias;
  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias, alpha: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const escena = new THREE.Scene();
  const fondo = new THREE.Color(universo?.fondo ?? manifiesto.luz.fondo ?? '#04060a');
  escena.background = fondo;
  escena.fog = new THREE.FogExp2(fondo, 0.016);
  const camara = new THREE.PerspectiveCamera(30, 1, 0.1, 900);

  // Luz: la opción elegida en el manifiesto (o en la URL); si su módulo no está, la provisional.
  {
    const L = manifiesto.luz;
    const candidatas = [ctx.config.luz, L.usar, 'provisional'].filter((k, i, v) => k && L.opciones?.[k] && v.indexOf(k) === i);
    for (const clave of candidatas) {
      try {
        const ajustes = L.opciones[clave];
        const { crearLuz } = await import(rutaLocal(ajustes.modulo, import.meta.url));
        S.luz = await crearLuz({ THREE, renderer, escena, ajustes });
        S.luzUsada = clave;
        break;
      } catch (error) {
        console.warn(`No se pudo montar la luz «${clave}»; se prueba la siguiente.`, error);
      }
    }
    if (!S.luz) throw new Error('Ninguna luz del manifiesto se pudo montar');
  }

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

  // ───────── mundos y relaciones: se montan por tramo ─────────
  function soltarMundo(e) {
    escena.remove(e.m.grupo);
    e.m.mod.liberar();
    if (e.cupula) { escena.remove(e.cupula.grupo); e.cupula.liberar(); }
  }
  function soltarHaz(haz) {
    if (haz) { escena.remove(haz.grupo); haz.liberar(); }
  }
  function soltarRelevo(id) {
    const r = S.relevos?.get(id);
    if (!r) return;
    soltarMundo(r.e);
    soltarHaz(r.haz);
    S.relevos.delete(id);
  }
  function soltarRelevos() {
    for (const id of [...(S.relevos?.keys() ?? [])]) soltarRelevo(id);
    soltarHaz(S.relevoCierre);
    S.relevoCierre = null;
  }

  /**
   * REGLA ÚNICA DE LOS RELEVOS (mundo con su cúpula, filamento de parada y filamento de cierre).
   * Un relevo se conserva, aunque esté invisible, MIENTRAS haya algún montaje pendiente o en curso
   * (de la escena o de un mundo); si vuelve a hacer falta antes de que exista su sustituto, se vuelve
   * a mostrar. Se libera en exactamente dos momentos:
   *   (a) cuando su sustituto queda montado, o
   *   (b) cuando la cola de montajes queda vacía y el relevo no es visible.
   * Tercer caso: si el montaje del sustituto FALLA, el relevo no se libera ni se retiene: se asciende
   * a titular en alFallarMontaje() y deja de ser relevo (ver allí).
   * Así la retención dura como mucho lo que duren los montajes y nunca hay plano vacío mientras
   * exista relevo. Este es el único punto donde se decide (se llama una vez por cuadro compuesto);
   * aparte solo se sueltan todos de golpe al cambiar de camino, porque sus posiciones dejan de valer.
   * `E` es la evaluación del camino en este cuadro: «visible» es lo que el cuadro va a enseñar.
   */
  function soltarRelevosCumplidos(E) {
    if (!S.relevos?.size && !S.relevoCierre) return;
    const colaVacia = S.montajes === 0 && S.pendientes.size === 0;
    S.camino.orden.forEach((id, i) => {
      if (!S.relevos?.has(id)) return;
      const r = E.relaciones.paradas[i];
      const visible = E.visibles[id] || (r.crece > 0.001 && r.retira < 0.999);
      if (S.mundos.get(id)?.estado === 'listo' || (colaVacia && !visible)) soltarRelevo(id);
    });
    if (S.relevoCierre && (S.rel.cierre || (colaVacia && !(E.relaciones.cierre[0] > 0.001)))) {
      soltarHaz(S.relevoCierre);
      S.relevoCierre = null;
    }
  }

  /**
   * Libera mundos y relaciones. Con `conservar` (solo cambia la calidad: las posiciones son las
   * mismas), lo que está en cuadro pasa a ser relevo y se sigue viendo hasta que llega su sustituto:
   * un descenso en mitad de una transición no deja el plano vacío mientras se vuelve a montar.
   * Un relevo solo se suelta cuando SU sustituto existe: si llega otro descenso antes de que el
   * sustituto termine de montarse (se descarta por generación), el relevo anterior sigue en cuadro.
   */
  function liberarMundosYRelaciones(conservar = false) {
    S.generacion++;
    S.fallos?.clear(); // montaje nuevo: los mundos que fallaron se vuelven a intentar
    if (!conservar) soltarRelevos(); // otro camino: las posiciones de los relevos ya no valen
    (S.camino?.orden ?? []).forEach((id, i) => {
      const e = S.mundos.get(id);
      const haz = S.rel.paradas[i] ?? null;
      if (e?.estado !== 'listo') return; // el que estaba a medio montar se libera él solo (generación); su relevo, si lo hay, se queda
      soltarRelevo(id); // ya tenía sustituto: ahora el que releva, si hace falta, es el sustituto
      if (conservar && (e.visible || haz?.grupo.visible)) (S.relevos ??= new Map()).set(id, { e, haz });
      else { soltarMundo(e); soltarHaz(haz); }
    });
    S.mundos.clear();
    S.rel.paradas = [];
    if (S.rel.cierre) {
      soltarHaz(S.relevoCierre);
      S.relevoCierre = null;
      if (conservar && S.rel.cierre.grupo.visible) S.relevoCierre = S.rel.cierre;
      else soltarHaz(S.rel.cierre);
    }
    S.rel.cierre = null;
  }

  function crearHaz(puntos, vigores, ajustes, propios) {
    const opciones = { THREE, puntos, calidad: S.nivel, vigores, movimientoReducido: S.reducido };
    if (universo?.relaciones?.colores) opciones.colores = universo.relaciones.colores;
    const haz = S.rel.modulo.crearRelaciones(opciones);
    haz.ajustar?.(propios ? { ...(ajustes ?? {}), ...propios } : ajustes ?? {});
    haz.grupo.visible = false;
    escena.add(haz.grupo);
    return haz;
  }

  /** Con los tres mundos listos, crea el haz de cierre si no existe. No lanza: si falla, asciende el relevo. */
  function asegurarCierre() {
    if (S.rel.cierre) return;
    const todos = S.camino.orden.map((x) => S.mundos.get(x));
    if (!todos.every((e) => e?.estado === 'listo')) return;
    try {
      const defs = S.camino.orden.map((x) => manifiesto.mundos.find((d) => d.id === x));
      S.rel.cierre = crearHaz(
        [S.camino.final, ...todos.map((e, k) => e.m.anclaje(defs[k].anclaje_relacion))],
        defs.map((d) => d.vigor ?? 1), manifiesto.relaciones.cierre?.ajustes, universo?.relaciones?.cierre,
      );
    } catch (error) {
      console.warn('No se pudo montar el filamento de cierre; si había uno del nivel anterior, se queda ese.', error);
      ascenderCierre();
    }
  }
  function ascenderCierre() {
    if (S.rel.cierre || !S.relevoCierre) return;
    S.rel.cierre = S.relevoCierre;
    S.relevoCierre = null;
  }

  /**
   * TERCER CASO de la regla de los relevos: el montaje de un mundo FALLA (ver soltarRelevosCumplidos).
   * · Si hay relevo, se ASCIENDE a titular: vuelve a ser el mundo vigente (con su cúpula y su
   *   filamento de parada, en el nivel anterior), sale del mapa de relevos y queda «listo». No hay
   *   relevo retenido ni plano vacío, y el siguiente cambio de nivel o de formato lo reintenta.
   * · Si no hay relevo, la entrada se borra y el montaje perezoso lo reintenta; tras REINTENTOS
   *   fallos seguidos queda «fallido» hasta el siguiente cambio de nivel o de formato (sin ese tope,
   *   un fallo permanente lanzaría un montaje por cuadro).
   * · El filamento de cierre: si con el ascenso vuelven a estar los tres mundos, se crea el nuevo;
   *   si el mundo queda «fallido» (no habrá sustituto), el de cierre conservado también asciende.
   */
  function alFallarMontaje(id, i, entrada, generacion, error) {
    if (generacion !== S.generacion) return; // montaje ya descartado por otro posterior: no hay nada que decidir
    if (entrada.estado === 'listo') { console.warn(`Fallo después de montar el mundo «${id}».`, error); return; }
    if (entrada.m) soltarMundo(entrada); // lo que el intento dejó a medias
    entrada.m = null;
    entrada.cupula = undefined;
    const veces = ((S.fallos ??= new Map()).get(id) ?? 0) + 1;
    S.fallos.set(id, veces);
    const relevo = S.relevos?.get(id);
    if (veces === 1) console.warn(`No se pudo montar el mundo «${id}» en «${entrada.nivel}»; ${relevo ? 'se queda el del nivel anterior' : 'se reintentará'}.`, error);
    if (relevo) {
      S.relevos.delete(id);
      relevo.e.ascendido = true;
      S.mundos.set(id, relevo.e);
      if (relevo.haz) S.rel.paradas[i] = relevo.haz;
    } else if (veces < REINTENTOS) S.mundos.delete(id);
    else entrada.estado = 'fallido';
    asegurarCierre();
    if (entrada.estado === 'fallido') ascenderCierre();
  }

  /** Monta el mundo `id` (una sola vez) y, con él, su filamento de parada; con los tres, los del cierre. */
  function asegurarMundo(id) {
    if (S.mundos.has(id)) return S.mundos.get(id).promesa;
    const generacion = S.generacion;
    const def = manifiesto.mundos.find((d) => d.id === id);
    const entrada = { estado: 'montando', nivel: S.nivel, m: null, visible: false, progreso: 0, montaje_ms: null };
    const inicio = performance.now();
    const i = S.camino.orden.indexOf(id);
    entrada.promesa = (async () => {
      // Ensayo (?descenso=…&fallo=<id>): el montaje de ese mundo falla después de un descenso.
      if (S.ensayoFallo === id && S.descensos.length) throw new Error(`fallo de ensayo (?fallo=${id})`);
      S.rel.modulo ??= await import(rutaLocal(manifiesto.relaciones.modulo, import.meta.url));
      const m = await montarMundo({ THREE, def, calidad: S.nivel, movimientoReducido: S.reducido, base: import.meta.url });
      if (generacion !== S.generacion) { m.mod.liberar(); return; }
      m.grupo.position.copy(S.camino.mundos[id]);
      orientar(THREE, m.grupo, def.vista ?? [0, 0, 1], S.camino.haciaCamara[id], S.camino.alabeo[id]);
      m.grupo.updateMatrixWorld(true);
      // Los sombreadores se compilan antes de enseñarlo, para que su primera aparición no dé un tirón.
      try { await renderer.compileAsync(m.grupo, camara, escena); } catch { /* se compilará al dibujarse */ }
      if (generacion !== S.generacion) { m.mod.liberar(); return; }
      m.grupo.visible = false;
      escena.add(m.grupo);
      entrada.m = m;
      const cristal = universo?.cupulas?.[id];
      if (cristal && moduloUniverso?.crearCupula) {
        entrada.cupula = moduloUniverso.crearCupula({ THREE, calidad: S.nivel, ajustes: cristal });
        entrada.cupula.grupo.position.copy(S.camino.mundos[id]);
        entrada.cupula.grupo.visible = false;
        escena.add(entrada.cupula.grupo);
      }
      S.rel.paradas[i] = crearHaz([S.camino.paradas[i], m.anclaje(def.anclaje_relacion)], [def.vigor ?? 1], manifiesto.relaciones.parada?.ajustes, universo?.relaciones?.parada);
      entrada.estado = 'listo';
      entrada.montaje_ms = Math.round(performance.now() - inicio);
      asegurarCierre();
      S.sucio = true;
    })().catch((error) => alFallarMontaje(id, i, entrada, generacion, error)).finally(() => {
      S.pendientes.delete(entrada.promesa);
      S.sucio = true; // un cuadro más, también si falló: ahí se aplica la regla de los relevos con la cola al día
    });
    S.pendientes.add(entrada.promesa);
    S.mundos.set(id, entrada);
    return entrada.promesa;
  }

  /**
   * El colibrí que toca para este nivel, formato y preferencia de movimiento, o null si el que hay
   * ya vale. Por defecto es el prerenderizado (ES-0040); con ?colibri=glb, o si sus hojas no se
   * pueden cargar, el GLB de antes. Cada módulo se importa solo si se usa.
   */
  async function fabricarColibri(L) {
    if (S.modoColibri === 'sprite') {
      try {
        const mod = await import('./colibri-sprite.js');
        const pedido = { manifiesto, nivel: S.nivel, formato: L.formato, reducido: L.reducido };
        if (S.colibri?.archivo === mod.claveSprite(pedido)) return null;
        return await mod.crearColibriSprite(pedido);
      } catch (error) {
        console.warn('No se pudo montar el colibrí prerenderizado; se usa el modelo GLB.', error);
        S.modoColibri = 'glb';
      }
    }
    const archivo = manifiesto.colibri.archivos[S.nivel] ?? manifiesto.colibri.archivos.alto;
    if (S.colibri?.archivo === archivo) {
      // Mismo GLB en otro nivel (medio y bajo lo comparten): el material sí puede cambiar.
      await S.colibri.revestir(S.nivel);
      return null;
    }
    const { crearColibri } = await import('./colibri.js');
    return crearColibri({ manifiesto, nivel: S.nivel, material: ctx.config.material });
  }

  // ───────── montaje: todo lo que depende de la calidad, del formato o del movimiento reducido ─────────
  async function montarAhora() {
    const L = ctx.leer();
    // Solo cambió la calidad si el camino es el mismo: entonces lo que está en cuadro se releva, no se corta.
    const soloCalidad = S.camino !== null && L.formato === S.formato && L.reducido === S.reducido;
    liberarMundosYRelaciones(soloCalidad);
    S.camino = crearCamino(L.formato, manifiesto.mundos);
    S.formato = L.formato;
    S.reducido = L.reducido;
    if (S.polvo) { escena.remove(S.polvo.grupo); S.polvo.liberar(); }
    if (S.ambiente) { escena.remove(S.ambiente.grupo); S.ambiente.liberar(); S.ambiente = null; }
    ajustarTamano();
    S.polvo = crearPolvo({
      THREE, camino: S.camino, calidad: S.nivel, relacionPixeles: renderer.getPixelRatio(),
      color: universo?.polvo?.color, opacidad: universo?.polvo?.opacidad,
    });
    escena.add(S.polvo.grupo);
    if (universo && moduloUniverso?.crearAmbiente) {
      S.ambiente = moduloUniverso.crearAmbiente({ THREE, camino: S.camino, calidad: S.nivel, ajustes: universo, relacionPixeles: renderer.getPixelRatio() });
      escena.add(S.ambiente.grupo);
    }

    const nuevo = await fabricarColibri(L);
    if (nuevo) {
      if (S.colibri) { nuevo.fase = S.colibri.fase; escena.remove(S.colibri.grupo); S.colibri.liberar(); }
      S.colibri = nuevo;
      escena.add(nuevo.grupo);
    }
    // Si solo cambió la calidad, el avance sigue suavizándose: un descenso en mitad de una transición
    // no la corta de golpe. Con otro formato u otra preferencia de movimiento el camino es otro: se salta.
    if (!soloCalidad) S.saltar = true;
    S.sucio = true;
    S.vigia = { n: 0, suma: 0, cuenta: 0, lentas: 0 };
  }
  // Los montajes van en fila. Uno que aún no ha empezado sirve para todas las peticiones que lleguen
  // mientras espera (leerá el estado más reciente): así un cambio de formato durante un descenso no
  // encola un montaje por cuadro. Un montaje fallido no bloquea los siguientes.
  let enCola = null;
  function montar() {
    if (enCola) return enCola;
    S.montajes++;
    const promesa = S.montando.catch(() => {}).then(() => { enCola = null; return montarAhora(); }).finally(() => { S.montajes--; S.sucio = true; });
    enCola = promesa;
    S.montando = promesa;
    return promesa;
  }

  async function bajarCalidad(media, motivo = 'cuadros lentos') {
    const i = ORDEN.indexOf(S.nivel);
    if (i >= ORDEN.length - 1) return;
    S.descensos.push({ de: ORDEN[i], a: ORDEN[i + 1], motivo, media_cuadro_ms: media === null ? null : redondear(media), umbral_ms: UMBRAL_MS, en_ms: Math.round(performance.now()), avance: redondear(S.p, 3) });
    S.nivel = ORDEN[i + 1];
    await montar();
  }

  function vigilar(dt) {
    // Ni montar un mundo ni volver a montar la escena cuentan como cuadros lentos: si contaran, el
    // tirón del propio descenso podría provocar el siguiente.
    if (S.forzada || dt > VIGILANCIA.pausa_ms || S.pendientes.size || S.montajes) return;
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
  const estadoAve = { pos: null, rumbo: 0, cabeceo: 0, alabeo: 0, volar: false, rapidez: 0, animar: false, t: 0, p: 0, camara, mira: null };
  const extra = { crecimientos: [0], retiros: [0], ave: undefined };
  const extraCierre = { crecimientos: [0, 0, 0], retiros: [0, 0, 0] };

  /**
   * Margen seguro (ES-0040, ronda 2): si el ave queda a menos de «margen_seguro» de un borde del
   * encuadre, la cámara gira lo justo para devolverla dentro. Solo actúa cuando hace falta, así que
   * la composición de camino.js no cambia en los planos que ya estaban bien.
   */
  const MARGEN_SEGURO = manifiesto.colibri_sprite?.margen_seguro ?? 0.08;
  const enVista = new THREE.Vector3();
  function encuadrarAve(posicion) {
    enVista.copy(posicion).applyMatrix4(camara.matrixWorldInverse);
    const fondoZ = -enVista.z;
    if (fondoZ < 0.5) return;
    const tanV = Math.tan(THREE.MathUtils.degToRad(camara.fov) / 2);
    const tanH = tanV * camara.aspect;
    const x = enVista.x / (fondoZ * tanH);
    const y = enVista.y / (fondoZ * tanV);
    // Medio cuerpo del ave en el encuadre (ocupa unos cuatro quintos del plano).
    const medio = 0.4 * (S.colibri?.lado ?? 1);
    const limX = Math.max(0.05, 1 - 2 * MARGEN_SEGURO - medio / (fondoZ * tanH));
    const limY = Math.max(0.05, 1 - 2 * MARGEN_SEGURO - medio / (fondoZ * tanV));
    const xd = THREE.MathUtils.clamp(x, -limX, limX);
    const yd = THREE.MathUtils.clamp(y, -limY, limY);
    if (xd === x && yd === y) return;
    // Girar la cámara a la izquierda lleva el ave hacia la derecha del encuadre; bajarla, hacia arriba.
    if (xd !== x) camara.rotateY(Math.atan(xd * tanH) - Math.atan(x * tanH));
    if (yd !== y) camara.rotateX(Math.atan(y * tanV) - Math.atan(yd * tanV));
    camara.updateMatrixWorld();
  }

  function componer(p, dt, animar, rapidez) {
    const E = S.camino.evaluar(p);
    escena.fog.density = E.niebla;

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
    camara.updateMatrixWorld();
    encuadrarAve(E.ave);

    // El colibrí va después de la cámara: el prerenderizado necesita saber desde dónde se le mira.
    estadoAve.pos = E.ave;
    estadoAve.rumbo = E.rumbo;
    estadoAve.cabeceo = E.cabeceo;
    estadoAve.alabeo = E.alabeo;
    estadoAve.volar = p > DESPEGUE && p < POSADA;
    estadoAve.rapidez = rapidez;
    estadoAve.animar = animar;
    estadoAve.t = S.t;
    estadoAve.p = p;
    estadoAve.mira = E.mira;
    S.colibri.actualizar(dt, estadoAve);

    // Mundos: se montan al acercarse su tramo; solo se actualiza y se dibuja el que toca.
    for (const id of S.camino.orden) if (E.montar[id] || E.visibles[id]) asegurarMundo(id);
    soltarRelevosCumplidos(E); // después de pedir los montajes de este cuadro: cuentan como pendientes
    for (const id of S.camino.orden) {
      let e = S.mundos.get(id);
      if (e?.estado !== 'listo') e = S.relevos?.get(id)?.e; // sin sustituto todavía: se muestra el relevo
      if (!e) continue;
      e.visible = E.visibles[id];
      e.progreso = E.mundos[id];
      e.m.grupo.visible = e.visible;
      if (e.visible) e.m.mod.actualizar(S.t, e.progreso);
      if (e.cupula) {
        e.cupula.grupo.visible = e.visible;
        if (e.visible) e.cupula.actualizar(S.t, e.progreso);
      }
    }
    S.ambiente?.actualizar(S.t);

    // Relaciones: un haz por parada (colibrí → mundo) y tres en el cierre. Nunca mundo ↔ mundo.
    S.camino.orden.forEach((id, i) => {
      const haz = S.rel.paradas[i] ?? S.relevos?.get(id)?.haz;
      if (!haz) return;
      const { crece, retira } = E.relaciones.paradas[i];
      haz.grupo.visible = crece > 0.001 && retira < 0.999;
      if (!haz.grupo.visible) return;
      extra.crecimientos[0] = crece;
      extra.retiros[0] = retira;
      extra.ave = animar ? E.ave : undefined; // la estela guarda estado: solo con las animaciones en marcha
      haz.actualizar(S.t, crece, extra);
    });
    const cierre = S.rel.cierre ?? S.relevoCierre;
    if (cierre) {
      const c = E.relaciones.cierre;
      cierre.grupo.visible = c[0] > 0.001;
      if (cierre.grupo.visible) {
        for (let i = 0; i < c.length; i++) extraCierre.crecimientos[i] = c[i];
        cierre.actualizar(S.t, (c[0] + c[1] + c[2]) / 3, extraCierre);
      }
    }
    S.luz.actualizar(camara, E.ave, E.rumbo);
  }

  function cuadro(ahora) {
    if (S.detenido) return;
    requestAnimationFrame(cuadro);
    if (!S.colibri || !S.camino) return;
    const dtMs = S.previo === null ? 16.7 : ahora - S.previo;
    S.previo = ahora;
    const dt = Math.min(dtMs, 100) / 1000;
    const L = ctx.leer();
    if (L.formato !== S.formato || L.reducido !== S.reducido) { montar().catch(ctx.alFallar); return; }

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

    // Con el cierre de la página tapando la película no se anima ni se dibuja; solo se atiende lo
    // que deja el plano al día (un salto pedido o un montaje que termina). Al volver, sigue donde estaba.
    if (L.oculto && !S.saltar && !S.sucio) { S.previo = null; S.estabaOculto = true; return; }
    if (S.estabaOculto && !L.oculto) { S.estabaOculto = false; S.sucio = true; }
    const animar = !L.reducido && !L.pausado && !L.oculto;
    if (!animar && !seMueve && !S.sucio && !S.saltar) return; // nada cambia: no se dibuja
    if (animar) S.t += dt;
    const instantaneo = !animar || S.saltar;
    componer(S.p, dt, !instantaneo, Math.abs(S.p - antes) / Math.max(dt, 1e-3));
    // Movimiento reducido: pose fija elegida. Con las animaciones detenidas a mano, la pose se congela donde estaba.
    if (L.reducido) S.colibri.asentar(S.p > DESPEGUE && S.p < POSADA);
    S.saltar = false;
    S.sucio = false;
    // Ensayo (?descenso=): baja un nivel al pasar por cada avance pedido, esté lo que esté en cuadro.
    if (S.ensayo?.length && S.p >= S.ensayo[0]) {
      S.ensayo.shift();
      bajarCalidad(null, 'ensayo con ?descenso=').catch(ctx.alFallar);
    }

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
    const mundos = {};
    for (const id of S.camino?.orden ?? []) {
      const e = S.mundos.get(id);
      const M = S.camino.momentos[id];
      mundos[id] = {
        montado: e?.estado === 'listo', visible: Boolean(e?.visible && e?.estado === 'listo'),
        progreso: e?.visible ? redondear(e.progreso, 3) : null, montaje_ms: e?.montaje_ms ?? null,
        presupuesto: e?.m?.presupuesto ?? null,
        cupula: e?.cupula?.info() ?? null,
        relevo_del_nivel_anterior: S.relevos?.has(id) ?? false,
        nivel: e?.estado === 'listo' ? e.nivel ?? null : null,
        estado: e?.estado ?? null,
        ascendido_tras_fallo: e?.ascendido === true,
        fallos_de_montaje: S.fallos?.get(id) ?? 0,
        tramo: { se_monta_desde: redondear(M.montar_desde, 3), se_ve_desde: M.desde, parada: M.parada, dentro: M.dentro, fuera_de_cuadro_desde: M.fuera },
      };
    }
    const haces = [...S.rel.paradas, S.rel.cierre].map((h, k) => (h ? { cual: k < 3 ? `parada-${S.camino.orden[k]}` : 'cierre', visible: h.grupo.visible, ...h.info?.() } : null)).filter(Boolean);
    window.__medidas = {
      encargo: 'ES-0035',
      modo: '3d',
      three: THREE.REVISION,
      webgl: ctx.webgl,
      advertencia: ctx.webgl.software ? 'WebGL por software (SwiftShader/llvmpipe): estas cifras no representan un equipo real.' : null,
      formato: S.formato,
      avance: redondear(S.p, 4),
      movimiento_reducido: L.reducido,
      animaciones_detenidas: L.pausado,
      en_pausa_bajo_el_cierre: Boolean(L.oculto),
      calidad: { nivel: S.nivel, forzada: S.forzada, motivo: S.motivo, ajustes: NIVELES[S.nivel], antialias_del_contexto: antialias, umbral_descenso_ms: UMBRAL_MS, descensos: S.descensos },
      luz: S.luzUsada,
      universo: universo ? { clave: ctx.config.universo, ambiente: S.ambiente?.info() ?? null } : null,
      colibri: S.colibri ? { tipo: S.modoColibri === 'sprite' ? 'prerenderizado' : 'glb', hojas: S.colibri.hojas ?? null, archivo: S.colibri.archivo, bytes: S.colibri.bytes, triangulos: S.colibri.triangulos, material: S.colibri.material, clips: S.colibri.clips, fase_de_vuelo: redondear(S.colibri.fase) } : null,
      mundos,
      relaciones: haces,
      renderer_info: { llamadas_de_dibujo: i.render.calls, triangulos: i.render.triangles, puntos: i.render.points, lineas: i.render.lines, geometrias: i.memory.geometries, texturas: i.memory.textures, programas: i.programs?.length ?? null },
      lienzo: { ancho_px: lienzo.width, alto_px: lienzo.height, relacion_pixeles_usada: renderer.getPixelRatio(), relacion_pixeles_dispositivo: window.devicePixelRatio },
      cuadro_ms: estadisticas(S.cuadros),
      render_cpu_ms: estadisticas(S.cpu),
      pagina: { pintura: ctx.pintura, importacion_3d_inicio_ms: redondear(ctx.importacion_inicio_ms), lista_ms: S.lista_ms ?? null },
      nota: 'cuadro_ms = diferencia entre marcas de requestAnimationFrame de los últimos cuadros dibujados (hasta 120); render_cpu_ms = duración de render() en el hilo principal, sin esperar a la GPU. renderer_info es del último cuadro: lo que se dibuja en este avance, no lo que hay montado.',
    };
  }

  // ───────── arranque ─────────
  new ResizeObserver(ajustarTamano).observe(marco);
  await montar();
  requestAnimationFrame(cuadro);
  await dosCuadros();
  S.lista_ms = Math.round(performance.now());
  publicar();

  return {
    /** Lleva la película al avance p sin transición y resuelve cuando el encuadre está dibujado (con sus mundos montados). */
    async asentar() {
      // Se repite si durante la espera arrancó otro montaje (un descenso de calidad, un cambio de formato).
      for (;;) {
        const montaje = S.montando;
        await montaje;
        S.saltar = true;
        S.sucio = true;
        await dosCuadros();
        while (S.pendientes.size) {
          await Promise.all([...S.pendientes]);
          S.saltar = true;
          S.sucio = true;
          await dosCuadros();
        }
        if (montaje === S.montando) break;
      }
      publicar();
    },
    marcarSucio() { S.sucio = true; },
  };
}
