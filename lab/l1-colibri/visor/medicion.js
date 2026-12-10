// Utilidades de medición: estadística de tiempos de cuadro, memoria y lectura de la imagen.
import * as THREE from 'three';

export const redondear = (x, d = 2) => (Number.isFinite(x) ? Math.round(x * 10 ** d) / 10 ** d : null);

/** Media, mediana, percentil 95 (rango más cercano) y extremos de una lista de milisegundos. */
export function estadisticas(valores) {
  if (!valores.length) return { n: 0, media: null, p50: null, p95: null, min: null, max: null };
  const o = [...valores].sort((a, b) => a - b);
  const p = (q) => o[Math.min(o.length - 1, Math.max(0, Math.ceil(q * o.length) - 1))];
  const media = o.reduce((s, v) => s + v, 0) / o.length;
  return {
    n: o.length,
    media: redondear(media),
    p50: redondear(p(0.5)),
    p95: redondear(p(0.95)),
    min: redondear(o[0]),
    max: redondear(o[o.length - 1]),
  };
}

/** Memoria JS: solo Chromium la expone (performance.memory, no estándar). Es montón JS, no memoria de GPU. */
export function memoriaJS() {
  const m = performance.memory;
  if (!m) return null;
  return {
    usado_mb: redondear(m.usedJSHeapSize / 1048576),
    total_mb: redondear(m.totalJSHeapSize / 1048576),
    limite_mb: redondear(m.jsHeapSizeLimit / 1048576),
    fuente: 'performance.memory (no estándar, solo Chromium; no incluye memoria de GPU)',
  };
}

const LUMA = [0.2126, 0.7152, 0.0722]; // Rec.709 sobre valores de pantalla, como en los guiones de Blender

/**
 * Mide la imagen actual con las mismas definiciones que lab/l1-colibri/fuentes/lookdev-malla/
 * malla_comun.py (medir): qué parte del encuadre queda vacía, luma media del objeto y qué parte
 * del objeto se funde con el fondo (|luma − luma del fondo| < 0,03).
 * La silueta sale de un segundo dibujado con material blanco plano, no de comparar colores.
 */
export function medirImagen(renderer, escena, camara, fondoHex) {
  const gl = renderer.getContext();
  const w = gl.drawingBufferWidth;
  const h = gl.drawingBufferHeight;
  const leer = () => {
    const px = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return px;
  };

  const previo = { fondo: escena.background, material: escena.overrideMaterial };
  const blanco = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, toneMapped: false });
  escena.background = new THREE.Color(0x000000);
  escena.overrideMaterial = blanco;
  renderer.render(escena, camara);
  const mascara = leer();
  escena.background = previo.fondo;
  escena.overrideMaterial = previo.material;
  blanco.dispose();
  renderer.render(escena, camara);
  const imagen = leer();

  // Valores de pantalla del fondo, leídos del hexadecimal (sin conversión de espacio de color).
  const n = parseInt(fondoHex.slice(1), 16);
  const fondo = [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  const lumaFondo = fondo[0] * LUMA[0] + fondo[1] * LUMA[1] + fondo[2] * LUMA[2];

  let objeto = 0;
  let fundido = 0;
  let quemado = 0;
  let sumaL = 0;
  let sumaCroma = 0;
  const sumaRGB = [0, 0, 0];
  const lumas = new Uint32Array(256);
  const cromas = new Uint32Array(256);
  for (let i = 0; i < w * h; i++) {
    if (mascara[i * 4] <= 127) continue;
    objeto++;
    const r = imagen[i * 4] / 255;
    const g = imagen[i * 4 + 1] / 255;
    const b = imagen[i * 4 + 2] / 255;
    const L = r * LUMA[0] + g * LUMA[1] + b * LUMA[2];
    const croma = Math.max(r, g, b) - Math.min(r, g, b);
    sumaL += L;
    sumaCroma += croma;
    sumaRGB[0] += r;
    sumaRGB[1] += g;
    sumaRGB[2] += b;
    lumas[Math.min(255, Math.round(L * 255))]++;
    cromas[Math.min(255, Math.round(croma * 255))]++;
    if (Math.abs(L - lumaFondo) < 0.03) fundido++;
    if (L > 0.92) quemado++;
  }
  const percentil = (histograma, q) => {
    let acumulado = 0;
    for (let k = 0; k < 256; k++) {
      acumulado += histograma[k];
      if (acumulado >= q * objeto) return redondear(k / 255, 3);
    }
    return null;
  };
  return {
    ancho: w,
    alto: h,
    encuadre_vacio_pct: redondear(100 * (1 - objeto / (w * h)), 1),
    L_media_objeto: objeto ? redondear(sumaL / objeto, 3) : null,
    L_p05_objeto: objeto ? percentil(lumas, 0.05) : null,
    L_p95_objeto: objeto ? percentil(lumas, 0.95) : null,
    objeto_fundido_pct: objeto ? redondear((100 * fundido) / objeto, 1) : null,
    objeto_quemado_pct: objeto ? redondear((100 * quemado) / objeto, 2) : null,
    croma_media_objeto: objeto ? redondear(sumaCroma / objeto, 3) : null,
    croma_p95_objeto: objeto ? percentil(cromas, 0.95) : null,
    color_medio_objeto: objeto ? sumaRGB.map((s) => redondear(s / objeto, 3)) : null,
    luma_del_fondo: redondear(lumaFondo, 3),
    definiciones: 'Luma Rec.709 sobre valores de pantalla 0..1; objeto = silueta dibujada aparte; fundido = |L − L del fondo| < 0,03; quemado = L > 0,92; croma = máx(R,G,B) − mín(R,G,B) sobre valores de pantalla (no es la croma de los guiones de Blender).',
  };
}
