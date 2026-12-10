// Luz de la experiencia (ES-0026) — exploración del Laboratorio 1, no dirección definitiva.
//
// Espacio oscuro profundo con luz selectiva: una clave fría alta, una franja baja que recorre el
// vientre y el tentáculo, dos contraluces estrechos que dibujan alas y lomo, una franja cenital y un
// relleno corto de frente. Todo lo demás es negro: el espacio negativo es parte de la luz.
// No hay suelo, pedestal ni sombra arrojada: el colibrí está suspendido.
//
// Toda la luz es un mapa de entorno generado en local (sin HDR, sin red, sin luces directas):
// emisores de borde suave dibujados en una escena auxiliar y prefiltrados con PMREMGenerator.
// Coste en ejecución: una textura (la del entorno); ningún pase extra por cuadro.
//
// ── API (estable; cambia VERSION_LUZ_EXPERIENCIA si se rompe) ───────────────────────────────
//
//   import { montarLuzExperiencia } from '../visor/luz-experiencia.js';   // «three» por importmap
//
//   const luz = montarLuzExperiencia(renderer, escena, opciones);
//
//   opciones (todas opcionales)
//     intensidad  número, 1 por defecto      → escena.environmentIntensity
//     giro        radianes alrededor de Y, 0 → escena.environmentRotation.y (la luz gira, el mundo no)
//     fondo       true por defecto            → escena.background = FONDO_EXPERIENCIA (color liso)
//     tono        true por defecto            → renderer.toneMapping = AgX y exposición 1
//
//   devuelve
//     luz.version            VERSION_LUZ_EXPERIENCIA
//     luz.entorno            THREE.Texture prefiltrada (ya puesta en escena.environment)
//     luz.fondo              '#rrggbb' del fondo
//     luz.ponerIntensidad(x) cambia la intensidad
//     luz.orientar(rad)      gira la luz alrededor de Y (p. ej. para que acompañe a la cámara)
//     luz.liberar()          libera la textura y quita el entorno de la escena si sigue siendo este
//
// Convención de ejes (la de los GLB del colibrí): Y arriba, pico hacia +X, costado derecho hacia +Z.
// Azimut de un emisor: 0° = +Z (cámara lateral), 90° = +X (de frente al pico), 180° = −Z, 270° = −X.
// La luz está fija en el mundo: al rodear al colibrí cambia el carácter (de lado modela, por detrás
// recorta). Si se quiere que acompañe a la cámara, llamar a orientar() con el azimut de la cámara.
//
// Qué NO hace: no anima nada, no añade objetos a la escena y no toca los materiales.
import * as THREE from 'three';

export const VERSION_LUZ_EXPERIENCIA = 1;

/** Fondo: casi negro con un punto de azul. No es negro puro (halo en OLED). */
export const FONDO_EXPERIENCIA = '#05070b';

/** Con qué se ajustó: mapeo de tonos, exposición e intensidad del entorno. */
export const AJUSTES_EXPERIENCIA = { tono: 'agx', exposicion: 1, intensidad: 1 };

/**
 * Emisores: nombre, azimut y elevación del centro (grados), ancho y alto aparentes (grados),
 * radiancia (lineal, relativa) y color. Los valores son juicio propio, ajustados mirando capturas.
 */
export const EMISORES_EXPERIENCIA = [
  { nombre: 'clave', azimut: 38, elevacion: 42, ancho: 54, alto: 40, radiancia: 3.2, color: [0.90, 0.95, 1.0] },
  { nombre: 'vientre', azimut: 24, elevacion: -44, ancho: 120, alto: 18, radiancia: 2.6, color: [0.72, 0.84, 1.0] },
  { nombre: 'contra-frente', azimut: 138, elevacion: 14, ancho: 13, alto: 74, radiancia: 9, color: [0.6, 0.77, 1.0] },
  { nombre: 'contra-cola', azimut: 224, elevacion: 18, ancho: 13, alto: 74, radiancia: 10, color: [0.6, 0.77, 1.0] },
  { nombre: 'cenital', azimut: 0, elevacion: 80, ancho: 86, alto: 13, radiancia: 4.5, color: [0.8, 0.9, 1.0] },
  { nombre: 'pico', azimut: 96, elevacion: 8, ancho: 24, alto: 34, radiancia: 1.2, color: [0.8, 0.9, 1.0] },
  { nombre: 'costado-izquierdo', azimut: 196, elevacion: -30, ancho: 70, alto: 14, radiancia: 1.2, color: [0.6, 0.77, 1.0] },
];

/**
 * Horizonte: un anillo tenue alrededor de toda la escena. De frente casi no se refleja; en el canto
 * (reflexión rasante) dibuja una línea fina que separa la silueta del fondo desde cualquier ángulo.
 */
export const HORIZONTE_EXPERIENCIA = { elevacion: 6, alto: 46, radiancia: 0.24, color: [0.3, 0.5, 1.0] };

/** Luz ambiente mínima del entorno (lineal): evita el negro absoluto en lo que no mira a ningún emisor. */
const AMBIENTE = [0.0016, 0.0022, 0.0042];
const RADIO = 10;

/** Textura de caída suave: 1 en el centro, 0 en el borde. Con `soloVertical` no cae a lo ancho (para el anillo). */
function texturaDeCaida(soloVertical = false) {
  const n = 64;
  const datos = new Uint8Array(n * n * 4);
  const suave = (t) => {
    const s = Math.min(1, Math.max(0, t / (soloVertical ? 0.5 : 0.36)));
    return s * s * (3 - 2 * s);
  };
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const u = (x + 0.5) / n;
      const v = (y + 0.5) / n;
      const k = Math.round(255 * (soloVertical ? 1 : suave(u) * suave(1 - u)) * suave(v) * suave(1 - v));
      datos.set([k, k, k, 255], (y * n + x) * 4);
    }
  }
  const textura = new THREE.DataTexture(datos, n, n, THREE.RGBAFormat);
  textura.magFilter = THREE.LinearFilter;
  textura.minFilter = THREE.LinearFilter;
  textura.needsUpdate = true;
  return textura;
}

function escenaDeEmisores() {
  const escena = new THREE.Scene();
  escena.background = new THREE.Color().setRGB(...AMBIENTE);
  const caida = texturaDeCaida();
  const rad = THREE.MathUtils.degToRad;
  for (const e of EMISORES_EXPERIENCIA) {
    const material = new THREE.MeshBasicMaterial({
      map: caida,
      color: new THREE.Color().setRGB(e.color[0] * e.radiancia, e.color[1] * e.radiancia, e.color[2] * e.radiancia),
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      depthTest: false,
      side: THREE.DoubleSide,
      toneMapped: false,
    });
    const ancho = 2 * RADIO * Math.tan(rad(e.ancho) / 2);
    const alto = 2 * RADIO * Math.tan(rad(e.alto) / 2);
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(ancho, alto), material);
    panel.name = e.nombre;
    const a = rad(e.azimut);
    const h = rad(e.elevacion);
    panel.position.set(Math.sin(a) * Math.cos(h), Math.sin(h), Math.cos(a) * Math.cos(h)).multiplyScalar(RADIO);
    panel.lookAt(0, 0, 0);
    escena.add(panel);
  }
  const H = HORIZONTE_EXPERIENCIA;
  const caidaAnillo = texturaDeCaida(true);
  const abajo = RADIO * Math.tan(rad(H.elevacion - H.alto / 2));
  const arriba = RADIO * Math.tan(rad(H.elevacion + H.alto / 2));
  const anillo = new THREE.Mesh(
    new THREE.CylinderGeometry(RADIO, RADIO, arriba - abajo, 48, 1, true),
    new THREE.MeshBasicMaterial({
      map: caidaAnillo,
      color: new THREE.Color().setRGB(H.color[0] * H.radiancia, H.color[1] * H.radiancia, H.color[2] * H.radiancia),
      blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, side: THREE.BackSide, toneMapped: false,
    }),
  );
  anillo.name = 'horizonte';
  anillo.position.y = (arriba + abajo) / 2;
  escena.add(anillo);
  return {
    escena,
    liberar() {
      caida.dispose();
      caidaAnillo.dispose();
      escena.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
    },
  };
}

/** Solo la textura de entorno prefiltrada: { textura, liberar() }. Para quien monte la escena a mano. */
export function crearEntornoExperiencia(renderer) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const emisores = escenaDeEmisores();
  const destino = pmrem.fromScene(emisores.escena, 0, 0.1, 100);
  emisores.liberar();
  pmrem.dispose();
  return { textura: destino.texture, liberar: () => destino.dispose() };
}

/** Monta la luz de la experiencia en la escena. Ver la cabecera del archivo. */
export function montarLuzExperiencia(renderer, escena, opciones = {}) {
  const { intensidad = AJUSTES_EXPERIENCIA.intensidad, giro = 0, fondo = true, tono = true } = opciones;
  const entorno = crearEntornoExperiencia(renderer);
  escena.environment = entorno.textura;
  escena.environmentIntensity = intensidad;
  escena.environmentRotation.set(0, giro, 0);
  if (fondo) escena.background = new THREE.Color(FONDO_EXPERIENCIA);
  if (tono) {
    renderer.toneMapping = THREE.AgXToneMapping;
    renderer.toneMappingExposure = AJUSTES_EXPERIENCIA.exposicion;
  }
  return {
    version: VERSION_LUZ_EXPERIENCIA,
    entorno: entorno.textura,
    fondo: FONDO_EXPERIENCIA,
    ponerIntensidad(x) { escena.environmentIntensity = x; },
    orientar(radianes) { escena.environmentRotation.set(0, radianes, 0); },
    liberar() {
      if (escena.environment === entorno.textura) escena.environment = null;
      entorno.liberar();
    },
  };
}
