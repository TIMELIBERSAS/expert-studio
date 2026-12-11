// Por dónde pasan las relaciones en cada momento: [x, y, z] en píxeles del marco
// (1672x941 en horizontal, 941x1672 en vertical). z < 0 pasa por detrás del sujeto; z > 0, por delante.
// Cada momento tiene su dibujo; los puentes los cosen en profundidad.
import * as THREE from '../local/three.module.js';
import { P, DIST, SEPARACION, azar } from './comun.js';
import { HACES, HACES_VERTICAL, BOKEH } from './hilos.js';

function PV(px, py, z = 0) {
  const k = (DIST - z) / DIST;
  return new THREE.Vector3(((px - 470.5) / 100) * k, ((836 - py) / 100) * k, z);
}

const haz = (pts, hilos, abre, brillo, nodos = []) => ({ pts, hilos, abre, brillo, nodos });

// El universo es la red misma: aquí las relaciones son el sujeto.
const UNIVERSO_H = [
  haz([[-300, 720, 1.0], [150, 640, 0.6], [480, 560, 0], [760, 500, -0.6], [1050, 385, -1.4], [1350, 330, -2.4], [1950, 250, -4]], 13, 62, 1.0, [[760, 500, 'lima', 1.35], [1350, 330, 'lima', 0.9], [150, 640, 'violeta', 0.6]]),
  haz([[-300, 440, -3], [200, 520, -2], [620, 650, -1], [990, 560, 0.2], [1300, 610, 0.8], [1950, 730, 1.4]], 11, 54, 0.95, [[620, 650, 'azul', 0.9], [990, 560, 'lima', 1.1]]),
  haz([[-250, 240, -7], [300, 335, -6.5], [700, 262, -7], [1100, 205, -6], [1950, 380, -7]], 8, 95, 0.85, [[300, 335, 'lima', 0.45], [1100, 205, 'azul', 0.5], [1560, 292, 'lima', 0.35]]),
  haz([[60, 1070, 3.5], [500, 830, 3.0], [900, 806, 2.0], [1400, 885, 3.0], [1950, 750, 3.5]], 4, 40, 0.7),
  haz([[-300, 830, -4], [300, 705, -3], [700, 520, -3.5], [1010, 700, -4], [1500, 500, -3], [1950, 470, -2]], 8, 60, 0.75, [[700, 520, 'ambar', 0.6], [1500, 500, 'lima', 1.05]]),
  haz([[180, -120, -5], [650, 252, -4], [990, 558, -1], [1150, 905, 0.5], [1320, 1110, 1.5]], 6, 36, 0.6),
  haz([[1950, 90, -9], [1300, 152, -10], [800, 78, -10], [-250, 150, -9]], 5, 80, 0.7, [[800, 78, 'azul', 0.4]]),
  haz([[-250, 930, -6], [420, 780, -7], [880, 400, -7], [1280, 480, -6], [1950, 600, -6]], 6, 85, 0.65, [[880, 400, 'azul', 0.45]]),
];
const UNIVERSO_V = [
  haz([[-300, 1250, 0.8], [150, 1105, 0.4], [500, 950, 0], [700, 700, -1], [765, 420, -2], [1150, 180, -3]], 13, 55, 1.0, [[500, 950, 'lima', 1.35], [700, 700, 'lima', 0.9]]),
  haz([[1250, 1300, -2], [700, 1180, -1], [300, 855, -0.5], [150, 560, -1.5], [-300, 390, -3]], 11, 52, 0.95, [[300, 855, 'azul', 1.0], [700, 1180, 'lima', 0.8]]),
  haz([[-220, 610, -6], [300, 380, -6.5], [700, 485, -6], [1200, 290, -7]], 7, 80, 0.85, [[300, 380, 'lima', 0.45], [700, 485, 'azul', 0.4]]),
  haz([[-150, 1760, 3.5], [350, 1500, 3], [800, 1455, 2.5], [1230, 1240, 3]], 4, 40, 0.7),
  haz([[1230, 895, -4], [600, 800, -4], [200, 1050, -3.5], [-300, 1000, -3]], 7, 58, 0.7, [[200, 1050, 'ambar', 0.6]]),
  haz([[-100, 90, -8], [500, 255, -8], [1050, 120, -9]], 5, 70, 0.7, [[500, 255, 'azul', 0.9]]),
  haz([[1200, 1650, -5], [720, 1380, -5.5], [380, 1440, -5], [-250, 1300, -5]], 6, 70, 0.65, [[380, 1440, 'azul', 0.8]]),
  haz([[-250, 760, -1.2], [180, 700, -0.6], [520, 560, -1.0], [690, 380, -2], [560, 120, -3], [200, -120, -3.5]], 9, 46, 0.8, [[520, 560, 'lima', 0.75], [180, 700, 'violeta', 0.5]]),
  haz([[1200, 760, 0.6], [860, 900, 0.4], [610, 1130, 0.2], [330, 1230, 0.7], [-250, 1520, 1.2]], 9, 44, 0.8, [[610, 1130, 'lima', 0.8], [860, 900, 'azul', 0.55]]),
  haz([[-200, 1050, -2.5], [250, 980, -2], [700, 1010, -2.4], [1180, 880, -3]], 7, 55, 0.7),
];

// Cierre: pocos hilos que rodean al ave y bajan hacia el texto sin taparlo.
const CIERRE_H = [
  haz([[-300, 480, -1], [300, 450, -0.8], [700, 385, -0.6], [1020, 300, -0.6], [1485, 236, -0.4], [1950, 120, -1]], 7, 34, 0.65, [[1485, 236, 'lima', 0.6], [700, 385, 'azul', 0.45]]),
  haz([[320, 470, -1.5], [665, 556, 0.4], [900, 760, 0.8], [1390, 692, 0.8], [1588, 558, 0.4], [1950, 420, -0.5]], 8, 34, 0.7, [[665, 556, 'lima', 0.55], [1390, 692, 'lima', 0.75], [1588, 558, 'violeta', 0.55]]),
  haz([[-300, 900, 1.5], [300, 1000, 1.4], [900, 960, 1.0], [1450, 860, 0.8], [1950, 700, 0.5]], 5, 40, 0.55),
  haz([[-300, 760, 4.5], [200, 955, 5], [620, 1130, 5.2]], 3, 40, 0.5),
];
const CIERRE_V = [
  haz([[-250, 760, -1], [200, 700, -0.8], [560, 780, 0.4], [780, 930, 0.6], [900, 1150, 0.3], [1200, 1240, -0.5]], 8, 34, 0.7, [[560, 780, 'lima', 0.65], [900, 1150, 'violeta', 0.55]]),
  haz([[1200, 700, -1.2], [820, 800, -0.8], [420, 920, -0.4], [130, 1100, 0.4], [250, 1330, 0.8], [700, 1380, 0.8], [1200, 1300, 0.5]], 7, 34, 0.65, [[130, 1100, 'lima', 0.6]]),
  haz([[-250, 150, -4], [300, 90, -4.5], [700, 190, -4], [1200, 60, -4]], 4, 55, 0.55),
  haz([[-250, 1520, 4.5], [200, 1700, 5], [620, 1880, 5.2]], 3, 40, 0.5),
];

function bokehDe(semilla, ancho, alto, n) {
  const r = azar(semilla);
  const colores = ['azul', 'azul', 'azul', 'cian', 'violeta', 'lima', 'ambar'];
  return Array.from({ length: n }, () => [
    -100 + r() * (ancho + 200), -60 + r() * (alto + 120), -9 + r() * 5,
    10 + r() * r() * 30, colores[Math.floor(r() * colores.length)], 0.06 + r() * 0.1,
  ]);
}

function mundo(h, v, semilla, motas = 24) {
  return [
    { haces: h, punto: P, cuando: 'horizontal', bokeh: bokehDe(semilla, 1672, 941, 16), motas: { n: motas, caja: [-100, 120, 1900, 860] } },
    { haces: v, punto: PV, cuando: 'vertical', bokeh: bokehDe(semilla + 1, 941, 1672, 16), motas: { n: motas, caja: [-100, 200, 1140, 1300] } },
  ];
}

export const TEJIDOS = {
  apertura: [
    { haces: HACES, punto: P, bokeh: BOKEH, motas: { n: 38, caja: [-100, 120, 1900, 860] } },
    { haces: HACES_VERTICAL, punto: P, cuando: 'vertical' },
  ],
  universo: mundo(UNIVERSO_H, UNIVERSO_V, 11, 60),
  // En el ecosistema las relaciones las pone la constelación, según el catálogo: aquí solo hay aire.
  constelacion: mundo([], [], 51, 20),
  cierre: mundo(CIERRE_H, CIERRE_V, 61),
};

/** Hilos largos que van de un momento al siguiente: la cámara viaja siguiéndolos. */
export function puentes(total) {
  const v = (x, y, z) => new THREE.Vector3(x, y, z);
  const haces = [];
  for (let i = 0; i < total - 1; i++) {
    const z = -i * SEPARACION;
    const l = i % 2 ? -1 : 1;
    haces.push({ v3: [v(7.5 * l, -4.4, z - 2), v(4.6 * l, -2.6, z - 8), v(3.2 * l, 0.6, z - 15), v(5.8 * l, 3.0, z - SEPARACION - 2)], hilos: 7, abre: 40, brillo: 0.5, nodos: [] });
    haces.push({ v3: [v(-8.0 * l, 3.6, z - 4), v(-4.4 * l, 1.4, z - 11), v(-3.0 * l, -2.5, z - 18), v(-6.2 * l, -3.8, z - SEPARACION - 4)], hilos: 4, abre: 30, brillo: 0.38, nodos: [] });
  }
  return [{ haces, punto: P }];
}
