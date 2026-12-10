// Trayectoria del colibrí y de la cámara, por formato. Todo es función del avance p (0…1): no hay
// estado ni tiempo aquí, así que cualquier punto del recorrido aguanta parado y al revés.
// Convención: rumbo ψ → frente = (cos ψ, 0, sin ψ), derecha = (−sin ψ, 0, cos ψ).
// Ángulo de cámara θ (grados) alrededor del colibrí: 0 = delante, +90 = su costado derecho, ±180 = detrás.
import * as THREE from 'three';

/** Avances de las seis anclas (los seis momentos con texto). */
export const ANCLAS = [0, 0.2, 0.4, 0.6, 0.8, 1];
/** El colibrí está en reposo antes de DESPEGUE y después de POSADA; entre medias, vuela. */
export const DESPEGUE = 0.13;
export const POSADA = 0.965;
const SALIDA = 0.14; // el recorrido empieza un instante después de despegar

// Claves de la cámara: avance de cada columna de las tablas de abajo.
const CLAVES = [0, 0.08, 0.14, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1];

/**
 * Composición por formato. No es un mismo plano recortado: cambian la posición de los mundos
 * (en horizontal se reparten a los lados; en vertical el viaje desciende y los mundos se apilan),
 * la distancia de parada, la lente, el tamaño del colibrí y dónde cae en el encuadre.
 * theta: monótona, el giro nunca cambia de sentido. cx, cy: dónde cae el punto de mira (−1…1).
 */
export const COMPOSICION = {
  escritorio: {
    mundos: { gastro: [70, -5, -26], travel: [128, 7, 30], operis: [196, -2, -22] },
    parada: 48,
    primer_mundo_desde: 0.16,
    // Final: el colibrí sale hacia un costado y se vuelve; los tres mundos quedan a su espalda como un triángulo.
    final: { pos: [133, 46, 172], dir: [0, 0.15, 1], foco: [131, 2, -4], desvio: -6 },
    theta: [58, 0, -90, -160, -178, -188, -189, -190, -191, -192, -250, -320],
    dist: [5.6, 4.0, 4.4, 5.2, 5.6, 7.0, 5.8, 7.0, 5.8, 7.0, 6.5, 5.4],
    elev: [3, -3, 2, 9, 10, 7, 10, 7, 10, 7, 12, 23],
    mira: [0, 0, 0, 0.05, 0.3, 0.85, 0.35, 0.85, 0.35, 0.85, 0.7, 0.9],
    alinea: [0, 0, 0, 0, 0.5, 1, 0.4, 1, 0.4, 1, 0.3, 0],
    campo: [27, 27, 27, 29, 31, 33, 32, 33, 32, 33, 36, 38],
    cx: [0.34, 0.12, 0, 0.1, -0.1, -0.28, -0.1, -0.28, -0.1, -0.28, -0.05, 0.1],
    cy: [0.02, 0, 0, 0.02, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.1, 0.24],
    niebla: [0.016, 0.016, 0.016, 0.016, 0.014, 0.011, 0.014, 0.011, 0.014, 0.011, 0.006, 0.0026],
  },
  movil: {
    mundos: { gastro: [70, 6, -10], travel: [132, -6, 12], operis: [198, -16, -8] },
    parada: 56,
    primer_mundo_desde: 0.25, // en vertical, a p = 0,2 el primer mundo quedaría cortado por el borde
    // Final: el colibrí sigue de frente y sube; la cámara mira atrás y abajo, y los mundos quedan apilados en profundidad.
    final: { pos: [308, 80, 0], dir: [1, 0.25, 0], foco: [150, -6, 2], desvio: 0 },
    theta: [58, 0, -90, -168, -178, -180, -180, -180, -180, -180, -250, -320],
    dist: [6.6, 5.0, 5.4, 6.2, 6.8, 8.5, 7.0, 8.5, 7.0, 8.5, 7.5, 6.6],
    elev: [4, -2, 3, 12, 14, 11, 14, 11, 14, 11, 10, 10],
    mira: [0, 0, 0, 0.02, 0.3, 0.85, 0.35, 0.85, 0.35, 0.85, 0.7, 0.9],
    alinea: [0, 0, 0, 0, 0.5, 1, 0.4, 1, 0.4, 1, 0.3, 0],
    campo: [40, 40, 40, 42, 44, 48, 46, 48, 46, 48, 52, 54],
    cx: [0, 0, 0, 0.1, 0, 0, 0, 0, 0, 0, 0, 0],
    cy: [0.3, 0.2, 0.2, 0.2, 0.2, 0.3, 0.2, 0.3, 0.2, 0.3, 0.16, 0.08],
    niebla: [0.012, 0.012, 0.012, 0.012, 0.011, 0.009, 0.011, 0.009, 0.011, 0.009, 0.006, 0.003],
  },
};

const grados = THREE.MathUtils.degToRad;
const fijar = THREE.MathUtils.clamp;
const suave = (a, b, x) => { const t = fijar((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/** Interpolación cúbica monótona (Fritsch–Carlson) con pendiente nula en los extremos. */
function curva(xs, ys) {
  const n = xs.length;
  const h = [];
  const d = [];
  const m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) { h[i] = xs[i + 1] - xs[i]; d[i] = (ys[i + 1] - ys[i]) / h[i]; }
  for (let i = 1; i < n - 1; i++) {
    m[i] = d[i - 1] * d[i] <= 0 ? 0
      : (3 * (h[i - 1] + h[i])) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
  }
  return (x) => {
    const v = fijar(x, xs[0], xs[n - 1]);
    let i = 0;
    while (i < n - 2 && v > xs[i + 1]) i++;
    const t = (v - xs[i]) / h[i];
    const t2 = t * t;
    const t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i]
      + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1];
  };
}

const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);

function hermite(p0, t0, p1, t1, s, salida) {
  const s2 = s * s;
  const s3 = s2 * s;
  return salida.set(0, 0, 0)
    .addScaledVector(p0, 2 * s3 - 3 * s2 + 1).addScaledVector(t0, s3 - 2 * s2 + s)
    .addScaledVector(p1, -2 * s3 + 3 * s2).addScaledVector(t1, s3 - s2);
}
function hermiteDerivada(p0, t0, p1, t1, s, salida) {
  const s2 = s * s;
  return salida.set(0, 0, 0)
    .addScaledVector(p0, 6 * s2 - 6 * s).addScaledVector(t0, 3 * s2 - 4 * s + 1)
    .addScaledVector(p1, -6 * s2 + 6 * s).addScaledVector(t1, 3 * s2 - 2 * s);
}

const mezclarAngulo = (a, b, t) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;

/** Construye el camino de un formato («escritorio» o «movil»). */
export function crearCamino(formato) {
  const C = COMPOSICION[formato];
  const mundos = Object.fromEntries(Object.entries(C.mundos).map(([id, pos]) => [id, V(pos)]));
  const orden = Object.keys(C.mundos);

  // Paradas del colibrí: frente a cada mundo, a «parada» unidades, llegando con el pico hacia él.
  const nodos = [{ p: SALIDA, pos: new THREE.Vector3(0, 0, 0), dir: new THREE.Vector3(1, 0, 0) }];
  orden.forEach((id, i) => {
    const previo = nodos.at(-1).pos;
    const dir = mundos[id].clone().sub(previo).normalize();
    nodos.push({ p: ANCLAS[i + 2], pos: mundos[id].clone().addScaledVector(dir, -C.parada), dir });
  });
  nodos.push({ p: 1, pos: V(C.final.pos), dir: V(C.final.dir).normalize() });
  const tramos = [];
  for (let i = 0; i < nodos.length - 1; i++) {
    const a = nodos[i];
    const b = nodos[i + 1];
    const largo = a.pos.distanceTo(b.pos) * 0.5;
    tramos.push({ a, b, ta: a.dir.clone().multiplyScalar(largo), tb: b.dir.clone().multiplyScalar(largo) });
  }

  const foco = V(C.final.foco);
  const thetaFinal = grados(C.theta.at(-1));
  // Rumbo final: el colibrí gira sobre sí mismo hasta que los mundos quedan a su espalda vistos
  // desde la cámara (θ final), con un desvío para que no se monte sobre ellos.
  const haciaFoco = Math.atan2(foco.z - C.final.pos[2], foco.x - C.final.pos[0]);
  const rumboFinal = haciaFoco + grados(C.final.desvio) - thetaFinal - Math.PI;

  const tabla = Object.fromEntries(['theta', 'dist', 'elev', 'mira', 'alinea', 'campo', 'cx', 'cy', 'niebla']
    .map((k) => [k, curva(CLAVES, C[k])]));

  const tmp = new THREE.Vector3();
  const tan = new THREE.Vector3();

  /** Posición y tangente del colibrí en p. */
  function ave(p, pos = new THREE.Vector3()) {
    if (p <= SALIDA) { tan.set(1, 0, 0); return { pos: pos.set(0, 0, 0), tan, vivo: 0 }; }
    const T = tramos.find((t) => p <= t.b.p) ?? tramos.at(-1);
    const u = fijar((p - T.a.p) / (T.b.p - T.a.p), 0, 1);
    const s = u * u * (3 - 2 * u);
    hermite(T.a.pos, T.ta, T.b.pos, T.tb, s, pos);
    hermiteDerivada(T.a.pos, T.ta, T.b.pos, T.tb, s, tan).normalize();
    return { pos, tan, vivo: Math.min(1, 4 * u * (1 - u)) };
  }

  function rumbo(p) {
    const r = ave(p, tmp);
    const psi = Math.atan2(r.tan.z, r.tan.x);
    return mezclarAngulo(psi, rumboFinal, suave(0.84, 1, p));
  }

  const focoMovil = new THREE.Vector3();
  /** Punto del universo al que tiende la mirada: el mundo del tramo y, al final, el conjunto. */
  function puntoDeInteres(p) {
    const [g, t, o] = orden.map((id) => mundos[id]);
    if (p <= 0.4) return focoMovil.copy(g);
    if (p <= 0.6) return focoMovil.lerpVectors(g, t, suave(0.44, 0.58, p));
    if (p <= 0.8) return focoMovil.lerpVectors(t, o, suave(0.64, 0.78, p));
    return focoMovil.lerpVectors(o, foco, suave(0.82, 0.96, p));
  }

  const E = {
    ave: new THREE.Vector3(), rumbo: 0, cabeceo: 0, alabeo: 0,
    camara: new THREE.Vector3(), mira: new THREE.Vector3(), campo: 30, cx: 0, cy: 0,
    niebla: 0.016, mundos: {}, relaciones: 0,
  };
  const frente = new THREE.Vector3();
  const derecha = new THREE.Vector3();

  /** Todo lo que la escena necesita saber en el avance p. Devuelve siempre el mismo objeto. */
  function evaluar(p) {
    const r = ave(p, E.ave);
    const psi = rumbo(p);
    const e = 0.004;
    const giro = Math.atan2(Math.sin(rumbo(p + e) - rumbo(p - e)), Math.cos(rumbo(p + e) - rumbo(p - e))) / (2 * e);
    ave(p, E.ave); // rumbo() reutiliza el vector temporal: se recalcula la tangente de p
    E.rumbo = psi;
    E.cabeceo = Math.asin(fijar(tan.y, -1, 1)) * 0.7 * r.vivo;
    E.alabeo = fijar(giro * 0.05, -0.4, 0.4);

    // «alinea»: ante un mundo, la cámara se coloca respecto a la línea colibrí → mundo (no respecto al
    // rumbo), para que el colibrí caiga siempre en el mismo sitio del encuadre suba o baje el camino.
    const interes = puntoDeInteres(p);
    const al = tabla.alinea(p);
    const dx = interes.x - E.ave.x;
    const dy = interes.y - E.ave.y;
    const dz = interes.z - E.ave.z;
    const psiCam = mezclarAngulo(psi, Math.atan2(dz, dx), al);
    const th = grados(tabla.theta(p));
    const el = grados(tabla.elev(p)) - Math.atan2(dy, Math.hypot(dx, dz)) * al;
    const d = tabla.dist(p);
    frente.set(Math.cos(psiCam), 0, Math.sin(psiCam));
    derecha.set(-Math.sin(psiCam), 0, Math.cos(psiCam));
    E.camara.copy(E.ave)
      .addScaledVector(frente, d * Math.cos(el) * Math.cos(th))
      .addScaledVector(derecha, d * Math.cos(el) * Math.sin(th));
    E.camara.y += d * Math.sin(el);
    E.mira.lerpVectors(E.ave, interes, tabla.mira(p));
    E.campo = tabla.campo(p);
    E.cx = tabla.cx(p);
    E.cy = tabla.cy(p);
    E.niebla = tabla.niebla(p);

    // Revelación: cada mundo se enciende al acercarse y ya no se apaga.
    E.mundos[orden[0]] = suave(C.primer_mundo_desde, 0.38, p);
    E.mundos[orden[1]] = suave(0.42, 0.58, p);
    E.mundos[orden[2]] = suave(0.62, 0.78, p);
    E.relaciones = fijar((p - 0.42) / 0.56, 0, 1);
    return E;
  }

  return { formato, mundos, orden, ave, evaluar };
}
