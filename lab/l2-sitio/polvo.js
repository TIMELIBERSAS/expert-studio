// Motas tenues alrededor del recorrido: dan profundidad a la oscuridad y hacen visible el viaje
// (sin ellas, en un espacio vacío no se percibe que el colibrí avanza). Una sola llamada de dibujo.

/** Generador determinista: las capturas se repiten igual. */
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

const CANTIDAD = { alto: 1400, medio: 800, bajo: 320 };

export function crearPolvo({ THREE, camino, calidad, relacionPixeles, color = 0x8ea2d6, opacidad = 0.5 }) {
  const n = CANTIDAD[calidad] ?? CANTIDAD.medio;
  const r = azar(27);
  const posiciones = new Float32Array(n * 3);
  const v = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    const { pos } = camino.ave(r(), v);
    // Dirección uniforme y radio entre 2,5 y 30: nada tan cerca del camino como para tapar al colibrí.
    const z = r() * 2 - 1;
    const a = r() * Math.PI * 2;
    const h = Math.sqrt(1 - z * z);
    const radio = 2.5 + 27.5 * Math.cbrt(r());
    posiciones[i * 3] = pos.x + radio * h * Math.cos(a);
    posiciones[i * 3 + 1] = pos.y + radio * z * 0.7;
    posiciones[i * 3 + 2] = pos.z + radio * h * Math.sin(a);
  }
  const geometria = new THREE.BufferGeometry();
  geometria.setAttribute('position', new THREE.BufferAttribute(posiciones, 3));
  const material = new THREE.PointsMaterial({
    color, size: 1.5 * relacionPixeles, sizeAttenuation: false,
    transparent: true, opacity: opacidad, depthWrite: false, fog: true,
  });
  const grupo = new THREE.Points(geometria, material);
  grupo.name = 'polvo';
  grupo.frustumCulled = false;
  return { grupo, liberar() { geometria.dispose(); material.dispose(); } };
}
