// Cámara por intención (ES-0047, commit 1030e62). Sin dependencias.
// Añadido por ES-0050, marcado con «explorando»: en el momento de exploración el cursor y el dedo
// exploran; de ahí solo saca un gesto claro (AJUSTES.claro), el teclado o el menú.
//
// El gesto dice ADÓNDE; la cámara decide CÓMO: cada viaje tiene su duración y su curva, siempre
// termina en un ancla y un gesto nunca salta más de un momento. El menú puede saltar a cualquiera.
//
//   import { crearCamara } from './camara.js';
//   const camara = crearCamara({ alLlegar: ({ id }) => marcarMenu(id) });
//   function ciclo(ahora) {
//     const c = camara.avanzar(ahora);          // c.p: 0 = descubrir … 3 = propósito (continuo)
//     escena.position.z = c.p * SEPARACION;     // c.p es la posición FINAL: no volver a suavizarla
//     textos.forEach((t, i) => { t.style.opacity = camara.texto(i); });
//     requestAnimationFrame(ciclo);
//   }
//   boton.onclick = () => camara.ir('ecosistema');
//
// Dentro del ecosistema: camara.enfocar('gastro') acerca a un mundo; c.focos.gastro va de 0 a 1.
// Un elemento con el atributo data-camara-libre (una lista con scroll propio) no mueve la cámara.

export const MOMENTOS = ['descubrir', 'filosofia', 'ecosistema', 'proposito'];

export const AJUSTES = {
  /** Segundos de cada viaje hacia delante: [0→1, 1→2, 2→3]. Llegar al ecosistema es la gran vista. */
  duraciones: [1.5, 1.8, 1.5],
  /** Volver dura un poco menos: ya se conoce el camino. */
  regreso: 0.85,
  /** Salto desde el menú pasando por encima de n momentos (n >= 2): crece poco y tiene techo. */
  salto: (n) => Math.min(1.5 + 0.45 * (n - 1), 2.6),
  /** Velocidad con la que arranca un viaje, en veces la velocidad media. 0 = tarda en notarse. */
  arranque: 0.4,
  /** Segundos en que se disuelve la velocidad que traía la cámara al cambiar de rumbo. */
  inercia: 0.12,
  /** Píxeles de rueda o trackpad que comprometen un viaje. Antes de eso la cámara ya se asoma. */
  umbralRueda: 40,
  /** Cuánto se asoma antes de comprometerse (en momentos). */
  asomo: 0.05,
  /** Milisegundos sin eventos de rueda tras los que el gesto se da por terminado. */
  silencio: 180,
  /** Otro gesto en el mismo sentido suma un momento solo si el viaje actual ya va por aquí. */
  encadenar: 0.6,
  /** Segundos de lectura garantizados antes de que una rueda que no se suelta pase al siguiente. */
  lectura: 0.9,
  /** Alto de pantalla que hay que arrastrar con el dedo para recorrer un momento entero. */
  dedoPorMomento: 0.75,
  /** Velocidad del dedo (momentos/s) a partir de la cual soltar cuenta como impulso. */
  impulsoDedo: 0.3,
  /** Si no hubo impulso, cuánto hay que haber arrastrado para no volver atrás. */
  arrastreMinimo: 0.18,
  /** Tope de velocidad de la cámara mientras el dedo la arrastra (momentos/s). */
  velocidadArrastreMaxima: 2.4,
  /** Tope de la velocidad con la que la cámara sale al soltar un impulso (momentos/s). */
  velocidadDedoMaxima: 1.8,
  /** Empujón que recibe al pedir seguir más allá del primer o del último momento. */
  rebote: 0.6,
  /** Rapidez del enfoque de un mundo: 5,9 llega al 95 % en 0,8 s. */
  enfoque: 5.9,
  /** Qué es «un gesto claro» explorando: píxeles de rueda (unas tres muescas, que pueden llegar
   *  separadas hasta `silencio` ms) o un deslizamiento del dedo de esa fracción del alto de la
   *  pantalla; con impulso basta con menos. */
  claro: { rueda: 240, silencio: 450, dedo: 0.28, conImpulso: 0.16 },
};

const limitar = (v, a, b) => Math.min(Math.max(v, a), b);
const suave = (x) => { const t = limitar(x, 0, 1); return t * t * (3 - 2 * t); };

/** Curva de quinto grado: de 0 a D en τ ∈ [0,1], saliendo con velocidad V y llegando quieta. */
function curva(tau, D, V) {
  const c3 = 10 * D - 6 * V, c4 = -15 * D + 8 * V, c5 = 6 * D - 3 * V;
  const t2 = tau * tau, t3 = t2 * tau, t4 = t3 * tau;
  return {
    x: V * tau + c3 * t3 + c4 * t4 + c5 * t4 * tau,
    v: V + 3 * c3 * t2 + 4 * c4 * t3 + 5 * c5 * t4,
  };
}

/**
 * @param {object}   [o]
 * @param {string[]} [o.momentos]     ids en orden; cada uno es un ancla (0, 1, 2…).
 * @param {string}   [o.exploracion]  id del momento donde se pueden enfocar mundos.
 * @param {string|number} [o.inicio]  momento en el que arranca.
 * @param {EventTarget} [o.elemento]  dónde se escuchan los gestos (window).
 * @param {boolean}  [o.reducido]     fuerza movimiento reducido; si falta, se lee del sistema.
 * @param {object}   [o.ajustes]      cambia valores de AJUSTES.
 * @param {Function} [o.alSalir]      ({ desde, hacia, id }) al empezar un viaje.
 * @param {Function} [o.alLlegar]     ({ indice, id }) al descansar en un ancla.
 * @param {Function} [o.alEnfocar]    (id | null).
 */
export function crearCamara(o = {}) {
  const ids = o.momentos ?? MOMENTOS;
  const ultimo = ids.length - 1;
  const A = { ...AJUSTES, ...o.ajustes };
  const exploracion = ids.indexOf(o.exploracion ?? 'ecosistema');
  const elemento = o.elemento ?? window;
  const consultaReducido = o.reducido === undefined ? matchMedia('(prefers-reduced-motion: reduce)') : null;
  const reducido = () => (consultaReducido ? consultaReducido.matches : o.reducido);

  const indiceDe = (m) => {
    const i = typeof m === 'number' ? m : ids.indexOf(m);
    return i < 0 ? null : limitar(Math.round(i), 0, ultimo);
  };

  let p = indiceDe(o.inicio ?? 0) ?? 0;
  let v = 0;
  let estado = 'reposo';          // reposo | asomo | arrastre | viaje
  let desde = Math.round(p);
  let hacia = Math.round(p);
  let viaje = null;
  let llegada = -1e9;
  let reloj = 0;                  // segundos de animación (un parón no hace saltar la cámara)
  let anterior = null;
  let fundido = 1;
  let bloqueada = false;
  let foco = null;
  const focos = {};               // id -> { x: peso 0..1, v }
  // explorando: quieta (o asomándose) en el momento donde la persona anda eligiendo
  const explorando = () => (estado === 'reposo' || estado === 'asomo') && hacia === exploracion;

  // ---------- viajes ----------
  function salir(destino) {
    o.alSalir?.({ desde, hacia: destino, id: ids[destino] });
  }

  function descansar(i) {
    p = hacia = desde = i;
    v = 0;
    viaje = null;
    estado = 'reposo';
    llegada = reloj;
    o.alLlegar?.({ indice: i, id: ids[i] });
  }

  /** Lleva la cámara a un ancla desde donde esté y con la velocidad que lleve. */
  function viajar(destino, origen = Math.round(p)) {
    destino = limitar(destino, 0, ultimo);
    const cambia = destino !== hacia || estado !== 'viaje';
    desde = origen;
    if (destino !== exploracion) enfocar(null);
    if (reducido()) {
      // Sin viaje: corte y fundido. La escena lee c.fundido.
      const mismo = destino === Math.round(p) && Math.abs(p - destino) < 0.001;
      if (!mismo) { salir(destino); fundido = 0; }
      descansar(destino);
      return;
    }
    const D = destino - p;
    if (Math.abs(D) < 0.002 && Math.abs(v) < 0.02) { descansar(destino); return; }

    const distancia = Math.abs(D);
    let T;
    if (distancia > 1.5) {
      T = A.salto(Math.round(distancia));
    } else {
      const tramo = A.duraciones[limitar(Math.floor(Math.min(p, destino) + 0.001), 0, A.duraciones.length - 1)] ?? 1.5;
      T = tramo * (D < 0 ? A.regreso : 1) * Math.max(0.45, Math.sqrt(distancia));
    }
    // La curva siempre avanza hacia el destino; la diferencia con la velocidad que ya traía la
    // cámara se disuelve aparte, así nunca hay un salto de velocidad al cambiar de rumbo.
    let k = distancia > 0.002 && v * D > 0 ? (v * T) / D : 0;
    if (k > 2.5) { T = Math.max(0.8, (2.5 * distancia) / Math.abs(v)); k = Math.min((v * T) / D, 2.5); }
    k = Math.max(k, A.arranque);
    const parado = Math.abs(v) < 0.02;
    const V = k * D;
    viaje = { x0: p, D, T, V, t: 0, resto: parado ? 0 : v - V / T };
    if (parado) v = V / T;
    hacia = destino;
    estado = 'viaje';
    if (cambia && destino !== origen) salir(destino);
  }

  /** Un paso adelante (+1) o atrás (-1) pedido con un gesto. */
  function paso(dir) {
    if (foco !== null) { enfocar(null); if (estado === 'asomo') viajar(hacia); return; }
    // una vuelta al propio ancla (desde === hacia) cuenta como estar en reposo
    if (estado === 'viaje' && desde !== hacia) {
      const sentido = Math.sign(viaje.D);
      if (dir === sentido) {
        const avance = limitar((p - viaje.x0) / viaje.D, 0, 1);
        if (avance >= A.encadenar) viajar(hacia + dir, hacia);
      } else {
        // dar la vuelta: al ancla que quedó justo detrás
        const atras = dir > 0 ? Math.ceil(p) : Math.floor(p);
        viajar(atras, hacia);
      }
      return;
    }
    const base = estado === 'reposo' ? Math.round(p) : hacia;
    if (base + dir < 0 || base + dir > ultimo) {
      // no hay más camino: cede un poco y vuelve, para que el gesto no parezca ignorado
      v = dir * A.rebote;
      viajar(base, base);
      return;
    }
    viajar(base + dir, base);
  }

  function ir(momento, { sinViaje = false } = {}) {
    const i = indiceDe(momento);
    if (i === null) return false;
    enfocar(null);
    rueda.gastado = true;
    dedo = null;
    if (sinViaje) { v = 0; salir(i); descansar(i); return true; }
    viajar(i, Math.round(p));
    return true;
  }

  function enfocar(id) {
    if (id === foco) return;
    foco = id;
    if (id !== null) {
      focos[id] ??= { x: 0, v: 0 };
      if (hacia !== exploracion) viajar(exploracion);
    }
    o.alEnfocar?.(id);
  }

  // ---------- rueda y trackpad ----------
  // Un gesto = como mucho un viaje. La inercia del trackpad llega como cientos de eventos que
  // decaen: se descartan hasta que haya silencio, cambio de sentido o un empujón claramente nuevo.
  const rueda = { ultimo: -1e9, acumulado: 0, gastado: false, signo: 0, pico: 0, media: 0, valle: 0, comprometido: 0, umbral: A.umbralRueda, silencio: A.silencio };

  function enRueda(e) {
    if (bloqueada || e.ctrlKey || e.defaultPrevented || e.target?.closest?.('[data-camara-libre]')) return;
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    e.preventDefault();
    const unidad = e.deltaMode === 1 ? 40 : e.deltaMode === 2 ? innerHeight : 1;
    const d = e.deltaY * unidad;
    if (!d) return;
    const ahora = performance.now();
    const magnitud = Math.abs(d);
    const signo = Math.sign(d);

    const firme = explorando();
    rueda.umbral = firme ? A.claro.rueda : A.umbralRueda;
    rueda.silencio = firme ? A.claro.silencio : A.silencio;
    const silencio = ahora - rueda.ultimo > rueda.silencio;
    const vuelta = signo !== rueda.signo && magnitud >= 8;
    const empujon = rueda.gastado && ahora - rueda.comprometido > 300 && magnitud > Math.max(24, rueda.valle * 3);
    if (silencio || vuelta || empujon) {
      Object.assign(rueda, { acumulado: 0, gastado: false, signo, pico: 0, media: magnitud, valle: magnitud });
    }
    rueda.ultimo = ahora;
    rueda.pico = Math.max(rueda.pico, magnitud);
    rueda.media += (magnitud - rueda.media) * 0.35;
    rueda.valle = Math.min(rueda.valle, rueda.media);

    if (rueda.gastado) {
      // rueda que no se suelta (no es inercia, porque no decae): pasa al siguiente tras leer
      const sostenida = !firme && magnitud >= rueda.pico * 0.8 && estado === 'reposo' && reloj - llegada >= A.lectura && ahora - rueda.comprometido > 600;
      if (!sostenida) return;
      rueda.gastado = false;
      rueda.acumulado = 0;
    }
    rueda.acumulado += d;
    if (Math.abs(rueda.acumulado) >= rueda.umbral) {
      rueda.gastado = true;
      rueda.comprometido = ahora;
      rueda.valle = rueda.media;
      paso(Math.sign(rueda.acumulado));
    } else if ((estado === 'reposo' || estado === 'asomo') && !reducido() && foco === null) {
      if (estado === 'reposo') hacia = desde = Math.round(p);
      estado = 'asomo';
    }
  }

  // ---------- dedo ----------
  // El dedo arrastra la cámara (máximo un momento); al soltar completa el viaje o vuelve.
  let dedo = null;

  function enBajar(e) {
    if (bloqueada || e.pointerType === 'mouse' || e.target?.closest?.('[data-camara-libre]')) return;
    if (dedo) { if (dedo.activo) viajar(dedo.origen); dedo = null; return; } // dos dedos: es un pellizco
    dedo = { id: e.pointerId, x: e.clientX, y: e.clientY, activo: false, muestras: [[e.timeStamp, e.clientY]] };
  }

  function enMover(e) {
    if (!dedo || e.pointerId !== dedo.id) return;
    const dx = e.clientX - dedo.x, dy = dedo.y - e.clientY;
    if (!dedo.activo) {
      if (Math.hypot(dx, dy) < 10) return;
      if (Math.abs(dx) > Math.abs(dy)) { dedo = null; return; } // horizontal: es para la escena
      dedo.activo = true;
      dedo.firme = explorando();
      dedo.y = e.clientY;
      dedo.p0 = p;
      dedo.origen = estado === 'viaje' ? limitar(Math.round(p), 0, ultimo) : Math.round(p);
      if (foco === null && !reducido()) {
        estado = 'arrastre';
        viaje = null;
        hacia = desde = dedo.origen;
      }
    }
    dedo.muestras.push([e.timeStamp, e.clientY]);
    while (dedo.muestras.length > 2 && e.timeStamp - dedo.muestras[0][0] > 100) dedo.muestras.shift();
    const recorrido = (dedo.y - e.clientY) / (innerHeight * A.dedoPorMomento);
    let meta = limitar(dedo.p0 + recorrido, dedo.origen - 1, dedo.origen + 1);
    // explorando, la cámara apenas se asoma: avisa de adónde llevaría seguir, sin llevarte
    if (dedo.firme) meta = dedo.origen + limitar(recorrido * 0.1, -0.06, 0.06);
    // en los extremos, resiste como una goma
    if (meta < 0) meta *= 0.12;
    if (meta > ultimo) meta = ultimo + (meta - ultimo) * 0.12;
    dedo.meta = meta;
    dedo.recorrido = recorrido;
  }

  function enSoltar(e) {
    if (!dedo || e.pointerId !== dedo.id) return;
    const g = dedo;
    dedo = null;
    if (!g.activo) return; // fue un toque: lo atiende la escena
    const [t0, y0] = g.muestras[0];
    const [t1, y1] = g.muestras.at(-1);
    const quieto = e.timeStamp - t1 > 90;
    const velocidad = !quieto && t1 > t0 ? ((y0 - y1) / (innerHeight * A.dedoPorMomento)) / ((t1 - t0) / 1000) : 0;
    const impulso = e.type === 'pointerup' && Math.abs(velocidad) > A.impulsoDedo;
    if (g.firme) {
      const largo = (g.y - e.clientY) / innerHeight;
      const claro = e.type === 'pointerup' && Math.abs(largo) > (impulso && velocidad * largo > 0 ? A.claro.conImpulso : A.claro.dedo);
      const sentido = claro ? Math.sign(largo) : 0;
      if (foco !== null) { if (sentido) enfocar(null); return; }
      v = 0;
      viajar(g.origen + sentido, g.origen);
      return;
    }
    const movido = (g.meta ?? p) - g.origen;
    let dir = 0;
    if (impulso) dir = Math.sign(velocidad);
    else if (e.type === 'pointerup' && Math.abs(reducido() || foco !== null ? g.recorrido : movido) > A.arrastreMinimo) {
      dir = Math.sign(reducido() || foco !== null ? g.recorrido : movido);
    }
    if (foco !== null) { if (dir) enfocar(null); return; }
    // un impulso en contra de lo arrastrado devuelve al origen, no salta al otro lado
    if (dir && movido * dir < -0.05) dir = 0;
    v = limitar(velocidad, -A.velocidadDedoMaxima, A.velocidadDedoMaxima);
    viajar(g.origen + dir, g.origen);
  }

  // ---------- teclado ----------
  function enTecla(e) {
    if (bloqueada || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'Escape' && foco !== null) { enfocar(null); return; }
    if (e.target?.closest?.('input, textarea, select, [contenteditable], [data-camara-libre]')) return;
    if (e.key === ' ' && e.target?.closest?.('button, a, summary')) return;
    let accion = null;
    if (e.key === 'ArrowDown' || e.key === 'PageDown' || (e.key === ' ' && !e.shiftKey)) accion = () => paso(1);
    else if (e.key === 'ArrowUp' || e.key === 'PageUp' || (e.key === ' ' && e.shiftKey)) accion = () => paso(-1);
    else if (e.key === 'Home') accion = () => ir(0);
    else if (e.key === 'End') accion = () => ir(ultimo);
    if (!accion) return;
    e.preventDefault();
    if (!e.repeat) accion();
  }

  const raiz = elemento === window ? document.documentElement : elemento;
  const estiloPrevio = { touchAction: raiz.style.touchAction, overscrollBehavior: raiz.style.overscrollBehavior };
  raiz.style.touchAction = 'pinch-zoom';      // sin scroll nativo, pero se puede ampliar
  raiz.style.overscrollBehavior = 'none';     // sin "tirar para recargar"
  const escuchas = [
    ['wheel', enRueda, { passive: false }],
    ['pointerdown', enBajar], ['pointermove', enMover], ['pointerup', enSoltar], ['pointercancel', enSoltar],
    ['keydown', enTecla],
  ];
  for (const [tipo, f, op] of escuchas) elemento.addEventListener(tipo, f, op);

  // ---------- cada cuadro ----------
  const publico = { p, velocidad: 0, estado, desde, hacia, id: ids[hacia], avance: 1, enReposo: true, fundido: 1, foco: null, focos: {} };

  function avanzar(ahora = performance.now()) {
    const dt = anterior === null ? 0 : limitar((ahora - anterior) / 1000, 0, 0.05);
    anterior = ahora;
    reloj += dt;

    if (estado === 'viaje') {
      viaje.t += dt;
      const tau = Math.min(viaje.t / viaje.T, 1);
      const c = curva(tau, viaje.D, viaje.V);
      const e = Math.exp(-viaje.t / A.inercia);
      p = viaje.x0 + c.x + viaje.resto * viaje.t * e;
      v = c.v / viaje.T + viaje.resto * e * (1 - viaje.t / A.inercia);
      p = limitar(p, -0.08, ultimo + 0.08);
      if (tau >= 1) descansar(hacia);
    } else if (estado === 'asomo' || (estado === 'arrastre' && dt > 0)) {
      let meta;
      if (estado === 'asomo') {
        const empuje = limitar(rueda.acumulado / rueda.umbral, -1, 1) * A.asomo;
        const fuera = (hacia === 0 && empuje < 0) || (hacia === ultimo && empuje > 0);
        meta = hacia + empuje * (fuera ? 0.5 : 1);
      } else {
        meta = dedo?.meta ?? p;
      }
      const antes = p;
      const tope = A.velocidadArrastreMaxima * dt;
      p += limitar((meta - p) * (1 - Math.exp(-dt / (estado === 'asomo' ? 0.08 : 0.04))), -tope, tope);
      if (dt > 0) v = (p - antes) / dt;
      if (estado === 'asomo' && performance.now() - rueda.ultimo > rueda.silencio) viajar(hacia, hacia);
    }

    if (fundido < 1) fundido = Math.min(1, fundido + dt / 0.3);

    // enfoque de mundos: resortes sin rebote, continuos aunque se cambie de mundo a medias
    for (const [id, f] of Object.entries(focos)) {
      const meta = id === foco ? 1 : 0;
      if (reducido()) { f.x = meta; f.v = 0; } else if (dt > 0) {
        const w = A.enfoque;
        const x = f.x - meta;
        const e = Math.exp(-w * dt);
        const j = f.v + w * x;
        f.x = meta + (x + j * dt) * e;
        f.v = (f.v - w * j * dt) * e;
      }
      publico.focos[id] = f.x;
    }

    publico.p = p;
    publico.velocidad = v;
    publico.estado = estado;
    publico.desde = desde;
    publico.hacia = hacia;
    publico.id = ids[hacia];
    publico.avance = estado === 'viaje' && desde !== hacia ? limitar((p - viaje.x0) / viaje.D, 0, 1) : 1;
    publico.enReposo = estado === 'reposo';
    publico.fundido = suave(fundido);
    publico.foco = foco;
    return publico;
  }

  /**
   * Opacidad del texto del momento i. Sale en el primer tercio del viaje y entra antes de llegar;
   * en un salto desde el menú los momentos de en medio no enseñan nada.
   */
  function texto(m) {
    const i = indiceDe(m);
    if (estado === 'viaje' && i !== desde && i !== hacia) return 0;
    return (1 - suave((Math.abs(p - i) - 0.08) / 0.37)) * suave(fundido);
  }

  return {
    avanzar,
    texto,
    ir,
    siguiente: () => paso(1),
    anterior: () => paso(-1),
    enfocar: (id) => enfocar(id ?? null),
    /** Mientras haya un diálogo o un formulario abierto, los gestos no mueven la cámara. */
    bloquear(si) {
      bloqueada = Boolean(si);
      if (!bloqueada) return;
      dedo = null;
      // a medio arrastre o asomo no puede quedarse: vuelve a su ancla
      if (estado === 'arrastre' || estado === 'asomo') viajar(hacia, hacia);
    },
    get momentos() { return ids; },
    destruir() {
      for (const [tipo, f, op] of escuchas) elemento.removeEventListener(tipo, f, op);
      Object.assign(raiz.style, estiloPrevio);
    },
  };
}
