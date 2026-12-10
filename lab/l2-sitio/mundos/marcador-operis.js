// MARCADOR PROVISIONAL del mundo Operis: dos poliedros de alambre anidados con sus vértices como
// puntos. No representa nada del producto; solo ocupa su lugar. El enchufe está en marcador-gastro.js.

export function crearMundo({ THREE, calidad }) {
  const grupo = new THREE.Group();
  grupo.name = 'mundo-operis-provisional';
  const detalle = calidad === 'bajo' ? 0 : 1;
  const lineas = new THREE.LineBasicMaterial({ color: 0x8ea2e6, transparent: true, opacity: 0 });
  const puntos = new THREE.PointsMaterial({ color: 0xc4d0ff, size: 3, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false });
  const piezas = [[8.6, detalle], [4.6, 0]].map(([radio, d]) => {
    const solido = new THREE.IcosahedronGeometry(radio, d);
    const aristas = new THREE.EdgesGeometry(solido, 1);
    const alambre = new THREE.LineSegments(aristas, lineas);
    const nodos = new THREE.Points(solido, puntos);
    const pieza = new THREE.Group();
    pieza.add(alambre, nodos);
    grupo.add(pieza);
    return { pieza, solido, aristas };
  });
  const nucleoMaterial = new THREE.MeshBasicMaterial({ color: 0xb7d46a, transparent: true, opacity: 0 });
  const nucleo = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), nucleoMaterial);
  grupo.add(nucleo);

  return {
    grupo,
    actualizar(t, progreso) {
      const e = progreso * progreso * (3 - 2 * progreso);
      lineas.opacity = 0.62 * e;
      puntos.opacity = 0.9 * e;
      nucleoMaterial.opacity = e;
      grupo.scale.setScalar(0.9 + 0.1 * e);
      piezas[0].pieza.rotation.set(0.3, t * 0.035, 0);
      piezas[1].pieza.rotation.set(t * 0.05, 0.5, -t * 0.06);
    },
    liberar() {
      for (const p of piezas) { p.solido.dispose(); p.aristas.dispose(); }
      nucleo.geometry.dispose();
      lineas.dispose();
      puntos.dispose();
      nucleoMaterial.dispose();
    },
  };
}
