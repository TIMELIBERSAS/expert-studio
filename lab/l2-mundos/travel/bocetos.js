// ES-0029 · Tres direcciones espaciales para el mundo de Travel, en boceto rápido.
// Mismo nivel de acabado las tres (líneas y velos planos, sin sombreadores propios) para
// compararlas en condiciones equivalentes. La elegida (A) se desarrolla en mundo.js.

const AZUL = 0x2f5fe0;
const AZUL_TENUE = 0x1a2f6e;
const CALIDO = 0xf2a45c;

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

export const DIRECCIONES = {
  a: { nombre: 'A · Telar de noches', idea: 'Las noches son urdimbre y las estancias, trama: tramos con principio y fin que giran a través de una costura fija, «esta noche».' },
  b: { nombre: 'B · Umbrales', idea: 'El espacio es una sucesión de velos concéntricos entreabiertos: cada uno que se cruza está más resguardado y es más cálido.' },
  c: { nombre: 'C · Lluvia suspendida', idea: 'Las estancias son hilos verticales detenidos en el aire; un plano horizontal, «esta noche», enciende los que atraviesa.' },
};

export function crearBoceto({ THREE, cual }) {
  const grupo = new THREE.Group();
  const r = azar(29);
  const recursos = [];
  const lineas = (puntos, color, opacidad) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(puntos, 3));
    const m = new THREE.LineBasicMaterial({ color, transparent: true, opacity: opacidad, blending: THREE.AdditiveBlending, depthWrite: false });
    recursos.push(g, m);
    const o = new THREE.LineSegments(g, m);
    grupo.add(o);
    return o;
  };
  let girar = null;

  if (cual === 'a') {
    // Tonel de arcos; los que cruzan el meridiano 0 son cálidos.
    const frios = [];
    const calidos = [];
    const tonel = new THREE.Group();
    const N = 96;
    for (let c = 0; c < 34; c++) {
      const y = -6.6 + (13.2 * c) / 33;
      const rad = 6.2 * (1 - 0.22 * (y / 7) ** 2);
      let n = Math.floor(r() * 4);
      while (n < N - 7) {
        const dur = 1 + Math.floor(r() * r() * 7);
        const cruza = n <= 24 && n + dur >= 24;
        for (let k = 0; k < dur * 2; k++) {
          const a0 = ((n + k / 2) * 2 * Math.PI) / N;
          const a1 = ((n + (k + 1) / 2) * 2 * Math.PI) / N;
          (cruza ? calidos : frios).push(Math.cos(a0) * rad, y, Math.sin(a0) * rad, Math.cos(a1) * rad, y, Math.sin(a1) * rad);
        }
        n += dur + Math.floor(r() * 4);
      }
    }
    const costura = [];
    for (let k = 0; k < 24; k++) {
      const y0 = -7 + (14 * k) / 24;
      const y1 = -7 + (14 * (k + 1)) / 24;
      const a = (24 * 2 * Math.PI) / N;
      const r0 = 6.25 * (1 - 0.22 * (y0 / 7) ** 2);
      const r1 = 6.25 * (1 - 0.22 * (y1 / 7) ** 2);
      costura.push(Math.cos(a) * r0, y0, Math.sin(a) * r0, Math.cos(a) * r1, y1, Math.sin(a) * r1);
    }
    for (const o of [lineas(frios, AZUL, 0.55), lineas(calidos, CALIDO, 0.95), lineas(costura, CALIDO, 0.6)]) tonel.add(o);
    tonel.rotation.set(0.35, 0.1, -1.0);
    grupo.add(tonel);
    girar = (t) => { tonel.rotation.y = 0.1 + Math.sin(t * 0.05) * 0.15; };
  } else if (cual === 'b') {
    // Velos esféricos entreabiertos, de azul fuera a cálido dentro.
    const velos = new THREE.Group();
    for (let i = 0; i < 7; i++) {
      const k = i / 6;
      const g = new THREE.SphereGeometry(8.6 - 6.6 * k, 48, 24, r() * 6.28, Math.PI * (1.25 + 0.3 * r()), 0.35, Math.PI - 0.7);
      const color = new THREE.Color(AZUL_TENUE).lerp(new THREE.Color(CALIDO), k ** 2.2);
      const m = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.05 + 0.07 * k, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
      const borde = new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false });
      const aristas = new THREE.EdgesGeometry(g, 60);
      recursos.push(g, m, borde, aristas);
      const velo = new THREE.Mesh(g, m);
      velo.add(new THREE.LineSegments(aristas, borde));
      velo.rotation.set(r() * 1.2 - 0.6, r() * 6.28, r() * 1.2 - 0.6);
      velo.userData.giro = (r() - 0.5) * 0.03;
      velos.add(velo);
    }
    grupo.add(velos);
    girar = (t) => { velos.rotation.y = t * 0.015; };
  } else {
    // Hilos verticales suspendidos; el plano y = 0 enciende los que atraviesa.
    const frios = [];
    const calidos = [];
    for (let i = 0; i < 620; i++) {
      const rad = 8.6 * Math.sqrt(r());
      const a = r() * 6.2832;
      const largo = 0.4 + 3.2 * r() * r();
      const y = (r() * 2 - 1) * 7 * Math.sqrt(Math.max(0, 1 - (rad / 9) ** 2));
      const x = Math.cos(a) * rad;
      const z = Math.sin(a) * rad;
      (y - largo / 2 < 0 && y + largo / 2 > 0 ? calidos : frios).push(x, y - largo / 2, z, x, y + largo / 2, z);
    }
    const aro = [];
    for (let k = 0; k < 96; k++) {
      const a0 = (k * 6.2832) / 96;
      const a1 = ((k + 1) * 6.2832) / 96;
      aro.push(Math.cos(a0) * 8.8, 0, Math.sin(a0) * 8.8, Math.cos(a1) * 8.8, 0, Math.sin(a1) * 8.8);
    }
    lineas(frios, AZUL, 0.5);
    lineas(calidos, CALIDO, 0.95);
    lineas(aro, CALIDO, 0.35);
    grupo.rotation.x = 0.22;
    girar = (t) => { grupo.rotation.y = t * 0.015; };
  }

  return {
    grupo,
    actualizar(t) { girar?.(t); },
    liberar() { for (const x of recursos) x.dispose(); grupo.removeFromParent(); },
  };
}
