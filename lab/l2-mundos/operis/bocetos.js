// ES-0030 · tres direcciones espaciales para Operis, en boceto rápido (solo valores, sin color).
// A · El devanado   B · El punto de vista   C · Las vueltas
// Sin Math.random(): cada boceto sale de una semilla.
import { trazarFilamentos } from './mundo.js';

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

export const BOCETOS = {
  a: {
    titulo: 'A · El devanado',
    idea: 'Un nudo que no se corta: se pasa por pasos. En cada paso el haz se aprieta y sale un poco más peinado, hasta quedar en secuencia.',
    camara: { pos: [3, 7, 23], obj: [0.8, 0, 0] },
  },
  b: {
    titulo: 'B · El punto de vista',
    idea: 'La materia no cambia: cambia desde dónde se mira. Una nube de trazos que solo se ordena en filas vista desde el eje de llegada.',
    camara: { pos: [25.2, 1.2, 5.6], obj: [0, 0, 0] },
  },
  c: {
    titulo: 'C · Las vueltas',
    idea: 'Aprender es repetir: una sola trayectoria que da vueltas torpes y, vuelta a vuelta, se asienta en una espiral regular.',
    camara: { pos: [2, 6, 22], obj: [0, 0, 0] },
  },
};

export function crearBoceto({ THREE, direccion }) {
  const grupo = new THREE.Group();
  const liberables = [];
  const trazo = (opacidad) => {
    const m = new THREE.LineBasicMaterial({ color: 0xc3ccdc, transparent: true, opacity: opacidad, depthWrite: false });
    liberables.push(m);
    return m;
  };
  const geometria = (puntos) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(puntos), 3));
    liberables.push(g);
    return g;
  };

  if (direccion === 'a') {
    const m = trazo(0.5);
    for (const fil of trazarFilamentos({ columnas: 11, muestras: 150 })) {
      grupo.add(new THREE.Line(geometria(fil.pos), m));
    }
  } else if (direccion === 'b') {
    // Anamorfosis: cada trazo está sobre el rayo que une el ojo privilegiado con un punto de una retícula.
    const r = azar(302);
    const ojo = [26, 0, 0];
    const puntos = [];
    for (let fila = 0; fila < 13; fila++) {
      for (let col = 0; col < 34; col++) {
        const y = (fila - 6) * 0.9;
        const z = (col - 16.5) * 0.52;
        const k = 0.55 + r() * 0.95; // profundidad a lo largo del rayo
        const largo = 0.27 * k;
        const p = [ojo[0] + (0 - ojo[0]) * k, y * k, z * k];
        puntos.push(p[0], p[1] - largo, p[2], p[0], p[1] + largo, p[2]);
      }
    }
    grupo.add(new THREE.LineSegments(geometria(puntos), trazo(0.75)));
  } else {
    const r = azar(303);
    const fases = Array.from({ length: 9 }, () => r() * Math.PI * 2);
    const ruido = (u, k) => Math.sin(u * 23 * (1 + k * 0.37) + fases[k]) * 0.6 + Math.sin(u * 61 * (1 + k * 0.21) + fases[k + 3]) * 0.4;
    const puntos = [];
    const N = 2600;
    for (let i = 0; i < N; i++) {
      const u = i / (N - 1);
      const torpe = (1 - u) ** 2.2;
      const ang = u * Math.PI * 2 * 15 + ruido(u, 2) * torpe * 2.5;
      const radio = 1.2 + 2.1 * (1 - u) + ruido(u, 0) * torpe * 2.4;
      puntos.push(-8.5 + 17 * u + ruido(u, 1) * torpe * 2.2, Math.cos(ang) * radio, Math.sin(ang) * radio);
    }
    grupo.add(new THREE.Line(geometria(puntos), trazo(0.8)));
  }

  return {
    grupo,
    ...BOCETOS[direccion],
    actualizar() {},
    liberar() {
      for (const o of [...grupo.children]) grupo.remove(o);
      for (const x of liberables) x.dispose();
    },
  };
}
