// ES-0038 — experimento híbrido: el colibrí es una hoja de sprites prerenderizada en Cycles (color con alfa y
// normales en espacio de cámara) sobre un plano; el entorno (fondo, cintas, partículas, halo, luz) es tiempo real.
// Parámetros:
//   ?sec=bucle|giro        secuencia: suspensión con micro-movimiento, o giro de cámara horneado
//   ?fot=tiempo|recorrido  qué gobierna el fotograma (giro: siempre el recorrido)
//   ?relum=1|0             reiluminación en tiempo real con el pase de normales (0 = «vídeo pegado»)
//   ?var=entera|mitad      tamaño de la hoja (por defecto, mitad en pantallas estrechas)
//   ?fmt=webp|png          formato de la hoja
//   ?p=0…1  ?px=-1…1  ?py=-1…1   recorrido y puntero fijos (capturas)   ?ver=normales   ?mezcla=0
// Todo se trabaja en valores de pantalla: la secuencia ya viene con AgX aplicado por Blender, así que no hay mapa de
// tonos ni conversión de espacio de color en la página, y la mezcla es en alfa premultiplicado.
import * as THREE from 'three';

const q = new URLSearchParams(location.search);
const num = (k, a, b) => (q.has(k) && q.get(k) !== '' && Number.isFinite(Number(q.get(k))) ? Math.min(b, Math.max(a, Number(q.get(k)))) : null);
const SEC = ['giro', 'vuelo'].includes(q.get('sec')) ? q.get('sec') : 'bucle';
const FOT = SEC === 'giro' ? 'recorrido' : (q.get('fot') === 'recorrido' ? 'recorrido' : 'tiempo');
const RELUM = q.get('relum') !== '0';
const VAR = ['entera', 'media', 'mitad'].includes(q.get('var')) ? q.get('var') : (Math.min(innerWidth, innerHeight) < 700 ? 'media' : 'entera');
const FMT = q.get('fmt') === 'png' ? 'png' : 'webp';
const VER = q.get('ver') === 'normales' ? 1 : 0;
const MEZCLA = q.get('mezcla') !== '0';
const CON_NORMALES = RELUM || VER === 1; /* lo que de verdad se descarga; la cifra de bytes usa lo mismo */
const fijo = { p: num('p', 0, 1), px: num('px', -1, 1), py: num('py', -1, 1) };
const estado = { pausa: matchMedia('(prefers-reduced-motion: reduce)').matches };

const cifras = document.getElementById('cifras');
const fallar = (texto, e) => {
  const f = document.getElementById('fallo');
  f.style.display = 'grid';
  f.textContent = texto;
  cifras.textContent = '';
  window.__medidas = { error: texto };
  window.__listo = true;
  if (e) throw e;
};

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('lienzo'), antialias: true, powerPreference: 'high-performance' });
} catch (e) {
  fallar('Este navegador no ofrece WebGL: no se puede mostrar el experimento.', e);
}
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.NoToneMapping;
renderer.setClearColor(0x01030a);
renderer.info.autoReset = false;
const escena = new THREE.Scene();
const camara = new THREE.PerspectiveCamera(30, 1, 0.1, 80);
escena.add(camara);

// ───────────────────────── secuencia ─────────────────────────
let man;
try {
  /* u: modelo unificado (ES-0036), el de por defecto · a1: criatura-a, que además sirve de reserva si falta la de u */
  const aves = q.get('ave') === 'a1' ? ['a1'] : ['u', 'a1'];
  for (const a of aves) {
    const r = await fetch(`sec/${a}-${SEC}.json`);
    if (r.ok) { man = await r.json(); break; }
  }
  if (!man) throw new Error('sin manifiesto');
} catch (e) {
  fallar(`Falta la secuencia «${SEC}» en sec/ (se genera en la jaula y se copia aparte; ver LEEME.md).`);
}
const sinMan = !man;
const variante = man?.variantes[VAR] ?? man?.variantes.mitad, N = man?.fotogramas ?? 1;
const cargar = async (clave, premultiplicar) => {
  const t = await new THREE.TextureLoader().loadAsync(`sec/${variante.archivos[clave].archivo}`);
  t.colorSpace = THREE.NoColorSpace;
  t.premultiplyAlpha = premultiplicar; // el filtrado bilineal sobre alfa recto deja un filo en el recorte
  t.minFilter = THREE.LinearFilter; // sin mipmaps: las celdas vecinas de la hoja no se mezclan
  t.generateMipmaps = false;
  return t;
};
let texColor = null, texNormal = null;
if (!sinMan) {
  try {
    /* sin reiluminación la hoja de normales no se descarga: una textura de 1 px con la normal mirando a cámara la sustituye */
    const plana = () => { const t = new THREE.DataTexture(new Uint8Array([128, 128, 0, 255]), 1, 1); t.needsUpdate = true; return t; };
    [texColor, texNormal] = await Promise.all([cargar(`color_${FMT}`, true), CON_NORMALES ? cargar(`normales_${FMT}`, false) : plana()]);
  } catch (e) {
    fallar('No se pudo cargar la hoja de la secuencia.');
  }
}

// ───────────────────────── entorno en tiempo real ─────────────────────────
const T = { value: 0 }, LUZ = { value: new THREE.Vector3(0, 1, 2) }, LUZ_NDC = { value: new THREE.Vector2() };
const RUIDO = 'float ruido(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }';

const fondo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
  depthTest: false, depthWrite: false, uniforms: { uLuz: LUZ_NDC, uAspecto: { value: 1 } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }',
  fragmentShader: `uniform vec2 uLuz; uniform float uAspecto; varying vec2 vUv; ${RUIDO}
    void main() {
      vec2 n = vUv * 2.0 - 1.0;
      vec3 c = mix(vec3(0.004, 0.008, 0.030), vec3(0.016, 0.030, 0.100), smoothstep(-1.0, 1.0, n.y + 0.25 * n.x));
      vec2 d = (n - uLuz) * vec2(uAspecto, 1.0);
      c += vec3(0.030, 0.048, 0.130) * exp(-dot(d, d) * 1.6);   // la luz del puntero también tiñe la atmósfera
      c *= 1.0 - 0.35 * dot(n, n) * 0.5;
      gl_FragColor = vec4(c + (ruido(gl_FragCoord.xy) - 0.5) / 255.0, 1.0);
    }`,
}));
fondo.frustumCulled = false;
fondo.renderOrder = -100;
escena.add(fondo);

function cinta(z, fase, amp, largo, ancho, vel, giroY, giroZ, y, fuerza) {
  const seg = 96, t = [], lado = [], pos = [], idx = [];
  for (let i = 0; i <= seg; i++) for (const s of [-1, 1]) { t.push(i / seg); lado.push(s); pos.push(0, 0, 0); }
  for (let i = 0; i < seg; i++) { const a = i * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aT', new THREE.Float32BufferAttribute(t, 1));
  g.setAttribute('aLado', new THREE.Float32BufferAttribute(lado, 1));
  g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { uT: T, uLuz: LUZ, uFase: { value: fase }, uAmp: { value: amp }, uLargo: { value: largo }, uAncho: { value: ancho },
      uVel: { value: vel }, uFuerza: { value: fuerza } },
    vertexShader: `attribute float aT; attribute float aLado;
      uniform float uT, uFase, uAmp, uLargo, uAncho, uVel;
      varying float vT; varying float vLado; varying float vCara; varying vec3 vW;
      vec3 curva(float t) {
        return vec3((t - 0.5) * uLargo,
          uAmp * sin(t * 5.0 + uT * uVel + uFase) + 0.35 * uAmp * sin(t * 11.0 - uT * uVel * 1.7 + uFase * 2.0),
          0.6 * uAmp * cos(t * 4.0 + uT * uVel * 0.8 + uFase * 1.3));
      }
      void main() {
        vec3 c = curva(aT), tg = normalize(curva(aT + 0.01) - curva(aT - 0.01));
        float tw = aT * 6.0 + uT * 0.35 + uFase;
        vec3 lat = normalize(cross(tg, vec3(0.0, 0.0, 1.0))) * cos(tw) + vec3(0.0, 0.0, 1.0) * sin(tw);
        vec3 p = c + lat * aLado * uAncho * pow(sin(3.14159 * aT), 0.6);
        vT = aT; vLado = aLado; vCara = abs(cos(tw));
        vec4 w = modelMatrix * vec4(p, 1.0);
        vW = w.xyz;
        gl_Position = projectionMatrix * viewMatrix * w;
      }`,
    fragmentShader: `uniform vec3 uLuz; uniform float uFuerza;
      varying float vT; varying float vLado; varying float vCara; varying vec3 vW;
      void main() {
        vec3 col = mix(vec3(0.03, 0.14, 0.62), vec3(0.34, 0.16, 0.62), smoothstep(0.2, 0.9, vT));
        float a = pow(sin(3.14159 * vT), 1.5) * (0.2 + 0.8 * vCara) * sqrt(max(0.0, 1.0 - vLado * vLado));
        vec3 d = vW - uLuz;
        a *= uFuerza * (0.55 + 1.6 * exp(-dot(d, d) * 0.35));   // se encienden al acercarse la luz
        gl_FragColor = vec4(col * a, 1.0);
      }`,
  }));
  m.position.set(0, y, z);
  m.rotation.set(0, giroY, giroZ);
  m.frustumCulled = false;
  escena.add(m);
  return m;
}
// detrás del ave (z < 0) y por delante (z > 0): que algo pase por delante es lo que la mete en el mundo
cinta(-3.4, 0.3, 0.55, 12, 0.10, 0.22, 0.25, 0.10, 0.5, 0.55);
cinta(-2.2, 2.1, 0.40, 10, 0.07, 0.30, -0.30, -0.18, -0.6, 0.6);
cinta(-1.3, 4.0, 0.32, 9, 0.05, 0.26, 0.15, 0.30, 0.2, 0.7);
cinta(-0.7, 1.2, 0.22, 7, 0.030, 0.34, -0.10, -0.42, -0.25, 0.8);
cinta(0.9, 5.3, 0.20, 7, 0.022, 0.30, 0.55, 0.22, -0.7, 0.55);
cinta(1.6, 3.1, 0.25, 8, 0.018, 0.24, -0.50, -0.12, 0.85, 0.45);

{
  const n = 420, pos = [], fase = [], tam = [];
  let s = 20261210;
  const azar = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  for (let i = 0; i < n; i++) { pos.push((azar() - 0.5) * 11, (azar() - 0.5) * 6, -5 + azar() * 7.5); fase.push(azar()); tam.push(0.5 + azar()); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aFase', new THREE.Float32BufferAttribute(fase, 1));
  g.setAttribute('aTam', new THREE.Float32BufferAttribute(tam, 1));
  const p = new THREE.Points(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: T, uLuz: LUZ, uPx: { value: 1 } },
    vertexShader: `attribute float aFase; attribute float aTam; uniform float uT, uPx; uniform vec3 uLuz; varying float vA;
      void main() {
        vec3 p = position + vec3(0.12 * cos(uT * 0.2 + aFase * 9.0), 0.18 * sin(uT * 0.3 + aFase * 6.28), 0.0);
        vec4 mv = viewMatrix * modelMatrix * vec4(p, 1.0);
        vec3 d = (modelMatrix * vec4(p, 1.0)).xyz - uLuz;
        vA = (0.45 + 0.55 * sin(uT * 1.3 + aFase * 40.0)) * (0.5 + 1.8 * exp(-dot(d, d) * 0.5));
        gl_PointSize = uPx * aTam * 26.0 / -mv.z;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `varying float vA;
      void main() {
        vec2 c = gl_PointCoord * 2.0 - 1.0;
        float a = exp(-dot(c, c) * 3.5) * vA;
        gl_FragColor = vec4(vec3(0.30, 0.48, 1.0) * a * 0.55, 1.0);
      }`,
  }));
  p.frustumCulled = false;
  escena.add(p);
  escena.userData.puntos = p;
}

// ───────────────────────── el ave: plano con la secuencia ─────────────────────────
const ALTO = 2.3; // lado del plano en unidades de mundo
const ave = new THREE.Group();
escena.add(ave);
const U = {
  uColor: { value: texColor }, uNormal: { value: texNormal }, uRejilla: { value: new THREE.Vector2(man?.columnas ?? 1, man?.filas ?? 1) },
  uA: { value: 0 }, uB: { value: 0 }, uMezcla: { value: 0 }, uLuzV: { value: new THREE.Vector3(0, 0, 1) },
  uRelum: { value: RELUM ? 1 : 0 }, uVer: { value: VER }, uLado: { value: variante?.lado ?? 1 },
};
const haloMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uLuzV: U.uLuzV, uT: T, uRelum: U.uRelum },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform vec3 uLuzV; uniform float uT, uRelum; varying vec2 vUv; ${RUIDO}
    void main() {
      // contraluz de atmósfera: se desplaza al lado contrario de la luz, como si esta viniera de detrás del ave
      vec2 d = (vUv * 2.0 - 1.0) + uLuzV.xy * 0.16 * uRelum + vec2(-0.05, -0.02);
      float r2 = dot(d, d);
      vec3 c = vec3(0.10, 0.16, 0.46) * exp(-r2 * 5.0) + vec3(0.20, 0.11, 0.24) * exp(-r2 * 16.0);
      c *= 0.85 + 0.15 * sin(uT * 0.7);
      gl_FragColor = vec4(c + (ruido(gl_FragCoord.xy) - 0.5) / 255.0, 1.0);
    }`,
});
const halo = new THREE.Mesh(new THREE.PlaneGeometry(ALTO * 2.1, ALTO * 2.1), haloMat);
halo.position.z = -0.25;
ave.add(halo);
if (!sinMan && texColor) {
  const plano = new THREE.Mesh(new THREE.PlaneGeometry(ALTO, ALTO), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, premultipliedAlpha: true, uniforms: U,
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D uColor, uNormal; uniform vec2 uRejilla; uniform float uA, uB, uMezcla, uRelum, uVer, uLado;
      uniform vec3 uLuzV; varying vec2 vUv;
      vec2 celda(float f) {
        /* +0.5: con 6 columnas, 18.0 / 6.0 puede dar 2.9999998 en la GPU y la celda caía en la columna 6, fuera de la hoja */
        float fila = floor((f + 0.5) / uRejilla.x);
        vec2 c = vec2(f - fila * uRejilla.x, fila);
        vec2 u = clamp(vUv, 0.5 / uLado, 1.0 - 0.5 / uLado);
        return vec2((c.x + u.x) / uRejilla.x, 1.0 - (c.y + 1.0 - u.y) / uRejilla.y);
      }
      void main() {
        vec2 a = celda(uA), b = celda(uB);
        vec4 c = mix(texture2D(uColor, a), texture2D(uColor, b), uMezcla);       // premultiplicado: la mezcla es correcta
        vec3 n = mix(texture2D(uNormal, a).xyz, texture2D(uNormal, b).xyz, uMezcla) * 2.0 - 1.0;
        n.z = -n.z;                                                                // Cycles: +Z de cámara hacia el fondo
        n = normalize(n + vec3(0.0, 0.0, 1e-4));
        if (uVer > 0.5) { gl_FragColor = vec4((n * 0.5 + 0.5) * c.a, c.a); return; }
        vec3 L = normalize(uLuzV), H = normalize(L + vec3(0.0, 0.0, 1.0));
        float nl = dot(n, L);
        // lo que el prerender dejó casi blanco (contraluz en la coronilla) se comprime: sobre el fondo se leía como un arco pegado
        // solo se recorta el exceso SIN color (el mínimo de los tres canales): un contraluz quemado a blanco se apaga,
        // pero el cian de la garganta y el cobalto, que tienen un canal bajo, pasan intactos
        float blanco = min(c.r, min(c.g, c.b)) / max(c.a, 1e-4);
        vec3 rgb = c.rgb - max(blanco - 0.55, 0.0) * 0.7 * c.a;
        // la luz del puntero tiñe multiplicando (no suma gris sobre el azul): algo cálido donde da, más frío y oscuro donde no
        float da = smoothstep(-0.25, 0.9, nl);
        rgb *= mix(vec3(1.0), mix(vec3(0.55, 0.62, 0.90), vec3(1.30, 1.12, 1.00), da), uRelum);
        float filo = pow(1.0 - max(n.z, 0.0), 3.0) * max(dot(normalize(n.xy + 1e-4), normalize(L.xy + 1e-4)), 0.0);
        vec3 extra = vec3(1.0, 0.70, 0.60) * filo * 0.20 + vec3(0.9, 0.8, 0.7) * pow(max(dot(n, H), 0.0), 40.0) * 0.18;
        rgb += extra * c.a * uRelum;
        rgb += vec3(0.010, 0.018, 0.050) * c.a * (1.0 - max(n.z, 0.0));           // el aire azul tiñe lo que no mira a cámara
        gl_FragColor = vec4(rgb, c.a);
      }`,
  }));
  plano.scale.setScalar(man.encuadre.ancho / 1.0107); /* el ave mide lo mismo en el mundo con cualquier encuadre */
  ave.add(plano);
}

// ───────────────────────── entrada ─────────────────────────
const puntero = { x: 0.35, y: 0.3, sx: 0.35, sy: 0.3, ultimo: -1e9 };
addEventListener('pointermove', (e) => { puntero.x = (e.clientX / innerWidth) * 2 - 1; puntero.y = 1 - (e.clientY / innerHeight) * 2; puntero.ultimo = performance.now(); }, { passive: true });
let pFijo = fijo.p;
window.__irA = (p) => { pFijo = Math.min(1, Math.max(0, Number(p) || 0)); };
const recorrido = () => pFijo ?? (scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight));

const ui = { sec: document.getElementById('sec'), fot: document.getElementById('fot'), relum: document.getElementById('relum'), pausa: document.getElementById('pausa') };
ui.sec.value = SEC; ui.fot.value = FOT; ui.fot.disabled = SEC === 'giro'; ui.relum.checked = RELUM;
const recargar = (k, v) => { const n = new URLSearchParams(location.search); n.set(k, v); location.search = n.toString(); };
ui.sec.addEventListener('change', () => recargar('sec', ui.sec.value));
ui.fot.addEventListener('change', () => recargar('fot', ui.fot.value));
/* activar la reiluminación exige la hoja de normales: si no se descargó, se recarga la página con ella */
ui.relum.addEventListener('change', () => { if (ui.relum.checked && !CON_NORMALES) recargar('relum', '1'); else U.uRelum.value = ui.relum.checked ? 1 : 0; });
const pintarPausa = () => { ui.pausa.textContent = estado.pausa ? 'Reanudar' : 'Pausar'; ui.pausa.setAttribute('aria-pressed', String(estado.pausa)); };
ui.pausa.addEventListener('click', () => { estado.pausa = !estado.pausa; pintarPausa(); });
pintarPausa();
if (q.has('limpio')) { document.getElementById('panel').style.display = 'none'; cifras.style.display = 'none'; }

const ajustar = () => {
  renderer.setSize(innerWidth, innerHeight, false);
  camara.aspect = innerWidth / innerHeight;
  camara.updateProjectionMatrix();
  fondo.material.uniforms.uAspecto.value = camara.aspect;
  escena.userData.puntos.material.uniforms.uPx.value = renderer.getPixelRatio() * (innerHeight / 900);
};
addEventListener('resize', ajustar);
ajustar();

// ───────────────────────── cuadro ─────────────────────────
const FPS = 12, GIRO = THREE.MathUtils.degToRad(30), v3 = new THREE.Vector3();
let anterior = performance.now();
function actualizar(ahora) {
  const dt = Math.min(0.1, (ahora - anterior) / 1000);
  anterior = ahora;
  if (!estado.pausa) T.value += dt;
  const t = T.value, p = recorrido();
  // sin puntero reciente (táctil, o nadie mueve el ratón) la luz deriva sola
  const libre = ahora - puntero.ultimo > 4000 && fijo.px === null;
  const ox = fijo.px ?? (libre ? 0.55 * Math.sin(t * 0.23) : puntero.x), oy = fijo.py ?? (libre ? 0.25 + 0.35 * Math.sin(t * 0.31 + 1.0) : puntero.y);
  const k = fijo.px !== null || estado.pausa ? 1 : 1 - Math.exp(-dt * 4);
  puntero.sx += (ox - puntero.sx) * k; puntero.sy += (oy - puntero.sy) * k;

  // cámara: el puntero la desplaza un poco (paralaje); el recorrido la acerca (bucle) o la hace orbitar (giro)
  const base = Math.max(6.6, 5.4 / camara.aspect);
  const az = SEC === 'giro' ? -GIRO + 2 * GIRO * p : puntero.sx * 0.10 + (p - 0.5) * 0.16;
  const el = 0.052 - puntero.sy * (SEC === 'giro' ? 0.02 : 0.07);
  const dist = SEC === 'giro' ? base : base * (1.12 - 0.34 * p);
  camara.position.set(Math.sin(az) * Math.cos(el) * dist, Math.sin(el) * dist + 0.05, Math.cos(az) * Math.cos(el) * dist);
  camara.lookAt(0, 0.05, 0);
  camara.updateMatrixWorld();

  // el plano mira siempre a cámara y flota; el halo va con él
  ave.position.set(0.03 * Math.sin(t * 0.7), 0.05 * Math.sin(t * 1.1), 0);
  ave.quaternion.copy(camara.quaternion);

  LUZ.value.set(puntero.sx * 2.8, 0.4 + puntero.sy * 1.7, 1.7);
  U.uLuzV.value.copy(v3.copy(LUZ.value).sub(ave.position).transformDirection(camara.matrixWorldInverse));
  v3.copy(LUZ.value).project(camara);
  LUZ_NDC.value.set(v3.x, v3.y);

  let f;
  if (SEC === 'giro') f = p * (N - 1);
  else if (FOT === 'recorrido') f = (p * 2 * N) % N;
  else f = (t * (SEC === 'vuelo' ? 8 : FPS)) % N;
  if (SEC === 'giro' && q.get('mezcla') !== '1') {
    /* dos ángulos distintos fundidos dan doble contorno: se muestra el más cercano (?mezcla=1 vuelve a fundir, para comparar) */
    U.uA.value = U.uB.value = Math.min(N - 1, Math.round(f));
    U.uMezcla.value = 0;
  } else {
    const a = Math.min(N - 1, Math.floor(f));
    U.uA.value = a;
    U.uB.value = SEC === 'giro' ? Math.min(N - 1, a + 1) : (a + 1) % N;
    U.uMezcla.value = MEZCLA ? f - a : 0;
  }
  return { p, f };
}

/** Coste relativo: N cuadros seguidos y una lectura que obliga a la GPU a terminar. No es fps. */
function medirCoste(n = 40) {
  const gl = renderer.getContext(), px = new Uint8Array(4);
  const leer = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  renderer.render(escena, camara); leer();
  const t0 = performance.now();
  for (let i = 0; i < n; i++) renderer.render(escena, camara);
  leer();
  return Math.round(((performance.now() - t0) / n) * 1000) / 1000;
}

let medido = false;
function cuadro(ahora) {
  const { p, f } = actualizar(ahora);
  renderer.info.reset();
  renderer.render(escena, camara);
  if (!medido && !sinMan && texColor) {
    medido = true;
    const i = renderer.info.render, ar = variante.archivos, hoja = variante.hoja;
    window.__medidas = {
      ave: man.ave, secuencia: SEC, fotograma_por: FOT, variante: VAR, formato: FMT, reiluminacion: RELUM, fotogramas: N, lado_px: variante.lado, hoja_px: hoja,
      bytes_color: ar[`color_${FMT}`].bytes, bytes_normales: ar[`normales_${FMT}`].bytes,
      normales_descargadas: CON_NORMALES,
      bytes_descarga: ar[`color_${FMT}`].bytes + (CON_NORMALES ? ar[`normales_${FMT}`].bytes : 0),
      bytes_todas_las_variantes: Object.fromEntries(Object.entries(man.variantes).map(([k, v]) => [k, Object.fromEntries(Object.entries(v.archivos).map(([c, d]) => [c, d.bytes]))])),
      memoria_gpu_texturas_bytes: hoja[0] * hoja[1] * 4 * (CON_NORMALES ? 2 : 1),
      llamadas_de_dibujo: i.calls, triangulos: i.triangles, puntos: i.points,
      lienzo_px: [renderer.domElement.width, renderer.domElement.height], relacion_de_pixeles: renderer.getPixelRatio(),
      ms_por_cuadro_forzado: medirCoste(), three: THREE.REVISION,
      nota: 'ms_por_cuadro_forzado es un coste relativo en este equipo, no rendimiento real',
    };
  }
  if (window.__medidas && !window.__medidas.error) {
    const m = window.__medidas;
    cifras.textContent = `${m.ave} · ${SEC} · ${N} fotogramas de ${m.lado_px} px · ${FMT} ${(m.bytes_descarga / 1024).toFixed(0)} KB`
      + ` · ${m.llamadas_de_dibujo} llamadas · fotograma ${f.toFixed(1)} · recorrido ${(p * 100).toFixed(0)} %`;
  }
  window.__listo = true;
  requestAnimationFrame(cuadro);
}
requestAnimationFrame(cuadro);
