// El ecosistema como espacio: un mundo por entrada del catálogo, unidos por relaciones.
// Si la entrada tiene imagen (momentos.json → mundos) se ve el lugar; si no, un nudo de hilos.
// Elegir un mundo no abre otra pantalla: la vista viaja hasta él y los demás quedan desenfocados.
import * as THREE from '../local/three.module.js';
import { DIST, SEPARACION, W0, azar } from './comun.js';
import { crearMateriales, crearRelaciones } from './hilos.js';
import { elegirAncho } from './capas.js';
import { imagenLocal } from './imagen-local.js';
import { disponer, ASPECTO, ROTULO } from './disposicion.js';
import { esCapacidad } from './explorar.js';

const TINTES = {
  cian: [0.08, 0.55, 0.85],
  violeta: [0.46, 0.34, 1.0],
  lima: [0.42, 0.78, 0.26],
  ambar: [0.95, 0.56, 0.2],
  azul: [0.14, 0.4, 1.0],
};
const SIN_MUNDO = ['cian', 'violeta', 'lima', 'azul', 'ambar'];
const FRANJA = 40; // alto del rótulo que separa las capacidades de los productos

const VERT = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

// El lugar recortado, con el borde disuelto en el aire para que flote en vez de ser una tarjeta.
const FRAG_LUGAR = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform vec4 uRecorte; // x, y, ancho y alto dentro de la imagen, desde arriba a la izquierda
uniform float uAlfa, uDesenfoque, uLuz, uAbre;
varying vec2 vUv;
void main() {
  vec2 q = uRecorte.xy + vec2(vUv.x, 1.0 - vUv.y) * uRecorte.zw;
  vec4 t = texture2D(uMapa, vec2(q.x, 1.0 - q.y), uDesenfoque);
  vec2 e = (vUv - 0.5) * 2.0;
  float pluma = 1.0 - smoothstep(mix(0.66, 0.84, uAbre), mix(1.04, 1.2, uAbre), length(e * vec2(0.98, 1.04)));
  pluma *= smoothstep(0.0, 0.2, vUv.y) * smoothstep(0.0, 0.18, 1.0 - vUv.y);
  pluma *= smoothstep(0.0, 0.08, vUv.x) * smoothstep(0.0, 0.08, 1.0 - vUv.x);
  gl_FragColor = vec4(t.rgb * (1.0 + 0.22 * uLuz), t.a) * (uAlfa * pluma);
}
`;

const FRAG_RESPLANDOR = /* glsl */ `
precision highp float;
uniform vec3 uColor;
uniform float uAlfa;
varying vec2 vUv;
void main() {
  vec2 e = (vUv - 0.5) * 2.0;
  float halo = exp(-dot(e, e) * 3.6) * 0.3;
  vec2 p = vec2(e.x * 1.3, (e.y + 0.4) * 4.6);
  float charco = exp(-dot(p, p) * 1.5) * 0.36;
  float borde = 1.0 - smoothstep(0.7, 1.0, length(e));
  gl_FragColor = vec4(uColor * (halo + charco) * uAlfa * borde, 1.0);
}
`;

// Al enfocar un mundo, su paisaje aparece detrás.
const FRAG_AMBIENTE = /* glsl */ `
precision highp float;
uniform sampler2D uMapa;
uniform float uAlfa;
varying vec2 vUv;
void main() {
  vec2 e = (vUv - 0.5) * 2.0;
  float a = uAlfa * (1.0 - smoothstep(0.6, 1.0, max(abs(e.x), abs(e.y))));
  gl_FragColor = vec4(texture2D(uMapa, vUv).rgb * a * 0.9, a);
}
`;

const PREMULTIPLICADA = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
const PLANO = new THREE.PlaneGeometry(1, 1);

function plano(frag, uniforms, orden, mezcla) {
  const m = new THREE.Mesh(PLANO, new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: frag, uniforms, transparent: true, depthTest: false, depthWrite: false, ...mezcla,
  }));
  m.renderOrder = orden;
  m.frustumCulled = false;
  return m;
}

/**
 * Lo que se ve cuando una entrada no tiene un lugar propio. Un producto: tres órbitas inclinadas,
 * un volumen. Una capacidad: dos anillos casi planos, algo que se acopla a otra cosa.
 */
function formaDeNudo(semilla, anillo) {
  const r = azar(semilla);
  return (anillo ? [0, 1] : [0, 1, 2]).map((n) => {
    const giro = anillo
      ? new THREE.Euler((r() - 0.5) * 0.35, (r() - 0.5) * 0.35, (r() - 0.5) * 0.4)
      : new THREE.Euler((r() - 0.5) * 2.1, (r() - 0.5) * 2.1, r() * Math.PI);
    const rx = anillo ? 1.12 - n * 0.4 : 0.82 + r() * 0.22;
    const ry = anillo ? 0.66 - n * 0.24 : 0.5 + r() * 0.34;
    const fase = r() * 6.283;
    const v3 = Array.from({ length: 13 }, (_, i) => {
      const a = fase + (i / 12) * Math.PI * 2.14;
      return new THREE.Vector3(Math.cos(a) * rx, Math.sin(a) * ry, 0).applyEuler(giro);
    });
    return { v3, hilos: anillo ? 3 : 4, abre: anillo ? 6 : 11, brillo: 0.85, nodos: [] };
  });
}

const suave = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
const mezclar = (a, b, k) => a + (b - a) * k;

export function crearConstelacion({ escena, uniformes, calidad, mundos, explorador, lista, rotuloCapacidades, ficha, indice, quieto, tope }) {
  const grupo = new THREE.Group();
  grupo.position.z = -indice * SEPARACION;
  grupo.visible = false;
  const red = new THREE.Group(); // las relaciones entre mundos
  grupo.add(red);
  escena.add(grupo);
  const cargador = new THREE.TextureLoader();

  const items = explorador.items.map((html, i) => {
    const e = html.entrada;
    const mundo = Object.hasOwn(mundos, e.mundo ?? '') ? mundos[e.mundo] : null;
    const tinte = mundo?.tinte || SIN_MUNDO[i % SIN_MUNDO.length];
    const r = azar(211 + i * 31);
    const item = {
      html, mundo, tinte, i,
      z: -1.9 * r() - (esCapacidad(e) ? 0.5 : 0) + 0.3,
      fase: r() * 6.283,
      x: 0, y: 0, w: 100, sel: 0, hov: 0,
      lazos: null, matLazos: crearMateriales(uniformes),
      lugar: null, nudo: null, matNudo: null, ambiente: null,
    };
    item.resplandor = plano(FRAG_RESPLANDOR, { uColor: { value: new THREE.Vector3(...TINTES[tinte]) }, uAlfa: { value: 0 } }, 10, { blending: THREE.AdditiveBlending });
    grupo.add(item.resplandor);
    if (mundo) {
      item.lugar = plano(FRAG_LUGAR, {
        uMapa: { value: null }, uRecorte: { value: new THREE.Vector4(...mundo.recorte) },
        uAlfa: { value: 0 }, uDesenfoque: { value: 0 }, uLuz: { value: 0 }, uAbre: { value: 0 },
      }, 12, PREMULTIPLICADA);
      item.lugar.visible = false;
      grupo.add(item.lugar);
    } else {
      item.matNudo = crearMateriales(uniformes);
      item.nudo = crearRelaciones(item.matNudo, [{
        haces: formaDeNudo(97 + i * 13, esCapacidad(e)),
        punto: (x, y, z) => new THREE.Vector3(x, y, z),
        bokeh: [[0, 0, 0, 15, tinte, 0.55], [0, 0, 0.01, 5, 'blanco', 0.7], [0.62, 0.3, 0.2, 4, 'lima', 0.8], [-0.55, -0.34, -0.2, 3, 'ambar', 0.7]],
      }], { ...calidad, segmentos: 72 }, 300 + i);
      grupo.add(item.nudo.atras, item.nudo.delante);
    }
    return item;
  });

  let pantalla = { ancho: 1, alto: 1, escala: 1, vertical: false, arriba: 70 };
  let hueco = null;
  let elegidoAntes = null;
  let foco = 0;
  let pedidas = false;
  // La vista es "el punto `a` del mapa se ve en `b`, con aumento `z`": así el viaje es en línea recta.
  const vista = { ax: 0, ay: 0, bx: 0, by: 0, z: 1 };

  const aMundo = (px, py, z) => {
    const k = (DIST - z) / DIST;
    const u = 1 / (100 * pantalla.escala);
    return new THREE.Vector3((px - pantalla.ancho / 2) * u * k, (pantalla.alto / 2 - py) * u * k, z);
  };

  function relaciones(item, centro) {
    const dx = item.x - centro.x;
    const dy = item.y - centro.y;
    const lado = item.i % 2 ? 1 : -1;
    const q = (t, s) => [centro.x + dx * t - dy * s * lado, centro.y + dy * t + dx * s * lado];
    const haces = [{
      pts: [[...q(0, 0), -2.4], [...q(0.34, 0.17), -3.2], [...q(0.7, 0.11), -2.2], [...q(1, 0.0), item.z - 0.7], [...q(1.16, -0.07), item.z - 1.4]],
      hilos: 5, abre: 24, brillo: 0.58, nodos: [[...q(0.52, 0.16), item.i % 3 ? 'azul' : 'lima', 0.34]],
    }];
    const otro = items[item.i + 1];
    if (otro) {
      // y entre un mundo y el siguiente, pasando por delante por la parte baja
      const mx = (item.x + otro.x) / 2;
      const my = (item.y + otro.y) / 2 + item.w * 0.3;
      haces.push({
        pts: [[item.x, item.y + item.w * 0.16, item.z - 0.5], [mx, my, 0.9], [otro.x, otro.y + otro.w * 0.18, otro.z - 0.5]],
        hilos: 3, abre: 18, brillo: 0.46, nodos: [[mx, my, 'lima', 0.28]],
      });
    }
    return haces;
  }

  /** Reparte un grupo en su zona y devuelve el ancho que le tocó a cada mundo. */
  function colocar(grupoDeItems, zona, maximo) {
    const { ancho: w, puestos } = disponer(grupoDeItems.length, zona, maximo);
    grupoDeItems.forEach((it, i) => {
      it.x = puestos[i].x;
      it.y = puestos[i].y;
      it.w = w;
      const b = it.html.boton.style;
      b.width = `${Math.round(Math.max(w, 88))}px`;
      b.height = `${Math.round(w / ASPECTO + ROTULO)}px`;
    });
    return w;
  }

  /** Se llama al abrir y al cambiar el tamaño de la pantalla. */
  function ajustar({ ancho, alto, visible, escala, arriba, bajoTexto }) {
    const vertical = ancho / alto < 1.05;
    pantalla = { ancho, alto, escala, vertical, arriba };
    // `visible` es lo que de verdad se ve en un móvil con la barra del navegador abierta
    const area = vertical
      ? { x: 6, y: bajoTexto + 6, w: ancho - 12, h: visible - bajoTexto - 20 }
      : { x: ancho * 0.35, y: arriba + 4, w: ancho * 0.63, h: visible - arriba - 22 };
    const capacidades = items.filter((it) => esCapacidad(it.html.entrada));
    const productos = items.filter((it) => !esCapacidad(it.html.entrada));
    if (capacidades.length && productos.length) {
      const parte = Math.min(Math.max((capacidades.length / items.length) * 1.1, 0.25), 0.4);
      const altoC = (area.h - FRANJA) * parte;
      const w = colocar(productos, { ...area, h: area.h - FRANJA - altoC });
      colocar(capacidades, { ...area, y: area.y + area.h - altoC, h: altoC }, w * 0.74);
      rotuloCapacidades.style.transform = `translate(${area.x}px, ${area.y + area.h - altoC - FRANJA + 4}px)`;
    } else {
      colocar(items, area);
      rotuloCapacidades.style.transform = `translate(${area.x}px, ${area.y}px)`;
    }
    rotuloCapacidades.style.width = `${area.w}px`;
    const centro = vertical ? { x: ancho * 0.5, y: area.y + area.h * 0.5 } : { x: ancho * 0.21, y: alto * 0.4 };
    for (const it of items) {
      if (it.lazos) {
        red.remove(it.lazos.atras, it.lazos.delante);
        it.lazos.liberar();
      }
      it.lazos = crearRelaciones(it.matLazos, [{ haces: relaciones(it, centro), punto: aMundo }], { ...calidad, segmentos: 70 }, 500 + it.i);
      red.add(it.lazos.atras, it.lazos.delante);
    }
    elegidoAntes = undefined; // obliga a recalcular el enfoque
  }

  function texturaDe(capa, anchoNecesario) {
    const ancho = elegirAncho(capa.anchos, anchoNecesario, tope);
    return { ancho, url: imagenLocal(`${capa.ruta}-${ancho}.webp`) };
  }

  /** Trae la imagen de un mundo; si ya tiene una igual o mayor, no hace nada. */
  function traerLugar(item, anchoPantalla) {
    const { mundo, lugar } = item;
    if (!mundo) return Promise.resolve();
    const { ancho, url } = texturaDe(mundo.sujeto, anchoPantalla / mundo.recorte[2]);
    if (ancho <= (item.anchoPedido || 0)) return item.pedido;
    item.anchoPedido = ancho;
    item.pedido = cargador.loadAsync(url).then((tex) => {
      if (ancho < item.anchoPedido) { tex.dispose(); return; }
      tex.premultiplyAlpha = true;
      tex.anisotropy = 4;
      lugar.material.uniforms.uMapa.value?.dispose();
      lugar.material.uniforms.uMapa.value = tex;
      lugar.visible = true;
    }).catch(() => console.warn(`Falta la imagen ${url}`));
    return item.pedido;
  }

  function traerAmbiente(item) {
    if (!item.mundo?.fondo || item.ambiente) return;
    item.ambiente = plano(FRAG_AMBIENTE, { uMapa: { value: null }, uAlfa: { value: 0 } }, 3, PREMULTIPLICADA);
    item.ambiente.visible = false;
    grupo.add(item.ambiente);
    const { url } = texturaDe(item.mundo.fondo, 1280);
    cargador.loadAsync(url).then((tex) => {
      item.ambiente.material.uniforms.uMapa.value = tex;
      item.ambiente.visible = true;
    }).catch(() => console.warn(`Falta la imagen ${url}`));
  }

  function cargar(dpr) {
    if (pedidas) return;
    pedidas = true;
    for (const it of items) traerLugar(it, it.w * Math.min(dpr, 2));
  }

  function calcularHueco() {
    const { ancho, alto, vertical, arriba } = pantalla;
    const r = ficha.getBoundingClientRect();
    if (vertical) {
      const a = arriba + 4;
      const b = Math.max(r.top - 4, a + 120);
      return { x: ancho / 2, y: (a + b) / 2, w: Math.min(ancho * 1.12, (b - a) * ASPECTO) };
    }
    const libre = ancho - r.right;
    return { x: r.right + libre * 0.5, y: alto * 0.52, w: Math.min(libre * 0.98, alto * 0.8 * ASPECTO) };
  }

  function apuntarA(item, dpr) {
    // reescribe la vista actual con el ancla en el nuevo mundo, sin que nada salte
    vista.bx += (item.x - vista.ax) * vista.z;
    vista.by += (item.y - vista.ay) * vista.z;
    vista.ax = item.x;
    vista.ay = item.y;
    hueco = calcularHueco();
    traerAmbiente(item);
    traerLugar(item, hueco.w * Math.min(dpr, 2));
  }

  const proyectado = new THREE.Vector3();

  /** s es la posición de la cámara en el recorrido. Devuelve cuánto está enfocado un mundo (0 a 1). */
  function actualizar({ s, dt, t, camara, dpr }) {
    const d = s - indice;
    const presencia = d < 0 ? suave(-0.72, -0.12, d) : 1 - suave(0.08, 0.5, d);
    grupo.visible = Math.abs(d) < 0.999;
    lista.style.opacity = String(presencia);
    if (!grupo.visible) return 0;
    cargar(dpr);

    const { ancho, alto, escala } = pantalla;
    const elegido = explorador.elegido ? items[explorador.elegido.i] : null;
    if (elegido !== elegidoAntes) {
      if (elegido) apuntarA(elegido, dpr);
      elegidoAntes = elegido;
    }
    const k = quieto || dt <= 0 ? 1 : 1 - Math.exp(-dt * 3.8);
    const kr = quieto || dt <= 0 ? 1 : 1 - Math.exp(-dt * 10);
    vista.z = Math.exp(mezclar(Math.log(vista.z), elegido ? Math.log(hueco.w / elegido.w) : 0, k));
    vista.bx = mezclar(vista.bx, elegido ? hueco.x : vista.ax, k);
    vista.by = mezclar(vista.by, elegido ? hueco.y : vista.ay, k);
    foco = mezclar(foco, elegido ? 1 : 0, k);

    const u = 1 / (100 * escala);
    const tx = vista.bx - vista.ax * vista.z;
    const ty = vista.by - vista.ay * vista.z;
    red.scale.set(vista.z, vista.z, 1);
    red.position.set((vista.z * (ancho / 2) + tx - ancho / 2) * u, -(vista.z * (alto / 2) + ty - alto / 2) * u, 0);

    const resaltado = explorador.resaltado ? items[explorador.resaltado.i] : null;
    for (const it of items) {
      it.sel = mezclar(it.sel, it === elegido ? 1 : 0, k);
      it.hov = mezclar(it.hov, it === resaltado ? 1 : 0, kr);
      const resto = (1 - it.sel) * foco; // cuánto estorba: se aleja, se apaga y se desenfoca
      const flota = quieto ? 0 : Math.sin(W0 * t + it.fase) * 3.5 * (1 - foco);
      const sx = it.x * vista.z + tx;
      const sy = (it.y + flota) * vista.z + ty;
      const z = it.z * (1 - it.sel) - 3 * resto;
      const wpx = it.w * vista.z * (1 + 0.07 * it.hov);
      const pos = aMundo(sx, sy, z);
      const w = wpx * u * (DIST - z) / DIST;
      const h = w / ASPECTO;
      const alfa = presencia * (1 - 0.85 * resto);

      it.resplandor.position.copy(pos);
      it.resplandor.scale.set(w * 1.6, w * 1.2, 1);
      it.resplandor.material.uniforms.uAlfa.value = alfa * (0.8 + 0.8 * it.hov) * (1 - 0.35 * it.sel);
      if (it.lugar) {
        it.lugar.position.copy(pos);
        it.lugar.scale.set(w, h, 1);
        it.lugar.renderOrder = it === elegido ? 17 : 12 + (it.z + 4) * 0.1;
        const m = it.lugar.material.uniforms;
        m.uAlfa.value = alfa;
        m.uDesenfoque.value = resto * 3.2;
        m.uLuz.value = it.hov;
        m.uAbre.value = it.sel;
      } else {
        for (const g of [it.nudo.atras, it.nudo.delante]) {
          g.position.copy(pos);
          g.scale.setScalar(h * 0.43 * (it === elegido ? 0.85 : 1));
          g.rotation.z = quieto ? 0 : Math.sin(W0 * t * 0.5 + it.fase) * 0.16;
        }
        for (const capa of it.matNudo) for (const mat of Object.values(capa)) mat.uniforms.uAlfa.value = alfa * (0.72 + 0.5 * it.hov);
      }
      if (it.ambiente) {
        const cubrir = Math.max(ancho / 16, alto / 9) * 1.3;
        const zA = -5;
        const kA = (DIST - zA) / DIST;
        it.ambiente.position.set(0, 0, zA);
        it.ambiente.scale.set(cubrir * 16 * u * kA, cubrir * 9 * u * kA, 1);
        it.ambiente.material.uniforms.uAlfa.value = presencia * it.sel * 0.85;
      }
      const lazo = presencia * (0.75 + 0.6 * it.hov) * (1 - 0.7 * foco);
      for (const capa of it.matLazos) for (const mat of Object.values(capa)) mat.uniforms.uAlfa.value = lazo;

      // el botón HTML va justo encima de su mundo
      proyectado.copy(pos).add(grupo.position).project(camara);
      const px = (proyectado.x + 1) / 2 * ancho;
      const py = (1 - proyectado.y) / 2 * alto;
      const bw = Math.round(Math.max(it.w, 88));
      it.html.boton.style.transform = `translate(${(px - bw / 2).toFixed(1)}px, ${(py - it.w / ASPECTO / 2).toFixed(1)}px)`;
    }
    return foco * presencia;
  }

  return { ajustar, actualizar, cargar };
}
