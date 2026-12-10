// ES-0039 · Variante «universo de la lámina» (?universo=lamina). Solo se importa si se pide: por
// defecto no cuesta nada. Dos piezas, las dos sin texturas ni pases extra:
//
//   crearAmbiente({ THREE, camino, calidad, ajustes, relacionPixeles })
//     → { grupo, actualizar(t), info(), liberar() }
//     Cintas de luz violeta y azul lejos del recorrido (una malla) y destellos cálidos puntuales
//     (una nube de puntos). Dos llamadas de dibujo.
//
//   crearCupula({ THREE, calidad, ajustes })
//     → { grupo, actualizar(t, progreso), info(), liberar() }
//     Falso cristal: una esfera aditiva con fresnel, filo luminoso, reflejo de entorno PROCEDURAL
//     (dos luces fijas respecto a la cámara; no se muestrea el entorno real) y un velo ámbar que
//     hace de interior cálido. No hay refracción: lo de dentro se ve sin deformar. Una llamada.
//     Nivel «bajo» (versión degradada): solo la cara exterior, sin reflejo y con menos triángulos;
//     al entrar en la cúpula deja de dibujarse.
//
// Colores en valores de pantalla (sRGB), como en lab/l2-relaciones: los sombreadores no convierten.
// Con movimiento reducido o las animaciones detenidas el tiempo no avanza y todo queda fijo.

const CINTAS = { alto: 7, medio: 5, bajo: 3 };
const DESTELLOS = { alto: 70, medio: 44, bajo: 20 };
const SEGMENTOS_CINTA = 56;
const ESFERA = { alto: [48, 32], medio: [32, 22], bajo: [20, 14] };
const DOS_PI = Math.PI * 2;

/** Generador determinista (mulberry32): las capturas se repiten igual. */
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

function hexAVector(THREE, hex, reserva) {
  const texto = /^#[0-9a-f]{6}$/i.test(hex ?? '') ? hex : reserva;
  const n = parseInt(texto.slice(1), 16);
  return new THREE.Vector3(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
}

// ───────────────────────────── cintas ─────────────────────────────

const VERT_CINTA = /* glsl */ `
attribute vec4 aDatos; // s a lo largo (0–1), lado (−1 o 1), tinte (0–1), fase (0–1)
uniform vec2 uCerca;
uniform float uNiebla;
varying float vS;
varying float vLado;
varying float vTinte;
varying float vFase;
varying float vVela;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  float dist = length(mv.xyz);
  vS = aDatos.x;
  vLado = aDatos.y;
  vTinte = aDatos.z;
  vFase = aDatos.w;
  // Cerca de la cámara se apaga: una cinta nunca vela al colibrí ni al texto.
  vVela = smoothstep(uCerca.x, uCerca.y, dist) * exp(-uNiebla * dist);
  gl_Position = projectionMatrix * mv;
}
`;

const FRAG_CINTA = /* glsl */ `
uniform vec3 uVioleta;
uniform vec3 uAzul;
uniform float uIntensidad;
uniform float uT;
varying float vS;
varying float vLado;
varying float vTinte;
varying float vFase;
varying float vVela;
void main() {
  float borde = 1.0 - vLado * vLado;
  borde *= borde;
  float vetas = 0.55 + 0.45 * sin(vLado * 9.0 + vS * 14.0 + vFase * 6.2831853 + uT * 0.15);
  // Un hilo fino y más vivo que serpentea dentro de la cinta.
  float desvio = vLado - 0.4 * sin(vS * 5.0 + vFase * 9.0 + uT * 0.05);
  float hilo = exp(-desvio * desvio / 0.0036);
  float puntas = smoothstep(0.0, 0.18, vS) * smoothstep(0.0, 0.18, 1.0 - vS);
  float mezcla = clamp(vTinte + 0.25 * sin(vS * 3.0 + vFase * 4.0 + uT * 0.1), 0.0, 1.0);
  vec3 col = mix(uVioleta, uAzul, mezcla);
  float alfa = uIntensidad * puntas * vVela * (borde * vetas * 0.6 + hilo * borde * 0.9);
  gl_FragColor = vec4(col, alfa);
}
`;

function construirCintas(THREE, camino, cantidad, rng) {
  const S = SEGMENTOS_CINTA;
  const porCinta = (S + 1) * 2;
  const pos = new Float32Array(cantidad * porCinta * 3);
  const datos = new Float32Array(cantidad * porCinta * 4);
  const indices = new Uint16Array(cantidad * S * 6);
  const centro = new THREE.Vector3();
  const fuera = new THREE.Vector3();
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const p = new THREE.Vector3();
  const lado = new THREE.Vector3();
  const arriba = new THREE.Vector3(0, 1, 0);
  const tan = new THREE.Vector3();
  let v = 0;
  let k = 0;
  for (let i = 0; i < cantidad; i++) {
    // Repartidas a lo largo del recorrido y alejadas de él entre 38 y 88 unidades.
    camino.ave(0.1 + 0.9 * ((i + rng()) / cantidad), centro, tan);
    const y = rng() * 1.2 - 0.6;
    const ang = rng() * DOS_PI;
    const h = Math.sqrt(1 - y * y);
    fuera.set(Math.cos(ang) * h, y, Math.sin(ang) * h);
    centro.addScaledVector(fuera, 38 + 50 * rng());
    // La cinta cruza el cielo: su dirección es perpendicular a la que la aleja del camino.
    a.set(rng() * 2 - 1, (rng() * 2 - 1) * 0.45, rng() * 2 - 1);
    a.addScaledVector(fuera, -a.dot(fuera));
    if (a.lengthSq() < 1e-3) a.crossVectors(fuera, arriba);
    a.normalize();
    b.crossVectors(fuera, a).normalize();
    const largo = 70 + 70 * rng();
    const ancho = 6 + 9 * rng();
    const onda = 6 + 10 * rng();
    const f1 = 1 + 1.5 * rng();
    const fase = rng();
    const giro = (rng() * 2 - 1) * 2.2;
    const tinte = rng();
    const base = v;
    for (let j = 0; j <= S; j++) {
      const s = j / S;
      p.copy(centro)
        .addScaledVector(a, (s - 0.5) * largo)
        .addScaledVector(b, Math.sin(s * Math.PI * f1 + fase * DOS_PI) * onda)
        .addScaledVector(fuera, Math.cos(s * Math.PI * 1.3 + fase * 5) * onda * 0.6);
      const g = fase * DOS_PI + s * giro;
      lado.set(0, 0, 0).addScaledVector(b, Math.cos(g)).addScaledVector(fuera, Math.sin(g));
      const medio = 0.5 * ancho * (0.55 + 0.45 * Math.sin(Math.PI * s));
      for (let signo = -1; signo <= 1; signo += 2) {
        pos[v * 3] = p.x + lado.x * signo * medio;
        pos[v * 3 + 1] = p.y + lado.y * signo * medio;
        pos[v * 3 + 2] = p.z + lado.z * signo * medio;
        datos[v * 4] = s;
        datos[v * 4 + 1] = signo;
        datos[v * 4 + 2] = tinte;
        datos[v * 4 + 3] = fase;
        v++;
      }
      if (j < S) {
        const q = base + j * 2;
        indices.set([q, q + 1, q + 2, q + 1, q + 3, q + 2], k);
        k += 6;
      }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aDatos', new THREE.BufferAttribute(datos, 4));
  g.setIndex(new THREE.BufferAttribute(indices, 1));
  return g;
}

// ───────────────────────────── destellos ─────────────────────────────

const VERT_DESTELLO = /* glsl */ `
attribute vec2 aDatos; // semilla, tamaño relativo
uniform float uT;
uniform float uTam;
uniform float uNiebla;
varying float vAlfa;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  float dist = length(mv.xyz);
  float s = aDatos.x;
  float latido = 0.6 + 0.4 * sin(uT * (0.5 + 1.3 * s) + s * 40.0);
  vAlfa = latido * exp(-uNiebla * dist) * smoothstep(3.0, 9.0, dist);
  gl_PointSize = max(2.0, uTam * aDatos.y);
  gl_Position = projectionMatrix * mv;
}
`;

const FRAG_DESTELLO = /* glsl */ `
uniform vec3 uColor;
uniform float uIntensidad;
varying float vAlfa;
void main() {
  vec2 q = gl_PointCoord - 0.5;
  float d2 = dot(q, q);
  float nucleo = exp(-d2 * 90.0);
  float halo = exp(-d2 * 16.0) * 0.28;
  float m = nucleo + halo - 0.005;
  if (m <= 0.0) discard;
  gl_FragColor = vec4(uColor, vAlfa * m * uIntensidad);
}
`;

function construirDestellos(THREE, camino, cantidad, rng) {
  const pos = new Float32Array(cantidad * 3);
  const datos = new Float32Array(cantidad * 2);
  const v = new THREE.Vector3();
  const tan = new THREE.Vector3();
  for (let i = 0; i < cantidad; i++) {
    camino.ave(rng(), v, tan);
    const y = rng() * 2 - 1;
    const ang = rng() * DOS_PI;
    const h = Math.sqrt(1 - y * y);
    const radio = 6 + 34 * Math.cbrt(rng());
    pos[i * 3] = v.x + radio * h * Math.cos(ang);
    pos[i * 3 + 1] = v.y + radio * y * 0.7;
    pos[i * 3 + 2] = v.z + radio * h * Math.sin(ang);
    datos[i * 2] = rng();
    datos[i * 2 + 1] = 0.6 + 0.8 * rng();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aDatos', new THREE.BufferAttribute(datos, 2));
  return g;
}

// ───────────────────────────── ambiente ─────────────────────────────

export function crearAmbiente({ THREE, camino, calidad, ajustes = {}, relacionPixeles = 1 }) {
  const C = ajustes.cintas ?? {};
  const D = ajustes.destellos ?? {};
  const nCintas = Math.max(0, Math.floor(C.cantidad?.[calidad] ?? CINTAS[calidad] ?? CINTAS.medio));
  const nDestellos = Math.max(0, Math.floor(D.cantidad?.[calidad] ?? DESTELLOS[calidad] ?? DESTELLOS.medio));
  const uT = { value: 0 };
  const grupo = new THREE.Group();
  grupo.name = 'universo-lamina';
  const comun = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false };

  let cintas = null;
  if (nCintas > 0) {
    cintas = new THREE.Mesh(
      construirCintas(THREE, camino, nCintas, azar(391)),
      new THREE.ShaderMaterial({
        ...comun,
        side: THREE.DoubleSide,
        forceSinglePass: true, // aditiva: una pasada da lo mismo que las dos que three haría por defecto
        vertexShader: VERT_CINTA,
        fragmentShader: FRAG_CINTA,
        uniforms: {
          uT,
          uVioleta: { value: hexAVector(THREE, C.violeta, '#6a3fd0') },
          uAzul: { value: hexAVector(THREE, C.azul, '#2a4fd8') },
          uIntensidad: { value: C.intensidad ?? 0.2 },
          uCerca: { value: new THREE.Vector2(C.cerca?.[0] ?? 10, C.cerca?.[1] ?? 34) },
          uNiebla: { value: C.niebla ?? 0.005 },
        },
      }),
    );
    cintas.name = 'cintas';
    cintas.frustumCulled = false;
    cintas.renderOrder = -2; // lo más lejano: antes que mundos y relaciones (todo es aditivo, solo por orden)
    grupo.add(cintas);
  }

  let destellos = null;
  if (nDestellos > 0) {
    destellos = new THREE.Points(
      construirDestellos(THREE, camino, nDestellos, azar(392)),
      new THREE.ShaderMaterial({
        ...comun,
        vertexShader: VERT_DESTELLO,
        fragmentShader: FRAG_DESTELLO,
        uniforms: {
          uT,
          uColor: { value: hexAVector(THREE, D.color, '#ffbe78') },
          uIntensidad: { value: D.intensidad ?? 0.9 },
          uTam: { value: (D.tam_px ?? 7) * relacionPixeles },
          uNiebla: { value: D.niebla ?? 0.012 },
        },
      }),
    );
    destellos.name = 'destellos';
    destellos.frustumCulled = false;
    grupo.add(destellos);
  }

  return {
    grupo,
    actualizar(t) { uT.value = t; },
    info() {
      return {
        cintas: nCintas,
        triangulos_cintas: nCintas * SEGMENTOS_CINTA * 2,
        destellos: nDestellos,
        llamadas: (cintas ? 1 : 0) + (destellos ? 1 : 0),
      };
    },
    liberar() {
      for (const o of [cintas, destellos]) {
        if (!o) continue;
        grupo.remove(o);
        o.geometry.dispose();
        o.material.dispose();
      }
      grupo.removeFromParent();
    },
  };
}

// ───────────────────────────── cúpula ─────────────────────────────

// Todo en espacio de vista: las dos luces del reflejo son fijas respecto a la cámara, así el brillo
// cae siempre arriba a la izquierda, como en una ilustración, se mire desde donde se mire.
const VERT_CUPULA = /* glsl */ `
uniform float uRadio;
varying vec3 vN;
varying vec3 vP;
varying float vCruce;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  vN = normalMatrix * normal;
  vP = mv.xyz;
  // Al cruzar el cristal la cúpula entera se apaga y vuelve: no hay corte contra el plano cercano.
  float alCristal = abs(length((modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz) - uRadio);
  vCruce = smoothstep(0.0, uRadio * 0.2, alCristal);
  gl_Position = projectionMatrix * mv;
}
`;

const FRAG_CUPULA = /* glsl */ `
uniform vec3 uFrio;
uniform vec3 uVioleta;
uniform vec3 uCalido;
uniform float uCalor;
uniform float uIntensidad;
varying vec3 vN;
varying vec3 vP;
varying float vCruce;
void main() {
  vec3 v = normalize(-vP);
  vec3 n = normalize(vN);
  float cara = 1.0;
  if (!gl_FrontFacing) { n = -n; cara = 0.45; } // la pared del fondo, vista a través de la de delante
  float ndv = clamp(dot(n, v), 0.0, 1.0);
  float fresnel = pow(1.0 - ndv, 3.0);
  float filo = pow(1.0 - ndv, 10.0);
  vec3 col = (uFrio * fresnel * 0.5 + uVioleta * filo * 0.8) * cara;
  #ifdef REFLEJO
  vec3 r = reflect(-v, n);
  float brillo = pow(max(dot(r, normalize(vec3(-0.5, 0.62, 0.6))), 0.0), 90.0);
  float velo = pow(max(dot(r, normalize(vec3(0.6, 0.3, 0.74))), 0.0), 14.0);
  col += (vec3(0.85, 0.9, 1.0) * brillo * 0.9 + uVioleta * velo * 0.12) * cara;
  #endif
  // Interior cálido: más ámbar donde el cristal se mira de frente (el centro de la burbuja).
  col += uCalido * uCalor * pow(ndv, 1.6);
  gl_FragColor = vec4(col * uIntensidad * vCruce, 1.0);
}
`;

export function crearCupula({ THREE, calidad, ajustes = {} }) {
  const nivel = ESFERA[calidad] ? calidad : 'medio';
  const [ancho, alto] = ESFERA[nivel];
  const degradada = nivel === 'bajo';
  const radio = ajustes.radio ?? 9.5;
  // En «bajo» solo hay una capa de cristal: el velo ámbar se refuerza para que el interior siga cálido.
  const calor = (ajustes.calor ?? 0.07) * (degradada ? 1.8 : 1);
  const U = {
    uRadio: { value: radio },
    uFrio: { value: hexAVector(THREE, ajustes.frio, '#5f86ff') },
    uVioleta: { value: hexAVector(THREE, ajustes.violeta, '#9a6cff') },
    uCalido: { value: hexAVector(THREE, ajustes.calido, '#ffab52') },
    uCalor: { value: calor },
    uIntensidad: { value: ajustes.intensidad ?? 1 },
  };
  const geometria = new THREE.SphereGeometry(radio, ancho, alto);
  const material = new THREE.ShaderMaterial({
    uniforms: U,
    defines: degradada ? {} : { REFLEJO: 1 },
    vertexShader: VERT_CUPULA,
    fragmentShader: FRAG_CUPULA,
    side: degradada ? THREE.FrontSide : THREE.DoubleSide,
    // Three dibuja lo transparente de doble cara en dos pasadas (caras traseras y luego delanteras)
    // para que se mezclen en orden. Aquí la mezcla es aditiva, que no depende del orden, y el
    // sombreador ya distingue la cara con gl_FrontFacing: una sola pasada da la misma imagen.
    forceSinglePass: true,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    toneMapped: false,
  });
  const grupo = new THREE.Mesh(geometria, material);
  grupo.name = 'cupula';
  grupo.renderOrder = 2; // después del mundo que envuelve

  return {
    grupo,
    /** El interior se templa al llegar el colibrí (progreso 0–1) y respira muy despacio. */
    actualizar(t, progreso = 0) {
      const p = Math.min(1, Math.max(0, progreso));
      U.uCalor.value = calor * (0.6 + 0.4 * p) * (1 + 0.08 * Math.sin(t * 0.7));
    },
    info() {
      return {
        radio,
        triangulos: geometria.index.count / 3,
        llamadas: 1, // una sola pasada también con doble cara (forceSinglePass)
        capas_de_cristal: degradada ? 1 : 2,
        reflejo: !degradada,
        refraccion: false,
      };
    },
    liberar() {
      grupo.removeFromParent();
      geometria.dispose();
      material.dispose();
    },
  };
}
