// ES-0029 · Mundo de Travel — «Telar de noches».
// Prototipo de laboratorio. No es el sitio ni dirección artística aprobada.
//
// Idea espacial: el espacio es un tejido. La urdimbre son las noches (meridianos de un tonel
// hueco); la trama son las estancias: tramos de luz con principio y fin, tendidos cada uno en
// su carril, que nunca se pisan. Todo el tejido gira despacio a través de una única costura
// fija: «esta noche». Lo que la costura atraviesa está habitado y es cálido; lo que aún no
// llega es contorno azul; lo que ya pasó es brasa que se apaga hacia la espalda del tonel.
//
// Contrato:
//   crearMundo({ THREE, calidad, movimientoReducido }) → { grupo, actualizar(t, progreso), liberar(), anclajes, presupuesto }
//   - calidad: 'alto' | 'medio' | 'bajo'
//   - t en segundos (el mundo vive por tiempo); progreso 0–1 = acercamiento
//   - contenido en ±10 unidades alrededor del origen de `grupo`
//   - no toca la cámara, el fondo ni el renderizador de quien lo aloja
//   - sin Math.random(): todo sale de una semilla fija

const NOCHES = 96;      // divisiones de la urdimbre (una vuelta completa)
const RADIO = 6.2;      // radio del tonel en el ecuador
const ALTO = 7.0;       // semialtura del tonel sobre su eje
const CURVA = 0.22;     // cuánto se cierra el tonel hacia las bocas
const SEMILLA = 20261210;
const VELOCIDAD = 1 / 7;   // noches por segundo que atraviesan la costura
const GIRO_REPOSO = 11.3;  // fase fija para movimiento reducido

const NIVELES = {
  alto: { carriles: 56, segmentos: 8, polvo: 1800, pasoUrdimbre: 1, segAnillo: 64, segMeridiano: 16 },
  medio: { carriles: 40, segmentos: 6, polvo: 900, pasoUrdimbre: 1, segAnillo: 48, segMeridiano: 12 },
  bajo: { carriles: 26, segmentos: 4, polvo: 320, pasoUrdimbre: 2, segAnillo: 32, segMeridiano: 8 },
};

// ───────────────────────────── orientación y anclajes (sin THREE) ─────────────────────────────

const norm = (v) => { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; };
const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const punto = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

/** Eje del tonel, dirección de la costura y tercer eje, en coordenadas de `grupo`. */
const EJE = norm([0.58, 0.34, 0.74]);
const HACIA = [-0.35, 0.45, 1.0];
const COSTURA = norm(HACIA.map((c, i) => c - punto(HACIA, EJE) * EJE[i]));
const TERCERO = cruz(COSTURA, EJE);

/** De coordenadas del telar (x hacia la costura, y sobre el eje, z = porvenir) a las del grupo. */
const aGrupo = (x, y, z) => [0, 1, 2].map((i) => +(COSTURA[i] * x + EJE[i] * y + TERCERO[i] * z).toFixed(4));
const enTejido = (noches, y, factor) => {
  const ang = (noches * 2 * Math.PI) / NOCHES;
  const r = RADIO * (1 - CURVA * (y / ALTO) ** 2) * factor;
  return [Math.cos(ang) * r, y, Math.sin(ang) * r];
};
const direccionRadial = (noches) => {
  const ang = (noches * 2 * Math.PI) / NOCHES;
  return aGrupo(Math.cos(ang), 0, Math.sin(ang));
};

/**
 * Puntos donde este mundo se deja «enganchar». Son anclajes ARTÍSTICOS para la película:
 * no describen ninguna integración ni flujo de datos entre productos.
 */
export const anclajes = [
  { id: 'llegada', posicion: aGrupo(0, ALTO + 1.5, 0), direccion: aGrupo(0, -1, 0), papel: 'Boca por la que entran la cámara y el colibrí, sobre el eje.' },
  { id: 'esta-noche', posicion: aGrupo(RADIO, 0, 0), direccion: aGrupo(1, 0, 0), papel: 'Centro de la costura: el único punto fijo del mundo. Aquí se suspende el colibrí.' },
  { id: 'porvenir', posicion: aGrupo(...enTejido(18, 2.5, 1.3)), direccion: direccionRadial(18), papel: 'Lado de lo que aún no llega: de aquí puede salir un hilo hacia otro mundo.' },
  { id: 'memoria', posicion: aGrupo(...enTejido(-20, -3, 1.3)), direccion: direccionRadial(-20), papel: 'Lado de lo ya pasado: aquí puede llegar un hilo desde otro mundo.' },
  { id: 'salida', posicion: aGrupo(0, -(ALTO + 1.5), 0), direccion: aGrupo(0, -1, 0), papel: 'Boca opuesta: por donde la película sigue hacia el siguiente mundo.' },
];

/** Geometría del mundo que necesita quien lo encuadra (unidades de `grupo`). */
export const medidasDelMundo = { radio: RADIO, semialto: ALTO, radioEnvolvente: 9.6, eje: EJE.map((c) => +c.toFixed(4)), costura: COSTURA.map((c) => +c.toFixed(4)) };

// ───────────────────────────── azar con semilla ─────────────────────────────

function azar(semilla) {
  let a = semilla >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const DURACIONES = [1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 5, 7];
const HUECOS = [0, 0, 1, 1, 1, 2, 3, 5];

/** Reparte estancias en cada carril: tramos de 1 a 7 noches que nunca se solapan. */
function tejer(carriles) {
  const r = azar(SEMILLA);
  const datos = [];
  for (let c = 0; c < carriles; c++) {
    const yn = carriles === 1 ? 0 : -1 + (2 * (c + 0.5)) / carriles;
    const raleo = 0.92 * Math.abs(yn) ** 2.2; // el tejido se deshilacha hacia las bocas
    let noche = Math.floor(r() * 4);
    for (;;) {
      const dur = DURACIONES[Math.floor(r() * DURACIONES.length)];
      const hueco = HUECOS[Math.floor(r() * HUECOS.length)];
      const semilla = r();
      const descartar = r() < raleo;
      if (noche + dur > NOCHES) break;
      if (!descartar) datos.push(yn, noche, dur, semilla);
      noche += dur + hueco;
    }
  }
  return new Float32Array(datos);
}

// ───────────────────────────── sombreadores ─────────────────────────────

const COMUN = /* glsl */`
  const float DOS_PI = 6.28318530718;
  const vec3 AZUL = vec3(0.14, 0.32, 0.86);
  const vec3 AZUL_CLARO = vec3(0.40, 0.58, 0.96);
  const vec3 AZUL_HONDO = vec3(0.06, 0.12, 0.36);
  const vec3 AMBAR = vec3(1.0, 0.46, 0.15);
  const vec3 LUMBRE = vec3(1.0, 0.70, 0.36);
  const vec3 LIMA = vec3(0.66, 0.88, 0.26);
  uniform float uGiro;
  uniform float uAbrir;
  float relativa(float noche) { return mod(noche - uGiro + ${(NOCHES / 2).toFixed(1)}, ${NOCHES.toFixed(1)}) - ${(NOCHES / 2).toFixed(1)}; }
  float radioTonel(float yn) { return ${RADIO.toFixed(2)} * (1.0 - ${CURVA.toFixed(2)} * yn * yn) * uAbrir; }
  vec3 enTonel(float noches, float yn, float r) {
    float ang = noches * DOS_PI / ${NOCHES.toFixed(1)};
    return vec3(cos(ang) * r, yn * ${ALTO.toFixed(2)}, sin(ang) * r);
  }
`;

const COMUN_VERTICE = /* glsl */`
  varying float vProf;
  float distanciaAlCentro() { return length(cameraPosition - modelMatrix[3].xyz) / length(modelMatrix[0].xyz); }
  // 0 = lo más cercano del tonel a la cámara · 1 = su espalda
  float profundidad(vec4 mv, float dc) {
    float cerca = max(dc - ${RADIO.toFixed(2)}, 0.0);
    return clamp((-mv.z / length(modelMatrix[0].xyz) - cerca) / ${(2 * RADIO).toFixed(2)}, 0.0, 1.0);
  }
`;

const COMUN_FRAGMENTO = /* glsl */`
  varying float vProf;
  vec3 alFondo(vec3 col) {
    float gris = dot(col, vec3(0.3, 0.5, 0.2));
    col = mix(col, gris * vec3(0.42, 0.60, 1.0), vProf * 0.55);
    return col * mix(1.0, 0.13, vProf);
  }
`;

const SALIDA = /* glsl */`
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
`;

const ESTANCIAS_V = /* glsl */`
  ${COMUN}
  ${COMUN_VERTICE}
  attribute vec4 aEstancia; // carril (−1…1), noche de inicio, duración en noches, semilla
  uniform float uAncho;
  varying vec2 vUv;
  varying vec3 vEst;
  varying float vLej;
  void main() {
    float dc = distanciaAlCentro();
    vLej = smoothstep(40.0, 260.0, dc);
    float rel0 = relativa(aEstancia.y);
    float rel = rel0 + position.x * aEstancia.z;
    float yn = aEstancia.x + position.y * uAncho * (1.0 + 2.5 * vLej);
    float r = radioTonel(yn) + (fract(aEstancia.w * 7.31) - 0.5) * 0.36;
    vec4 mv = modelViewMatrix * vec4(enTonel(rel, yn, r), 1.0);
    vUv = position.xy;
    vEst = vec3(rel0, aEstancia.z, aEstancia.w);
    vProf = profundidad(mv, dc);
    gl_Position = projectionMatrix * mv;
  }
`;

const ESTANCIAS_F = /* glsl */`
  ${COMUN}
  ${COMUN_FRAGMENTO}
  uniform float uTiempo;
  uniform float uDetalle;
  varying vec2 vUv;
  varying vec3 vEst;
  varying float vLej;
  void main() {
    float dur = vEst.y;
    float sem = vEst.z;
    float n = vUv.x * dur;       // noche dentro de la estancia
    float rel = vEst.x + n;      // noches respecto a hoy (+ = por venir)
    float relFin = vEst.x + dur;
    float b = 1.0 - abs(vUv.y);  // 0 en el borde de la cinta, 1 en su centro

    float punta = smoothstep(0.0, 0.16, n) * smoothstep(0.0, 0.16, dur - n);
    float cuerpo = smoothstep(0.0, 0.45, b);
    float filo = smoothstep(0.0, 0.18, b) * (1.0 - smoothstep(0.22, 0.62, b));
    float c = fract(n);
    float muesca = smoothstep(0.0, 0.11, c) * smoothstep(0.0, 0.11, 1.0 - c);
    float celdas = mix(1.0, 0.08 + 0.92 * muesca, uDetalle); // de cerca, cada noche es una celda

    float llegada = clamp(-vEst.x / 0.7, 0.0, 1.0);
    float salida = clamp(relFin / 0.7, 0.0, 1.0);
    float habitada = llegada * salida;

    // por venir: solo contorno, más tenue cuanto más lejos queda
    vec3 col = AZUL_CLARO * (filo * 0.55 + cuerpo * 0.05) * (0.04 + exp(-max(vEst.x, 0.0) / 11.0)) * (1.0 - llegada);
    // pasada: brasa azul que se apaga hacia la espalda
    col += mix(AZUL, AZUL_HONDO, clamp(-relFin / 14.0, 0.0, 1.0)) * cuerpo * 0.34 * (0.05 + exp(min(relFin, 0.0) / 9.0)) * (1.0 - salida);
    // habitada esta noche: noches ya dormidas llenas, noches que faltan en contorno
    float dormida = smoothstep(0.5, -0.5, rel);
    float aliento = 0.86 + 0.14 * sin(uTiempo * 0.9 + sem * DOS_PI);
    vec3 calida = AMBAR * (cuerpo * mix(0.22, 0.72, dormida) + filo * mix(0.85, 0.10, dormida));
    calida += LUMBRE * cuerpo * exp(-rel * rel * 1.6) * 0.85;
    col += calida * habitada * aliento;
    // chispa puntual al cruzar la costura (lima, solo en algunas llegadas)
    float chispa = llegada * (1.0 - llegada) * 4.0 * exp(-n * 2.5) * step(sem, 0.4);
    col += LIMA * chispa * cuerpo * 0.8;

    col *= punta * celdas * (1.0 - 0.72 * vLej);
    gl_FragColor = vec4(alFondo(col), 1.0);
    ${SALIDA}
  }
`;

const HILOS_V = /* glsl */`
  ${COMUN}
  ${COMUN_VERTICE}
  varying float vLuz;
  void main() {
    // position = (noche o ángulo en noches, carril −1…1, 1 si gira con el tejido)
    float dc = distanciaAlCentro();
    float rel = position.z > 0.5 ? relativa(position.x) : position.x;
    float cerca = exp(-abs(rel) / 7.0);
    float deshilachado = 1.0 - smoothstep(0.45, 1.0, abs(position.y)); // los hilos se pierden hacia las bocas
    vLuz = (position.z > 0.5 ? 0.012 + 0.15 * cerca : 0.006 + 0.05 * cerca) * deshilachado * (1.0 - smoothstep(40.0, 200.0, dc));
    vec4 mv = modelViewMatrix * vec4(enTonel(rel, position.y, radioTonel(position.y) - 0.03), 1.0);
    vProf = profundidad(mv, dc);
    gl_Position = projectionMatrix * mv;
  }
`;

const HILOS_F = /* glsl */`
  ${COMUN}
  ${COMUN_FRAGMENTO}
  varying float vLuz;
  void main() {
    gl_FragColor = vec4(alFondo(AZUL * vLuz), 1.0);
    ${SALIDA}
  }
`;

const COSTURA_V = /* glsl */`
  ${COMUN}
  ${COMUN_VERTICE}
  varying vec2 vUv;
  void main() {
    float dc = distanciaAlCentro();
    float ancho = 1.3 * (1.0 + 2.0 * smoothstep(40.0, 260.0, dc));
    vec4 mv = modelViewMatrix * vec4(enTonel(position.x * ancho, position.y, radioTonel(position.y) + 0.05), 1.0);
    vUv = position.xy;
    vProf = profundidad(mv, dc);
    gl_Position = projectionMatrix * mv;
  }
`;

const COSTURA_F = /* glsl */`
  ${COMUN}
  ${COMUN_FRAGMENTO}
  uniform float uTiempo;
  varying vec2 vUv;
  void main() {
    float x = vUv.x;
    float extremos = 1.0 - smoothstep(0.62, 1.0, abs(vUv.y));
    float pulso = 0.9 + 0.1 * sin(vUv.y * 9.0 - uTiempo * 0.6);
    vec3 col = AMBAR * exp(-x * x * 6.0) * 0.10 + LUMBRE * exp(-x * x * 70.0) * 0.50;
    gl_FragColor = vec4(alFondo(col * extremos * pulso), 1.0);
    ${SALIDA}
  }
`;

const POLVO_V = /* glsl */`
  attribute vec4 aMota; // tres fases y tamaño en unidades
  uniform float uTiempo;
  uniform float uAltoPx;
  varying float vAlfa;
  void main() {
    vec3 p = position + 0.35 * vec3(sin(uTiempo * 0.07 + aMota.x * 6.2832), sin(uTiempo * 0.05 + aMota.y * 6.2832), cos(uTiempo * 0.06 + aMota.z * 6.2832));
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    float d = -mv.z;
    float px = aMota.w * uAltoPx * projectionMatrix[1][1] * 0.5 / max(d, 0.01);
    gl_PointSize = clamp(px, 1.0, 5.0);
    vAlfa = smoothstep(0.6, 2.5, d) * (1.0 - smoothstep(50.0, 160.0, d)) * min(1.0, px / 1.2) * (0.4 + 0.6 * aMota.x);
    gl_Position = projectionMatrix * mv;
  }
`;

const POLVO_F = /* glsl */`
  varying float vAlfa;
  void main() {
    vec2 q = gl_PointCoord - 0.5;
    float disco = 1.0 - smoothstep(0.1, 0.5, length(q));
    gl_FragColor = vec4(vec3(0.22, 0.36, 0.80) * disco * vAlfa * 0.26, 1.0);
    ${SALIDA}
  }
`;

// De lejos el tejido no se resuelve: queda un grano azul con una hebra cálida (la costura).
const HALO_V = /* glsl */`
  varying vec2 vP;
  varying vec2 vEje;
  varying vec2 vCostura;
  varying float vLej;
  void main() {
    float esc = length(modelMatrix[0].xyz);
    vec4 c = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
    vEje = (modelViewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xy / esc;
    vCostura = (modelViewMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xy / esc * ${(RADIO / 10).toFixed(3)};
    vP = position.xy;
    vLej = smoothstep(60.0, 300.0, length(c.xyz) / esc);
    c.xy += position.xy * 10.0 * esc;
    gl_Position = vLej > 0.001 ? projectionMatrix * c : vec4(2.0, 2.0, 2.0, 1.0);
  }
`;

const HALO_F = /* glsl */`
  const vec3 AZUL = vec3(0.14, 0.32, 0.86);
  const vec3 LUMBRE = vec3(1.0, 0.70, 0.36);
  varying vec2 vP;
  varying vec2 vEje;
  varying vec2 vCostura;
  varying float vLej;
  void main() {
    float le = length(vEje);
    vec2 ej = le > 0.001 ? vEje / le : vec2(0.0, 1.0);
    vec2 pe = vec2(-ej.y, ej.x);
    float r2 = dot(vP, vP);
    vec2 q = vP - vCostura;
    float qa = dot(q, ej);
    float qb = dot(q, pe);
    float velo = exp(-r2 * 3.4);
    float hebra = exp(-(qa * qa * 3.5 / max(le * le, 0.08) + qb * qb * 110.0));
    vec3 col = AZUL * velo * 0.16 + LUMBRE * hebra * 0.85;
    col *= vLej * (1.0 - smoothstep(0.6, 1.0, sqrt(r2)));
    gl_FragColor = vec4(col, 1.0);
    ${SALIDA}
  }
`;

// ───────────────────────────── construcción ─────────────────────────────

export function crearMundo({ THREE, calidad = 'alto', movimientoReducido } = {}) {
  if (!THREE) throw new Error('crearMundo necesita { THREE }');
  const nivel = NIVELES[calidad] ?? NIVELES.alto;
  const reducido = movimientoReducido ?? (typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches);

  const grupo = new THREE.Group();
  grupo.name = 'mundo-travel';
  const telar = new THREE.Group();
  telar.name = 'telar';
  telar.matrix.makeBasis(new THREE.Vector3(...COSTURA), new THREE.Vector3(...EJE), new THREE.Vector3(...TERCERO));
  telar.matrix.decompose(telar.position, telar.quaternion, telar.scale);
  grupo.add(telar);

  const compartidos = { uGiro: { value: GIRO_REPOSO }, uAbrir: { value: 1 }, uTiempo: { value: 0 } };
  const material = (vertexShader, fragmentShader, uniforms = {}) => new THREE.ShaderMaterial({
    vertexShader, fragmentShader,
    uniforms: { ...compartidos, ...uniforms },
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide,
  });
  const propios = [];
  const colgar = (objeto, orden) => {
    objeto.frustumCulled = false; // la forma la da el sombreador, no la caja de la geometría
    objeto.renderOrder = orden;
    telar.add(objeto);
    propios.push(objeto);
    return objeto;
  };

  // 1 · estancias: una cinta instanciada por tramo
  const estancias = tejer(nivel.carriles);
  const nEstancias = estancias.length / 4;
  const S = nivel.segmentos;
  const cinta = new THREE.InstancedBufferGeometry();
  const pos = [];
  const ind = [];
  for (let i = 0; i <= S; i++) pos.push(i / S, -1, 0, i / S, 1, 0);
  for (let i = 0; i < S; i++) ind.push(2 * i, 2 * i + 2, 2 * i + 1, 2 * i + 1, 2 * i + 2, 2 * i + 3);
  cinta.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  cinta.setIndex(ind);
  cinta.setAttribute('aEstancia', new THREE.InstancedBufferAttribute(estancias, 4));
  cinta.instanceCount = nEstancias;
  const uDetalle = { value: 0 };
  colgar(new THREE.Mesh(cinta, material(ESTANCIAS_V, ESTANCIAS_F, { uAncho: { value: 0.42 / nivel.carriles }, uDetalle })), 2);

  // 2 · hilos: urdimbre (un meridiano por noche, gira) y carriles (anillos fijos)
  const hilos = [];
  for (let m = 0; m < NOCHES; m += nivel.pasoUrdimbre) {
    for (let k = 0; k < nivel.segMeridiano; k++) {
      hilos.push(m, -1 + (2 * k) / nivel.segMeridiano, 1, m, -1 + (2 * (k + 1)) / nivel.segMeridiano, 1);
    }
  }
  for (let c = 0; c < nivel.carriles; c++) {
    const yn = -1 + (2 * (c + 0.5)) / nivel.carriles;
    for (let k = 0; k < nivel.segAnillo; k++) {
      const a = -NOCHES / 2 + (NOCHES * k) / nivel.segAnillo;
      hilos.push(a, yn, 0, a + NOCHES / nivel.segAnillo, yn, 0);
    }
  }
  const geoHilos = new THREE.BufferGeometry();
  geoHilos.setAttribute('position', new THREE.Float32BufferAttribute(hilos, 3));
  colgar(new THREE.LineSegments(geoHilos, material(HILOS_V, HILOS_F)), 1);

  // 3 · costura: «esta noche», el único elemento que no gira
  const SC = 24;
  const posC = [];
  const indC = [];
  for (let i = 0; i <= SC; i++) posC.push(-1, -1 + (2 * i) / SC, 0, 1, -1 + (2 * i) / SC, 0);
  for (let i = 0; i < SC; i++) indC.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  const geoCostura = new THREE.BufferGeometry();
  geoCostura.setAttribute('position', new THREE.Float32BufferAttribute(posC, 3));
  geoCostura.setIndex(indC);
  colgar(new THREE.Mesh(geoCostura, material(COSTURA_V, COSTURA_F)), 3);

  // 4 · polvo: profundidad del aire, dentro y alrededor del tonel
  const r = azar(SEMILLA ^ 0x9e3779b9);
  const posP = new Float32Array(nivel.polvo * 3);
  const motas = new Float32Array(nivel.polvo * 4);
  for (let i = 0; i < nivel.polvo; i++) {
    const u = r() * 2 - 1;
    const fi = r() * 2 * Math.PI;
    const rad = 9.2 * Math.cbrt(r());
    const s = Math.sqrt(1 - u * u);
    posP.set([rad * s * Math.cos(fi), rad * u, rad * s * Math.sin(fi)], i * 3);
    motas.set([r(), r(), r(), 0.012 + 0.02 * r()], i * 4);
  }
  const geoPolvo = new THREE.BufferGeometry();
  geoPolvo.setAttribute('position', new THREE.BufferAttribute(posP, 3));
  geoPolvo.setAttribute('aMota', new THREE.BufferAttribute(motas, 4));
  const uAltoPx = { value: 900 };
  const polvo = colgar(new THREE.Points(geoPolvo, material(POLVO_V, POLVO_F, { uAltoPx })), 0);
  const tam = new THREE.Vector2();
  polvo.onBeforeRender = (renderer) => { uAltoPx.value = renderer.getDrawingBufferSize(tam).y; };

  // 5 · halo: lectura lejana
  const geoHalo = new THREE.BufferGeometry();
  geoHalo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  geoHalo.setIndex([0, 1, 2, 0, 2, 3]);
  colgar(new THREE.Mesh(geoHalo, material(HALO_V, HALO_F)), 4);

  const suave = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

  function actualizar(t = 0, progreso = 0) {
    const tt = reducido ? 0 : t;
    const p = Math.min(1, Math.max(0, progreso));
    compartidos.uTiempo.value = tt;
    compartidos.uGiro.value = GIRO_REPOSO + tt * VELOCIDAD;
    compartidos.uAbrir.value = 0.94 + 0.06 * suave(0.3, 1, p); // el tejido se abre un poco al acercarse
    uDetalle.value = suave(0.55, 0.9, p);                      // las celdas de cada noche aparecen de cerca
  }
  actualizar(0, 0);

  function liberar() {
    for (const o of propios) {
      o.onBeforeRender = () => {};
      o.geometry.dispose();
      o.material.dispose();
      telar.remove(o);
    }
    propios.length = 0;
    grupo.remove(telar);
    grupo.removeFromParent();
  }

  const presupuesto = {
    calidad: NIVELES[calidad] ? calidad : 'alto',
    estancias: nEstancias,
    triangulos: nEstancias * S * 2 + SC * 2 + 2,
    segmentos_de_linea: hilos.length / 6,
    puntos: nivel.polvo,
    llamadas_de_dibujo: 5,
    semilla: SEMILLA,
  };

  return { grupo, actualizar, liberar, anclajes, presupuesto, movimientoReducido: reducido };
}
