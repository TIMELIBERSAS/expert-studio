// El ecosistema: cada entrada del catálogo es una cúpula asentada en el valle y unida a sus vecinas
// con hilos. Con imagen, se ve el lugar dentro; sin ella, la misma cúpula tejida; una capacidad es un
// nudo redondo. La escena solo dibuja: lo que se elige es el enlace HTML que va encima de cada una.
// La forma de explorar es la de ES-0049; las posiciones, su algoritmo (disposicion.js).
import * as THREE from '../local/three.module.js';
import { DIST, SEPARACION, W0, azar } from './comun.js';
import { crearMateriales, crearRelaciones } from './hilos.js';
import { cargarTextura, soltarTextura } from './texturas.js';
import { imagenLocal } from './imagen-local.js';
import { elegirAncho } from './capas.js';
import { disponer, hilosEntre, PROPORCION, ROTULO } from './disposicion.js';
import { crearPaisaje, plano } from './paisaje.js';
import { crearVistaMundo } from './enfoque.js';

const TONOS = { cian: [0.08, 0.72, 0.83], ambar: [0.96, 0.69, 0.34], azul: [0.36, 0.55, 1.0], violeta: [0.6, 0.48, 1.0] };
const SIN_MUNDO = ['cian', 'ambar', 'azul'];
const LIMA = [0.78, 0.96, 0.3];
const PUNTO = (x, y, z) => new THREE.Vector3(x, y, z);

const RECORTE = /* glsl */ `
// la imagen cubre la cúpula (que es menos ancha que 16:9) y se acerca a su punto de interés
vec2 recortada(vec2 e) {
  vec2 z = (e - uRecorte.xy) / uRecorte.z + uRecorte.xy;
  return vec2((1.0 - uRecorte.w) * uRecorte.x + z.x * uRecorte.w, z.y);
}
`;

const FRAG_CUPULA = /* glsl */ `
precision highp float;
uniform sampler2D uFondo, uSujeto;
uniform vec4 uRecorte;
uniform vec3 uTono;
uniform vec2 uParalaje;
uniform float uConImagen, uRedonda, uAlfa, uLuz, uApaga, uProf;
varying vec2 vUv;
${RECORTE}
// distancia al borde, en altos de cúpula: arco arriba y base casi recta; las capacidades, redondas
float forma(vec2 e) {
  if (uRedonda > 0.5) return length(e - 0.5) - 0.495;
  float rx = 0.6944;                          // medio ancho: 1 / 0.72 / 2
  vec2 p = vec2((e.x - 0.5) * 2.0 * rx, e.y);
  float ry = 0.66;
  if (p.y < ry) return max((length(vec2(p.x / (rx - 0.004), (p.y - ry) / (ry - 0.004))) - 1.0) * ry, abs(p.x) - rx);
  float r = 0.085;
  vec2 d = vec2(abs(p.x) - (rx - 0.004 - r), p.y - (0.996 - r));
  return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r;
}
void main() {
  vec2 e = vec2(vUv.x, 1.0 - vUv.y);
  float d = forma(e);
  float aa = fwidth(d);
  float dentro = 1.0 - smoothstep(-aa, aa, d);
  if (dentro < 0.002) discard;
  vec3 c;
  float cuerpo = 1.0;
  if (uConImagen > 0.5) {
    vec2 i = recortada(e);
    // el fondo y el sujeto se mueven distinto: la cúpula tiene profundidad por dentro
    vec2 f = i + uParalaje * vec2(0.014, 0.009);
    vec2 s = i - uParalaje * vec2(0.006, 0.004);
    float borroso = (1.0 - uProf) * 1.0;
    vec3 fondo = texture2D(uFondo, vec2(f.x, 1.0 - f.y), borroso + 0.5).rgb;
    vec4 suj = texture2D(uSujeto, vec2(s.x, 1.0 - s.y), borroso);
    c = suj.rgb + fondo * 1.3 * (1.0 - suj.a);
  } else {
    float g = 1.0 - smoothstep(0.0, 1.0, length((e - vec2(0.5, 0.9)) / vec2(0.72, 0.7)));
    c = vec3(0.022, 0.058, 0.155) + uTono * g * g * 0.55;
    vec2 s = (e - vec2(0.5, uRedonda > 0.5 ? 0.82 : 0.93)) / vec2(0.3, 0.032);
    c += vec3(0.75, 0.85, 1.0) * exp(-dot(s, s)) * 0.2;
    cuerpo = 0.76;
  }
  // cristal: canto de luz, un brillo interior y un reflejo arriba
  float canto = exp(-pow((d + 0.011) / 0.01, 2.0));
  float arriba = 1.0 - smoothstep(0.0, 0.8, e.y);
  c += mix(uTono, vec3(0.82, 0.9, 1.0), 0.65) * canto * (0.22 + 0.45 * arriba + 0.4 * uLuz);
  c += vec3(0.5, 0.68, 1.0) * exp(-pow((d + 0.07) / 0.055, 2.0)) * arriba * 0.09;
  vec2 br = (e - vec2(0.31, 0.19)) / vec2(0.17, 0.065);
  c += vec3(0.8, 0.9, 1.0) * exp(-dot(br, br)) * 0.08;
  // la distancia: lo lejano es más azul y con menos contraste
  c = mix(c, vec3(0.07, 0.16, 0.35), (1.0 - uProf) * 0.3);
  c *= (0.94 + 0.06 * uProf + 0.2 * uLuz) * (1.0 - 0.45 * uApaga);
  float a = dentro * uAlfa * mix(cuerpo, 1.0, canto);
  gl_FragColor = vec4(c * a, a);
}
`;

// Lo que la asienta en el terreno: sombra de contacto, la luz que cae al suelo, el óvalo de su
// plataforma y el reflejo en el agua. El plano empieza un cuarto de cúpula por encima de la base.
const FRAG_ASIENTO = /* glsl */ `
precision highp float;
uniform sampler2D uSujeto;
uniform vec4 uRecorte;
uniform vec3 uTono;
uniform float uConImagen, uAlfa, uLuz, uApaga, uRedonda, uT;
varying vec2 vUv;
${RECORTE}
void main() {
  vec2 e = vec2(vUv.x, 1.0 - vUv.y);
  float x = (e.x - 0.5) * 1.8;                 // en anchos de cúpula
  float y = e.y - 0.25;                        // en altos de cúpula, hacia abajo desde la base
  float orilla = smoothstep(0.0, 0.08, e.x) * smoothstep(0.0, 0.08, 1.0 - e.x) * smoothstep(0.0, 0.1, e.y) * (1.0 - smoothstep(0.8, 1.0, e.y));
  float sombra = mix(0.8, 0.3, uRedonda) * exp(-pow(x / 0.56, 4.0) - pow((y - 0.03) / 0.1, 2.0));
  vec3 luz = uTono * (0.3 + 0.3 * uLuz) * exp(-pow(x / 0.55, 2.0) - pow((y - 0.09) / 0.12, 2.0));
  float r = length(vec2(x / 0.62, y / 0.1));
  float ovalo = exp(-pow((r - 1.0) / 0.05, 2.0)) * smoothstep(-0.035, 0.05, y);
  luz += mix(uTono, vec3(0.82, 0.91, 1.0), 0.55) * ovalo * (0.34 + 0.4 * uLuz) * (1.0 - 0.5 * uRedonda);
  if (y > 0.08) {
    float ondea = sin(y * 80.0 - uT * 2.1 + x * 9.0) * 0.014;
    float cae = exp(-(y - 0.08) * 4.2) * (1.0 - smoothstep(0.36, 0.52, abs(x)));
    vec3 reflejo = uTono * 0.45;
    if (uConImagen > 0.5) {
      vec2 i = recortada(vec2(clamp(x + 0.5 + ondea, 0.0, 1.0), clamp(1.0 - (y - 0.08) * 1.3, 0.0, 1.0)));
      reflejo = texture2D(uSujeto, vec2(i.x, 1.0 - i.y), 2.0).rgb;
    }
    float rayas = 0.82 + 0.18 * sin(y * 70.0 - uT * 2.8 + x * 5.0);
    luz += reflejo * cae * rayas * mix(0.6, 0.28, uRedonda);
  }
  float f = uAlfa * orilla;
  gl_FragColor = vec4(luz * f * (1.0 - 0.45 * uApaga), sombra * f);
}
`;

const suave = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
const mezclar = (a, b, k) => a + (b - a) * k;
const limitar = (v, a, b) => Math.min(Math.max(v, a), b);

/** Los hilos del ecosistema se leen de cerca: casi sin el desenfoque por distancia de los demás. */
function materialesNitidos(uniformes, apertura) {
  const mat = crearMateriales(uniformes);
  for (const capa of mat) for (const m of Object.values(capa)) m.uniforms.uApertura = { value: apertura };
  return mat;
}

function semillaDe(texto) {
  let h = 2166136261;
  for (const c of texto) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return h >>> 0;
}

/**
 * Interior de una cúpula sin imagen: arcos, ramas u órbitas según su id, así que siempre es el mismo.
 * Son los dibujos de la maqueta de ES-0049, en hilos 3D. Coordenadas suyas: x 0–100, y 0–72.
 */
function tejidoDe(id, redonda) {
  const h = semillaDe(id);
  const r = azar(h);
  const dibujo = redonda ? 2 : Math.floor(h / 7) % 3;
  const P = (x, y, z = 0) => new THREE.Vector3((x - 50) * (3 / 72), (0.5 - y / 72) * 3, z);
  const trazos = [];
  const luces = [];
  if (dibujo === 0) { // arcos
    for (let i = 0; i < 5; i++) {
      const rad = 11 + i * 7;
      const alto = rad * (0.78 + r() * 0.35);
      trazos.push(Array.from({ length: 9 }, (_, n) => {
        const a = Math.PI * (1 - n / 8);
        return P(50 + Math.cos(a) * rad, 65 - Math.sin(a) * alto, Math.sin(a * 2 + i) * 0.22);
      }));
      if (i % 2) { const a = Math.PI * (0.2 + r() * 0.6); luces.push(P(50 + Math.cos(a) * rad, 65 - Math.sin(a) * alto)); }
    }
  } else if (dibujo === 1) { // ramas
    for (let i = 0; i < 6; i++) {
      const x = 20 + i * 12 + (r() - 0.5) * 6;
      const y = 18 + Math.abs(i - 2.5) * 6 + (r() - 0.5) * 7;
      trazos.push([P(50, 67), P(50, 54, 0.05), P((x + 50) / 2, y + 21, (r() - 0.5) * 0.5), P(x, y, (r() - 0.5) * 0.4)]);
      if (i % 2 === 0) luces.push(P(x, y));
    }
  } else { // órbitas
    for (let i = 0; i < 4; i++) {
      const rx = (redonda ? 12 : 17) + i * (redonda ? 4.2 : 5);
      const ry = 5 + r() * 11;
      const g = ((-55 + i * 36 + r() * 14) * Math.PI) / 180;
      const fase = r() * 6.283;
      const pts = Array.from({ length: 13 }, (_, n) => {
        const a = fase + (n / 12) * Math.PI * 2.1;
        const x = Math.cos(a) * rx, y = Math.sin(a) * ry;
        return P(50 + x * Math.cos(g) - y * Math.sin(g), (redonda ? 36 : 40) + x * Math.sin(g) + y * Math.cos(g), Math.sin(a + i) * 0.3);
      });
      trazos.push(pts);
      luces.push(pts[(i * 3 + 1) % 12]);
    }
  }
  return {
    haces: trazos.map((v3) => ({ v3, hilos: 3, abre: 6, brillo: 0.95, nodos: [] })),
    luces: (tono) => [
      [0, redonda ? 0 : -0.95, -0.1, 20, tono, 0.24],
      ...luces.slice(0, 4).map((p, i) => [p.x, p.y, p.z, i ? 3.2 : 4.5, i ? 'blanco' : 'lima', 0.9]),
    ],
  };
}

export function crearConstelacion({ escena, uniformes, config, explorador, lista, paginador, ficha, indice, quieto, tope }) {
  const { mundos = {}, anchos, paisaje } = config;
  const grupo = new THREE.Group();
  grupo.position.z = -indice * SEPARACION;
  grupo.visible = false;
  escena.add(grupo);
  const valle = crearPaisaje({ grupo, mundos, anchos, paisaje, uniformes, tope });
  const red = new THREE.Group(); // los hilos entre cúpulas
  grupo.add(red);

  const items = explorador.items.map((html, i) => {
    const e = html.entrada;
    const mundo = !html.redondo && Object.hasOwn(mundos, e.mundo ?? '') ? mundos[e.mundo] : null;
    const h = semillaDe(e.id);
    const tono = TONOS[mundo?.tinte] ? mundo.tinte : SIN_MUNDO[h % 3];
    // uniformes que comparten la cúpula y su asiento
    const comunes = {
      uSujeto: { value: null },
      uRecorte: { value: new THREE.Vector4(...(mundo ? [...mundo.recorte, (1 / PROPORCION) / (16 / 9)] : [0.5, 0.5, 1, 1])) },
      uTono: { value: new THREE.Vector3(...TONOS[tono]) },
      uConImagen: { value: 0 }, uLuz: { value: 0 }, uApaga: { value: 0 }, uRedonda: { value: html.redondo ? 1 : 0 },
    };
    const cupula = plano(FRAG_CUPULA, { ...comunes, uFondo: { value: null }, uAlfa: { value: 0 }, uProf: { value: 1 }, uParalaje: { value: new THREE.Vector2() } }, 6);
    const asiento = plano(FRAG_ASIENTO, { ...comunes, uAlfa: { value: 0 }, uT: uniformes.uT }, 5);
    grupo.add(asiento, cupula);
    const item = {
      html, entrada: e, id: e.id, i, mundo, redondo: html.redondo, comunes, cupula, asiento,
      tejido: null, mat: null, vista: null, entera: false, ordenVista: 40, anchoCupula: 0,
      sitio: null, z: 0, fase: azar(h)() * 6.283, hov: 0, apaga: 0, cerca: 0, cercaObj: 0,
      pantalla: { x: 0, y: 0, w: 1, h: 1 },
    };
    if (!mundo) {
      const { haces, luces } = tejidoDe(e.id, html.redondo);
      item.mat = materialesNitidos(uniformes, 0.006);
      item.tejido = crearRelaciones(item.mat, [{ haces, punto: PUNTO, bokeh: luces(tono) }], { hilos: 1, segmentos: 56, motas: 0 }, 300 + i);
      grupo.add(item.tejido.atras, item.tejido.delante);
    }
    return item;
  });

  let geo = null;
  let plan = { paginas: 1, sitios: [] };
  let relaciones = [];
  let pagina = 0;
  let desplazada = 0;
  let foco = 0;
  let abiertoAntes = null;
  let vistas = 0;
  let hueco = { x: 0, y: 0, h: 100 };
  let libre = 0; // en vertical, dónde empieza la ficha
  let pedidas = false;

  const profundidad = (s) => -4.2 * (1 - s.prof);
  /** Cuántas unidades del mundo mide un píxel de pantalla a la profundidad z. */
  const escalaEn = (z) => (DIST - z) / DIST / (100 * geo.vista.escala);
  /** El punto del mundo que, con la cámara en reposo, cae sobre el píxel (px, py). */
  function aMundo(px, py, z) {
    const s = escalaEn(z);
    return new THREE.Vector3((px - geo.ancho / 2 + geo.vista.ox) * s, (geo.alto / 2 - geo.vista.oy - py) * s, z);
  }

  function tejerRelaciones() {
    for (const r of relaciones) {
      red.remove(r.tejido.atras, r.tejido.delante);
      r.tejido.liberar();
    }
    const { campo } = geo;
    relaciones = hilosEntre(plan.sitios).map(([a, b], i) => {
      const p = a.pagina;
      const pie = (s) => ({ x: campo.x + s.x - p * campo.w, y: campo.y + s.y + s.d * PROPORCION * 0.5, z: profundidad(s) - 0.35 });
      const A = pie(a), B = pie(b);
      const caida = Math.hypot(B.x - A.x, B.y - A.y) * (i % 2 ? 0.17 : -0.09);
      const medioCamino = (t, c) => aMundo(mezclar(A.x, B.x, t), mezclar(A.y, B.y, t) + caida * c, mezclar(A.z, B.z, t) - 0.5 * c);
      const pts = [aMundo(A.x, A.y, A.z), medioCamino(0.3, 1), medioCamino(0.7, 0.8), aMundo(B.x, B.y, B.z)];
      const nudo = new THREE.CatmullRomCurve3(pts, false, 'centripetal').getPoint(0.5);
      const mat = materialesNitidos(uniformes, 0.01);
      // dos haces casi juntos: uno solo se pierde contra el paisaje
      const gemelo = pts.map((p, n) => (n === 0 || n === pts.length - 1 ? p : p.clone().add(new THREE.Vector3(0, i % 2 ? 0.1 : -0.1, 0.05))));
      const tejido = crearRelaciones(mat, [{
        haces: [
          { v3: pts, hilos: 6, abre: 13, brillo: 1.5, nodos: [] },
          { v3: gemelo, hilos: 3, abre: 8, brillo: 1.1, nodos: [] },
        ],
        punto: PUNTO,
        bokeh: [[nudo.x, nudo.y, nudo.z, 4.5, 'lima', 0.95]],
      }], { hilos: 1, segmentos: 72, motas: 0 }, 500 + i);
      for (const g of [tejido.atras, tejido.delante]) for (const m of g.children) m.renderOrder = 5.5;
      red.add(tejido.atras, tejido.delante);
      return { a: a.id, b: b.id, pagina: p, mat, tejido, luz: 0, base: 1 };
    });
  }

  function pintarPaginador() {
    paginador.hidden = plan.paginas < 2;
    paginador.querySelector('span').textContent = `${pagina + 1} de ${plan.paginas}`;
    paginador.querySelector('[data-paso="-1"]').disabled = pagina === 0;
    paginador.querySelector('[data-paso="1"]').disabled = pagina === plan.paginas - 1;
  }

  function pasarPagina(d) {
    pagina = limitar(pagina + d, 0, plan.paginas - 1);
    pintarPaginador();
  }

  function mostrarPaginaDe(id) {
    const s = plan.sitios.find((x) => x.id === id);
    if (s && s.pagina !== pagina) pasarPagina(s.pagina - pagina);
  }

  /** Se llama al abrir y al cambiar el tamaño de la pantalla. */
  function ajustar(nueva) {
    geo = { ...nueva, vertical: nueva.ancho / nueva.alto < 1.05 };
    const entradas = items.map((it) => it.entrada);
    plan = disponer(entradas, geo.campo.w, geo.campo.h);
    if (plan.paginas > 1) { // hace falta sitio debajo para pasar de página
      geo.campo = { ...geo.campo, h: geo.campo.h - 50 };
      plan = disponer(entradas, geo.campo.w, geo.campo.h);
    }
    paginador.style.left = `${Math.round(geo.campo.x + geo.campo.w / 2)}px`;
    paginador.style.top = `${Math.round(geo.campo.y + geo.campo.h + 3)}px`;
    for (const it of items) {
      it.sitio = plan.sitios.find((s) => s.id === it.id);
      it.z = profundidad(it.sitio);
      const estilo = it.html.enlace.style;
      estilo.width = `${Math.round(Math.max(it.sitio.d, 128))}px`;
      estilo.height = `${Math.round(it.sitio.d * PROPORCION + ROTULO)}px`;
      it.html.li.classList.toggle('abajo', it.sitio.y < geo.campo.h * 0.42);
    }
    pagina = Math.min(pagina, plan.paginas - 1);
    desplazada = pagina;
    tejerRelaciones();
    valle.ajustar({ ancho: geo.ancho, alto: geo.alto, aMundo, escalaEn });
    pintarPaginador();
    if (explorador.abierto) { calcularHueco(); mostrarPaginaDe(explorador.abierto.entrada.id); }
    if (pedidas) { pedidas = false; cargar(); }
  }

  /** Trae el valle y lo que se ve dentro de cada cúpula. */
  function cargar() {
    if (pedidas || !geo) return;
    pedidas = true;
    valle.cargar();
    for (const it of items) {
      if (!it.mundo) continue;
      const ancho = elegirAncho(anchos['16x9'], it.sitio.d * Math.min(geo.dpr, 2) * 1.7, 1920);
      if (ancho <= it.anchoCupula) continue;
      it.anchoCupula = ancho;
      for (const [capa, uniforme] of [['fondo', it.cupula.material.uniforms.uFondo], ['sujeto', it.comunes.uSujeto]]) {
        const url = imagenLocal(`${it.mundo.carpeta}/${capa}-16x9-${ancho}.webp`);
        cargarTextura(url, { conAlfa: capa === 'sujeto' }).then((tex) => {
          if (ancho < it.anchoCupula) { soltarTextura(tex); return; }
          soltarTextura(uniforme.value);
          uniforme.value = tex;
        }).catch(() => console.warn(`Falta la imagen ${url}`));
      }
    }
  }

  /** La zona que deja libre la ficha: ahí crece la cúpula que no tiene imagen. */
  function calcularHueco() {
    const r = ficha.getBoundingClientRect();
    libre = geo.vertical ? r.top : geo.alto;
    if (geo.vertical) {
      const a = geo.cabecera + 8;
      const b = Math.max(r.top - 12, a + 120);
      hueco = { x: geo.ancho / 2, y: (a + b) / 2, h: Math.min((b - a) * 0.82, geo.ancho * 0.84 * PROPORCION) };
    } else {
      const libre = geo.ancho - r.right;
      hueco = { x: r.right + libre / 2, y: geo.alto * 0.49, h: Math.min(libre * 0.7 * PROPORCION, geo.alto * 0.58) };
    }
  }

  function abrir(elegido) {
    if (!geo) return;
    const it = items[elegido.i];
    // de un mundo a otro no se vuelve a crecer desde la cúpula: se funden
    it.entera = Boolean(abiertoAntes && abiertoAntes !== it);
    if (it.entera) abiertoAntes.entera = true;
    abiertoAntes = it;
    calcularHueco();
    mostrarPaginaDe(it.id);
    if (!it.mundo) return;
    it.vista ||= crearVistaMundo({
      escena, uniformes, mundo: it.mundo, anchos, tope,
      previas: () => ({ fondo: it.cupula.material.uniforms.uFondo.value, sujeto: it.comunes.uSujeto.value }),
    });
    it.ordenVista = 40 + (++vistas) * 0.001;
    const proporcion = geo.vertical ? 9 / 16 : 16 / 9;
    it.vista.cargar(geo.vertical, Math.max(geo.ancho, geo.alto * proporcion) * Math.min(geo.dpr, 2));
  }

  function cerrar() {
    if (abiertoAntes) abiertoAntes.entera = false;
    abiertoAntes = null;
  }

  /** Cuanto más cerca pasa el cursor de una cúpula, más se enciende. */
  function puntero(x, y) {
    for (const it of items) {
      const dist = x === null ? Infinity : Math.hypot(x - it.pantalla.x, y - it.pantalla.y);
      it.cercaObj = limitar(1 - (dist - it.pantalla.w / 2) / (it.pantalla.w * 1.1), 0, 1);
    }
  }

  const v = new THREE.Vector3();

  /** s: posición de la cámara; focos: cuánto está abierta cada entrada. Devuelve cuánto tapa lo abierto. */
  function actualizar({ s, dt, t, camara, focos, mira }) {
    const d = s - indice;
    // cruce solapado (ES-0047): el valle asoma antes de que el momento anterior termine de irse
    const presencia = d < 0 ? suave(0.3, 0.92, d + 1) : 1 - suave(0.1, 0.65, d);
    grupo.visible = presencia > 0.001;
    lista.style.opacity = String(suave(0.45, 1, presencia));
    lista.inert = presencia < 0.85;
    if (!grupo.visible) {
      for (const it of items) it.vista?.actualizar({ p: 0, presencia: 0 });
      return 0;
    }
    cargar();
    // el valle se acerca a un cuarto de la velocidad de la cámara: llega con calma y sin enseñar bordes
    grupo.position.z = -SEPARACION * (s + (indice - s) * 0.26);
    foco = 0;
    for (const it of items) foco = Math.max(foco, focos[it.id] || 0);
    const k = quieto || dt <= 0 ? 1 : 1 - Math.exp(-dt * 11);
    desplazada = mezclar(desplazada, pagina, quieto || dt <= 0 ? 1 : 1 - Math.exp(-dt * 7));
    valle.actualizar({ presencia, foco });
    const resaltado = explorador.resaltado ? items[explorador.resaltado.i] : null;

    for (const r of relaciones) {
      const lejos = r.pagina - desplazada;
      r.tejido.atras.visible = r.tejido.delante.visible = Math.abs(lejos) < 0.999;
      if (!r.tejido.atras.visible) continue;
      r.tejido.atras.position.x = r.tejido.delante.position.x = lejos * geo.campo.w * escalaEn(-2);
      // al apuntar a una cúpula, sus hilos se encienden en lima y los demás se apagan
      const vivo = resaltado && (r.a === resaltado.id || r.b === resaltado.id);
      r.luz = mezclar(r.luz, vivo ? 1 : 0, k);
      r.base = mezclar(r.base, resaltado && !vivo ? 0.35 : 1, k);
      const alfa = presencia * (1 - Math.abs(lejos)) * (r.base * 1.15 + r.luz * 0.8) * (1 - 0.85 * foco);
      for (const capa of r.mat) {
        for (const m of Object.values(capa)) {
          m.uniforms.uAlfa.value = alfa;
          m.uniforms.uTinte.value.set(...LIMA, r.luz * 0.85);
        }
      }
    }

    for (const it of items) {
      const peso = focos[it.id] || 0;
      it.hov = mezclar(it.hov, it === resaltado ? 1 : 0, k);
      it.apaga = mezclar(it.apaga, resaltado && it !== resaltado ? 1 : 0, k);
      it.cerca = mezclar(it.cerca, it.cercaObj, k);
      const enPagina = 1 - suave(0.2, 0.9, Math.abs(it.sitio.pagina - desplazada));
      const flota = quieto ? 0 : Math.sin(W0 * t * 0.5 + it.fase) * (it.redondo ? 4 : 0.8) * (1 - foco);
      const alto0 = it.sitio.d * PROPORCION;
      let x = geo.campo.x + it.sitio.x - desplazada * geo.campo.w;
      let y = geo.campo.y + it.sitio.y + flota;
      let h = alto0 * (1 + 0.06 * it.hov);
      let z = it.z;
      // sin imagen no hay lugar al que entrar: es la propia cúpula la que crece en la zona libre
      const crece = it.mundo ? 0 : peso;
      if (crece > 0) {
        x = mezclar(x, hueco.x, crece);
        y = mezclar(y, hueco.y, crece);
        h = mezclar(h, it.redondo ? hueco.h * 0.84 : hueco.h, crece);
        z = mezclar(z, 0.6, crece);
      }
      const w = it.redondo ? h : h / PROPORCION;
      const alfa = presencia * enPagina * (1 - 0.88 * Math.max(foco - peso, 0));
      const pos = aMundo(x, y, z);
      const esc = escalaEn(z);
      const orden = crece > 0.01 ? 9.6 : 6 + it.sitio.prof * 3 + it.i * 0.001;
      const luz = Math.max(it.hov, it.cerca * 0.45);

      const u = it.cupula.material.uniforms;
      it.cupula.position.copy(pos);
      it.cupula.scale.set(w * esc, h * esc, 1);
      it.cupula.renderOrder = orden;
      u.uAlfa.value = alfa;
      u.uProf.value = mezclar(it.sitio.prof, 1, crece);
      u.uParalaje.value.set(mira.x, mira.y);
      it.comunes.uLuz.value = luz;
      it.comunes.uApaga.value = it.apaga;
      it.comunes.uConImagen.value = u.uFondo.value && it.comunes.uSujeto.value ? 1 : 0;

      const base = y + h / 2 + (it.redondo ? h * 0.1 : 0);
      it.asiento.position.copy(aMundo(x, base + h * 0.25, z));
      it.asiento.scale.set(w * 1.8 * esc, h * esc, 1);
      it.asiento.renderOrder = 5 + it.sitio.prof * 0.4;
      it.asiento.material.uniforms.uAlfa.value = alfa * (1 - crece);

      if (it.tejido) {
        for (const g of [it.tejido.atras, it.tejido.delante]) {
          g.position.copy(pos);
          g.scale.setScalar((h * esc) / 3);
          g.rotation.z = it.redondo && !quieto ? Math.sin(W0 * t * 0.4 + it.fase) * 0.2 : 0;
          for (const m of g.children) m.renderOrder = orden + 0.0004;
        }
        for (const capa of it.mat) {
          for (const m of Object.values(capa)) m.uniforms.uAlfa.value = alfa * (0.85 + 0.4 * luz) * (1 - 0.45 * it.apaga);
        }
      }

      // el enlace HTML va justo encima de su cúpula, también cuando la cámara se mece
      v.copy(pos).add(grupo.position).project(camara);
      const px = (v.x + 1) / 2 * geo.ancho;
      const py = (1 - v.y) / 2 * geo.alto;
      Object.assign(it.pantalla, { x: px, y: py, w, h });
      const estilo = it.html.enlace.style;
      const anchoEnlace = Math.round(Math.max(it.sitio.d, 128));
      estilo.transform = `translate(${(px - anchoEnlace / 2).toFixed(1)}px, ${(py - alto0 / 2).toFixed(1)}px)`;
      estilo.opacity = enPagina.toFixed(2);
      estilo.pointerEvents = enPagina > 0.6 ? '' : 'none';

      it.vista?.actualizar({ p: peso, entera: it.entera, cupula: it.pantalla, ancho: geo.ancho, alto: geo.alto, libre, presencia, mira, orden: it.ordenVista });
    }
    return foco * presencia;
  }

  return {
    ajustar, actualizar, cargar, abrir, cerrar, puntero, pasarPagina, mostrarPaginaDe,
    get pagina() { return pagina; },
    get paginas() { return plan.paginas; },
  };
}
